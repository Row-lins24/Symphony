# CampusIQ Database Design — Comparison and Revised Direction

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

**Reviewed against:** the earlier `CampusIQ_PDFs/07_Database_Design_Document.pdf`, the attached `campusiq_extracted.txt` (proposal Version 2.0, November 2026), `schema.sql`, `seed.sql`, and `EXPLANATION.md`.

## Decision

Follow the initial project proposal's selected architecture: **React + TypeScript on Vercel; Node.js + tRPC on Render; Supabase PostgreSQL with pgvector, Supabase Auth and Supabase Storage; Drizzle ORM**. The attached 31-table PERN DDL is a useful logical reference for the expanded feature set, but its Express/PERN framing and Google-OAuth-owned `users` table are not the implementation authority. Translate the accepted relational design into Drizzle schema and migrations for Supabase. Do not treat either SQL file as production-ready. Keep supplied files unchanged as references and resolve the integrity findings before implementation.

## 1. Side-by-side comparison

| Area | Earlier DDD PDF (07) | Attached proposal + SQL package | Revised direction |
|---|---|---|---|
| Project scope | Older, narrower course hub / assistant model. | Proposal V2 expands to five gated releases: identity, course hub/library, RAG assistant, collaboration, coursework, insight and polish. | Model the whole approved scope, but build by release; do not implement all tables in Sprint 1. |
| Data model | 15 tables: core course/resource/RAG/discussion/quiz/analytics entities. | 31 tables covering institutions, programmes/terms, tags, announcements, groups, Meet links, assignments, notifications, assistant history, rate limits and evaluation set. | Adopt the attached entity coverage as the target baseline, with the gaps and integrity repairs in this review. |
| Course structure | `semesters` and `topics`. | `terms` and `course_weeks`, matching the V2 glossary (“Week/Topic”). | Use `terms` and `course_weeks`; do not retain a second semester/topic model without a clear requirement. |
| Identity | Earlier draft stores application credentials in the profile table. | Supplied SQL owns Google OAuth identity and duplicates email; proposal names Supabase Auth and storage. | Supabase Auth owns credentials/provider identity. Application `users` is a profile keyed by `auth.users.id`; keep platform roles separate from course enrolment roles. Configure any institutional sign-in provider in Supabase Auth, not in seed SQL. |
| RAG history | One `queries` row with JSON retrieval payload. | `conversations`, `messages`, structured `message_citations`, feedback and rate limits. | Prefer the attached conversation/message model; it supports history, citations and feedback. Treat structured citation rows as the source of truth; avoid duplicating citation data in JSON unless required for API snapshots. |
| Retrieval | Hard-coded `vector(1536)` with HNSW recommended in the earlier DDD. | `vector(1536)`, generated `tsvector`, GIN + IVFFlat indexes, hybrid search/RRF in the explanation. | Keep dense + keyword retrieval. Select HNSW vs IVFFlat only after the embedding model and real corpus size are fixed and benchmarked. Include the selected course and enrolment in every retrieval query. |
| Access control | Supabase Auth / RLS assumptions. | PERN/Express framing; Google OAuth identity duplicated in `users`; sample RLS policies are commented out. | Use Supabase Auth JWT verification in tRPC, enrolment checks in each router, and tested Supabase RLS policies for user-scoped access. Never expose the service-role key to the frontend. |
| Future features | Quizzes and `learning_analytics` appeared in the old DDD. | V2 also lists R5 summaries, quizzes, recommendations and offline downloads; those tables are not in the attached schema. | Resolve those data needs when the R5 design is approved; event-derived analytics may avoid a separate aggregate table. Add only the persistence needed by the chosen R5 features. |

## 2. What the attachment improves

The supplied design is a substantial step up from the earlier draft. It models platform roles separately from enrolment roles; makes course weeks and terms first-class; separates resource tags from the resource; tracks verification separately from ingestion status; supports page/slide citations; adds hybrid full-text and vector retrieval; and covers the collaboration, coursework, notifications and evaluation work described in the revised proposal. It also makes a clear case for a single-institution deployment that can be extended later.

The old DDD should therefore be treated as superseded for scope, not as a competing schema to merge table-by-table. Its useful principles remain: UUID identifiers, relational constraints, course-scoped access, vector search, explicit RAG evaluation, and separate deliverables.

## 3. Findings to resolve before calling the SQL implementation-ready

### Blockers / high priority

1. **Auth model must match the proposal's services:** Supabase Auth owns sign-in and provider identity. The attached SQL's `google_sub` and independently unique email fields should not become a second authentication store. Make the profile `users.user_id` a UUID primary key and foreign key to `auth.users(id)`; keep only app profile/role fields there. Do not put OAuth client IDs, secrets, or credentials in seed data.
2. **Tenant/course consistency is not guaranteed by the foreign keys:** a course may refer to a programme or term from another institution; an enrolment may join a user from institution A to a course in institution B; and a resource's `week_id` may point to a week belonging to a different course. Add composite uniqueness/FKs or equivalent validated constraints where institution/course ownership must match.
3. **RLS is only commented example code:** no table has RLS enabled in the supplied DDL. Verify Supabase Auth JWTs in tRPC, enforce enrolment checks in routers, and add actual Supabase RLS policies with tests before direct user-scoped data access. Never expose Supabase service-role credentials to the browser; if the backend uses a privileged DB role, it must perform authorization itself and not assume RLS still applies.
4. **R5 coverage is incomplete:** the proposal mentions summaries, quizzes, recommendations and offline downloads; the schema has no quiz/recommendation/offline-download persistence model. Decide whether these are genuinely in scope and add their design before those releases, or trim the approved scope through supervisor sign-off.
5. **Seed data does not load as written:** 54 distinct malformed ID values appear in UUID columns. `seed_reviewed.sql` fixes those IDs deterministically, but it is still sample data and must be adapted for Supabase Auth: seed test identities through Supabase Auth/local tooling and use their actual auth user UUIDs in profile rows. Never include production identity records or credentials in this seed.

