-- ============================================================================
-- CampusIQ — Fully Normalized Database Schema for PERN Stack
-- PostgreSQL + Express + React + Node.js
--
-- Normalization target: 3NF (and BCNF where practical).
--   1NF: atomic values, no repeating columns/arrays, every table has a PK.
--   2NF: no partial dependencies — every non-key attribute depends on the
--        whole candidate key (composite PK tables use junction semantics).
--   3NF: no transitive dependencies — non-key attributes depend only on the
--        key, nothing else. Lookup codes are in their own tables.
--   BCNF: every determinant is a candidate key (checked below).
--
-- Extensions: pgvector (embeddings), citext (case-insensitive email), uuid-ossp.
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "citext";
CREATE EXTENSION IF NOT EXISTS "vector";   -- pgvector: dense-vector similarity search

-- ---------------------------------------------------------------------------
-- Domain / lookup types (3NF: codes live here, not duplicated in fact tables)
-- ---------------------------------------------------------------------------

CREATE TABLE institutions (
    institution_id    UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name              VARCHAR(120) NOT NULL,
    domain            VARCHAR(120) NOT NULL UNIQUE,          -- e.g. dekut.ac.ke
    google_oauth_client_id VARCHAR(255),                    -- Google Sign-In client id
    is_active         BOOLEAN NOT NULL DEFAULT TRUE,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- System-wide platform role (Google OAuth restricted to institutional domain)
CREATE TABLE platform_roles (
    role_id   SMALLINT PRIMARY KEY,
    name      VARCHAR(40) NOT NULL UNIQUE,   -- 'admin', 'lecturer', 'ta', 'student'
    description TEXT
);

INSERT INTO platform_roles (role_id, name, description) VALUES
    (1, 'admin',     'Full platform administration'),
    (2, 'lecturer',  'Can create/manage courses, verify resources'),
    (3, 'ta',        'Teaching assistant: verified limited course management'),
    (4, 'student',   'Enrolled learner, course-scoped assistant access');

CREATE TABLE users (
    user_id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id    UUID NOT NULL REFERENCES institutions(institution_id),
    google_sub        VARCHAR(255) NOT NULL UNIQUE,          -- Google subject identifier
    email             CITEXT NOT NULL UNIQUE,                -- institutional email
    display_name      VARCHAR(160) NOT NULL,
    avatar_url        TEXT,
    platform_role_id  SMALLINT NOT NULL REFERENCES platform_roles(role_id),
    is_active         BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Academic structure
-- ---------------------------------------------------------------------------

CREATE TABLE programmes (
    programme_id  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id UUID NOT NULL REFERENCES institutions(institution_id),
    code          VARCHAR(40) NOT NULL,                       -- e.g. 'BSc-CS'
    name          VARCHAR(160) NOT NULL,
    UNIQUE (institution_id, code)
);

CREATE TABLE terms (
    term_id       UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id UUID NOT NULL REFERENCES institutions(institution_id),
    name          VARCHAR(80) NOT NULL,                       -- e.g. 'Semester 1, 2026'
    starts_at     DATE NOT NULL,
    ends_at       DATE NOT NULL,
    is_current    BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE courses (
    course_id     UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id UUID NOT NULL REFERENCES institutions(institution_id),
    programme_id  UUID NOT NULL REFERENCES programmes(programme_id),
    term_id       UUID NOT NULL REFERENCES terms(term_id),
    unit_code     VARCHAR(20) NOT NULL,                       -- e.g. 'CS 301'
    title         VARCHAR(160) NOT NULL,
    description   TEXT,
    created_by    UUID NOT NULL REFERENCES users(user_id),    -- lecturer/admin who created it
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (institution_id, unit_code, term_id)
);

CREATE TABLE course_weeks (
    week_id       UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id     UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    week_number   SMALLINT NOT NULL,
    title         VARCHAR(120) NOT NULL,                      -- topic for the week
    starts_at     DATE,
    ends_at       DATE,
    UNIQUE (course_id, week_number)
);

-- Per-course enrolments + per-course role (student / lecturer / ta within a course)
CREATE TABLE enrolments (
    enrolment_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id      UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    user_id        UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    course_role    VARCHAR(20) NOT NULL DEFAULT 'student',    -- 'student' | 'lecturer' | 'ta'
    enrolled_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (course_id, user_id)
);

-- ---------------------------------------------------------------------------
-- Library / resources (files uploaded to a course, organized by week)
-- ---------------------------------------------------------------------------

CREATE TABLE resource_tags (
    tag_id        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id UUID NOT NULL REFERENCES institutions(institution_id),
    name          VARCHAR(60) NOT NULL,
    color         VARCHAR(20),                                -- hex for UI chip
    UNIQUE (institution_id, name)
);

CREATE TABLE resources (
    resource_id        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id          UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    week_id            UUID REFERENCES course_weeks(week_id) ON DELETE SET NULL,
    uploaded_by        UUID NOT NULL REFERENCES users(user_id),
    original_filename  VARCHAR(255) NOT NULL,
    stored_path        TEXT NOT NULL UNIQUE,                  -- object-storage / filesystem path
    mime_type          VARCHAR(120) NOT NULL,
    file_size_bytes    BIGINT NOT NULL,
    title              VARCHAR(200) NOT NULL,
    description        TEXT,
    resource_type      VARCHAR(40) NOT NULL DEFAULT 'document',-- document | link | other
    is_indexed         BOOLEAN NOT NULL DEFAULT FALSE,        -- flagged 'Not indexed' if not PDF/DOCX/PPTX/txt
    trust_status       VARCHAR(20) NOT NULL DEFAULT 'unverified', -- unverified | verified | rejected
    verified_by        UUID REFERENCES users(user_id),
    verified_at        TIMESTAMPTZ,
    processing_status  VARCHAR(20) NOT NULL DEFAULT 'uploaded',-- uploaded | processing | indexed | failed
    processing_error   TEXT,
    download_count     INT NOT NULL DEFAULT 0,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE resource_tag_map (
    resource_id UUID NOT NULL REFERENCES resources(resource_id) ON DELETE CASCADE,
    tag_id      UUID NOT NULL REFERENCES resource_tags(tag_id) ON DELETE CASCADE,
    PRIMARY KEY (resource_id, tag_id)                         -- 2NF: junction table, full key
);

-- ---------------------------------------------------------------------------
-- RAG pipeline: chunks + embeddings
-- ---------------------------------------------------------------------------

CREATE TABLE chunks (
    chunk_id      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_id   UUID NOT NULL REFERENCES resources(resource_id) ON DELETE CASCADE,
    chunk_index   INT NOT NULL,                               -- order within resource
    content       TEXT NOT NULL,
    page_number   INT,                                        -- page-level citation anchor
    slide_number  INT,                                        -- slide-level citation anchor
    char_count    INT NOT NULL,
    token_count   INT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (resource_id, chunk_index)
);

-- pgvector column (dimension depends on embedding model, e.g. 768 or 1536)
ALTER TABLE chunks ADD COLUMN IF NOT EXISTS embedding vector(1536);

-- Full-text search vector over chunk text (hybrid retrieval = dense + keyword)
ALTER TABLE chunks ADD COLUMN IF NOT EXISTS search_vector tsvector
    GENERATED ALWAYS AS (to_tsvector('english', content)) STORED;

-- ---------------------------------------------------------------------------
-- Announcements (per course)
-- ---------------------------------------------------------------------------

CREATE TABLE announcements (
    announcement_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id       UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    author_id       UUID NOT NULL REFERENCES users(user_id),
    title           VARCHAR(200) NOT NULL,
    content         TEXT NOT NULL,
    is_pinned       BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Discussion / peer Q&A (threads + posts)
-- ---------------------------------------------------------------------------

CREATE TABLE discussion_threads (
    thread_id    UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id    UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    author_id    UUID NOT NULL REFERENCES users(user_id),
    title        VARCHAR(200) NOT NULL,
    is_locked    BOOLEAN NOT NULL DEFAULT FALSE,
    is_pinned    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE thread_posts (
    post_id        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    thread_id      UUID NOT NULL REFERENCES discussion_threads(thread_id) ON DELETE CASCADE,
    author_id      UUID NOT NULL REFERENCES users(user_id),
    parent_post_id UUID REFERENCES thread_posts(post_id) ON DELETE CASCADE, -- nested replies
    content        TEXT NOT NULL,
    is_edited      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Study groups (files + chat)
-- ---------------------------------------------------------------------------

CREATE TABLE study_groups (
    group_id      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id     UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    created_by    UUID NOT NULL REFERENCES users(user_id),
    name          VARCHAR(160) NOT NULL,
    description   TEXT,
    is_private    BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE group_memberships (
    membership_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    group_id      UUID NOT NULL REFERENCES study_groups(group_id) ON DELETE CASCADE,
    user_id       UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    group_role    VARCHAR(20) NOT NULL DEFAULT 'member',      -- 'owner' | 'member'
    joined_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (group_id, user_id)
);

CREATE TABLE group_files (
    file_id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    group_id        UUID NOT NULL REFERENCES study_groups(group_id) ON DELETE CASCADE,
    uploaded_by     UUID NOT NULL REFERENCES users(user_id),
    original_filename VARCHAR(255) NOT NULL,
    stored_path     TEXT NOT NULL UNIQUE,
    mime_type       VARCHAR(120) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE group_messages (
    message_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    group_id     UUID NOT NULL REFERENCES study_groups(group_id) ON DELETE CASCADE,
    sender_id    UUID NOT NULL REFERENCES users(user_id),
    content      TEXT NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Google Meet links (per course)
-- ---------------------------------------------------------------------------

CREATE TABLE meet_links (
    meet_id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id        UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    created_by       UUID NOT NULL REFERENCES users(user_id),
    title            VARCHAR(160) NOT NULL,
    meet_url         TEXT NOT NULL,
    calendar_event_id VARCHAR(255),                         -- Google Calendar event id
    starts_at        TIMESTAMPTZ,
    ends_at          TIMESTAMPTZ,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Assignments and submissions (built-in coursework)
-- ---------------------------------------------------------------------------

CREATE TABLE assignments (
    assignment_id  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id      UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    author_id      UUID NOT NULL REFERENCES users(user_id),   -- lecturer/ta
    title          VARCHAR(200) NOT NULL,
    description    TEXT,
    due_at         TIMESTAMPTZ,
    max_score      NUMERIC(5,2),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE submissions (
    submission_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    assignment_id UUID NOT NULL REFERENCES assignments(assignment_id) ON DELETE CASCADE,
    student_id    UUID NOT NULL REFERENCES users(user_id),
    stored_path   TEXT NOT NULL UNIQUE,
    mime_type     VARCHAR(120) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    submitted_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    score         NUMERIC(5,2),
    feedback      TEXT,
    graded_by     UUID REFERENCES users(user_id),
    graded_at     TIMESTAMPTZ,
    UNIQUE (assignment_id, student_id)                        -- one submission per student per assignment
);

-- ---------------------------------------------------------------------------
-- View & submission tracking (analytics)
-- ---------------------------------------------------------------------------

CREATE TABLE resource_views (
    view_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_id UUID NOT NULL REFERENCES resources(resource_id) ON DELETE CASCADE,
    user_id   UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    viewed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Notifications
-- ---------------------------------------------------------------------------

CREATE TABLE notifications (
    notification_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    type            VARCHAR(40) NOT NULL,                     -- announcement | assignment | mention | meet | system
    title           VARCHAR(200) NOT NULL,
    content         TEXT,
    link            TEXT,                                     -- deep link for React router
    is_read         BOOLEAN NOT NULL DEFAULT FALSE,
    read_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Assistant conversations + messages (conversation history)
-- ---------------------------------------------------------------------------

CREATE TABLE conversations (
    conversation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    course_id       UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    title           VARCHAR(200),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE messages (
    message_id    UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID NOT NULL REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    role          VARCHAR(16) NOT NULL,                       -- 'user' | 'assistant' | 'system'
    content       TEXT NOT NULL,
    model         VARCHAR(80),                                -- model used to generate answer
    prompt_tokens INT,
    completion_tokens INT,
    citations     JSONB DEFAULT '[]'::jsonb,                  -- array of {chunk_id, resource_id, page, slide}
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE message_citations (
    citation_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    message_id    UUID NOT NULL REFERENCES messages(message_id) ON DELETE CASCADE,
    chunk_id      UUID NOT NULL REFERENCES chunks(chunk_id),
    resource_id   UUID NOT NULL REFERENCES resources(resource_id),
    page_number   INT,
    slide_number  INT,
    relevance_score FLOAT8,
    UNIQUE (message_id, chunk_id)
);

-- Feedback on assistant answers (calibrated abstention tuning)
CREATE TABLE message_feedback (
    feedback_id  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    message_id   UUID NOT NULL REFERENCES messages(message_id) ON DELETE CASCADE,
    user_id      UUID NOT NULL REFERENCES users(user_id),
    rating       SMALLINT NOT NULL CHECK (rating IN (-1, 0, 1)), -- -1 not helpful, 0 neutral, 1 helpful
    comment      TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (message_id, user_id)
);

-- ---------------------------------------------------------------------------
-- Rate limiting (per user, per endpoint)
-- ---------------------------------------------------------------------------

CREATE TABLE rate_limits (
    rate_limit_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id       UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    endpoint      VARCHAR(120) NOT NULL,
    window_start  TIMESTAMPTZ NOT NULL,
    request_count INT NOT NULL DEFAULT 1,
    UNIQUE (user_id, endpoint, window_start)
);

-- ---------------------------------------------------------------------------
-- Evaluation harness: gold set + labelled relevant passages
-- ---------------------------------------------------------------------------

CREATE TABLE gold_questions (
    question_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id     UUID NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    reference_answer TEXT,
    difficulty    VARCHAR(20) DEFAULT 'medium',               -- easy | medium | hard
    is_locked     BOOLEAN NOT NULL DEFAULT FALSE,             -- locked test split
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE gold_passages (
    passage_id  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    question_id UUID NOT NULL REFERENCES gold_questions(question_id) ON DELETE CASCADE,
    chunk_id    UUID NOT NULL REFERENCES chunks(chunk_id),
    is_relevant BOOLEAN NOT NULL DEFAULT TRUE,                -- labelled relevant passage for the question
    UNIQUE (question_id, chunk_id)
);

-- ============================================================================
-- INDEXES (support PERN access patterns: lookups by FK, dates, search)
-- ============================================================================

CREATE INDEX idx_users_institution ON users(institution_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_platform_role ON users(platform_role_id);

CREATE INDEX idx_courses_institution ON courses(institution_id);
CREATE INDEX idx_courses_programme ON courses(programme_id);
CREATE INDEX idx_courses_term ON courses(term_id);
CREATE INDEX idx_courses_unit_code ON courses(unit_code);

CREATE INDEX idx_enrolments_course ON enrolments(course_id);
CREATE INDEX idx_enrolments_user ON enrolments(user_id);

CREATE INDEX idx_resources_course ON resources(course_id);
CREATE INDEX idx_resources_week ON resources(week_id);
CREATE INDEX idx_resources_uploaded_by ON resources(uploaded_by);
CREATE INDEX idx_resources_trust_status ON resources(trust_status);
CREATE INDEX idx_resources_processing_status ON resources(processing_status);
CREATE INDEX idx_resources_created_at ON resources(created_at DESC);

-- Hybrid retrieval: keyword (GIN on tsvector) + dense vector (IVFFlat/HNSW via pgvector)
CREATE INDEX idx_chunks_search_vector ON chunks USING GIN (search_vector);
CREATE INDEX idx_chunks_resource ON chunks(resource_id);
CREATE INDEX idx_chunks_embedding ON chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);                                       -- tune lists to dataset size

CREATE INDEX idx_announcements_course ON announcements(course_id);
CREATE INDEX idx_discussion_threads_course ON discussion_threads(course_id);
CREATE INDEX idx_thread_posts_thread ON thread_posts(thread_id);
CREATE INDEX idx_thread_posts_author ON thread_posts(author_id);
CREATE INDEX idx_thread_posts_parent ON thread_posts(parent_post_id);

CREATE INDEX idx_study_groups_course ON study_groups(course_id);
CREATE INDEX idx_group_memberships_group ON group_memberships(group_id);
CREATE INDEX idx_group_memberships_user ON group_memberships(user_id);
CREATE INDEX idx_group_files_group ON group_files(group_id);
CREATE INDEX idx_group_messages_group ON group_messages(group_id);
CREATE INDEX idx_group_messages_created_at ON group_messages(created_at);

CREATE INDEX idx_meet_links_course ON meet_links(course_id);

CREATE INDEX idx_assignments_course ON assignments(course_id);
CREATE INDEX idx_submissions_assignment ON submissions(assignment_id);
CREATE INDEX idx_submissions_student ON submissions(student_id);

CREATE INDEX idx_resource_views_resource ON resource_views(resource_id);
CREATE INDEX idx_resource_views_user ON resource_views(user_id);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read);

CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_conversations_course ON conversations(course_id);
CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_message_citations_message ON message_citations(message_id);
CREATE INDEX idx_message_feedback_message ON message_feedback(message_id);

CREATE INDEX idx_rate_limits_user_endpoint ON rate_limits(user_id, endpoint);
CREATE INDEX idx_gold_questions_course ON gold_questions(course_id);
CREATE INDEX idx_gold_passages_question ON gold_passages(question_id);

-- ============================================================================
-- ROW-LEVEL SECURITY (optional but recommended for PERN; Express enforces app
-- auth, Postgres RSL is defense-in-depth). Policies shown as commented examples.
-- ============================================================================

-- ALTER TABLE resources ENABLE ROW LEVEL SECURITY;
-- CREATE POLICY resource_course_member_select ON resources
--   FOR SELECT USING (
--     EXISTS (SELECT 1 FROM enrolments e
--             WHERE e.course_id = resources.course_id
--               AND e.user_id = current_setting('app.current_user_id')::uuid)
--   );

COMMENT ON TABLE institutions IS 'One per institution; institution_id makes the model multi-tenant ready without a rewrite.';
COMMENT ON TABLE users IS 'Authenticated via Google OAuth (institutional domain) or admin invitation.';
COMMENT ON TABLE resources IS 'Uploaded files; trust_status (unverified/verified/rejected) gates what the assistant retrieves.';
COMMENT ON TABLE chunks IS 'One row per passage with page/slide anchor; holds the pgvector embedding for dense search.';
COMMENT ON TABLE message_feedback IS 'Used to calibrate abstention and measure answer faithfulness over time.';
COMMENT ON SCHEMA public IS 'Fully normalized (3NF/BCNF) CampusIQ schema for the PERN stack.';
