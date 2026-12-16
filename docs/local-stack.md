# Local stack

How to run Tchek-Am on your machine and test it over real WhatsApp. Commands are run from the
repository root; they work in Git Bash and PowerShell unless noted.

## What runs

| Part | How it runs | Address |
|---|---|---|
| Postgres 16 + pgvector | Docker (`db`) | `localhost:5432` |
| Evidence storage (SeaweedFS, S3) | Docker (`s3`, `s3-init`) | `localhost:8333` |
| WhatsApp bridge (WAHA, GOWS) | Docker (`waha`, profile `whatsapp`) | <http://localhost:3008/dashboard> |
| Web app (Django) | on the host, terminal 1 | <http://127.0.0.1:8000> |
| Background worker (Procrastinate) | on the host, terminal 2 | none |

A message goes: phone → WAHA → `POST /webhooks/whatsapp` → web app → worker → WAHA → phone.
Both the web app **and** the worker must be running, or the bot stays silent.

## First-time setup

You need [uv](https://docs.astral.sh/uv/), Docker Desktop, and a **spare** WhatsApp number for
the bot (WAHA is unofficial, the number can be banned). Use a second phone to chat with it.

```bash
cp .env.example .env      # only if you have no .env yet; it holds your keys
uv sync
```

Then set in `.env` (never commit it):

| Variable | Needed for |
|---|---|
| `MESSAGING_CHANNEL=waha` | WhatsApp |
| `WAHA_API_KEY`, `WAHA_WEBHOOK_HMAC_SECRET`, `WAHA_DASHBOARD_PASSWORD` | WhatsApp |
| `ALLOWED_HOSTS` including `host.docker.internal` | WAHA reaching the web app |
| `OPENROUTER_API_KEY` | chat, screenshot reading, voice notes (paid) |
| `AGENT_ROLE_POLICIES` | assistant; copy the example line in `.env.example` |
| `AGENT_MEMORY_KEYS={"v1":"<random>"}`, `AGENT_OPERATION_KEY=<random>` | assistant |
| `AGENT_DAILY_BUDGET_MICROUSD`, `AGENT_MONTHLY_BUDGET_MICROUSD` | assistant spending caps; `0` blocks all paid calls (1 000 000 = $1) |
| `AGENT_LANGUAGES=fr,en,pcm` | assistant in French, English and Pidgin |
| `SERPAPI_API_KEY` or `GOOGLE_VISION_API_KEY`, listed in `WEB_SEARCH_BACKEND` | product photo checks |
| `EMBEDDER_BACKEND=fake` | run without the `ml` extra (photo similarity is then not real) |

Generate a random value with `python -c "import secrets; print(secrets.token_hex(32))"`.

Without the assistant keys the bot still works, with the plain scripted screens.

## Start

1. Open Docker Desktop and wait until it is running.
2. Start the containers and update the database:

   ```bash
   docker compose --profile whatsapp up -d
   uv run python src/manage.py migrate
   ```

3. Terminal 1, the web app:

   ```bash
   uv run python src/manage.py runserver 127.0.0.1:8000
   ```

4. Terminal 2, the worker:

   ```bash
   uv run python src/manage.py procrastinate worker
   ```

   On Windows, "Skipping signal handling" at startup is normal.

The web app reloads itself when code changes. The worker does **not**: restart it after any
code or `.env` change. After a `.env` change that WAHA uses, run `docker compose --profile
whatsapp up -d` again.

## Link the phone

1. Open <http://localhost:3008/dashboard> (the bare `:3008` address shows `Cannot GET /`).
2. Sign in as `admin` with `WAHA_DASHBOARD_PASSWORD`. If asked for an API key, use
   `WAHA_API_KEY`.
3. Open the `default` session and scan the QR code with the bot's phone: WhatsApp → Linked
   devices → Link a device. The code expires within minutes.
4. Wait for status `WORKING`.

The link survives restarts. If the status is `FAILED`, restart the session in the dashboard to
get a new QR code.

## Check the stack is up

```bash
curl http://127.0.0.1:8000/healthz                      # {"status": "ok"}
docker compose --profile whatsapp ps                    # db and s3 healthy, waha up
docker compose --profile whatsapp exec -T waha wget -qO- http://host.docker.internal:8000/healthz
```

The last command checks that WAHA can reach the web app.

## Test it

Send these from the second phone to the bot's number.

| # | Do | Expect |
|---|---|---|
| 1 | As a new user, say "hello" (or "bonjour") | One reply from the assistant in your language, with the terms link underneath |
| 2 | Ask in Pidgin or French how to know if a seller is a scam | A conversational answer in that language |
| 3 | "Can you check 677 12 34 56?" | A result for that number |
| 4 | Forward a suspicious payment message and ask about it | A check of the message |
| 5 | Send a product photo | A question or result about the photo |
| 6 | "I want to report a scam", send a screenshot or text, then "I'm done" | The bot lists what it understood, as bullets |
| 7 | "the amount was 40 000", "no name", "it happened yesterday" | The list updates |
| 8 | "yes that's right", then "I agree" | The report is sent for review |
| 9 | Start a report, then say "cancel" | The report stops |
| 10 | Say "menu" or "help" | The assistant answers; during a report, "menu" leaves it |

Things to watch in every reply: it never calls a person a scammer, never shows who reported,
and never says it is safe to pay.

### Review a report

A report has no effect on check results until a moderator approves it.

```bash
uv run python src/manage.py createsuperuser
uv run python src/manage.py add_totp <username>
```

`add_totp` prints the TOTP secret and recovery codes once. Add it to an authenticator app, and
don't save that output to a file or log. Sign in at <http://127.0.0.1:8000/admin/>, then review
at <http://127.0.0.1:8000/moderation/>. Afterwards, check the reported number again.

### Test as a new user again

Users can't be deleted from the admin. To see first contact and language detection again, delete your
test user with its conversation (local testing only; use your own number, in `+237…` form):

```bash
uv run python src/manage.py shell -c "from tchekam.conversations.models import BotUser; print(BotUser.objects.filter(wa_phone='+237XXXXXXXXX').delete())"
```

It prints what was deleted; `0` means no user matched. Per-day limits (`CHECKS_PER_DAY`, `REPORTS_PER_DAY`)
still apply; raise them in `.env` for long test sessions.

### Automated tests

```bash
uv run pytest            # needs the db container; uses fake AI and messaging, costs nothing
uv run ruff check src tests
```

## Logs

| What | Where |
|---|---|
| Incoming webhooks, replies sent | terminal 1 |
| Jobs, assistant runs, send failures | terminal 2 |
| WhatsApp connection | `docker compose --profile whatsapp logs -f waha` |

## Problems

| Symptom | Check |
|---|---|
| `failed to connect to the docker API` | Docker Desktop is not running |
| No reply at all | Both terminals running? Session `WORKING`? Terminal 1 shows the `POST /webhooks/whatsapp`? |
| No webhook in terminal 1 | Run the WAHA reachability check above; `ALLOWED_HOSTS` needs `host.docker.internal` |
| Webhook returns 401 | `WAHA_WEBHOOK_HMAC_SECRET` differs between app and container; restart both |
| `webhook: ignored ...` in terminal 1 | The message type or chat was not handled; the line shows its shape, not its content |
| Scripted screens instead of the assistant | Assistant keys, `AGENT_LANGUAGES`, budgets; the **Agent control** switch in the admin |
| Replies stop after some testing | Daily or monthly budget, or the per-day limits |
| Web app or worker disappeared | The machine may be low on memory; start it again |

## Stop and reset

Press Ctrl+C in both terminals, then:

```bash
docker compose --profile whatsapp stop
```

To wipe everything (database, evidence **and** the WhatsApp link, so you must scan again):

```bash
docker compose --profile whatsapp down --volumes
```

## More

[WAHA integration](integrations/waha.md) · [Runbook](runbook.md) (deploy, retention, agent
operations)
