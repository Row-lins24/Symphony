# Drizzle + Supabase Implementation Plan

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

This plan translates the project proposal's selected stack into database implementation decisions. The attached PERN SQL is a logical reference, not the final Supabase migration.

## Fixed stack from the proposal

- React + TypeScript frontend — Vercel
- Node.js + tRPC API — Render
- Supabase PostgreSQL + `pgvector`
- Drizzle ORM and Drizzle migrations
- Supabase Auth and Supabase Storage

## Identity and profile mapping

Supabase Auth is authoritative for authentication and provider identity. The application database must not hold password hashes or its own independent Google OAuth identity key.

Recommended application profile shape:

```text
users
  user_id       uuid primary key references auth.users(id) on delete cascade
  display_name  text not null
  avatar_url    text null
  platform_role smallint not null references platform_roles(role_id)
  is_active     boolean not null default true
  created_at    timestamptz not null default now()
  updated_at    timestamptz not null default now()
```

`email` should remain authoritative in Supabase Auth. If a denormalized display/search copy is later required, define how it is synchronized and prevent it from being used for authentication or uniqueness decisions. Configure any allowed sign-in provider in Supabase Auth; never seed OAuth client IDs or secrets.

## Drizzle migration rules

1. Keep Drizzle schema and migrations under the Node/tRPC application repository; make migrations the sole source of application-table changes.
2. Supabase-managed schemas/extensions (`auth`, `storage`, `vector`) are platform-owned. Do not ask Drizzle to recreate their tables. Use explicit SQL migrations for `CREATE EXTENSION IF NOT EXISTS vector` and the profile FK to `auth.users(id)` where needed.
3. Use `uuid` primary keys with `gen_random_uuid()` defaults for application-owned entities. Auth profile IDs are supplied by Supabase Auth, not generated separately.
4. Use `pgvector` with one selected embedding dimension per embedding column. The proposal chooses pgvector but does not specify the embedding model or dimension; do not lock `vector(1536)` until the provider is selected.
5. Store Supabase Storage bucket/object keys in `resources`, `group_files`, and `submissions`; generate short-lived signed URLs after authorization.
6. Run migrations against a local or disposable Supabase project with the same PostgreSQL and pgvector versions intended for deployment.
7. Keep demo seed data development-only. Create test Auth accounts through local Supabase Auth, then seed profile rows using those generated UUIDs. Never seed production user records.

## Authorization flow

- The current scaffold validates the Supabase access token using `auth.getUser` in the tRPC request context and obtains the authenticated user UUID.
- Course-scoped procedures require an active `enrolments` row for that exact user and course; the minimal resource listing route uses this guard.
- Drizzle user-scoped queries run in a transaction that sets the `authenticated` database role and transaction-local verified user claims. Confirm the Render/Supabase DB role can safely `SET ROLE authenticated` in the disposable integration environment before enabling this in production.
- Retrieval SQL includes the selected `course_id`, active enrolment, resource trust state and indexed-processing state in the query itself.
- Supabase RLS should protect user-scoped tables and storage if clients can access them directly. Policies must be tested with student, lecturer and admin JWTs.
- A Render backend using a service-role credential can bypass RLS; do not treat RLS as the only control on privileged server code. Authorize each operation in tRPC and keep service credentials server-only.

## Release ordering

- **R1:** Supabase Auth profile/roles, semesters, courses, topics, enrolments, resources, tags and announcements. The first typed Drizzle baseline omits programme/institution tables because the initial proposal scopes the prototype to DeKUT; revisit only if multi-institution operation is approved.
- **R2:** chunks, embeddings, conversations/messages, citation records, feedback, rate limits and gold evaluation set.
- **R3:** discussions, posts, study groups, group files/messages and meeting links.
- **R4:** assignments, submissions, notifications and view tracking.
- **R5:** add persistence only for the features retained after the scope decision (e.g. quiz attempts, recommendation state or offline-download tracking). Derive analytics from events where practical rather than duplicating aggregates prematurely.

## Tests required before use

- Migrations install cleanly in an empty Supabase test project.
- Duplicate enrolments and invalid cross-course resource/week associations fail.
- A user cannot read another course's resources, chunks, conversations or files.
- Rejected resources and unindexed chunks are excluded from RAG retrieval.
- Citation rows cannot pair a chunk with a different resource.
- Supabase Auth profile deletion behavior is deliberate and tested.
- Storage signed URLs require course membership and expire as configured.
