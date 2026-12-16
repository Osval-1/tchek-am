"""Input router: turns one inbound private message into replies.

Flow and intent handlers register here by name. Later issues plug in by calling
`register_intent` / `register_flow`; intents nobody has registered answer "coming soon".
"""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.utils import timezone

from tchekam.i18n import t
from tchekam.identifiers.phone import find_numbers, normalize_cm_number
from tchekam.messaging.channel import InboundMessage

from .language import detect_language, explicit_language
from .models import BotUser, Conversation

MAX_NUMBERS = 10  # the check handler decides how many it actually checks
# Keywords only count in short messages, so a pasted message that mentions "scam" is still checked.
# Verbs state an intent ("je veux signaler une arnaque"), so they get a longer allowance than
# the bare nouns, which also appear in pasted scam messages.
VERB_MAX_WORDS = 8
NOUN_MAX_WORDS = 4
PROMPT_TTL = timedelta(minutes=30)
LANGUAGES = {
    "1": BotUser.Language.FR,
    "2": BotUser.Language.EN,
    "3": BotUser.Language.PCM,
    "fr": BotUser.Language.FR,
    "en": BotUser.Language.EN,
    "pcm": BotUser.Language.PCM,
}
REPORT_VERBS = {"report", "signaler", "signalement"}
REPORT_NOUNS = {"arnaque", "scam"}
HELP_WORDS = {"help", "aide"}
# Answers to "product photo or scam evidence?" given in words.
IMAGE_REPORT_WORDS = {
    "proof",
    "preuve",
    "evidence",
    "scam",
    "arnaque",
    "report",
    "signaler",
    "signalement",
    "escroquerie",
    "reporter",
}
IMAGE_CHECK_WORDS = {"product", "produit", "item", "article", "check", "verifier", "verifie"}
APPEAL_WORDS = {"appeal", "contester", "contest"}
GLOBAL_COMMANDS = {
    "menu": "menu",
    "0": "menu",
    "lang": "lang",
    "langue": "lang",
    "langage": "lang",
    "stop group": "group_opt_out",
    "stop groupe": "group_opt_out",
    "stop training": "training_opt_out",
    "appeal": "appeal",
    "contester": "appeal",
    "contest": "appeal",
}
# Data-protection requests are honoured even before onboarding and even for blocked users: a
# group member who never used the bot must be able to opt out with their first message, and
# blocking someone must never keep their group photos collected or their voice notes used for
# training. The handlers answer without needing a language.
DATA_PROTECTION_COMMANDS = {"group_opt_out", "training_opt_out"}
# Scripted shortcuts that the assistant replaces when it is available (ADR-029).
BACKUP_COMMANDS = {"menu", "lang"}
# Menu digit -> prompt flow that waits for the input, then dispatches the intent.
MENU_PROMPTS = {
    "1": ("await_number", "prompt.send_number"),
    "2": ("await_photo", "prompt.send_photo"),
    "3": ("await_message", "prompt.send_message"),
}


@dataclass
class Reply:
    text: str
    image_url: str | None = None


@dataclass
class Context:
    user: BotUser
    conversation: Conversation
    msg: InboundMessage
    extra: dict[str, Any] = field(default_factory=dict)  # intent arguments, e.g. "numbers"
    jobs: list[tuple[str, dict[str, Any]]] = field(default_factory=list)

    def enqueue_after(self, name: str, **kwargs: Any) -> None:
        """Queue a background task to run once this message's transaction has committed.

        Handlers run under the conversation row lock, so slow work (downloads, AI) goes here.
        """
        self.jobs.append((name, kwargs))

    @property
    def lang(self) -> str | None:
        return self.user.language


Handler = Callable[[Context], list[Reply]]
FLOWS: dict[str, Handler] = {}
INTENTS: dict[str, Handler] = {}


def register_flow(name: str, handler: Handler) -> None:
    FLOWS[name] = handler


def register_intent(name: str, handler: Handler) -> None:
    INTENTS[name] = handler


def say(ctx: Context, key: str, **fmt: object) -> list[Reply]:
    return [Reply(t(key, ctx.lang, **fmt))]


def dispatch(ctx: Context, intent: str, **extra: Any) -> list[Reply]:
    """Leave any prompt flow and hand over to an intent; the handler may start its own flow."""
    ctx.conversation.reset()
    ctx.extra.update(extra)
    handler = INTENTS.get(intent)
    if handler is None:
        return say(ctx, "common.coming_soon")
    return handler(ctx)


def start_flow(
    conv: Conversation,
    name: str,
    step: str = "",
    state: dict[str, Any] | None = None,
    ttl: timedelta | None = None,
) -> None:
    """Enter a flow. With a ttl the router drops the flow once it has gone stale."""
    from tchekam.ai.agent.execution import invalidate

    if conv.pk:
        invalidate(conv)
    else:
        conv.agent_generation += 1
    conv.flow = name
    conv.step = step
    conv.state = state or {}
    conv.expires_at = timezone.now() + ttl if ttl else None


