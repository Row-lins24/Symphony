# CampusIQ Drizzle schema baseline — R1

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

This is the original proposal-aligned schema implementation slice and database-design record, not a deployed database. The active API now has a platform-owned copy at `CampusIQ_Platform/apps/api/src/db/schema.ts` with its migrations under `CampusIQ_Platform/apps/api/drizzle/`; update that platform copy when building the application, then synchronize this design reference deliberately. Shared decisions are recorded in `../TEAM_AND_DECISION_LOG.md`. It starts the R1 course hub foundation and prepares for later R2–R5 releases.

## Selected stack

React + TypeScript (Vercel), Node.js + tRPC (Render), Supabase PostgreSQL with pgvector, Supabase Auth and Storage, and Drizzle ORM/migrations. Full rationale is in `../ADR-001-Technology-Stack.md`; decisions specific to this schema are listed below.

## Decisions recorded

1. **Supabase Auth owns accounts.** `public.users.id` references `auth.users.id`; the app table is a profile, not a credential store. No password hash, Google subject or OAuth secret is stored in app tables.
2. **One DeKUT deployment for the prototype.** `institutions` was left out of this R1 schema because the initial proposal scopes the prototype to DeKUT. Add tenant scoping only if approved as a real requirement; do not create unused tenant columns everywhere.
3. **Course offerings are semester-scoped.** `courses` has a semester FK and a unique `(semester_id, unit_code)` constraint. `topics` belongs to a course; a resource can optionally target a topic, with a composite FK ensuring the topic is from the same course.
4. **Resource metadata is normalized.** Tags use `resource_tags` and `resource_tag_map`. The resource stores a Supabase Storage bucket and object key, never a permanent public URL or local path.
5. **Trust and processing are independent.** `trust_status` is lecturer quality review; `processing_status` is the ingestion pipeline. A verified marker requires both reviewer ID and review time.
6. **Role scopes are explicit.** Global profile role (`student`, `lecturer`, `administrator`) differs from per-course enrolment role (`student`, `lecturer`). Membership is unique on `(course_id, user_id)` and has active/withdrawn status.
7. **No quiz/RAG tables in R1 migration.** Chunks, pgvector, conversations, citations, quizzes and learning analytics are later migrations. Avoid adding unused structures before their release and embedding model are agreed.
8. **RLS is enabled with read policies for R1.** Users can read their own profile and enrolments; course content is readable only to active course members. Direct client writes are intentionally not enabled yet. Mutations must go through tRPC with explicit role and membership checks until the appropriate write policies are designed and tested.
9. **Admin operations are server-authorized.** The RLS policies are user-scoped; administrative workflows must have explicit tRPC role checks. If privileged/service-role access is used, its key is server-only and it bypasses RLS, so API authorization remains mandatory.
10. **Current semester is globally unique for this single-institution prototype.** A partial unique index permits at most one `is_current = true` row. If the university requires parallel academic calendars, revisit this constraint.
11. **Database-generated UUIDs.** `gen_random_uuid()` is used for app-owned rows; Auth profile IDs come from Supabase Auth.
12. **No hard-coded embedding dimension yet.** The proposal requires pgvector but does not select the embedding model/dimension; R2 migration will define that with the selected provider.

## Files

- `src/schema.ts` — typed Drizzle tables and RLS policies for R1.
- `src/context.ts`, `src/trpc.ts` — Supabase token validation and protected tRPC procedure base.
- `src/course-access.ts`, `src/router.ts` — transaction-scoped RLS context, membership guard, metadata listing endpoint.
- `src/storage.ts` — short-lived user-JWT signed-download helper (requires Storage RLS configuration before use).
- `src/db.ts` — server-only Postgres/Drizzle connection.
- `test/r1-rls.test.ts` — synthetic PGlite migration/RLS tests.
- `drizzle/0000_0001_r1_foundation.sql` — generated base DDL.
- `drizzle/0001_r1_rls_and_constraints.sql` — generated RLS and policy DDL.
- `drizzle/meta/` — Drizzle migration journal/snapshots.
- `drizzle.config.ts` — public-schema-only migration config. Supabase-managed `auth` is referenced as an external FK target, not created or migrated.
- `package.json`, `package-lock.json` — pinned dependency resolution for reproducible generation.

## Commands

```sh
npm ci
npm run db:check
npm run db:generate -- --name=change_name
```

`db:generate` is schema-diff generation only. Applying migrations requires a disposable local/test Supabase Postgres connection and confirmation that the external `auth.users` reference resolves. No `.env` or production credentials are included.

## Validation performed

- TypeScript strict type check: passed.
- Drizzle migration generation: passed; 9 R1 tables detected.
- Both generated migrations parse as PostgreSQL SQL.
- `npm run test:rls`: passed in PGlite against the actual generated migrations. Synthetic tests cover course membership isolation, profile self-read, lecturer visibility of rejected resources, student exclusion from rejected/cross-course resources, and denial of direct client writes.
- This is an embedded PostgreSQL/RLS simulation with a minimal `auth.users`/`auth.uid()` stand-in, **not** a Supabase integration test. FK integration with Supabase-managed Auth, actual JWT claims, Storage policies, Supabase grants, deployed-version differences and network/client behavior still need a disposable local Supabase test.

## Professional practice and privacy

`../PRIVACY_AND_PROFESSIONAL_PRACTICE.md` applies across research, system design, build, deployment and evaluation. Key constraints are ethics clearance before participant contact; no real student identifiers in fixtures; separation of research data from production; minimization of profile/log/prompt data; disclosure of model-provider processing; source rights before upload/indexing; access and deletion controls; and human accountability for moderation and verification. Retention periods, controller/processor roles and cross-border processing must be agreed with the supervisor and university privacy/ethics contacts before a pilot. No collection or production launch is authorized by this schema work.

## Remaining work before deployment

- Verify `auth.getUser` and the transaction-local role/claim strategy against a disposable Supabase project; the DB role must be allowed to `SET ROLE authenticated`.
- Complete tRPC role guards for administrator and lecturer mutations; the current router only lists resources and requests a signed download URL.
- Keep direct client writes blocked until explicit write policies and server-side validation exist.
- Add and test Supabase Storage bucket policies and signed-upload/download paths; the current download helper must not be exposed until Storage RLS is configured.
- Add integration tests against local Supabase for student, lecturer and administrator identities.
- Create a local Auth test account before inserting the matching profile row.
- Design R2 migration (pgvector extension/dimension, chunks, assistant conversations and source citations) only after embedding model selection.
