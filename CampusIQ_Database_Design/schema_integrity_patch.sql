-- CampusIQ PostgreSQL integrity patch for schema_reference.sql
-- One-time migration; apply only after the baseline schema is installed.
-- Review constraints against real data before production rollout.
BEGIN;

-- Closed status vocabularies and scalar bounds claimed by the schema explanation.
ALTER TABLE enrolments
  ADD CONSTRAINT ck_enrolments_course_role
  CHECK (course_role IN ('student', 'lecturer', 'ta'));

ALTER TABLE resources
  ADD CONSTRAINT ck_resources_resource_type
    CHECK (resource_type IN ('document', 'link', 'other')),
  ADD CONSTRAINT ck_resources_trust_status
    CHECK (trust_status IN ('unverified', 'verified', 'rejected')),
  ADD CONSTRAINT ck_resources_processing_status
    CHECK (processing_status IN ('uploaded', 'processing', 'indexed', 'failed')),
  ADD CONSTRAINT ck_resources_file_size_nonnegative
    CHECK (file_size_bytes >= 0),
  ADD CONSTRAINT ck_resources_download_count_nonnegative
    CHECK (download_count >= 0),
  ADD CONSTRAINT ck_resources_verification_fields
    CHECK ((trust_status = 'verified' AND verified_by IS NOT NULL AND verified_at IS NOT NULL)
        OR (trust_status <> 'verified'));

ALTER TABLE chunks
  ADD CONSTRAINT ck_chunks_index_nonnegative CHECK (chunk_index >= 0),
  ADD CONSTRAINT ck_chunks_char_count_nonnegative CHECK (char_count >= 0),
  ADD CONSTRAINT ck_chunks_token_count_nonnegative CHECK (token_count >= 0);

ALTER TABLE group_memberships
  ADD CONSTRAINT ck_group_memberships_role CHECK (group_role IN ('owner', 'member'));

ALTER TABLE group_files
  ADD CONSTRAINT ck_group_files_size_nonnegative CHECK (file_size_bytes >= 0);

ALTER TABLE meet_links
  ADD CONSTRAINT ck_meet_links_time_order
  CHECK (starts_at IS NULL OR ends_at IS NULL OR ends_at > starts_at);

ALTER TABLE assignments
  ADD CONSTRAINT ck_assignments_max_score_positive
  CHECK (max_score IS NULL OR max_score > 0);

ALTER TABLE submissions
  ADD CONSTRAINT ck_submissions_file_size_nonnegative CHECK (file_size_bytes >= 0),
  ADD CONSTRAINT ck_submissions_score_nonnegative CHECK (score IS NULL OR score >= 0),
  ADD CONSTRAINT ck_submissions_grading_fields
  CHECK ((graded_at IS NULL AND graded_by IS NULL)
      OR (graded_at IS NOT NULL AND graded_by IS NOT NULL));

ALTER TABLE notifications
  ADD CONSTRAINT ck_notifications_type
  CHECK (type IN ('announcement', 'assignment', 'mention', 'meet', 'system')),
  ADD CONSTRAINT ck_notifications_read_state
  CHECK ((is_read = FALSE AND read_at IS NULL) OR (is_read = TRUE));

ALTER TABLE messages
  ADD CONSTRAINT ck_messages_role CHECK (role IN ('user', 'assistant', 'system')),
  ADD CONSTRAINT ck_messages_token_counts
  CHECK ((prompt_tokens IS NULL OR prompt_tokens >= 0)
     AND (completion_tokens IS NULL OR completion_tokens >= 0));

ALTER TABLE message_citations
  ADD CONSTRAINT ck_message_citations_relevance
  CHECK (relevance_score IS NULL OR (relevance_score >= 0 AND relevance_score <= 1));

ALTER TABLE gold_questions
  ADD CONSTRAINT ck_gold_questions_difficulty
  CHECK (difficulty IN ('easy', 'medium', 'hard'));

ALTER TABLE rate_limits
  ADD CONSTRAINT ck_rate_limits_request_count CHECK (request_count >= 0);

-- Common missing temporal / uniqueness rules.
ALTER TABLE terms
  ADD CONSTRAINT uq_terms_institution_name UNIQUE (institution_id, name),
  ADD CONSTRAINT ck_terms_date_order CHECK (ends_at >= starts_at);
CREATE UNIQUE INDEX uq_terms_one_current_per_institution
  ON terms (institution_id) WHERE is_current = TRUE;

ALTER TABLE courses
  ADD CONSTRAINT uq_courses_id_institution UNIQUE (course_id, institution_id);

-- Prevent a resource from linking to a week in a different course.
ALTER TABLE course_weeks
  ADD CONSTRAINT uq_course_weeks_week_course UNIQUE (week_id, course_id);
ALTER TABLE resources
  ADD CONSTRAINT fk_resources_week_same_course
  FOREIGN KEY (week_id, course_id)
  REFERENCES course_weeks (week_id, course_id);

-- Prevent a citation from pairing a passage with another resource.
ALTER TABLE chunks
  ADD CONSTRAINT uq_chunks_chunk_resource UNIQUE (chunk_id, resource_id);
ALTER TABLE message_citations
  ADD CONSTRAINT fk_message_citations_chunk_resource
  FOREIGN KEY (chunk_id, resource_id)
  REFERENCES chunks (chunk_id, resource_id);

-- Prevent a threaded reply from pointing to a post in a different thread.
ALTER TABLE thread_posts
  ADD CONSTRAINT uq_thread_posts_post_thread UNIQUE (post_id, thread_id);
ALTER TABLE thread_posts
  ADD CONSTRAINT fk_thread_posts_parent_same_thread
  FOREIGN KEY (parent_post_id, thread_id)
  REFERENCES thread_posts (post_id, thread_id)
  ON DELETE CASCADE;

-- NOTE: tenant consistency across users, courses and programmes needs an
-- application-level check or a separately designed composite-key migration;
-- do not infer it from institution_id columns alone. Real RLS policies are
-- also deliberately not included until the auth/DB stack ADR is approved.

COMMIT;
