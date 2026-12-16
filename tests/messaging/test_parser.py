import pytest

from tchekam.messaging.parser import parse_payload


@pytest.mark.parametrize(
    ("fixture", "message_id", "phone", "text"),
    [
        ("private_text_received", "MSG-PRIV-1", "237670000001", "Hello bot"),
        ("private_text_personal", "MSG-PRIV-2", "237670000002", "Is this number safe?"),
    ],
)
def test_private_text_from_lid_and_phone_chats(payload, fixture, message_id, phone, text):
    msg = parse_payload(payload(fixture))

    assert msg.message_id == message_id
    assert msg.chat_type == "private"
    assert msg.group_jid is None
    assert msg.kind == "text"
    assert msg.text == text
    assert msg.sender_phone == phone
    assert msg.media is None


def test_sender_phone_is_none_when_only_a_lid_is_known(payload):
    data = payload("private_text_received")
    data["payload"]["_data"]["Info"] = {}

    msg = parse_payload(data)

    assert msg.sender_jid == "123456789012345@lid"
    assert msg.sender_phone is None


def test_group_text(payload):
    msg = parse_payload(payload("group_text"))

    assert msg.chat_type == "group"
    assert msg.group_jid == "120363000000000001@g.us"
    assert msg.sender_jid == "987654321098765@lid"
    assert msg.sender_phone == "237670000003"
    assert msg.text == "Anyone know this seller?"


def test_group_message_id_drops_the_poster(payload):
    data = payload("group_text")
    data["payload"]["id"] = "false_120363000000000001@g.us_ABC123_237670000003@c.us"

    assert parse_payload(data).message_id == "false_120363000000000001@g.us_ABC123"


def test_image_with_caption(payload):
    msg = parse_payload(payload("image_caption"))

    assert msg.kind == "image"
    assert msg.text == "Look at this receipt"
    assert msg.media["type"] == "imageMessage"
    assert msg.media["mimetype"] == "image/jpeg"


def test_audio(payload):
    msg = parse_payload(payload("audio"))

    assert msg.kind == "audio"
    assert msg.text is None
    assert msg.media["type"] == "audioMessage"


@pytest.mark.parametrize(
    ("mimetype", "proto"),
    [
        ("video/mp4", {"videoMessage": {}}),
        ("image/webp", {"stickerMessage": {}}),
        ("image/jpeg", {"documentMessage": {}}),
        ("application/pdf", {}),
    ],
)
def test_other_media_is_not_treated_as_a_photo(payload, mimetype, proto):
    data = payload("image_caption")
    data["payload"]["media"]["mimetype"] = mimetype
    data["payload"]["_data"]["Message"] = proto

    assert parse_payload(data).kind == "other"


def test_contact_card_exposes_vcard_as_text(payload):
    msg = parse_payload(payload("contact_card"))

    assert msg.kind == "contact"
    assert "237690000000" in msg.text


def test_empty_message_is_other(payload):
    data = payload("private_text_received")
    data["payload"]["body"] = ""

    msg = parse_payload(data)

    assert msg.kind == "other"
    assert msg.text is None


@pytest.mark.parametrize("chat", ["status@broadcast", "123@newsletter"])
def test_statuses_and_channels_are_ignored(payload, chat):
    data = payload("private_text_received")
    data["payload"]["from"] = chat

    assert parse_payload(data) is None


def test_from_me_is_ignored(payload):
    assert parse_payload(payload("from_me")) is None


@pytest.mark.parametrize(
    "garbage",
    [
        {},
        {"event": "message"},
        {"event": "message", "payload": None},
        {"event": "message", "payload": {"id": "x"}},
        {"event": "message", "payload": {"from": "1@c.us"}},
        {"event": "session.status", "payload": {"status": "WORKING"}},
        [],
        "string",
    ],
)
def test_malformed_payloads_return_none(garbage):
    assert parse_payload(garbage) is None


def test_inbound_text_is_cut_to_the_hard_maximum(payload):
    data = payload("private_text_received")
    data["payload"]["body"] = "a" * 9000

    assert parse_payload(data).text == "a" * 4000
