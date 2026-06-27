# LegalCase AI — Backend (Phase 1)

Phase 1 scope: project scaffolding, JWT authentication, and Case CRUD.

## 1. Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then edit SECRET_KEY at minimum
```

## 2. Start a local Postgres (or point DATABASE_URL at Neon/Supabase free tier)

```bash
docker-compose up -d
```

This starts Postgres on `localhost:5432` with the credentials already set in `.env.example`.

## 3. Run database migrations

The repo ships with the app code and model definitions but no migration history yet
(this needs a live DB to autogenerate against). Generate the initial migration once
your database is reachable:

```bash
alembic revision --autogenerate -m "init: users, categories, subcategories, cases"
alembic upgrade head
```

## 4. Seed initial categories/subcategories

```bash
python -m app.db.seed_data
```

## 5. Run the API

```bash
uvicorn app.main:app --reload
```

- Swagger docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## 6. Run tests

Tests use an isolated in-memory SQLite DB — no Postgres needed to run them:

```bash
pytest app/tests -v
```

## Endpoints implemented in Phase 1

| Method | Path | Auth required | Description |
|---|---|---|---|
| POST | /api/v1/auth/register | No | Create a new user account |
| POST | /api/v1/auth/login | No | Get access + refresh token (OAuth2 form: `username`=email, `password`) |
| POST | /api/v1/auth/refresh | No | Exchange a refresh token for a new token pair |
| GET | /api/v1/auth/me | Yes | Get the current logged-in user |
| POST | /api/v1/cases | Yes | Create a case |
| GET | /api/v1/cases | Yes | List the current user's cases (optional `?status=`) |
| GET | /api/v1/cases/{case_id} | Yes | Get one case (owner or admin only) |
| PATCH | /api/v1/cases/{case_id} | Yes | Partially update a case |
| DELETE | /api/v1/cases/{case_id} | Yes | Delete a case |

## Phase 2 — AI intake, fact extraction, classification

### Get a free Groq API key

1. Go to https://console.groq.com/keys (sign up with email/Google, no credit card).
2. Generate a key, paste it into `backend/.env` as `GROQ_API_KEY=...`.

### New endpoints

| Method | Path | Description |
|---|---|---|
| POST | /api/v1/cases/{case_id}/intake/message | Send one chat turn; returns the agent's reply, any newly extracted facts, and whether intake is complete |
| GET | /api/v1/cases/{case_id}/facts | List all facts extracted so far for a case |
| POST | /api/v1/cases/{case_id}/classify | Run classification against the seeded category/subcategory taxonomy |

### New tables — re-run the migration step

Phase 2 adds two tables (`case_facts`, `agent_logs`). Generate and apply the migration the same way as before:

```bash
alembic revision --autogenerate -m "add case_facts and agent_logs"
alembic upgrade head
```

### How the intake flow works

- The frontend keeps the running chat transcript in memory and resends it with every message as `history` — there's no server-side chat-message table in Phase 2. Only the *extracted facts* are persisted (in `case_facts`), not the raw conversation. This keeps the schema small; a `case_messages` table can be added later if a literal chat history view is needed.
- Every agent call is logged to `agent_logs` (input/output JSON, success/error) regardless of which endpoint triggered it — useful for debugging prompt/response issues without re-running the LLM call.
- `IntakeAgent` combines what the architecture doc calls the "Intake" and "Clarification" agents into a single LLM call per turn (extract facts + decide the next question together) — splitting them would double latency/cost per turn for no real benefit at this scale. `ClassificationAgent` stayed separate since it's triggered independently (its own endpoint), not on every chat turn.
- `ClassificationAgent` is given the full category/subcategory list directly in the prompt rather than via RAG retrieval — the taxonomy is small and fixed, so embedding it directly is simpler and more reliable. RAG is reserved for the larger, free-text knowledge base (complaint templates, evidence checklists) used by the Drafting and Procedure Guidance agents in Phase 4.
- If the model returns a category/subcategory that doesn't match the seeded taxonomy, classification fails with a 409 rather than silently saving a bad value — check `agent_logs` for the raw model output if this happens often (usually means the taxonomy needs a clearer name, or facts are too thin to classify confidently).

### Switching to local Ollama instead of Groq

Set in `.env`:
```
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1
```
Then `ollama pull llama3.1` and make sure `ollama serve` is running. No other code changes needed — agents call `get_llm_provider()`, never a specific SDK.

## What's deliberately NOT in Phase 1

Evidence/documents, drafts, timeline, tasks, AI agents, and admin endpoints are out of
scope for Phase 1 — they're added incrementally in Phases 2–5, each with their own
Alembic migration, to keep schema changes reviewable and reversible.

## Notes / gotchas

- `bcrypt` is pinned to `4.0.1` in `requirements.txt` — newer `bcrypt` 4.1+ breaks
  `passlib==1.7.4`'s internal backend self-test (`ValueError: password cannot be
  longer than 72 bytes...` on *any* password, including short ones). Don't bump
  `bcrypt` without also bumping `passlib`.
- Case `id`/`user_id` columns use SQLAlchemy 2.0's portable `Uuid` type rather than
  `postgresql.UUID`, so the same models work against both Postgres (native UUID) and
  SQLite (used only in tests).

## Phase 3 — Evidence upload, OCR, and document analysis

### Install Tesseract OCR (system binary — not a pip package)

`pip install pytesseract` only installs a thin Python wrapper. The actual OCR
engine is a separate program you must install yourself:

**Windows:**
1. Download the installer from https://github.com/UB-Mannheim/tesseract/wiki (UB-Mannheim build is the standard Windows distribution)
2. Run it, keep the default install path (`C:\Program Files\Tesseract-OCR`)
3. If `pytesseract` can't find it automatically, set the path explicitly at the top of `app/services/ocr/image_ocr.py`:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
   ```