### Important integrity and performance improvements

6. Add `CHECK` constraints for closed vocabularies (`trust_status`, `processing_status`, `resource_type`, `course_role`, `group_role`, message role, difficulty, notification type), numeric ranges (file sizes, counts, scores), and time ordering (term dates, meeting dates, assignment score bounds). Several are described as validated in `EXPLANATION.md` but are not present in `schema.sql`.
7. Add uniqueness rules for terms within an institution and at most one current term if that is the intended rule. Add an explicit unique constraint for institution-scoped identity if global email uniqueness is not the intended policy.
8. `message_citations` can reference a `chunk_id` and a different `resource_id`; constrain the pair or remove the redundant resource FK and derive it through the chunk. Similarly, constrain parent posts to the same thread if cross-thread replies are invalid.
9. `chunks.embedding` is nullable. That is useful during ingestion but retrieval must filter out null embeddings. Make model/dimension explicit and keep a chunk unsearchable until its embedding and indexing state are ready.
10. The sample RAG queries only filter by enrolment and verified status; they do not constrain the currently selected `course_id`. The proposal requires course-scoped assistance. Filter to the selected course and the requesting user's active enrolment in the SQL query. Prefer verified resources, never retrieve rejected ones, and use a documented fallback rule for unverified content when verified coverage is insufficient.
11. The explanation calls `search_vector` a denormalisation, but it is a generated stored derivative. The larger duplication is `messages.citations` JSON plus normalized `message_citations`; document which is authoritative and how consistency is maintained.
12. The IVFFlat index with `lists = 100` is a fixed tuning value and is not a good default assumption for a tiny pilot corpus. Benchmark with representative data and the deployed pgvector version; use exact search for small datasets if it is simpler and meets latency targets.

## 4. Revised target entity register

The supplied schema has 31 tables, grouped as follows:

- **Identity/tenancy:** `institutions`, `platform_roles`, `users`, `enrolments`.
- **Academic structure:** `programmes`, `terms`, `courses`, `course_weeks`.
- **Library/RAG:** `resource_tags`, `resources`, `resource_tag_map`, `chunks`.
- **Course communication:** `announcements`, `discussion_threads`, `thread_posts`, `study_groups`, `group_memberships`, `group_files`, `group_messages`, `meet_links`.
- **Coursework/operations:** `assignments`, `submissions`, `resource_views`, `notifications`.
- **Assistant/evaluation:** `conversations`, `messages`, `message_citations`, `message_feedback`, `rate_limits`, `gold_questions`, `gold_passages`.

This provides a solid functional baseline for R1–R4 and assistant evaluation. It is not yet a complete persistence design for all listed R5 work.

## 5. Implementation sequence

1. Implement the architecture already selected in the proposal: React + TypeScript (Vercel), Node.js + tRPC (Render), Supabase PostgreSQL + pgvector, Supabase Auth/Storage, and Drizzle ORM. Record it in a short ADR for the project repo so the PERN attachment is not mistaken for the chosen stack.
2. Convert the accepted relational entities into Drizzle table definitions and ordered Drizzle migrations. Use Supabase Auth as the identity source; make the profile ID reference `auth.users(id)`, and store uploaded file object paths in Supabase Storage.
3. Revise relational constraints and access control (tenant/course consistency, course/week consistency, citation integrity, status/range checks, tRPC auth and tested Supabase RLS). Keep course access checks in both tRPC business logic and policies where client access can reach the database.
4. Decide and document the R5 persistence scope.
5. Apply migrations against a disposable Supabase project or local Supabase stack with pgvector enabled. Adapt `seed_reviewed.sql` for local Auth test users, then test migration repeatability, FK constraints, course isolation, trust filtering, citations and enrolment revocation. Never seed production with demo identities.
6. Implement by release: R1 institutions/profile/roles/programmes/terms/courses/weeks/enrolments/resources/tags/announcements; R2 chunks/embeddings/conversations/messages/citations/feedback/rate limits and the locked gold set; then collaboration and coursework in R3–R4.

## 6. Validation status

The provided schema, repaired seed and proposed integrity patch pass PostgreSQL grammar parsing with `pglast`. This is syntax checking only: no PostgreSQL server was used, so extension availability, type resolution, referential integrity, index behavior, RLS behavior and successful execution have **not** been integration-tested. `schema_integrity_patch.sql` is a review aid against the supplied baseline, not the final migration: it does not yet adapt the `users` table to Supabase Auth and must be translated into Drizzle migrations. Source attachments are preserved as `schema_reference.sql` and `EXPLANATION_reference.md`; the original seed is not overwritten.
