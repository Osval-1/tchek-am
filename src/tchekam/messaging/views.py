import hashlib
import hmac
import json
import logging

from django.conf import settings
from django.db import DataError, transaction
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from tchekam.core import tasks

from . import outbox
from .models import InboundEvent
from .parser import parse_payload, storable_payload

logger = logging.getLogger(__name__)


def _signature_ok(request: HttpRequest) -> bool:
    # WAHA signs the raw body with HMAC-SHA512. Fail closed if no secret is configured.
    secret = settings.WAHA_WEBHOOK_HMAC_SECRET
    given = request.headers.get("X-Webhook-Hmac", "")
    if not secret or not given:
        return False
    expected = hmac.new(secret.encode(), request.body, hashlib.sha512).hexdigest()
    return hmac.compare_digest(given.encode(), expected.encode())


@csrf_exempt
@require_POST
def whatsapp_webhook(request: HttpRequest) -> JsonResponse:
    """Authenticate, store once, enqueue. No network I/O here: the provider wants a fast 200."""
    if not _signature_ok(request):
        return JsonResponse({"ok": False}, status=401)
    try:
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False}, status=400)

    msg = parse_payload(payload)
    if msg is None:
        # Shape only, never content: lets us see why a live message was not acted on.
        body = payload.get("payload") if isinstance(payload, dict) else None
        body = body if isinstance(body, dict) else {}
        logger.warning(
            "webhook: ignored event=%s from_me=%s chat_suffix=%s has_id=%s",
            payload.get("event") if isinstance(payload, dict) else None,
            body.get("fromMe"),
            str(body.get("from") or "").rpartition("@")[2] or None,
            bool(body.get("id")),
        )
        return JsonResponse({"ok": True})
    try:
        # Savepoint so a rejected row does not poison an enclosing transaction.
        with transaction.atomic():
            # Group payloads lose all text here, before anything touches the database.
            event, created = InboundEvent.record(msg, storable_payload(payload, msg))
    except DataError as exc:
        # e.g. a NUL character Postgres refuses in jsonb/text. A retry would fail the same
        # way, so acknowledge it rather than make the provider redeliver forever.
        logger.warning("webhook: unstorable %s payload (%s)", msg.raw_event, type(exc).__name__)
        return JsonResponse({"ok": True, "ignored": True})
    if created:
        key = msg.sender_phone or msg.sender_jid or msg.group_jid or ""
        # Same recipient, same lock: their messages are processed one after another.
        transaction.on_commit(
            lambda: tasks.enqueue(
                "messaging.process_inbound",
                queue=outbox.QUEUE,
                lock=outbox.lock_for(key),
                event_id=event.pk,
            )
        )
    return JsonResponse({"ok": True})
