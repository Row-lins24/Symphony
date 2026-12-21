# CampusIQ — Fully Normalized Database for the PERN Stack

**PostgreSQL · Express · React · Node.js**  
Application context: **CampusIQ**, a unified course hub with a verified-source retrieval-augmented (RAG) study assistant for Kenyan universities (single institution, multi-tenant-ready via `institution_id`).

---

## 1. What "fully normalized" means here

The schema in `schema.sql` targets **3NF**, with **BCNF** where practical. The three normal forms are:

| Normal form | Rule | How the schema satisfies it |
|---|---|---|
| **1NF** | Atomic values only; no repeating groups/arrays; every table has a primary key. | Every column holds a single scalar value (text, uuid, number, timestamp, vector). No comma-separated tags, no nested documents. Every table has a `PRIMARY KEY` (UUID or surrogate). |
| **2NF** | No partial dependencies: every non-key attribute depends on the **whole** candidate key. | All single-column PK tables trivially satisfy this. Composite-PK junction tables (`resource_tag_map`, `enrolments` via unique pair, `message_citations`, `gold_passages`) store only the relationship columns — nothing describes "half" of the key. |
| **3NF** | No transitive dependencies: non-key attributes depend on **the key, the whole key, and nothing but the key**. | Lookup codes live in their own tables (`platform_roles`, `programmes`, `terms`, `resource_tags`). E.g. a user's role name is stored in `platform_roles`, not repeated on every enrolment. Trust status values are validated by `CHECK` but the *meaning* of a status is not duplicated across rows. |
| **BCNF** | Every determinant is a candidate key. | All functional dependencies flow from the PK (or a declared unique key). Example: `courses.unit_code` is unique within an institution+term, so `unit_code → course_id` is protected by a unique constraint; no non-key attribute determines another non-key attribute. |

> **Denormalization note:** `resources.download_count` and `chunks.search_vector` are the only deliberate denormalizations — a counter cache and a pre-computed search vector. They are maintained by triggers/application logic and are documented exceptions for read performance.

---

## 2. Entity–Relationship overview (Mermaid)

```mermaid
erDiagram
    institutions ||--o{ users : hosts
    institutions ||--o{ programmes : contains
    institutions ||--o{ terms : defines
    institutions ||--o{ courses : owns
    institutions ||--o{ resource_tags : defines

    programmes ||--o{ courses : includes
    terms ||--o{ courses : runs
    courses ||--o{ course_weeks : organizes
    courses ||--o{ enrolments : has
    courses ||--o{ resources : contains
    courses ||--o{ announcements : publishes
    courses ||--o{ discussion_threads : hosts
    courses ||--o{ study_groups : contains
    courses ||--o{ meet_links : schedules
    courses ||--o{ assignments : sets
    courses ||--o{ gold_questions : evaluates
    courses ||--o{ conversations : scopes

    users ||--o{ enrolments : joins
    users ||--o{ resources : uploads
    users ||--o{ announcements : authors
    users ||--o{ discussion_threads : starts
    users ||--o{ thread_posts : writes
    users ||--o{ study_groups : creates
    users ||--o{ group_memberships : joins
    users ||--o{ group_files : uploads
    users ||--o{ group_messages : sends
    users ||--o{ meet_links : creates
    users ||--o{ submissions : submits
    users ||--o{ submissions : grades
    users ||--o{ resource_views : views
    users ||--o{ notifications : receives
    users ||--o{ conversations : owns
    users ||--o{ messages : sends
    users ||--o{ message_feedback : rates
    users ||--o{ rate_limits : throttles

    platform_roles ||--o{ users : assigns

    course_weeks ||--o{ resources : files_belong_to

    resources ||--o{ chunks : chunks_into
    resources ||--o{ resource_tag_map : tagged_by
    resources ||--o{ resource_views : viewed_by
    resources ||--o{ message_citations : cited_in

    resource_tags ||--o{ resource_tag_map : tags

    chunks ||--o{ chunk_embeddings : embedded_as
    chunks ||--o{ message_citations : cited_in
    chunks ||--o{ gold_passages : labelled_in

    discussion_threads ||--o{ thread_posts : contains
    thread_posts ||--o{ thread_posts : replies_to

    study_groups ||--o{ group_memberships : memberships
    study_groups ||--o{ group_files : shares
    study_groups ||--o{ group_messages : chats

    assignments ||--o{ submissions : receives
    gold_questions ||--o{ gold_passages : labels

    conversations ||--o{ messages : contains
    messages ||--o{ message_citations : cites
    messages ||--o{ message_feedback : receives_feedback
```

