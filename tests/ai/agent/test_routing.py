from unittest.mock import patch

import pytest
from django.db import transaction

from tchekam.ai.models import AgentControl, AgentRun
from tchekam.conversations.models import Conversation
from tchekam.conversations.router import Context, route
from tchekam.messaging.parser import parse_payload

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "kind,text,agent",
    [
        ("text", "Is 677123456 OK to pay?", True),
        ("text", "And what should I do now?", True),
        ("text", "Is this a scam?", True),
        ("text", "Help me after I sent money", True),
        ("text", "677123456", False),
        ("text", "1", True),
        ("image", "payment screenshot", True),
        ("audio", "", True),
        ("text", "MENU", True),
        ("text", "lang", True),
        ("text", "report", True),
        ("text", "help", True),
        ("text", "appeal", False),
        ("text", "STOP TRAINING", False),
    ],
)
def test_routing_matrix(make_run, actor, kind, text, agent):
    source = make_run(text, kind=kind)
    event = source.inbound
    source.delete()  # fixture creates a stored inbound; the router must create the run itself
    conv = Conversation.objects.get(user=actor)
    context = Context(actor, conv, parse_payload(event.payload))
    with transaction.atomic(), patch("tchekam.conversations.router.dispatch", return_value=[]):
        route(context)
    assert AgentRun.objects.filter(inbound=event).exists() is agent
    if agent:
        assert context.jobs[0][0] == "agent.process"
        assert set(context.jobs[0][1]) == {"run_id", "queue", "lock"}


def test_agent_off_preserves_embedded_number_shortcut(make_run, actor):
    AgentControl.objects.filter(pk=1).update(enabled=False)
    run = make_run("Check 677123456 please")
    msg = parse_payload(run.inbound.payload)
    run.delete()
    with patch("tchekam.conversations.router.dispatch", return_value=[]) as dispatch:
        route(Context(actor, Conversation.objects.get(user=actor), msg))
    assert dispatch.call_args.args[1] == "check_number"


def test_active_flow_is_never_agent(make_run, actor):
    run = make_run("And what now?")
    msg = parse_payload(run.inbound.payload)
    run.delete()
    conv = Conversation.objects.get(user=actor)
    conv.flow = "await_number"
    with patch("tchekam.conversations.router.queue_turn", create=True) as queue:
        route(Context(actor, conv, msg))
    assert not queue.called
    assert not AgentRun.objects.exists()


def test_first_message_from_new_user_keeps_its_agent_run(make_run, actor):
    source = make_run("Hello, is this a scam?")
    event = source.inbound
    source.delete()
    actor.language = None
    actor.save(update_fields=["language"])
    conv = Conversation.objects.get(user=actor)
    context = Context(actor, conv, parse_payload(event.payload))
    with transaction.atomic():
        replies = route(context)
    run = AgentRun.objects.get(inbound=event)
    conv.refresh_from_db()
    assert actor.language == "en"
    assert replies == []  # no scripted welcome: the assistant answers first
    assert run.status == "pending"
    assert run.generation == conv.agent_generation


@pytest.mark.parametrize("text", ["MENU", "lang"])
def test_scripted_commands_stay_when_agent_is_off(make_run, actor, text):
    AgentControl.objects.filter(pk=1).update(enabled=False)
    run = make_run(text)
    msg = parse_payload(run.inbound.payload)
    run.delete()
    replies = route(Context(actor, Conversation.objects.get(user=actor), msg))
    assert replies
    assert not AgentRun.objects.exists()
