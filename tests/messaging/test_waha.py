import json

import httpx
import pytest

from tchekam.messaging.channel import ChannelError, MediaTooLarge, RateLimited
from tchekam.messaging.parser import parse_payload
from tchekam.messaging.waha import WahaChannel

BASE = "http://waha.test"


def make(responder=lambda r: httpx.Response(201, json={"id": "x"})):
    requests: list[httpx.Request] = []

    def handler(request):
        requests.append(request)
        return responder(request)

    channel = WahaChannel(api_key="key", base_url=BASE, transport=httpx.MockTransport(handler))
    return channel, requests


def sent(requests):
    return json.loads(requests[-1].content)


def test_send_text():
    channel, requests = make()

    channel.send_text("237670000001", "hi")

    assert str(requests[0].url) == f"{BASE}/api/sendText"
    assert requests[0].headers["X-Api-Key"] == "key"
    assert sent(requests) == {"session": "default", "chatId": "237670000001@c.us", "text": "hi"}


def test_send_image_with_caption():
    channel, requests = make()

    channel.send_image("237670000001", "https://r2/x.jpg", caption="cap")

    assert requests[0].url.path == "/api/sendImage"
    assert sent(requests)["file"]["url"] == "https://r2/x.jpg"
    assert sent(requests)["caption"] == "cap"


def test_send_typing_keeps_a_lid():
    channel, requests = make()

    channel.send_typing("123@lid", 1500)

    assert requests[0].url.path == "/api/startTyping"
    assert sent(requests) == {"session": "default", "chatId": "123@lid"}


def test_leave_group():
    channel, requests = make()

    channel.leave_group("1203@g.us")

    assert requests[0].method == "POST"
    assert requests[0].url.path == "/api/default/groups/1203@g.us/leave"


@pytest.mark.parametrize(
    "body",
    [
        {"subject": "Market", "participants": [{}, {}]},
        {"Name": "Market", "Participants": [{}, {}]},
    ],
)
def test_group_metadata_accepts_both_casings(body):
    channel, requests = make(lambda r: httpx.Response(200, json=body))

    assert channel.group_metadata("1203@g.us") == {"subject": "Market", "participants": [{}, {}]}
    assert requests[0].url.path == "/api/default/groups/1203@g.us"


def test_429_raises_rate_limited():
    channel, _ = make(lambda r: httpx.Response(429, headers={"Retry-After": "7"}))

    with pytest.raises(RateLimited) as exc:
        channel.send_text("237670000001", "hi")

    assert exc.value.retry_after == 7


def test_errors_never_carry_the_text_or_recipient():
    channel, _ = make(lambda r: httpx.Response(422, text="237670000001 secret text"))

    with pytest.raises(ChannelError) as exc:
        channel.send_text("237670000001", "secret text")

    assert str(exc.value) == "WAHA sendText: HTTP 422"


def test_transport_error_becomes_channel_error():
    def boom(request):
        raise httpx.ConnectError("down", request=request)

    channel, _ = make(boom)

    with pytest.raises(ChannelError):
        channel.send_text("237670000001", "hi")


def test_download_media_asks_the_configured_server(payload):
    msg = parse_payload(payload("image_caption"))  # its URL says localhost:3000
    channel, requests = make(
        lambda r: httpx.Response(200, content=b"JPEG", headers={"Content-Type": "image/jpeg"})
    )

    assert channel.download_media(msg) == (b"JPEG", "image/jpeg")
    assert str(requests[0].url) == f"{BASE}/api/files/default/MSG-IMG-1"
    assert requests[0].headers["X-Api-Key"] == "key"


@pytest.mark.parametrize(
    "url", ["https://evil.test/steal", "http://localhost:3000/api/files/../sessions", ""]
)
def test_download_media_refuses_anything_but_a_waha_file(payload, url):
    body = payload("image_caption")
    body["payload"]["media"]["url"] = url
    channel, requests = make()

    with pytest.raises(ChannelError):
        channel.download_media(parse_payload(body))
    assert requests == []


def test_download_media_rejects_oversize(payload):
    msg = parse_payload(payload("image_caption"))
    channel, _ = make(lambda r: httpx.Response(200, content=b"x" * (16 * 1024 * 1024 + 1)))

    with pytest.raises(MediaTooLarge):
        channel.download_media(msg)


def test_download_media_without_media_raises(payload):
    channel, requests = make()

    with pytest.raises(ChannelError):
        channel.download_media(parse_payload(payload("private_text_received")))
    assert requests == []
