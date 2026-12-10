# WAHA (WhatsApp, GOWS engine)

Tchek-Am talks to a self-hosted [WAHA](https://waha.devlike.pro) container using the GOWS engine
(ADR-028). WAHA is an unofficial WhatsApp client: **use a spare number**, it can be banned.

## Run it locally

```bash
docker compose --profile whatsapp up -d          # Postgres, S3 and WAHA (http://localhost:3008)
uv run python src/manage.py migrate
uv run python src/manage.py runserver            # terminal 1
uv run python src/manage.py procrastinate worker # terminal 2
```

`.env` needs `MESSAGING_CHANNEL=waha`, `WAHA_BASE_URL`, `WAHA_API_KEY`,
`WAHA_WEBHOOK_HMAC_SECRET`, `WAHA_DASHBOARD_PASSWORD`, and `host.docker.internal` in
`ALLOWED_HOSTS` (see `.env.example`). Compose passes the same values to the container.

## Link a phone

1. Open <http://localhost:3008/dashboard> and sign in as `admin` with `WAHA_DASHBOARD_PASSWORD`.
2. If the dashboard asks for the server's API key, give it `WAHA_API_KEY`.
3. Open the `default` session and scan its QR code (WhatsApp > Linked devices > Link a device).
4. When the session shows `WORKING`, message that number from another phone.

The link survives restarts (volume `wahasessions`). History-sync limits apply only before the
first pairing.

## How it connects

- Inbound: WAHA posts `message` events to `/webhooks/whatsapp`, signed with HMAC-SHA512 in
  `X-Webhook-Hmac`. Unsigned or wrongly signed requests get 401.
- Outbound: `messaging/waha.py` calls `/api/sendText`, `/api/sendImage`, `/api/startTyping` and
  the group endpoints with `X-Api-Key`.
- Media: WAHA keeps downloaded files for 24 hours; the app fetches them from `/api/files/`.
- Group message ids end with the poster's id; the parser drops it (ADR-012).
- Phone numbers behind LID chats come from the GOWS field `_data.Info.SenderAlt`.

## Not verified yet

Payload field names, media download and group metadata are tested against mocks built from
WAHA's documented shapes, not against a live GOWS capture. Check them once a phone is linked.
