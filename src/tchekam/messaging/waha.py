"""WAHA (GOWS engine) HTTP adapter. Only tchekam.messaging may import this module (see the
boundary test). Notes on the setup: docs/integrations/waha.md.
"""

from typing import Any
from urllib.parse import quote, urlsplit

import httpx

from .channel import (
    MAX_MEDIA_BYTES,
    ChannelError,
    InboundMessage,
    MediaTooLarge,
    RateLimited,
    refuse_group,
)

TIMEOUT_SECONDS = 30.0
DEFAULT_RETRY_AFTER = 60
MAX_RETRY_AFTER = 3600
FILES_PATH = "/api/files/"


def _retry_after(value: Any) -> int:
    try:
        seconds = int(float(value))
    except (TypeError, ValueError, OverflowError):  # missing, garbage, nan, inf
        return DEFAULT_RETRY_AFTER
    return min(max(seconds, 1), MAX_RETRY_AFTER)


def chat_id(to: str) -> str:
    """Bare digits become a WhatsApp user id; a full JID (@lid, @g.us, @c.us) is kept."""
    if "@" in to:
        return to.replace("@s.whatsapp.net", "@c.us")
    return f"{to.lstrip('+')}@c.us"


class WahaChannel:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        session: str = "default",
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._session = session
        self._api = httpx.Client(
            base_url=base_url.rstrip("/") + "/",
            headers={"X-Api-Key": api_key},
            timeout=TIMEOUT_SECONDS,
            transport=transport,
        )

    def send_text(self, to: str, text: str, *, allow_group: bool = False) -> None:
        refuse_group(to, allow_group)
        self._call("POST", "api/sendText", {**self._target(to), "text": text})

    def send_image(
        self, to: str, image_url: str, caption: str | None = None, *, allow_group: bool = False
    ) -> None:
        refuse_group(to, allow_group)
        body: dict[str, Any] = {
            **self._target(to),
            "file": {"url": image_url, "mimetype": "image/jpeg", "filename": "image.jpg"},
        }
        if caption:
            body["caption"] = caption
        self._call("POST", "api/sendImage", body)

    def send_typing(self, jid: str, ms: int, *, allow_group: bool = False) -> None:
        # WAHA has no duration: the indicator clears when the message is sent.
        refuse_group(jid, allow_group)
        self._call("POST", "api/startTyping", self._target(jid))

    def leave_group(self, group_jid: str) -> None:
        self._call("POST", f"{self._group_path(group_jid)}/leave")

    def group_metadata(self, group_jid: str) -> dict[str, Any]:
        """`{"subject": str, "participants": list}`, whichever casing the engine uses."""
        data = self._call("GET", self._group_path(group_jid))
        if not isinstance(data, dict):
            return {}
        return {
            "subject": data.get("subject") or data.get("Name"),
            "participants": data.get("participants") or data.get("Participants"),
        }

    def download_media(self, msg: InboundMessage) -> tuple[bytes, str]:
        url = msg.media.get("url") if msg.media else None
        if not isinstance(url, str) or not url:
            raise ChannelError("message has no media")
        # WAHA reports its own idea of its host. Keep only the path and ask our configured
        # server, so the API key can never be sent anywhere else.
        path = urlsplit(url).path
        if not path.startswith(FILES_PATH) or ".." in path:
            raise ChannelError("media URL is not a WAHA file")
        data, mimetype = self._fetch(path.lstrip("/"))
        fallback = msg.media.get("mimetype")
        return data, mimetype or (
            fallback if isinstance(fallback, str) else "application/octet-stream"
        )

    def _target(self, to: str) -> dict[str, str]:
        return {"session": self._session, "chatId": chat_id(to)}

    def _group_path(self, group_jid: str) -> str:
        return f"api/{quote(self._session, safe='')}/groups/{quote(group_jid, safe='@.')}"

    def _fetch(self, path: str) -> tuple[bytes, str]:
        try:
            with self._api.stream("GET", path) as resp:
                if not resp.is_success:
                    raise ChannelError(f"media fetch failed: HTTP {resp.status_code}")
                declared = resp.headers.get("Content-Length", "")
                if declared.isdigit() and int(declared) > MAX_MEDIA_BYTES:
                    raise MediaTooLarge("media exceeds size limit")
                chunks, size = [], 0
                for chunk in resp.iter_bytes():
                    size += len(chunk)
                    if size > MAX_MEDIA_BYTES:
                        raise MediaTooLarge("media exceeds size limit")
                    chunks.append(chunk)
                mimetype = resp.headers.get("Content-Type", "").strip()
        except httpx.HTTPError as exc:
            raise ChannelError(f"media fetch failed: {type(exc).__name__}") from exc
        return b"".join(chunks), mimetype

    def _call(self, method: str, path: str, json: dict | None = None) -> Any:
        # Error text names the endpoint and status only: never bodies or recipients.
        endpoint = path.split("/")[-1] if path.count("/") == 1 else "groups"
        try:
            resp = self._api.request(method, path, json=json)
        except httpx.HTTPError as exc:
            raise ChannelError(f"WAHA {endpoint}: {type(exc).__name__}") from exc
        if resp.status_code == 429:
            raise RateLimited(_retry_after(resp.headers.get("Retry-After")))
        if not resp.is_success:
            raise ChannelError(f"WAHA {endpoint}: HTTP {resp.status_code}")
        try:
            return resp.json()
        except ValueError:
            return None
