# CampusIQ team and database decision log

**Institution:** Dedan Kimathi University of Technology (DeKUT)  
**Programme:** BSc. Computer Science  
**Supervisor:** Dr. George Musumba  
**Project team / authors:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku

Both project authors are responsible for reviewing and approving technical and research decisions together. This log does not assign individual responsibilities beyond the roles already stated in the proposal. Supervisor and institutional ethics/data-protection approval are required where indicated.

## Decisions

| ID | Decision | Reason and safeguards | Status |
|---|---|---|---|
| D-001 | Use React + TypeScript on Vercel; Node.js + tRPC on Render; Supabase PostgreSQL + pgvector, Auth and Storage; Drizzle ORM. | These technologies are named in the initial proposal. The attached PERN/Express explanation is a reference model, not the chosen stack. | Accepted |
| D-002 | Implement the database by release, starting with R1. | The nine-table R1 baseline covers auth profile, semester/course, enrolment, topic, resource metadata/tags and announcements. RAG, collaboration and coursework are staged later. | In progress |
| D-003 | Supabase Auth owns identity; `public.users.id` references `auth.users.id`. | Avoid a parallel password/OAuth store and minimize duplicated personal data. | Implemented in schema |
| D-004 | Keep research participant files outside the platform database and RAG corpus. | Protect confidentiality and prevent research data from being repurposed as course content. | Accepted; applies project-wide |
| D-005 | Enforce course access in both RLS and tRPC; use transaction-scoped user claims for Drizzle queries. | Prevent cross-course access and avoid relying on UI checks. Authenticated identity must be verified by Supabase before deriving the claim. Privileged access remains server-only. | RLS generated; tRPC auth and membership helpers drafted; real Supabase verification pending |
| D-006 | R1 client writes remain blocked until explicit write procedures/policies are designed. | Avoid broad direct write access and protect role/trust fields from client tampering. | Implemented in R1 policies |
| D-007 | Use only short-lived signed Storage URLs after checking resource visibility under the user's JWT. | Keep course files private and avoid exposing permanent public links. Storage bucket policies still need to be configured and tested. | Helper drafted; Supabase integration pending |
| D-008 | Use synthetic identities and resources in development tests. | No real student records, tokens or credentials in repository fixtures. | Implemented in PGlite test |
| D-009 | Do not choose vector dimension until the embedding model is selected. | Prevent a costly schema migration caused by premature dimension assumptions. | Deferred to R2 |
| D-010 | Do not choose retention periods or assert legal compliance without university review. | Ethics/DPO approval must determine retention, controller/processor roles, cross-border processing, notices and incident duties. | Pending institutional review |
| D-011 | Do not collect participant data before ethics clearance. | Applies to the survey, interviews, recordings and pilot, not only database implementation. | Required project gate |
| D-012 | Verify Supabase access tokens with `auth.getUser`; then set transaction-local `authenticated` role/claims for RLS-scoped Drizzle queries. | Avoid trusting client-supplied IDs; never log or persist bearer tokens. The DB connection must be permitted to assume the authenticated role. | Code drafted; verify against deployed Supabase |
| D-013 | Use PGlite for fast migration/RLS tests with synthetic identities; still require a disposable Supabase integration test. | PGlite is a local PostgreSQL simulation; it does not reproduce managed Supabase Auth, grants, Storage or network behavior. | Test passes; integration remains pending |
| D-014 | Create a 60-second signed download URL only after RLS-scoped resource lookup, using the requesting user's JWT. | Keep file storage private and signed URLs short-lived. Storage RLS must be configured first; helper fails closed if Storage denies access. | Helper drafted; bucket policy/integration pending |
| D-015 | Use Supabase Auth with DeKUT institutional Google sign-in; do not maintain CampusIQ passwords. | Project user supplied `dkut.ac.ke` and `students.dkut.ac.ke` as allowed-domain candidates and confirmed the team is authorized to register OAuth. Confirm domain ownership with DeKUT IT; backend verifies Supabase tokens, verified email and exact-domain allowlist. | Auth code scaffolded; Supabase project/OAuth client still must be created and configured |
| D-016 | Use local Ollama as the preferred AI direction, with an isolated server-side provider adapter; the team laptop is only a candidate host. | Avoid external prompt transfer and recurring token charges. Hardware is unknown; exact models and production hosting must match compute, uptime and budget. | Adapter scaffolded; inference/retrieval disabled pending hardware/model review |
| D-017 | Keep real course data unconfigured until the official pilot catalogue is supplied. | No unofficial course data, student records or real identities are fabricated. | Demo mode with synthetic course fixtures |
| D-018 | Do not enable real sign-in until team-owned Supabase and approved Google OAuth settings are configured. | OAuth registration is authorized, but the agent cannot create accounts or configure secrets remotely. Never send client secrets in chat. | Waiting on team service setup |
| D-019 | Keep a platform-owned R1 schema/migration copy under `CampusIQ_Platform/apps/api`; treat the earlier database-design implementation as the original design reference. | The deployable app needs its own migrations and package scripts; the reference copy remains intact for documentation. Deliberately synchronize design changes. | Implemented |
| D-020 | Use explicit `APP_MODE=production` to opt into database-backed reads; default remains demo. | Avoid accidental use of production behavior without Auth, domain allowlist and database configuration. Production mode fails closed; writes and RAG remain disabled. | Implemented; Supabase integration pending |

## Current implementation status

- Working scaffold runs from `CampusIQ_Platform/` in demo mode with React/Vite, Node/tRPC, optional Supabase Google sign-in, exact-domain verification and an explicit production-mode gate.
- Production mode now has R1 DB-backed read paths through Drizzle/RLS for courses, resources and announcements; writes remain disabled pending role workflows and integration testing.
- Local Ollama adapter is implemented but disabled until hardware/model review and RAG retrieval are ready.
- R1 migrations and PGlite tests are copied into the platform API; the original database-design implementation remains as a reference.
- TypeScript checks and the synthetic PGlite RLS test pass.
- Actual Supabase migration/auth/storage integration is not complete; no database was modified.
- Professional and privacy control register: `PRIVACY_AND_PROFESSIONAL_PRACTICE.md`.
- Technical stack decision: `ADR-001-Technology-Stack.md`.

## Change process

Both project authors should review changes to schema, access policy, data collection or model-provider handling. Record a new decision row here when a material choice changes. For ethics, consent, retention or legal/privacy questions, consult Dr. Musumba and the relevant DeKUT ethics/data-protection contact before collection or deployment.
