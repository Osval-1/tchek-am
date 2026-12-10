"""Turn a WAHA webhook payload into an InboundMessage.

Every lookup is defensive: wrong types or missing fields mean "not a message", never a crash.
The fields under `_data` are specific to the GOWS engine.
"""

import re
from typing import Any

from .channel import InboundMessage, Kind

_PHONE_JID_SUFFIXES = ("@c.us", "@s.whatsapp.net")
_IGNORED_CHAT_SUFFIXES = ("@broadcast", "@newsletter")  # statuses and channels
_CONTACT_KEYS = ("contactMessage", "contactsArrayMessage")
_OTHER_MEDIA_KEYS = ("videoMessage", "documentMessage", "stickerMessage")


def _dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _str(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _phone_from_jid(jid: Any) -> str | None:
    # Only "<number>@c.us" or "@s.whatsapp.net" encodes a phone number; a "@lid" never does.
    if isinstance(jid, str) and jid.endswith(_PHONE_JID_SUFFIXES):
        return re.sub(r"\D", "", jid.split("@")[0].split(":")[0]) or None
    return None


def _timestamp(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


# Hard cap on inbound text, applied here so no handler (story, edits, checks) ever parses an
# unbounded string. The story itself is capped at the same size in reports.flow.
MAX_TEXT_CHARS = 4000


def _media_type(proto: dict, mimetype: str) -> tuple[Kind, str]:
    for key in _OTHER_MEDIA_KEYS:
        if key in proto:
            return "other", key
    if "imageMessage" in proto:
        return "image", "imageMessage"
    if "audioMessage" in proto or mimetype.startswith("audio/"):
        return "audio", "audioMessage"
    if mimetype == "image/webp":
        return "other", "stickerMessage"
    if mimetype.startswith("image/"):
        return "image", "imageMessage"
    return "other", "documentMessage"


def _content(body: dict) -> tuple[Kind, str | None, dict | None]:
    """Return (kind, text, media)."""
    text = _str(body.get("body"))
    proto = _dict(_dict(body.get("_data")).get("Message"))
    cards = body.get("vCards")
    vcards = [v for v in cards if _str(v)] if isinstance(cards, list) else []
    if vcards or any(key in proto for key in _CONTACT_KEYS):
        return "contact", "\n".join(vcards) or text, None
    media = _dict(body.get("media"))
    if media or body.get("hasMedia") is True:
        mimetype = _str(media.get("mimetype")) or ""
        kind, media_type = _media_type(proto, mimetype)
        descriptor: dict[str, Any] = {"type": media_type}
        if url := _str(media.get("url")):
            descriptor["url"] = url
        if mimetype:
            descriptor["mimetype"] = mimetype
        return kind, text, descriptor
    return ("text", text, None) if text else ("other", None, None)


def parse_payload(payload: Any) -> InboundMessage | None:
    """Return the normalised message, or None for anything we must not act on."""
    if not isinstance(payload, dict) or payload.get("event") != "message":
        return None
    body = _dict(payload.get("payload"))
    message_id = _str(body.get("id"))
    chat = _str(body.get("from"))
    if message_id is None or chat is None or body.get("fromMe") is True:
        return None
    if chat.endswith(_IGNORED_CHAT_SUFFIXES):
        return None

    participant = _str(body.get("participant"))
    is_group = bool(participant) or chat.endswith("@g.us")
    if is_group:
        # "false_<group>_<id>_<poster>": drop the poster, so the id we keep names nobody.
        message_id = "_".join(message_id.split("_")[:3])
    sender_jid = participant if is_group else chat
    info = _dict(_dict(body.get("_data")).get("Info"))
    # With LID addressing the phone number is only in the "alternate" sender field.
    candidates = (sender_jid, info.get("SenderAlt"), info.get("Sender"))
    phone = next((p for jid in candidates if (p := _phone_from_jid(jid))), None)

    kind, text, media = _content(body)
    return InboundMessage(
        message_id=message_id,
        sender_phone=phone,
        sender_jid=sender_jid,
        chat_type="group" if is_group else "private",
        group_jid=chat if is_group else None,
        kind=kind,
        text=text[:MAX_TEXT_CHARS] if text else text,
        media=media,
        timestamp=_timestamp(body.get("timestamp")),
        raw_event="message",
    )


def _scalars(source: dict, fields: tuple[str, ...]) -> dict:
    return {name: source[name] for name in fields if isinstance(source.get(name), str | int)}


def storable_payload(payload: dict, msg: InboundMessage) -> dict:
    """The payload as it may be persisted. Private messages are kept as received.

    A group message is rebuilt from scratch (ADR-012): ids and the timestamp, and for an image
    only the file pointer. Message text, captions, quoted messages, vCards, display names and
    thumbnails are never stored for anyone in a group. Whitelists, so a field the engine adds
    later is dropped, not kept.
    """
    if msg.chat_type != "group":
        return payload
    body = _dict(payload.get("payload"))
    stored: dict[str, Any] = {
        **_scalars(body, ("from", "participant", "fromMe", "timestamp")),
        "id": msg.message_id,
        "redacted": msg.kind,
    }
    sender_alt = _scalars(_dict(_dict(body.get("_data")).get("Info")), ("SenderAlt", "Sender"))
    if sender_alt:
        stored["_data"] = {"Info": sender_alt}
    if msg.kind == "image" and msg.media is not None:
        stored["media"] = _scalars(_dict(body.get("media")), ("url", "mimetype"))
        stored["hasMedia"] = True
    return {"event": msg.raw_event, "payload": stored}


def scrubbed_group_payload(payload: Any) -> dict | None:
    """A stored group payload minus the poster and the media pointer, or None if `payload`
    is not a redacted group payload (or is already scrubbed).

    Used once a group message is known not to need ingesting (ISSUES.md Issue 20 follow-up c).
    Keeps the message id, the group jid, the kind marker and the timestamp.
    """
    stored = _dict(_dict(payload).get("payload"))
    if "redacted" not in stored or stored.get("scrubbed") is True:
        return None
    return {
        "event": payload.get("event"),
        "payload": {
            **_scalars(stored, ("id", "from", "fromMe", "timestamp")),
            "redacted": stored["redacted"],
            "scrubbed": True,
        },
    }