**macOS:** `brew install tesseract`

**Linux:** `sudo apt-get install tesseract-ocr`

Verify it worked:
```
tesseract --version
```

### New tables — re-run the migration step

Phase 3 adds `documents` and `document_analysis`:
```bash
alembic revision --autogenerate -m "add documents and document_analysis"
alembic upgrade head
```

### New endpoints

| Method | Path | Description |
|---|---|---|
| POST | /api/v1/cases/{case_id}/evidence | Upload a file (multipart `file` field). Saves it, extracts text, and runs the Evidence Analysis Agent synchronously |
| GET | /api/v1/cases/{case_id}/evidence | List all uploaded documents with their analysis |
| GET | /api/v1/cases/{case_id}/evidence/checklist | Missing/covered evidence checklist for the case's category |
| DELETE | /api/v1/cases/{case_id}/evidence/{document_id} | Delete a document and its file from disk |

### How the pipeline works

- **Allowed types:** PDF, DOCX, JPG, JPEG, PNG. Validated by extension, size (`MAX_UPLOAD_SIZE_MB`, default 15MB), and a magic-byte check that the file content actually matches its claimed type — this catches a renamed `.exe` claiming to be a `.pdf` without needing `libmagic` (which is awkward to install on Windows).
- **Text extraction** (`app/services/ocr/pipeline.py`) dispatches by extension:
  - PDF: `pdfplumber` first; if a page has almost no extractable text (a strong signal it's a scanned/photographed page rather than a native PDF), it falls back to rendering that page with PyMuPDF and running Tesseract on the image.
  - DOCX: `python-docx`, including table cell text.
  - JPG/PNG: Tesseract directly, with grayscale + autocontrast preprocessing (no OpenCV dependency — this was enough to meaningfully improve accuracy on typical phone screenshots without adding a heavier dependency).
- **Evidence Analysis Agent** classifies the extracted text into one fixed category (`app/services/evidence_checklist.py`) and writes a short factual summary — same corrective-retry pattern as the Intake Agent for malformed JSON responses.
- **The evidence checklist is deterministic, not AI-generated** — "a salary dispute needs a salary slip" doesn't change case-to-case, so a hand-curated list per category is more reliable and instant compared to asking an LLM to regenerate it every time. Categories without a specific checklist yet fall back to a generic one rather than an empty list.
- **If analysis fails** (Groq down, unreadable scan, etc.), the document is still saved — you just see no classification/summary rather than losing the upload. There's no automatic retry yet; for now, re-uploading is the workaround if a particular document needs re-analysis.

## Phase 4 — Drafting, procedure guidance, timeline, and tasks

### New tables — re-run the migration step

```bash
alembic revision --autogenerate -m "add complaint_drafts, case_tasks, case_timeline"
alembic upgrade head
```

### New endpoints

| Method | Path | Description |
|---|---|---|
| POST | /api/v1/cases/{case_id}/drafts | Generate a draft. Body: `{"draft_type": "complaint_letter" \| "email" \| "legal_notice" \| "evidence_summary" \| "chronology"}` |
| GET | /api/v1/cases/{case_id}/drafts | List all drafts (all versions, newest first) |
| PATCH | /api/v1/cases/{case_id}/drafts/{draft_id} | Edit a draft's content (marks it `is_user_edited`) |
| POST | /api/v1/cases/{case_id}/drafts/procedure-guidance | Generate the "what to do next" guidance |
| GET / POST / PATCH / DELETE | /api/v1/cases/{case_id}/tasks | Manual task CRUD |
| POST | /api/v1/cases/{case_id}/tasks/generate | Seed a deterministic starter task list (safe to call repeatedly — won't duplicate) |
| GET / POST / DELETE | /api/v1/cases/{case_id}/timeline | Timeline events (most are auto-created; users can also add their own) |
| GET | /api/v1/cases/{case_id}/summary | Read-only aggregation of facts, evidence, drafts, tasks, timeline for one case |

### Design decisions worth knowing about

- **Drafts return plain text, not JSON.** Unlike the other agents, `DraftingAgent` and `ProcedureAgent` just return the document/guidance text directly — there's no structured data to extract, so adding a JSON wrapper around prose would only add a failure mode (the malformed-JSON retry logic used elsewhere) for no benefit.
- **Each draft type is versioned, not overwritten.** Regenerating a `complaint_letter` creates v2, v3, etc. rather than replacing v1 — `GET /drafts` returns full history so nothing a user already reviewed/edited silently disappears.
- **Procedure guidance is stored as a `complaint_drafts` row** (`draft_type="procedure_guidance"`) rather than a separate table, reusing the same versioning behavior instead of adding a dedicated cache table for what is structurally the same kind of object (generated text tied to a case).
- **Task generation is deterministic, not LLM-driven** (`app/services/task_seeder.py`) — same reasoning as the evidence checklist: "collect the missing evidence" and "follow up after 7 days" don't need a model call to produce, and a fixed function is instant and 100% consistent. `POST /tasks/generate` is idempotent — re-running it skips any task whose title already exists for that case.
- **The Case Summary endpoint makes no new agent call.** It's a straight read-and-assemble of facts, documents, drafts, tasks, and timeline that already exist. Generating a fresh LLM summary on top of already-generated content would risk it subtly disagreeing with what's already on record (e.g. summarizing a fact slightly differently than the draft that used it), for no real benefit over just returning the underlying records directly.
- **Timeline events are auto-logged** at the moments that actually matter: case creation (if an incident date was given), evidence upload, classification, and draft generation — all with `created_by="ai"`. Users can also add their own custom events (`created_by="user"`).
- **Legal-notice drafts never cite specific laws/sections** — the prompt explicitly leaves a placeholder for that and tells the user to have an advocate review it before sending, consistent with the project's "not a law firm" positioning.

## Phase 5 — Admin panel, analytics, and deployment

### Getting your first admin account

There's no admin signup flow by design (anyone registering as admin would be
a real security hole). Register normally, then promote yourself via script:

```bash
python -m app.db.promote_admin you@example.com
```

### New endpoints (all require an admin account)

| Method | Path | Description |
|---|---|---|
| GET / PATCH | /api/v1/admin/users / /api/v1/admin/users/{id} | List users, activate/deactivate, change role |
| GET | /api/v1/admin/cases | All cases across all users (metadata only — never exposes another user's case description, facts, or drafts) |
| GET / POST / PATCH / DELETE | /api/v1/admin/categories(/{id}) | Manage the category taxonomy |
| POST / DELETE | /api/v1/admin/categories/{id}/subcategories, /api/v1/admin/subcategories/{id} | Manage subcategories |
| GET | /api/v1/admin/analytics | Total users/cases, breakdown by status and category, most common category |

### What's deliberately NOT in the admin panel

The original brief mentions admin screens for "complaint templates" and a
"legal knowledge base." Neither of those exists as a separate system in this
build — drafting works directly from case facts + evidence via the LLM
(`DraftingAgent`), not from a stored template library, and the planned RAG
layer (`kb_chunks` + pgvector) was never actually wired into any agent: the
fixed category taxonomy turned out to be sufficient for classification, and
the evidence checklist's small fixed list didn't need retrieval either (see
earlier README notes on both of those decisions). Building admin screens to
manage data that nothing reads would just be UI for its own sake. If a real
template library or RAG-backed knowledge base gets built later, the admin
screens for managing it belong in that same effort, not bolted on now.

### Deployment

See `DEPLOYMENT.md` for the full guide (Neon Postgres, Render backend via the
included `Dockerfile`, Vercel frontend) — including what's explicitly **not**
production-hardened yet (no background job queue, no rate limiting on your
own API, local-disk file storage isn't durable on most free hosts).

### Test suite

```bash
pytest app/tests -v
```
45 tests covering auth, case CRUD, intake/classification (with a mocked LLM
provider — no real Groq key needed to run these), evidence upload (including
one test that exercises the *actual* Tesseract binary on a generated image),
drafts/tasks/timeline, and admin endpoints.