def normalize(text: str | None) -> str:
    """Lower-case, accent-free, punctuation-free, single-spaced."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
    return " ".join(re.sub(r"[^\w\s]", " ", stripped).split())


def _numbers(msg: InboundMessage) -> list[str]:
    """Cameroonian numbers in a text or contact card, as E.164, at most MAX_NUMBERS."""
    text = msg.text or ""
    if msg.kind == "contact":
        values = [line.partition(":")[2] for line in text.splitlines() if line[:3].upper() == "TEL"]
        found = [n for v in values if (n := normalize_cm_number(v))]
    elif msg.kind == "text":
        # A number typed alone may be a fixed line; inside a sentence only mobiles are matched.
        alone = normalize_cm_number(text.strip())
        found = [alone] if alone else find_numbers(text)
    else:
        found = []
    return list(dict.fromkeys(found))[:MAX_NUMBERS]


def _show_menu(ctx: Context, first: bool = False) -> list[Reply]:
    ctx.conversation.reset()
    parts = [t("menu.main", ctx.lang), t("menu.terms", ctx.lang, url=settings.TERMS_URL)]
    if first:  # the welcome line is for the first menu after onboarding only
        parts.insert(0, t("menu.welcome", ctx.lang))
    return [Reply("\n\n".join(parts))]


def _start_language_picker(ctx: Context) -> list[Reply]:
    ctx.conversation.reset()
    start_flow(ctx.conversation, "language_pick")
    return say(ctx, "lang.picker")


def _language_pick(ctx: Context) -> list[Reply]:
    text = ctx.msg.text if ctx.msg.kind == "text" else None
    # Someone may answer with a word, a sentence ("English please") or the old 1/2/3.
    choice = LANGUAGES.get(normalize(text)) or explicit_language(text) or detect_language(text)
    if choice is None:
        return say(ctx, "lang.picker")
    ctx.user.language = choice
    ctx.user.save(update_fields=["language"])
    return _show_menu(ctx, first=True)


def _ask_image_choice(ctx: Context) -> list[Reply]:
    state = {"pending_image": ctx.msg.media, "pending_image_msg_id": ctx.msg.message_id}
    start_flow(ctx.conversation, "image_choice", state=state, ttl=PROMPT_TTL)
    return say(ctx, "image.choice")


def _image_choice(ctx: Context) -> list[Reply]:
    state = ctx.conversation.state
    if ctx.msg.kind == "image":  # a newer image replaces the pending one
        return _ask_image_choice(ctx)
    choice = normalize(ctx.msg.text) if ctx.msg.kind == "text" else ""
    intent = {"1": "check_photo", "2": "report"}.get(choice)
    if intent is None and choice:
        # Answered in words ("a product", "preuve", "e be proof"): the nearest short phrase wins.
        words = set(choice.split())
        if len(words) <= 8:
            wants_report = words & IMAGE_REPORT_WORDS
            wants_check = words & IMAGE_CHECK_WORDS
            if wants_report and not wants_check:
                intent = "report"
            elif wants_check and not wants_report:
                intent = "check_photo"
    if intent is None:
        return say(ctx, "image.choice")
    return dispatch(
        ctx,
        intent,
        image=state.get("pending_image"),
        image_msg_id=state.get("pending_image_msg_id"),
    )


def _await_number(ctx: Context) -> list[Reply]:
    numbers = _numbers(ctx.msg)
    if not numbers:
        return say(ctx, "prompt.no_number")
    return dispatch(ctx, "check_number", numbers=numbers)


def _await_photo(ctx: Context) -> list[Reply]:
    if ctx.msg.kind != "image":
        return say(ctx, "prompt.expected_photo")
    return dispatch(ctx, "check_photo", image=ctx.msg.media, image_msg_id=ctx.msg.message_id)


def _await_message(ctx: Context) -> list[Reply]:
    if ctx.msg.kind != "text" or not ctx.msg.text:
        return say(ctx, "prompt.expected_message")
    return dispatch(ctx, "check_message")


def _route_idle(ctx: Context) -> list[Reply]:
    msg = ctx.msg
    from tchekam.ai.agent.execution import queue_turn

    # The assistant takes everything but cheap bare-number/contact checks. Natural text
    # containing a number must reach it before the legacy embedded-number branch. What follows
    # the queue_turn call is the scripted backup for when it is not available.
    norm = normalize(msg.text)
    eligible = msg.kind in ("image", "audio") or (
        msg.kind == "text"
        and bool(norm)
        and normalize_cm_number((msg.text or "").strip()) is None
    )
    if eligible and queue_turn(ctx):
        ctx.extra["agent_queued"] = True
        return ctx.extra.pop("agent_reply", [])
    if msg.kind == "image":
        return _ask_image_choice(ctx)
    if msg.kind == "audio":
        return dispatch(ctx, "report")
    if msg.kind not in ("text", "contact"):
        return say(ctx, "common.unsupported")
    numbers = _numbers(msg)
    if msg.kind == "text" and set(normalize(msg.text).split()) & APPEAL_WORDS:
        # Someone else's number next to the word ("Contest winner call 677...") is a normal check.
        short = len((msg.text or "").split()) <= VERB_MAX_WORDS
        if short and set(numbers) <= {ctx.user.wa_phone}:
            return dispatch(ctx, "appeal", typed_numbers=numbers)
    if numbers:
        return dispatch(ctx, "check_number", numbers=numbers)
    if msg.kind == "contact":
        return say(ctx, "prompt.no_number")

    norm = normalize(msg.text)
    if not norm:
        return say(ctx, "common.unsupported")
    if norm in MENU_PROMPTS:
        flow, prompt = MENU_PROMPTS[norm]
        start_flow(ctx.conversation, flow, ttl=PROMPT_TTL)
        return say(ctx, prompt)
    # Count on the raw whitespace split so elisions ("j'ai") are one word, not two.
    count = len((msg.text or "").split())
    words = set(norm.split())
    if norm == "4" or (count <= VERB_MAX_WORDS and words & REPORT_VERBS):
        return dispatch(ctx, "report")
    if count <= NOUN_MAX_WORDS and words & REPORT_NOUNS:
        return dispatch(ctx, "report")
    if norm == "5" or (count <= VERB_MAX_WORDS and words & HELP_WORDS):
        return dispatch(ctx, "help")
    if norm == "6":
        return dispatch(ctx, "appeal")
    if norm.isdigit() and len(norm) <= 2:  # a menu choice that does not exist
        return _show_menu(ctx)
    return dispatch(ctx, "check_message")


def _onboard(ctx: Context) -> tuple[list[Reply], bool]:
    """Language for someone who has none yet: (replies, handled).

    Their own words usually say it ("Bonjour", "can you check..."), so the first message is
    answered straight away, with a short welcome and the terms link in front. Only when the
    wording is unclear do we ask, in plain words, which language they prefer.
    """
    conv = ctx.conversation
    if conv.flow == "language_pick":
        return _language_pick(ctx), True
    detected = detect_language(ctx.msg.text) if ctx.msg.kind in ("text", "image") else None
    if detected is None:
        return _start_language_picker(ctx), True
    ctx.user.language = detected
    ctx.user.save(update_fields=["language"])
    from tchekam.ai.agent.policy import enabled_for

    if not enabled_for(ctx.user):  # no assistant to answer them: show the plain start screen
        return _show_menu(ctx, first=True), True
    # Dropped if the assistant takes this message: its reply then carries the privacy link.
    welcome = "\n\n".join(
        [t("menu.welcome", ctx.lang), t("menu.terms", ctx.lang, url=settings.TERMS_URL)]
    )
    return [Reply(welcome)], False


def _route(ctx: Context) -> list[Reply]:
    conv = ctx.conversation
    command = _command(ctx)
    welcome: list[Reply] = []
    if ctx.user.language is None and command not in DATA_PROTECTION_COMMANDS:
        # Onboarding comes before everything else: no language, no copy.
        welcome, handled = _onboard(ctx)
        if handled:
            return welcome
    command = _command(ctx)

    if command == "menu":
        return welcome + _show_menu(ctx)
    if command == "lang":
        return _start_language_picker(ctx)
    if command:
        return welcome + dispatch(ctx, command)

    if conv.expires_at and conv.expires_at <= timezone.now():
        conv.reset()  # a stale prompt must not swallow a fresh message
    if conv.flow != Conversation.IDLE:
        handler = FLOWS.get(conv.flow)
        if handler is not None:
            return welcome + handler(ctx)
        conv.reset()  # flow from an older deploy that no longer exists
    replies = _route_idle(ctx)
    return replies if ctx.extra.get("agent_queued") else welcome + replies


def _command(ctx: Context) -> str | None:
    msg = ctx.msg
    command = GLOBAL_COMMANDS.get(normalize(msg.text)) if msg.kind == "text" else None
    # Inside a flow these stay, so there is always a way out of it.
    if command in BACKUP_COMMANDS and ctx.conversation.flow == Conversation.IDLE:
        from tchekam.ai.agent.policy import enabled_for

        if enabled_for(ctx.user):
            return None
    return command


def route(ctx: Context) -> list[Reply]:
    """Route one message; persists the conversation.

    Blocked users get no reply, except for data-protection commands: their STOP GROUP is still
    honoured (and confirmed), so blocking never keeps someone's group photos collected.
    """
    before = (ctx.conversation.flow, ctx.conversation.step, ctx.user.language)
    if ctx.user.blocked:
        command = _command(ctx)
        if command not in DATA_PROTECTION_COMMANDS:
            return []
        replies = dispatch(ctx, command)
    else:
        replies = _route(ctx)
    after = (ctx.conversation.flow, ctx.conversation.step, ctx.user.language)
    if before[2] is None:  # a first language is not a change: onboarding may have queued a run
        after = (*after[:2], None)
    if before != after or _command(ctx) is not None:
        from tchekam.ai.agent.execution import invalidate

        invalidate(ctx.conversation)
    ctx.conversation.save()
    return replies


def _help(ctx: Context) -> list[Reply]:
    return say(ctx, "help.main")


register_intent("help", _help)
register_flow("language_pick", _language_pick)
register_flow("image_choice", _image_choice)
register_flow("await_number", _await_number)
register_flow("await_photo", _await_photo)
register_flow("await_message", _await_message)