---

## 3. Schema tour — tables and their purpose

| Group | Tables | CampusIQ feature served |
|---|---|---|
| **Identity & access** | `institutions`, `users`, `platform_roles`, `enrolments` | Google Sign-In restricted to institutional domain; platform roles (admin/lecturer/TA/student) and per-course roles; enrolment-scoped access (the assistant only answers for enrolled courses). |
| **Academic structure** | `programmes`, `terms`, `courses`, `course_weeks` | Course units with unit codes, organized by programme/term/week-topic. |
| **Library** | `resources`, `resource_tags`, `resource_tag_map` | File library with metadata (title, type, week, tags), signed-download paths, large-file storage. |
| **Trust & verification** | `resources.trust_status`, `resources.verified_by/verified_at` | Lecturer/TA/admin set trust status (unverified → verified → rejected); verification queue for staff tooling. |
| **RAG pipeline** | `chunks` (incl. `embedding` + `search_vector`) | Ingestion splits resources into page/slide-anchored chunks; `embedding` column (pgvector) for dense similarity search; `search_vector` (tsvector) for keyword full-text search → **hybrid retrieval**. |
| **Announcements** | `announcements` | Per-course posts, pinning support. |
| **Discussion / peer Q&A** | `discussion_threads`, `thread_posts` | Threads, nested replies, locking/pinning, moderation. |
| **Study groups** | `study_groups`, `group_memberships`, `group_files`, `group_messages` | Groups with files and chat; private/public groups; group roles. |
| **Meetings** | `meet_links` | Google Meet links with Calendar event IDs, scheduled times. |
| **Coursework** | `assignments`, `submissions` | Built-in assignments, one submission per student, grading + feedback. |
| **Analytics / tracking** | `resource_views`, `notifications` | View/submission tracking for dashboards; notifications to students/lecturers. |
| **Assistant** | `conversations`, `messages`, `message_citations`, `message_feedback` | Conversation history, page/slide citations, model + token usage, feedback for abstention calibration. |
| **Rate limiting** | `rate_limits` | Per-user per-endpoint request windows (third-party model API cost control). |
| **Evaluation** | `gold_questions`, `gold_passages` | Locked gold set (150 questions) with reference answers and labelled relevant passages for technical evaluation (faithfulness, abstention recall/precision). |

---

## 4. Key design decisions for PERN

### 4.1 PostgreSQL as the single source of truth
PERN uses PostgreSQL, so we can exploit features no document store offers natively:
* **pgvector** — `chunks.embedding vector(1536)` stores dense embeddings; cosine-similarity (`<=>`) indexes (`ivfflat`) power the dense half of hybrid retrieval directly in SQL.
* **Full-text search** — `chunks.search_vector tsvector GENERATED ... STORED` with a GIN index powers the keyword half; Express can merge both rankings with **RRF** (reciprocal rank fusion) in Node or SQL.
* **JSONB** — `messages.citations` stores the citation array flexibly without a rigid schema, while `message_citations` keeps the structured, queryable version for analytics.

### 4.2 UUID primary keys
All IDs are `uuid_generate_v4()`. React frontend and Node services can generate IDs client-side without round-trips, and IDs never leak row counts (good for APIs).

### 4.3 Trust tiers as first-class data
`resources.trust_status` (`unverified \| verified \| rejected`) plus `verified_by`/`verified_at` makes lecturer verification a database concern, not only UI state. The assistant's retrieval query filters `WHERE trust_status = 'verified'` first, falling back to unverified only when configured — directly implementing "prefers lecturer-verified material."

### 4.4 Page/slide-level citations
`chunks.page_number` and `chunks.slide_number` are carried into `message_citations`, so the React UI can render "p. 12 · Slide 4" next to each answer sentence — the visible-source requirement.

### 4.5 Abstention tracking
`message_feedback` (`rating IN (-1, 0, 1)`) plus `messages.citations` lets the team measure abstention precision/recalibrate the refusal threshold over the pilot.

