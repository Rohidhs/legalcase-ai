# Deploying the frontend (Vercel)

Full deployment guide (database, backend, frontend) is in `backend/DEPLOYMENT.md`
— this is just the frontend-specific quick reference.

1. Push this folder to GitHub.
2. On https://vercel.com, import the repo (set **Root Directory** to `frontend`
   if it's in a monorepo with the backend).
3. Set one environment variable:

   | Key | Value |
   |---|---|
   | `NEXT_PUBLIC_API_BASE_URL` | your deployed backend URL + `/api/v1` |

4. Deploy — Vercel auto-detects Next.js, no other config needed.
5. After your first deploy, copy the Vercel URL it gives you and set it as
   `BACKEND_CORS_ORIGINS` on the backend (Render) — the backend needs to know
   your frontend's real origin to allow requests from it.
