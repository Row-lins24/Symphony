# ADR-001: CampusIQ application and data stack

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

- **Status:** Accepted — follows the initial project proposal
- **Date:** 21 December 2026

## Context

The supplied `EXPLANATION.md` describes a PERN application (PostgreSQL, Express, React, Node.js), direct Google OAuth identifiers, and `pg` access. That attachment is useful as a logical data-model reference, but it conflicts with the initial CampusIQ project proposal's explicit technology choices.

## Decision

Use the stack named in the project proposal:

- **Frontend:** React + TypeScript, hosted on Vercel.
- **Application/API:** Node.js + tRPC, hosted on Render.
- **Relational database:** PostgreSQL managed by Supabase, with `pgvector` enabled for embeddings.
- **ORM and migrations:** Drizzle ORM; schema definitions and migrations belong in the application repository.
- **Authentication:** Supabase Auth. The application validates Supabase access tokens in tRPC context. Provider configuration (including any institutional Google sign-in, if approved) belongs in Supabase Auth configuration, not in SQL seed data.
- **File storage:** Supabase Storage. The database stores bucket/object keys and metadata, not local filesystem paths or credentials.
- **AI provider:** provider adapter for Gemini, Groq or local Ollama, as set out in the proposal.

## Consequences for the attached schema

1. Treat its PostgreSQL table relationships as a candidate functional model, not a ready-to-run PERN implementation.
2. Replace the independent `users.google_sub` authentication design with an application profile whose UUID primary key references `auth.users(id)`. Do not store password hashes or OAuth secrets in the app database. Store only fields needed by CampusIQ (display name, profile data, platform role, active status, timestamps). Avoid duplicating email unless the application needs a synchronized display/search copy; Supabase Auth remains authoritative.
3. Adapt all seed fixtures to local Supabase Auth test identities; use their actual Auth UUIDs in profile rows. Never seed production identities.
4. Keep the Express-specific layer mapping out of implementation docs. tRPC routers own authorization, validation and application use cases.
5. Implement Drizzle schema/migrations and validate them on a disposable local Supabase stack or test project with pgvector enabled.
6. Design access control for Supabase: check the verified Supabase user in tRPC and verify active course enrolment in each course-scoped operation. Add and test RLS policies for any direct user-scoped database/storage access. Do not expose a service-role key to browser code; privileged server paths must enforce authorization explicitly.
7. Store only Supabase Storage object keys in resource/group/submission rows. Generate signed URLs from authorized server actions rather than persisting permanent public URLs.
8. Choose the embedding provider/model and exact vector dimension before finalizing `vector(n)` and its index. The proposal specifies pgvector but does not lock a dimension.

## Alternatives considered

- **PERN/Express with Google OAuth and generic object storage:** rejected because it is the attachment's explanation, not the stack chosen by the initial proposal.
- **Supabase client only, with no tRPC server:** rejected because the proposal explicitly names a Node.js/tRPC application layer hosted on Render.
- **Separate vector database:** rejected by the proposal, which selects pgvector in the relational database to limit operational complexity.
