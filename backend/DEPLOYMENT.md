# Deploying LegalCase AI (free tier)

This covers getting the app live using only free services: **Neon** (Postgres),
**Render** (backend), and **Vercel** (frontend).

---

## 1. Database — Neon (free Postgres)

1. Go to https://neon.tech, sign up, create a project.
2. Copy the connection string it gives you (starts with `postgresql://...`).
   This is your production `DATABASE_URL`.
3. Neon's free tier suspends the database after inactivity and wakes it on
   the next connection (a few seconds delay) — fine for a personal/portfolio
   deployment, not for a real production SLA.

*(Supabase's free Postgres works equally well as an alternative — same idea, copy the connection string.)*

---

## 2. Backend — Render (free web service)

1. Push this `backend/` folder to a GitHub repo (Render deploys from a git repo, not a zip upload).
2. On https://render.com, create a **New Web Service**, connect the repo, set:
   - **Root directory**: `backend` (if backend and frontend are in the same repo)
   - **Runtime**: Docker (Render will use the included `Dockerfile`)
3. Set environment variables in Render's dashboard (Settings → Environment):

   | Key | Value |
   |---|---|
   | `DATABASE_URL` | your Neon connection string |
   | `SECRET_KEY` | generate with `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
   | `GROQ_API_KEY` | your Groq key |
   | `BACKEND_CORS_ORIGINS` | your deployed frontend URL, e.g. `https://your-app.vercel.app` |
   | `ENVIRONMENT` | `production` |

4. Deploy. Render builds the Docker image (this installs Tesseract as part of
   the build — see `Dockerfile`) and starts the service.
5. Once live, run the migration and seed data **once**, against the production
   database. Easiest way: temporarily set your local `.env`'s `DATABASE_URL`
   to the Neon connection string, then from your machine:
   ```bash
   alembic upgrade head
   python -m app.db.seed_data
   python -m app.db.promote_admin you@example.com
   ```
   Switch `DATABASE_URL` back to local Postgres afterward for day-to-day dev.

6. **File uploads on Render's free tier don't persist across deploys** — the
   filesystem is ephemeral. This is fine for demoing, but evidence files
   uploaded between deploys will be lost on the next deploy/restart. For a
   real deployment, swap `app/services/file_storage.py` for an S3-compatible
   bucket (e.g. Supabase Storage's free tier) — the function signature was
   kept deliberately simple so this is a localized change, not a rewrite.

---

## 3. Frontend — Vercel

1. Push `frontend/` to the same (or a separate) GitHub repo.
2. On https://vercel.com, import the repo, set **Root Directory** to `frontend`
   if needed.
3. Set environment variable:

   | Key | Value |
   |---|---|
   | `NEXT_PUBLIC_API_BASE_URL` | your Render backend URL + `/api/v1`, e.g. `https://legalcase-api.onrender.com/api/v1` |

4. Deploy. Vercel auto-detects Next.js — no other config needed.
5. Go back to Render and update `BACKEND_CORS_ORIGINS` to the real Vercel URL
   once you have it (it's only known after the first deploy).

---

## 4. Smoke test after deploying

1. Open the Vercel URL, register an account.
2. Create a case, send an intake message, upload a piece of evidence.
3. If intake/evidence/classification fail but the page loads, it's almost
   always one of: CORS origin mismatch, missing `GROQ_API_KEY`, or the
   migration not having been run against the production DB yet — check
   Render's logs for the actual error first.

---

## 5. What's NOT production-hardened yet

Being direct about this rather than implying it's deploy-and-forget:

- **No background job queue.** Evidence analysis and draft generation run
  synchronously inside the request — fine at low traffic, but a slow Groq
  response holds the HTTP connection open for that whole time. Phase 6+
  would move these to Celery/RQ + Redis if this needed to handle real load.
- **No rate limiting on your own API** — only Groq's own free-tier limit
  protects you from cost. Add `slowapi` or similar before any public launch.
- **File storage is local disk**, not durable on most free hosts — see point 6 above.
- **No automated CI** — tests exist (`pytest app/tests`) but nothing runs them
  automatically on push yet.
