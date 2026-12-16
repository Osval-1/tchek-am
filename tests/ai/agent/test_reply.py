"""The assistant writes its own conversational words; the text guard is the backstop."""

import json

import pytest
from langchain_core.messages import AIMessage
from pydantic import ValidationError

from tchekam.ai.agent import textguard
from tchekam.ai.agent.execution import claim
from tchekam.ai.agent.graph import build_graph
from tchekam.ai.agent.models import fake_model
from tchekam.ai.agent.render import render
from tchekam.ai.agent.schemas import ResponseAction
from tchekam.ai.models import AgentDelivery, AgentTurn
from tchekam.conversations.models import Conversation
from tchekam.i18n import t

pytestmark = pytest.mark.django_db(transaction=True)


def reply(text):
    return AIMessage(content=json.dumps({"kind": "reply", "text": text}))


def run_graph(run, messages):
    ctx = claim(run.pk)
    ctx.model = fake_model(messages)
    return ctx, build_graph(ctx).invoke({"run_id": run.pk})


def test_the_model_can_answer_in_its_own_words(make_run, fake_channel):
    run = make_run("hello")
    words = "Hi! Send me a number, a screenshot or a voice note and I'll look into it."

    _, state = run_graph(run, [reply(words)])

    assert state["completed"]
    assert AgentDelivery.objects.get(run=run).text == words
    assert AgentTurn.objects.filter(run=run).count() == 2  # remembered for the next turn


def test_results_keep_the_reviewed_text_after_the_models_lead_in(make_run, fake_channel):
    run = make_run("Check 677123456")
    tool_call = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "check_number",
                "args": {"numbers": ["677123456"]},
                "id": "call-1",
                "type": "tool_call",
            }
        ],
    )
    final = AIMessage(content=json.dumps({"kind": "results", "handles": ["r1"], "text": "Voilà :"}))

    _, state = run_graph(run, [tool_call, final])

    sent = [d.text for d in AgentDelivery.objects.filter(run=run).order_by("index")]
    assert sent[0] == "Voilà :"
    assert t("check.number.green", "en") in sent[1]  # the verdict is code-written, not the model's


@pytest.mark.parametrize(
    "words",
    [
        "Good news, that seller is safe to pay.",
        "Don't worry, it's not a scam.",
        "Ce vendeur est un arnaqueur.",
        "He is a scammer, avoid him.",
        "Call me on 677 12 34 56.",
        "Look at www.tchek-am.example now",
        "What do you want to do?\n1. Check a number\n2. Report a scam",
        "Reply 1 to continue",
        "Tapez 4 pour signaler",
        "\U0001f7e2 all good",
        "I guarantee you'll get your money back.",
    ],
)
def test_text_that_reads_like_a_verdict_or_a_menu_never_reaches_the_user(
    make_run, fake_channel, words
):
    run = make_run("hello")

    _, state = run_graph(run, [reply(words)])

    assert state["outcome"] == "fallback"
    assert AgentDelivery.objects.get(run=run).text == t("common.coming_soon", "en")


@pytest.mark.parametrize(
    "words",
    [
        "Of course. Send me the number you want me to look at.",
        "I'm sorry that happened. You did the right thing by stopping. Tell me what was sent.",
        "Pas de souci, envoyez-moi la capture d'écran et je regarde ça.",
        "No wahala, abeg paste di message make I check am for you.",
        "A seller asking for money upfront and rushing you is a common warning sign.",
    ],
)
def test_ordinary_helpful_text_is_allowed(words):
    assert textguard.violation(words) is None


def test_reply_needs_text_and_no_handles():
    with pytest.raises(ValidationError):
        ResponseAction(kind="reply")
    with pytest.raises(ValidationError):
        ResponseAction(kind="reply", text="hi", handles=["r1"])


def test_text_is_not_allowed_on_other_kinds():
    for kind in ("advice", "clarify", "handoff", "language"):
        with pytest.raises(ValidationError):
            ResponseAction(kind=kind, text="hello")


def test_reply_renders_exactly_the_text(make_run):
    ctx = claim(make_run("hello").pk)
    assert render(ResponseAction(kind="reply", text="  Hello!  "), ctx) == ["Hello!"]


def test_plain_prose_is_accepted_as_the_reply(make_run, fake_channel):
    run = make_run("hello")

    _, state = run_graph(run, [AIMessage(content="Hi! What can I check for you today?")])

    assert state["completed"]
    assert AgentDelivery.objects.get(run=run).text == "Hi! What can I check for you today?"


def test_prose_after_a_tool_keeps_the_reviewed_result(make_run, fake_channel):
    run = make_run("Check 677123456")
    tool_call = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "check_number",
                "args": {"numbers": ["677123456"]},
                "id": "c1",
                "type": "tool_call",
            }
        ],
    )

    run_graph(run, [tool_call, AIMessage(content="Here is what I found:")])

    sent = [d.text for d in AgentDelivery.objects.filter(run=run).order_by("index")]
    assert sent[0] == "Here is what I found:"
    assert t("check.number.green", "en") in sent[1]


def test_prose_is_guarded_like_json(make_run, fake_channel):
    run = make_run("hello")

    _, state = run_graph(run, [AIMessage(content="That seller is a scammer.")])

    assert state["outcome"] == "fallback"


@pytest.mark.parametrize("sequence,has_link", [(1, True), (2, False)])
def test_code_adds_the_privacy_link_to_the_first_reply_only(
    make_run, actor, fake_channel, settings, sequence, has_link
):
    Conversation.objects.filter(user=actor).update(agent_sequence=sequence - 1)
    words = "Welcome! What can I check for you?"
    run = make_run("Hello")
    run_graph(run, [reply(words)])
    text = AgentDelivery.objects.get(run=run).text
    terms = t("menu.terms", "en", url=settings.TERMS_URL)
    assert text == (f"{words}\n\n{terms}" if has_link else words)
