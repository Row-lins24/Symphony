# CampusIQ Platform

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

This is the clean application scaffold for the team to build toward the proposal's final platform. It uses the proposal's stack: React + TypeScript, Node.js + tRPC, Supabase PostgreSQL/Auth/Storage, Drizzle ORM, Vercel and Render.

## What works now

- Responsive React workspace with overview, course library, study assistant demo, and roadmap states for discussions/assignments.
- tRPC API with typed course/resource/announcement queries. Demo mode uses synthetic fixtures; `APP_MODE=production` uses the R1 Drizzle schema and user-scoped RLS transactions for course/resource/announcement reads.
- Search filters resources by title/topic in either mode.
- Assistant pane explains the intended verified-source workflow and clearly returns a stub response instead of pretending an AI model is configured.
- Server-only Ollama adapter accepts retrieved passages, abstains when evidence is empty, treats passage text as untrusted input, caps prompt size, and does not persist prompts/answers. It is not connected to retrieval until R2.
- Demo mode uses synthetic fixtures only. Production mode is gated and fails startup without Supabase/Auth/domain/database configuration; production reads require institutional sign-in and active enrolment. The current production path is read-only; course creation, uploads and other writes are not implemented. The Supabase sign-in scaffold can be exercised after Google OAuth is configured, but the database path has not been tested against a real Supabase project.
- Vite proxies `/trpc` and `/health` to the API. Browser code uses same-origin relative paths.

## Run locally

```sh
npm ci
npm run dev
```

Open the Vite URL shown by the terminal (usually `http://localhost:5173`). The API listens on port 4000. No secrets are required for the demo.

```sh
npm run typecheck
npm run build
```

## Configuration needed for real services

The team selected **Supabase Auth with institutional Google sign-in** as the recommended long-term path, subject to DeKUT approval and confirmation of the official email domain(s). The team also selected **local Ollama** as the preferred AI direction; this remains disabled until a suitable, managed model host and exact models are agreed. The API does not yet connect to either service.

`/.env.example` has empty placeholders only. Do not send passwords, API keys, OAuth secrets, Supabase service-role keys, or database URLs in chat or commit them. Keep real values in local `.env` files (ignored by Git) or the deployment providers' secret managers.

Before switching out of demo mode, the team will need to:

1. Create a Supabase project and configure Auth provider(s), PostgreSQL and a private Storage bucket.
2. Review and apply the platform-owned Drizzle R1 migrations in `apps/api/drizzle/` after testing them against the disposable project's Auth schema. The design-project copy is retained as a reference; this platform copy is the application migration source of truth.
3. Configure course membership, database RLS and Storage policies; test with student, lecturer and administrator identities.
4. Confirm the supplied DeKUT email domains with IT, register the approved Google OAuth client, and configure Supabase redirect URLs.
5. Set `APP_MODE=production` only in a disposable/test deployment first. From this project root, `npm run db:migrate -w @campusiq/api` applies the current R1 migrations; verify Auth FKs and RLS against that Supabase project before any production use.
6. Select the Ollama chat and embedding models only after the laptop/host hardware review. The RAG pipeline is not wired yet.
7. Add real DeKUT course catalogue/content only after permission and an approved pilot plan.
8. Configure Vercel/Render projects and exact `VITE_API_URL` / `WEB_ALLOWED_ORIGINS` values. No deployment has been created.

These service signups, OAuth consent configuration, keys, institutional approvals and production course data cannot be obtained or approved from this workspace. See `SETUP_CHECKLIST.md` for the specific information the team must provide/configure.

## Code map

- `apps/web` — React/Vite frontend and responsive interface.
- `apps/api/src/db/schema.ts` and `apps/api/drizzle/` — platform-owned R1 Drizzle schema and migrations.
- `apps/api/src` — Node/tRPC routes, Supabase token/domain validation, transaction-scoped RLS, and the Ollama adapter.
- `apps/api/test` — demo API and PGlite RLS tests against the platform migration copies.
- `../CampusIQ_Database_Design/implementation` — original database-design deliverable/reference; the platform copy is now the app migration source of truth.
- `../CampusIQ_Database_Design/PRIVACY_AND_PROFESSIONAL_PRACTICE.md` — project-wide ethics, privacy and professional safeguards.
- `../CampusIQ_Database_Design/TEAM_AND_DECISION_LOG.md` — decisions and team governance.

## Privacy and professional safeguards

This scaffold uses only synthetic sample content; it does not collect identity or research data. Do not deploy the demo as a student service. Before pilot use, get required ethics and supervisor approval, publish privacy/AI notices, configure auth and course access, obtain rights to uploaded material, agree data retention with the university privacy contact, and test account deletion, access revocation, backups, incidents and accessibility. The legal/privacy register is a planning control, not a compliance certification.
