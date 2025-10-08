# Multi-tenant Conversational Sales Agent (MVP)

## 1) Setup
- Python 3.10+
- `cp .env.example .env` and fill values
- `python -m venv .venv && source .venv/bin/activate`
- `pip install -r requirements.txt`

## 2) Run
- `uvicorn app.main:app --reload`

## 3) Endpoints
- `POST /auth/token` → returns JWT (dev creds)
- `POST /api/ingest` → { path } → chunks+embeds → Pinecone (tenant namespace)
- `POST /api/chat` → purchase intent → lead capture → RAG answer
- `GET /oauth/google/init` → get auth_url (requires Bearer)
- `GET /oauth/google/callback` → saves tokens in Mongo per org/branch
- `POST /api/appointments` (book)
- `PATCH /api/appointments/{id}` (reschedule)
- `DELETE /api/appointments/{id}` (cancel)

## 4) Tenancy
- All tenant info is taken from **JWT claims** (`org_id`, `branch_id`, `user_id`).
- Pinecone namespace: `org_{org_id}__branch_{branch_id}`.

## 5) Notes
- Ensure Pinecone index dimension == `EMBED_OUTPUT_DIM` (e.g., 768) with metric=cosine.
- Google OAuth scopes required: calendar.events, calendar.readonly.
- Email sending is stubbed; wire SendGrid/SES if you want to actually send messages.
