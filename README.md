# AI Customer Support

An AI-powered Gmail support assistant for **Harbor & Pine**. The application polls a Gmail inbox, triages customer emails, retrieves approved answers from a PostgreSQL knowledge base, sends replies, and escalates messages that require a human.

It includes a protected React dashboard for reviewing events, tickets, message history, and knowledge-base entries.

## Features

- Polls Gmail for unread, unprocessed support emails
- Classifies messages into support categories
- Uses Pydantic AI agents backed by Groq models
- Answers from a version-controlled knowledge base
- Escalates refunds, angry customers, safety issues, attachments, and unsupported requests
- Adds `ai-processed` and `needs-human` Gmail labels
- Stores events, tickets, messages, and AI decisions in PostgreSQL
- Provides an authenticated dashboard at the application root
- Runs as separate API and polling containers with Docker Compose

## Architecture

```text
Gmail inbox
    |
    v
Gmail poller --> FastAPI API --> PostgreSQL
    |                                |
    v                                v
Pydantic AI agents --> Knowledge base
                              |
                              v
                         React dashboard
```

The poller checks for new messages on a configurable interval. The processing pipeline:

1. Skips sent, automated, bulk, and self-addressed mail.
2. Detects escalated threads and already-handled messages.
3. Classifies the message and selects a knowledge-base section.
4. Writes a reply only when the knowledge base contains enough information.
5. Sends the reply or adds the `needs-human` label.
6. Records the result and message history.

## Tech Stack

- **Backend:** Python 3.13, FastAPI, Pydantic, Pydantic AI
- **AI:** Groq models through Pydantic AI
- **Email:** Gmail API
- **Database:** PostgreSQL / Supabase
- **Dashboard:** React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui
- **Deployment:** Docker, Docker Compose, Uvicorn

## Repository Layout

```text
app/                 FastAPI application and support pipeline
app/ai/              Classifier, support agent, schemas, and escalation rules
dashboard/           React + TypeScript dashboard
knowledge_base/      Markdown support articles grouped by section
scripts/             Gmail OAuth and database setup helpers
supabase/migrations/ Database schema migration
evals/               Evaluation fixtures
playground/          Local development experiments
```

## Prerequisites

- Python 3.13
- [uv](https://docs.astral.sh/uv/)
- Node.js 22+ and npm
- Docker and Docker Compose
- A PostgreSQL or Supabase database
- A Gmail account and Google OAuth desktop credentials
- A Groq API key

## Environment Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Fill in `.env`:

| Variable | Description |
| --- | --- |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret |
| `GOOGLE_REFRESH_TOKEN` | Gmail account refresh token |
| `DATABASE_URL` | PostgreSQL connection string |
| `GROQ_API_KEY` | Groq API key |
| `CLASSIFIER_MODEL` | Pydantic AI classifier model |
| `AGENT_MODEL` | Pydantic AI reply-agent model |
| `POLL_INTERVAL_SECONDS` | Seconds between Gmail polls |
| `DASHBOARD_USERNAME` | Dashboard login username |
| `DASHBOARD_PASSWORD` | Dashboard login password |

The default models are `groq:openai/gpt-oss-20b` for classification and `groq:openai/gpt-oss-120b` for replies.

## Gmail Setup

Create OAuth desktop credentials in Google Cloud, download the client JSON as `credentials.json`, and run:

```bash
uv sync --dev
uv run python scripts/get_refresh_token.py
```

Add the printed client ID, client secret, and refresh token to `.env`. Test the Gmail connection with:

```bash
uv run python scripts/gmail_check.py
```

The script sends a test reply, so use it only with an appropriate mailbox.

## Database Setup

Apply the migration in `supabase/migrations/20261217120700_create_tables.sql` to your PostgreSQL or Supabase database.

When using the Supabase CLI:

```bash
supabase login
supabase link --project-ref <project-ref>
supabase db push
```

Seed the Markdown knowledge base:

```bash
uv run python scripts/seed_knowledge_base.py
```

## Running Locally

Install dependencies and start the API:

```bash
uv sync --dev
npm --prefix dashboard ci
npm --prefix dashboard run build
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

Start the Gmail poller in another terminal:

```bash
uv run python -m app.poller
```

Open `http://localhost:8080`. The API health check is available at `http://localhost:8080/health`.

For dashboard development with hot reload:

```bash
npm --prefix dashboard run dev
```

The Vite dashboard requires the API running separately; the Docker build serves the production dashboard from FastAPI.

## Running with Docker

Create `.env`, then build and start both services:

```bash
docker compose up --build
```

The API is published only on `127.0.0.1:8080`. The poller runs as the `poller` service.

Useful Docker commands:

```bash
docker compose logs -f poller
docker compose logs -f api
docker compose down
```

## Dashboard

The dashboard provides:

- **Events:** Processing status, attempts, errors, and AI decisions
- **Tickets:** Customer threads, categories, status, and proposed actions
- **Knowledge base:** Searchable support entries with inline editing

Set `DASHBOARD_PASSWORD` to enable HTTP Basic Authentication. `DASHBOARD_USERNAME` defaults to `admin`.

## API

All routes below `/api` require dashboard authentication.

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `GET` | `/api/login` | Validate dashboard credentials |
| `GET` | `/api/events` | List processing events |
| `GET` | `/api/tickets` | List support tickets |
| `GET` | `/api/tickets/{ticket_id}/messages` | List a ticket's messages |
| `GET` | `/api/knowledge-base` | List knowledge-base entries |
| `PUT` | `/api/knowledge-base/{entry_id}` | Update a knowledge-base entry |
| `POST` | `/api/poll` | Run one Gmail polling cycle |

## Development

Run the dashboard checks:

```bash
npm --prefix dashboard run typecheck
npm --prefix dashboard run lint
npm --prefix dashboard run build
```

Evaluation-related code is under `evals/` and `playground/`.
