"""Google Cloud Vision `WEB_DETECTION` adapter. Only this module and web.py may name it.

The image is read from the signed URL and sent as bytes, so Google never receives the URL and
does not depend on being able to fetch from our storage. The signed URL carries a signature and
httpx puts URLs in its exception messages, so nothing from an httpx exception is ever logged or
re-raised: errors are reduced to a class name or status code and raised `from None`. The API key
travels in a header, never in the URL.
"""

import base64
import html
import logging
from typing import Any

import httpx
from django.conf import settings
from django.utils.html import strip_tags

from tchekam.ai.extraction import MAX_IMAGE_BYTES

from .web import WebMatch, WebSearchError, WebSearchQuotaError, classify

logger = logging.getLogger(__name__)

ENDPOINT = "https://vision.googleapis.com/v1/images:annotate"
TIMEOUT_SECONDS = 20.0
MAX_MATCHES = 30
MAX_TITLE = 200
MAX_URL = 500
_RESOURCE_EXHAUSTED = 8  # google.rpc.Code


def parse_web_detection(payload: Any) -> list[WebMatch]:
    """Classified matches from an `images:annotate` body. Skips bad rows.

    Raises when there is no per-image response or it carries an error, so a failure is never
    cached as "no matches". A response without `webDetection` really is "no matches".
    """
    responses = payload.get("responses") if isinstance(payload, dict) else None
    first = responses[0] if isinstance(responses, list) and responses else None
    if not isinstance(first, dict):
        raise WebSearchError("Vision returned no response")
    error = first.get("error")
    if error:
        # The error text can echo request details: look only at the numeric code.
        code = error.get("code") if isinstance(error, dict) else None
        if code == _RESOURCE_EXHAUSTED:
            raise WebSearchQuotaError("Vision quota exhausted")
        raise WebSearchError("Vision reported an error")
    detection = first.get("webDetection")
    rows = detection.get("pagesWithMatchingImages") if isinstance(detection, dict) else None
    if not isinstance(rows, list):
        return []
    matches: list[WebMatch] = []
    for row in rows:
        link = row.get("url") if isinstance(row, dict) else None
        classified = classify(link) if isinstance(link, str) and len(link) <= MAX_URL else None
        if classified is None:
            continue
        title = row.get("pageTitle")
        # Titles come with HTML markup and entities.
        title = html.unescape(strip_tags(title)) if isinstance(title, str) else ""
        domain, kind = classified
        matches.append(WebMatch(url=link, title=title[:MAX_TITLE], source_domain=domain, kind=kind))
        if len(matches) >= MAX_MATCHES:
            break
    return matches


class GoogleVisionWebDetectionProvider:
    def __init__(
        self, *, api_key: str | None = None, transport: httpx.BaseTransport | None = None
    ) -> None:
        self._api_key = settings.GOOGLE_VISION_API_KEY if api_key is None else api_key
        self._transport = transport

    def search(self, image_url: str) -> list[WebMatch]:
        try:
            with httpx.Client(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                content = self._download(client, image_url)
                image = {"content": base64.b64encode(content).decode("ascii")}
                features = [{"type": "WEB_DETECTION", "maxResults": MAX_MATCHES}]
                response = client.post(
                    ENDPOINT,
                    headers={"x-goog-api-key": self._api_key},
                    json={"requests": [{"image": image, "features": features}]},
                )
                if response.status_code == 429:
                    raise WebSearchQuotaError("HTTPStatusError:429")
                response.raise_for_status()
                return parse_web_detection(response.json())
        except WebSearchError:
            raise
        except httpx.HTTPStatusError as exc:
            reason = f"HTTPStatusError:{exc.response.status_code}"
        except Exception as exc:  # noqa: BLE001 - any failure must reach the caller as one type
            reason = type(exc).__name__
        logger.warning("web search failed: %s", reason)
        raise WebSearchError(reason) from None

    def _download(self, client: httpx.Client, image_url: str) -> bytes:
        response = client.get(image_url)
        # A storage failure (429 included) is not a provider quota refusal.
        if response.status_code != 200:
            raise WebSearchError(f"image download HTTP {response.status_code}")
        # The same cap as at ingest, which also keeps the request under Vision's JSON limit.
        if not response.content or len(response.content) > MAX_IMAGE_BYTES:
            raise WebSearchError("image empty or over the size cap")
        return response.content
