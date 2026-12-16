"""Builds webhook bodies in the shape WAHA's GOWS engine posts them."""


def message(
    message_id,
    chat,
    text="",
    *,
    phone=None,
    participant=None,
    media=None,
    proto=None,
    from_me=False,
    timestamp=1633456789,
    event="message",
):
    """`chat` is a JID. `phone` fills SenderAlt, where GOWS puts the number behind a LID.
    `media` is a mimetype; `proto` is the raw WhatsApp message the engine passes through.
    """
    info = {"SenderAlt": f"{phone}@s.whatsapp.net"} if phone else {}
    body = {
        "id": message_id,
        "from": chat,
        "fromMe": from_me,
        "timestamp": timestamp,
        "body": text,
        "hasMedia": media is not None,
        "_data": {"Info": info, "Message": proto or {}},
    }
    if participant:
        body["participant"] = participant
    if media is not None:
        body["media"] = {
            "url": f"http://localhost:3000/api/files/default/{message_id}",
            "mimetype": media,
        }
    return {"event": event, "session": "default", "payload": body}