### 4.6 Multi-tenant ready, single-tenant by default
`institution_id` is on every top-level table. Deployment at DeKUT uses one institution; adding another university later is a new row, not a rewrite (matches the proposal's scope note).

### 4.7 Row-level security (defense-in-depth)
`schema.sql` contains commented RLS policies. Express authenticates via Google OAuth and sets `app.current_user_id` per request; Postgres RLS then enforces that a student can only `SELECT` resources from courses they are enrolled in — even if Express has a bug.

---

## 5. How normalization protects the CampusIQ use cases

1. **No update anomalies** — If a lecturer changes a course's `unit_code`, it is updated in exactly one row (`courses`). All enrolments, resources, and announcements reference `course_id`, so nothing else changes.
2. **No insertion anomalies** — You can create a `course_week` or `resource_tag` before any resource exists, because they are independent entities.
3. **No deletion anomalies** — Deleting a `resource` cascades to its `chunks` (which carry the embeddings), but does not delete the `course` or other students' data.
4. **Enrolment scoping** — `enrolments.course_id + user_id` is unique, so a student cannot be double-enrolled; the assistant resolves `user → enrolments → courses` to scope retrieval exactly.

---

## 6. Sample SQL queries (Node/pg would call these from Express)

### 6.1 Enrolment-scoped resource search (hybrid retrieval)
```sql
-- Dense (vector) half
SELECT c.chunk_id, c.resource_id, c.content, c.page_number, c.slide_number,
       1 - (c.embedding <=> $1::vector) AS dense_score
FROM chunks c
JOIN resources r ON r.resource_id = c.resource_id
JOIN enrolments e ON e.course_id = r.course_id
WHERE e.user_id = $2
  AND r.trust_status = 'verified'
  AND r.processing_status = 'indexed'
ORDER BY dense_score DESC
LIMIT 20;

-- Keyword half (tsvector)
SELECT c.chunk_id, c.resource_id, c.content, c.page_number, c.slide_number,
       ts_rank_cd(c.search_vector, websearch_to_tsquery('english', $3)) AS kw_score
FROM chunks c
JOIN resources r ON r.resource_id = c.resource_id
JOIN enrolments e ON e.course_id = r.course_id
WHERE e.user_id = $2
  AND r.trust_status = 'verified'
ORDER BY kw_score DESC
LIMIT 20;

-- In Express/Node, merge both lists with Reciprocal Rank Fusion (RRF):
-- score = sum(1 / (k + rank)) for k = 60
```

### 6.2 Record an assistant answer with citations
```sql
INSERT INTO messages (conversation_id, role, content, model, prompt_tokens,
                      completion_tokens, citations)
VALUES ($1, 'assistant', $2, $3, $4, $5, $6::jsonb)
RETURNING message_id;

INSERT INTO message_citations (message_id, chunk_id, resource_id, page_number, slide_number, relevance_score)
VALUES ($1, $2, $3, $4, $5, $6);
```

### 6.3 Lecturer dashboard: most-viewed verified resources this term
```sql
SELECT r.title, r.unit_code, COUNT(rv.view_id) AS views
FROM resources r
JOIN resource_views rv ON rv.resource_id = r.resource_id
WHERE r.trust_status = 'verified'
  AND rv.viewed_at >= now() - interval '28 days'
GROUP BY r.resource_id, r.title, r.unit_code
ORDER BY views DESC
LIMIT 10;
```

### 6.4 Abstention report (for RQ3 in the proposal)
```sql
SELECT m.role, mf.rating, COUNT(*)
FROM messages m
JOIN message_feedback mf ON mf.message_id = m.message_id
WHERE m.role = 'assistant'
GROUP BY m.role, mf.rating;
```

---

## 7. PERN layer mapping

| Layer | Responsibility | Schema dependency |
|---|---|---|
| **PostgreSQL** | Data storage, ACID transactions, pgvector search, full-text search, RLS | `schema.sql` |
| **Node/Express** | REST/GraphQL API, auth (Google OAuth), business logic (RAG orchestration, verification queue, rate limits), RLS session config (`SET app.current_user_id`) | All tables via `pg` pool |
| **React** | Course hub UI, file library, discussion threads, study groups, chat with citations, lecturer/admin dashboards | Reads via Express endpoints; UUIDs map 1:1 to frontend entity IDs |

---

## 8. Files delivered

* `schema.sql` — Complete, executable DDL: extensions, tables, PK/FK/unique/check constraints, indexes, pgvector column, generated `tsvector`, and commented RLS policies.
* `EXPLANATION.md` — This document: normal-form analysis, ER diagram, feature mapping, design rationale, sample queries, and PERN layer mapping.

To deploy: run `schema.sql` against a PostgreSQL 15+ instance with the `pgvector` extension installed, then connect your Express service with `pg`/`pg-pool` and point your React frontend at the Express API.
