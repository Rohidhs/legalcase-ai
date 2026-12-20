# ⚖️ LegalCase AI

**AI-powered complaint drafting, evidence organization, and case guidance for citizens.**

LegalCase AI turns a messy, informal description of a problem — an unpaid salary, a scam, a deposit a landlord won't return — into a structured case file: extracted facts, organized evidence, a properly drafted complaint, and a clear list of next steps.

> ⚠️ **This is a complaint drafting and case organization tool, not a law firm.** It does not provide legal advice, predict outcomes, or replace a licensed advocate.

🔗 **Live demo:** [legalcase-ai.vercel.app](https://legalcase-ai.vercel.app)
🔗 **API docs:** [legalcase-ai.onrender.com/docs](https://legalcase-ai.onrender.com/docs)
Also available as an AI agent skill on Agensi: https://www.agensi.io/skills/legalcase-ai

---

## What it does

| Step | What happens |
|---|---|
| **1. Describe the issue** | Free-text description — no legal language needed |
| **2. Guided AI intake** | An agent asks targeted follow-up questions and extracts structured facts as you answer |
| **3. Classification** | The case is matched to a category & subcategory (Consumer, Cyber, Employment, Rental) with a confidence score and rationale |
| **4. Evidence upload** | Screenshots, PDFs, and Word docs are OCR'd, classified, and summarized automatically |
| **5. Draft generation** | Complaint letters, formal emails, legal-notice-style drafts, evidence summaries, and chronologies — generated from the actual facts and evidence on file, fully editable |
| **6. Guidance, tasks & timeline** | A non-legal "what to do next" guide, a starter task checklist, and an auto-logged case timeline |

---

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| Backend | FastAPI, SQLAlchemy 2.0, Alembic |
| Database | PostgreSQL (Neon, free tier) |
| Auth | JWT (access + refresh tokens), bcrypt password hashing |
| AI / LLM | Groq (free-tier, OpenAI-compatible API) behind a swappable provider interface — Ollama supported as a local/offline alternative |
| OCR / documents | Tesseract, PyMuPDF, pdfplumber, python-docx |
| Hosting | Render (backend, Docker) + Vercel (frontend) |

---

## Architecture

```
Next.js Frontend  ─────▶  FastAPI Backend  ─────▶  PostgreSQL
                                │
                                ▼
                       CaseOrchestrator
                                │
        ┌───────────┬──────────┼──────────┬───────────────┐
        ▼           ▼          ▼          ▼               ▼
  IntakeAgent  Classification  Evidence  Drafting     Procedure
                   Agent       Agent      Agent      Guidance Agent
        │           │          │          │               │
        └───────────┴──────────┴──────────┴───────────────┘
                                │
                    LLMProvider (Groq ⇄ Ollama, swappable)
```

Every agent call is logged (input/output, success/error) for traceability and debugging — see `agent_logs` in the schema.

**Notable engineering decisions** (each documented in more depth in `backend/README.md`):
- The evidence checklist and starter task list are **deterministic, not LLM-generated** — "a salary dispute needs a salary slip" doesn't change case-to-case, so a hand-curated list is faster and more consistent than a model call.
- The case summary endpoint **assembles already-generated content** rather than making a fresh LLM call, avoiding the risk of a summary subtly contradicting the drafts it's summarizing.
- Documents uploaded *before* a case is classified are **automatically re-analyzed** once classification happens, so evidence categorization always reflects the final case category.
- The LLM provider sits behind an abstraction (`LLMProvider`) so swapping Groq for a local Ollama model — or anything else with a chat-completions API — touches one file, not the agents.

---

## Project structure

```
LegalCase-AI/
├── backend/                 FastAPI application
│   ├── app/
│   │   ├── api/routes/      auth, cases, evidence, intake, drafts, tasks, timeline, admin
│   │   ├── models/          SQLAlchemy models
│   │   ├── schemas/         Pydantic request/response models
│   │   ├── services/
│   │   │   ├── ai/          agents, prompts, LLM provider abstraction
│   │   │   └── ocr/         PDF/DOCX/image text extraction
│   │   └── tests/           45 tests — pytest, mocked LLM, real Tesseract OCR
│   ├── Dockerfile
│   └── DEPLOYMENT.md
├── frontend/                Next.js application
│   ├── app/                 routes (public + authenticated app shell)
│   ├── components/          UI primitives, case workspace, admin panel
│   └── services/            typed API client functions
└── README.md                you are here
```

---

## Running locally

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env
# fill in SECRET_KEY and GROQ_API_KEY in .env
docker compose up -d           # starts local Postgres
alembic upgrade head
python -m app.db.seed_data
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
copy .env.local.example .env.local
npm run dev
```

Full setup notes (including the Tesseract OCR system install) are in `backend/README.md` and `frontend/README.md`.

### Tests
```bash
cd backend
pytest app/tests -v
```
45 tests, no real API key required — the LLM provider is mocked.

### Becoming an admin
```bash
python -m app.db.promote_admin you@example.com
```

---

## Deployment

Deployed on free tiers: **Neon** (Postgres) + **Render** (backend, via Docker) + **Vercel** (frontend). Full walkthrough in `backend/DEPLOYMENT.md`.

**Known limitations of the current deployment** (intentionally not hidden):
- No background job queue — AI calls run synchronously in the request
- Uploaded evidence files don't persist across Render redeploys (ephemeral disk on the free tier)
- No rate limiting on the API itself, only Groq's own free-tier cap

---

## Disclaimer

LegalCase AI provides general informational assistance, complaint drafting support, and case organization features. It is **not** a substitute for a licensed legal professional and does not guarantee any outcome.

---

## License

MIT
