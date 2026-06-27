# LegalCase AI — Frontend (Phase 1)

Next.js 14 (App Router) + TypeScript + Tailwind. Implements: landing page, auth
(register/login), dashboard, and case CRUD (list, create, detail with status
updates and delete).

## 1. Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local   # point NEXT_PUBLIC_API_BASE_URL at your backend
npm run dev
```

App runs at http://localhost:3000. It expects the backend (Phase 1) running at
http://localhost:8000 by default.

## 2. Build

```bash
npm run build
npm start
```

Building requires network access to `fonts.googleapis.com` (Next.js fetches and
self-hosts the Google Fonts used in the design at build time — no runtime calls to
Google happen after that). If you're building somewhere without that access, swap
`next/font/google` in `app/layout.tsx` for self-hosted font files instead.

## 3. Design system

- **Palette**: deep navy-ink (`#14213D`) for text/primary actions, warm paper
  background (`#F8F6F1`) instead of stark white, a muted gold "seal" accent
  (`#9C6B30`) used sparingly for emphasis (case-type tags, the hero's drafted
  letter), plus standard success/danger colors. See `tailwind.config.ts`.
- **Type**: Source Serif 4 for headings (gives the product the gravitas of a
  formal document rather than a generic SaaS sans-serif look), Inter for body
  text, IBM Plex Mono for case IDs, timestamps, and stamp-style tags.
- **Signature element**: the landing page hero shows an informal complaint
  message transforming into a formatted legal draft side-by-side — a literal,
  concrete representation of what the product does, rather than a generic
  hero illustration.

## 4. Folder structure

```
app/
  (public)/        — landing, login, register (no auth required)
  (app)/            — dashboard, cases (wrapped in RequireAuth + AppShell)
components/
  ui/               — button, input, card, badge, skeleton, empty-state, form-error
  auth/             — login/register forms, auth layout, route guard
  dashboard/        — stat cards, recent cases widget
  cases/            — case list/detail building blocks, tabs, new-case form
  layout/           — authenticated app shell (navbar + sidebar)
lib/                — api.ts (fetch wrapper + JWT handling), utils.ts (cn helper)
services/           — typed functions per backend resource (auth, cases)
hooks/              — use-auth.tsx (auth context/provider)
types/              — shared TS types mirroring backend Pydantic schemas
```

## 5. Auth flow

- Tokens are stored in cookies (`lc_access_token`, `lc_refresh_token`), not
  `localStorage` — slightly safer, and consistent regardless of where the app
  is rendered.
- `lib/api.ts` attaches the access token to every request and silently retries
  once via `/auth/refresh` on a 401 before giving up.
- `components/auth/require-auth.tsx` redirects to `/login` if there's no
  authenticated user once the initial session check finishes.

## 6. What's deliberately a placeholder

The case detail page has tabs for Evidence, Drafts, Timeline, Tasks, and
Next steps — each currently shows a "Coming in Phase X" panel
(`components/cases/coming-soon-panel.tsx`) rather than a broken or fake feature.
**Facts is now live as of Phase 2** — it has the AI intake chat, the extracted
facts list, and a "Classify case" action once enough facts are collected.
The remaining placeholders get built out in Phases 3–4 alongside their backend
endpoints.

## 7. Phase 2 — AI intake chat

- `components/cases/intake-chat.tsx` keeps the conversation transcript in
  React state only — it's resent as `history` with every message (see backend
  README for why chat history isn't persisted server-side). Refreshing the
  page clears the visible transcript, but any facts already extracted are
  safe in the database and reload from `GET /cases/{id}/facts`.
- `components/cases/facts-panel.tsx` ties the chat, the facts list, and
  classification together: once the agent signals `is_complete`, the
  "Classify case" button in `facts-list.tsx` becomes available.
- `services/categories.ts` calls the new `GET /categories` endpoint so the
  classification result can show real category/subcategory names instead of
  raw IDs — this was added as a small backend addition alongside the chat UI
  since there was no other way to resolve those names client-side.

## 7. Verified

- `npx tsc --noEmit` passes with no errors.
- `npm run build` produces a clean production build (8 routes, all
  static/prerendered except the dynamic case detail route) — verified in this
  environment with fonts temporarily stubbed out due to a sandboxed network;
  font fetching itself is a standard Next.js build step that will work
  wherever `fonts.googleapis.com` is reachable.

## 8. Phase 3 — Evidence upload UI

- `components/cases/evidence-uploader.tsx` is a drag-and-drop zone supporting
  multiple files at once; each upload is sent sequentially (not in parallel)
  so per-file progress/errors stay easy to follow in the UI rather than
  juggling several simultaneous request states.
- `components/cases/document-list.tsx` shows each file's classification badge,
  confidence, and AI summary once analysis completes — or "Not analyzed yet"
  if the backend saved the file but the analysis step failed (matches the
  backend's graceful-degradation behavior — see backend README).
- `components/cases/evidence-checklist-card.tsx` shows covered items with a
  strikethrough and remaining items as open circles — pulled from
  `GET /evidence/checklist`, which only makes sense once the case has been
  classified (Facts tab); before that it shows a prompt to classify first.

## 9. Phase 4 — Drafts, Next Steps, Tasks, Timeline

All case workspace tabs are now live — there are no more "Coming in Phase X" placeholders.

- `components/cases/drafts-panel.tsx` has its own sub-tab bar for the five draft
  types. Each is independent: switching sub-tabs doesn't lose unsaved edits in
  another type, since edits are saved per-draft via `PATCH`, not held in one
  shared form. "Regenerate" always creates a new version rather than
  overwriting — matches the backend's versioning behavior.
- `components/cases/next-steps-panel.tsx` is read-only with a visible
  disclaimer above the content at all times — this is intentional given the
  project's "not a law firm" positioning, not just a backend-side concern.
- `components/cases/tasks-panel.tsx` and `timeline-panel.tsx` are both
  optimistic-refresh (re-fetch after every mutation rather than local state
  patching) — simpler to reason about correctness-wise, and these lists are
  small enough that the extra round-trip isn't noticeable.

## 10. Phase 5 — Admin panel and mobile navigation

- `/admin`, `/admin/users`, `/admin/cases`, `/admin/categories` are all
  gated by `components/auth/require-admin.tsx`, which redirects non-admins
  to `/dashboard`. The Admin link in the sidebar only renders at all if
  `user.role === "admin"` — a non-admin never sees it exists.
- **Mobile navigation was a real gap before this phase** — the sidebar was
  `hidden` below the `md` breakpoint with nothing replacing it, so there was
  no way to navigate between Dashboard/Cases/Admin on a phone-sized screen
  except the browser back button. `components/layout/app-shell.tsx` now has
  a hamburger-triggered drawer for small screens.
- To get your own account into the admin panel, promote it from the backend
  (`python -m app.db.promote_admin you@example.com`) — there's no UI path to
  becoming an admin, intentionally.
