#!/usr/bin/env python3
"""Generate CampusIQ Database Design Document PDF."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib import colors
import os

OUT_DIR = "CampusIQ_PDFs"
os.makedirs(OUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()
sTitle = ParagraphStyle('Title2', parent=styles['Title'], fontSize=20, leading=24, alignment=TA_CENTER, spaceAfter=6)
sSubtitle = ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=4)
sH1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=14, leading=17, spaceBefore=14, spaceAfter=6, textColor=HexColor('#1a3a5c'))
sH2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12, leading=15, spaceBefore=10, spaceAfter=4, textColor=HexColor('#1a3a5c'))
sBody = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10.5, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
sBullet = ParagraphStyle('Bullet', parent=sBody, leftIndent=14, bulletIndent=6, spaceAfter=3)
sCell = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8.5, leading=11)
sCellH = ParagraphStyle('CellH', parent=sCell, fontName='Helvetica-Bold', textColor=colors.white)
sCaption = ParagraphStyle('Caption', parent=styles['Normal'], fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8, textColor=HexColor('#444444'))
sCode = ParagraphStyle('Code', parent=styles['Code'], fontSize=8.5, leading=11, leftIndent=8, spaceAfter=6, fontName='Courier')

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HexColor('#666666'))
    canvas.drawString(20*mm, 12*mm, "CampusIQ — Database Design Document")
    canvas.drawRightString(A4[0]-20*mm, 12*mm, f"Page {doc.page}")
    canvas.restoreState()

def styled_table(headers, rows, col_widths=None):
    data = [[Paragraph(h, sCellH) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), sCell) for c in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#1a3a5c')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, HexColor('#f0f4f8')]),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    return t

def build_ddd():
    path = os.path.join(OUT_DIR, "07_Database_Design_Document.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Database Design Document", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = []
    story.append(Spacer(1, 30*mm))
    story.append(Paragraph("CAMPUSIQ", sTitle))
    story.append(Paragraph("Database Design Document", sSubtitle))
    story.append(Paragraph("PostgreSQL Schema with pgvector — Design Phase Deliverable", sSubtitle))
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku", sSubtitle))
    story.append(Paragraph("Dedan Kimathi University of Technology — BSc. Computer Science", sSubtitle))
    story.append(Paragraph("December 2026", sSubtitle))
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width="60%", thickness=1, color=HexColor('#1a3a5c')))
    story.append(Spacer(1, 4*mm))
    story.append(PageBreak())

    story.append(Paragraph("1. Introduction", sH1))
    story.append(Paragraph("This document is the Database Design Document (DDD) for CampusIQ. It turns the Entity Relationship Diagram in the refined UML package (Section 8) into a complete, implementable PostgreSQL schema: every table, column, constraint, index and foreign key, normalised to third normal form, with the pgvector embedding strategy spelled out. It is written so a developer can create the Drizzle schema directly from it without guessing.", sBody))
    story.append(Paragraph("The stack is fixed by the proposal: PostgreSQL via Supabase, Drizzle ORM, pgvector for semantic retrieval, Supabase Auth for authentication and Supabase Storage for uploaded files. The schema below assumes those services. No separate vector database is used.", sBody))

    story.append(Paragraph("2. Design principles", sH1))
    story.append(Paragraph("<b>Normalisation.</b> All tables are in third normal form. No repeating groups, no transitive dependencies. Course, topic, semester and uploader are separate entities; Resource only stores foreign keys to them. Chunk text lives in chunks, not duplicated in resources.", sBody))
    story.append(Paragraph("<b>Keys and types.</b> Every table has a <b>uuid</b> primary key generated by the database (gen_random_uuid()). Timestamps are <b>timestamptz</b> with a default of now(). Text is <b>text</b> (not varchar with arbitrary limits). Enums are PostgreSQL enums where the set is fixed (user role, verification status, file type). The embedding column is <b>vector(1536)</b>.", sBody))
    story.append(Paragraph("<b>Naming.</b> Tables are plural, lowercase with underscores (users, courses, enrolments, resources, chunks). Columns are lowercase with underscores. Foreign keys are <i>table_singular_id</i> (course_id, topic_id, uploader_id). This matches Drizzle conventions and keeps SQL readable.", sBody))
    story.append(Paragraph("<b>Course-scoping.</b> Every query that touches resources, chunks, discussions, quizzes or analytics must be filtered by enrolment. That is NFR3 implemented at the data layer, not just in the UI. The schema makes it possible: enrolments links users to courses, and every content table carries a course_id (directly or via its parent).", sBody))
    story.append(Paragraph("<b>Audit and analytics.</b> Queries, quiz_attempts and learning_analytics exist so every interaction can be logged (NFR8) and evaluated (faithfulness, usability). Nothing is logged that is not needed; nothing needed is left unlogged.", sBody))

    story.append(Paragraph("3. Entity overview", sH1))
    story.append(styled_table(
        ["Table", "Purpose", "Key relationships"],
        [
            ["users", "All accounts (student / lecturer / admin).", "1—* enrolments, resources, queries, posts"],
            ["courses", "Course units.", "1—* topics, resources, discussions, quizzes"],
            ["enrolments", "Junction: user ↔ course with role.", "users *—1 courses (many-to-many)"],
            ["topics", "Topics within a course.", "courses 1—* topics"],
            ["semesters", "Academic semesters.", "1—* resources"],
            ["resources", "Uploaded materials + metadata.", "courses/topics/semesters/users; 1—* chunks"],
            ["chunks", "Embedded text segments for RAG.", "resources 1—* chunks (composition)"],
            ["queries", "Logged assistant questions + retrieval.", "users/courses; 1—* (retrieved passages)"],
            ["discussions", "Topic discussion threads.", "courses/topics/users; 1—* posts"],
            ["discussion_posts", "Threaded replies.", "discussions 1—* posts (parent_post_id)"],
            ["annotations", "Shared notes on resources.", "resources/users"],
            ["quizzes", "AI-generated quizzes.", "courses/topics/users; 1—* questions"],
            ["quiz_questions", "Questions within a quiz.", "quizzes 1—* questions"],
            ["quiz_attempts", "Student attempts + scores.", "users/quizzes"],
            ["learning_analytics", "Progress + engagement metrics.", "users/courses"],
        ],
        col_widths=[38*mm, 62*mm, 70*mm]
    ))
    story.append(Paragraph("Table 1. Entity overview. Fifteen tables, all in 3NF.", sCaption))

    story.append(Paragraph("4. Table definitions", sH1))
    story.append(Paragraph("Each table below lists columns with PostgreSQL types, nullability, defaults and constraints. «PK» = primary key, «FK» = foreign key, «UQ» = unique, «NN» = not null.", sBody))

    tables = [
        ("users", [
            ["id", "uuid", "PK, default gen_random_uuid()"],
            ["name", "text", "NN"],
            ["email", "text", "NN, UQ"],
            ["password_hash", "text", "NN"],
            ["role", "user_role enum", "NN — student / lecturer / admin"],
            ["created_at", "timestamptz", "NN, default now()"],
        ], "One row per account. Role determines actor. Email is unique (UC-01 duplicate check)."),
        ("courses", [
            ["id", "uuid", "PK"],
            ["code", "text", "NN, UQ — e.g. CCS 3105"],
            ["name", "text", "NN"],
            ["department", "text", "NN"],
            ["semester_offered", "text", "NN — e.g. 2026-1"],
            ["created_at", "timestamptz", "NN"],
        ], "Course units. Code is the natural unique key."),
        ("enrolments", [
            ["id", "uuid", "PK"],
            ["user_id", "uuid", "FK → users.id, NN"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["role_in_course", "text", "NN — student / lecturer / admin"],
            ["enrollment_date", "timestamptz", "NN"],
            ["status", "text", "NN — active / withdrawn"],
            ["UQ(user_id, course_id)", "—", "One active enrolment per user per course"],
        ], "Carries the many-to-many relationship and the member's role. This is the table every access check joins through."),
        ("topics", [
            ["id", "uuid", "PK"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["name", "text", "NN"],
            ["description", "text", "nullable"],
            ["display_order", "integer", "NN"],
        ], "Topics belong to exactly one course (composition)."),
        ("semesters", [
            ["id", "uuid", "PK"],
            ["name", "text", "NN, UQ — e.g. 2026-1"],
            ["year", "integer", "NN"],
        ], "Restored from proposal §3.7. Resources reference a semester."),
        ("resources", [
            ["id", "uuid", "PK"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["topic_id", "uuid", "FK → topics.id, NN"],
            ["semester_id", "uuid", "FK → semesters.id, NN"],
            ["uploader_id", "uuid", "FK → users.id, NN"],
            ["file_type", "text", "NN — pdf / docx / pptx / etc."],
            ["title", "text", "NN"],
            ["description", "text", "nullable"],
            ["storage_path", "text", "NN — path in Supabase Storage"],
            ["upload_date", "timestamptz", "NN"],
            ["status", "text", "NN — pending / indexed / indexing_failed"],
            ["verification_status", "text", "NN — pending / verified / rejected"],
        ], "The repository's core table. status tracks indexing (UC-05); verification_status tracks lecturer/admin review (UC-08/UC-12)."),
        ("chunks", [
            ["id", "uuid", "PK"],
            ["resource_id", "uuid", "FK → resources.id, NN (ON DELETE CASCADE)"],
            ["content", "text", "NN — chunk text"],
            ["vector_embedding", "vector(1536)", "NN — pgvector"],
            ["chunk_order", "integer", "NN"],
            ["created_at", "timestamptz", "NN"],
        ], "One resource has many chunks. Deleting a resource deletes its chunks. The vector column is indexed (see §6)."),
        ("queries", [
            ["id", "uuid", "PK"],
            ["student_id", "uuid", "FK → users.id, NN"],
            ["course_id", "uuid", "FK → courses.id, NN — mandatory (course-scoped, E-06)"],
            ["question_text", "text", "NN"],
            ["timestamp", "timestamptz", "NN"],
            ["retrieved_passages", "jsonb", "NN — [{chunk_id, resource_id, score}]"],
            ["generated_answer", "text", "nullable — null when no-match"],
            ["grounding_verified", "boolean", "nullable — set during evaluation"],
        ], "Logs every assistant question for faithfulness evaluation and analytics. retrieved_passages is jsonb so the exact retrieval can be replayed."),
        ("discussions", [
            ["id", "uuid", "PK"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["topic_id", "uuid", "FK → topics.id, NN"],
            ["title", "text", "NN"],
            ["created_by", "uuid", "FK → users.id, NN"],
            ["created_date", "timestamptz", "NN"],
        ], "Discussion threads by course and topic (FR12)."),
        ("discussion_posts", [
            ["id", "uuid", "PK"],
            ["discussion_id", "uuid", "FK → discussions.id, NN (ON DELETE CASCADE)"],
            ["author_id", "uuid", "FK → users.id, NN"],
            ["content", "text", "NN"],
            ["timestamp", "timestamptz", "NN"],
            ["parent_post_id", "uuid", "FK → discussion_posts.id, nullable (threading)"],
        ], "Threaded replies. parent_post_id null = top-level post."),
        ("annotations", [
            ["id", "uuid", "PK"],
            ["resource_id", "uuid", "FK → resources.id, NN"],
            ["student_id", "uuid", "FK → users.id, NN"],
            ["content", "text", "NN"],
            ["location_reference", "text", "NN — page / offset / highlight"],
            ["timestamp", "timestamptz", "NN"],
        ], "Shared annotations (FR14)."),
        ("quizzes", [
            ["id", "uuid", "PK"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["topic_id", "uuid", "FK → topics.id, NN"],
            ["title", "text", "NN"],
            ["created_by", "uuid", "FK → users.id, NN"],
            ["created_date", "timestamptz", "NN"],
        ], "AI-generated quizzes (FR9)."),
        ("quiz_questions", [
            ["id", "uuid", "PK"],
            ["quiz_id", "uuid", "FK → quizzes.id, NN (ON DELETE CASCADE)"],
            ["question_text", "text", "NN"],
            ["correct_answer", "text", "NN"],
            ["options", "jsonb", "NN — [{key, text}]"],
        ], "Questions within a quiz."),
        ("quiz_attempts", [
            ["id", "uuid", "PK"],
            ["student_id", "uuid", "FK → users.id, NN"],
            ["quiz_id", "uuid", "FK → quizzes.id, NN"],
            ["score", "numeric", "NN"],
            ["attempt_date", "timestamptz", "NN"],
        ], "Student attempts feed learning analytics (FR16)."),
        ("learning_analytics", [
            ["id", "uuid", "PK"],
            ["student_id", "uuid", "FK → users.id, NN"],
            ["course_id", "uuid", "FK → courses.id, NN"],
            ["metric_type", "text", "NN — engagement / mastery / access"],
            ["metric_value", "numeric", "NN"],
            ["recorded_at", "timestamptz", "NN"],
        ], "Aggregated progress and engagement records (FR16, FR17)."),
    ]
    for name, cols, note in tables:
        story.append(Paragraph(f"4.{tables.index((name, cols, note))+1} {name}", sH2))
        story.append(styled_table(
            ["Column", "Type", "Constraints / notes"],
            cols,
            col_widths=[45*mm, 45*mm, 80*mm]
        ))
        story.append(Paragraph(note, sBody))

    story.append(Paragraph("5. Relationships and cardinalities", sH1))
    story.append(styled_table(
        ["Relationship", "Cardinality", "Enforced by"],
        [
            ["users — enrolments — courses", "Many-to-many via enrolments", "enrolments.user_id + course_id, UQ pair"],
            ["courses — topics", "1 to many", "topics.course_id"],
            ["courses — resources", "1 to many", "resources.course_id"],
            ["resources — chunks", "1 to many (composition)", "chunks.resource_id, ON DELETE CASCADE"],
            ["discussions — discussion_posts", "1 to many (composition)", "discussion_posts.discussion_id, CASCADE"],
            ["quizzes — quiz_questions", "1 to many (composition)", "quiz_questions.quiz_id, CASCADE"],
            ["users — queries", "1 to many", "queries.student_id"],
            ["users — quiz_attempts", "1 to many", "quiz_attempts.student_id"],
        ],
        col_widths=[55*mm, 55*mm, 60*mm]
    ))
    story.append(Paragraph("Table 2. Relationships. Every class in the UML class diagram maps to exactly one table here, and vice versa.", sCaption))

    story.append(Paragraph("6. Indexes", sH1))
    story.append(styled_table(
        ["Index", "On", "Why"],
        [
            ["users_email_unique", "users(email)", "UC-01 duplicate check; login lookup"],
            ["enrolments_user_course", "enrolments(user_id, course_id)", "Every access check (NFR3)"],
            ["resources_course_topic", "resources(course_id, topic_id)", "FR3 search/filter"],
            ["resources_verification", "resources(verification_status)", "Lecturer queue (UC-08)"],
            ["chunks_resource", "chunks(resource_id)", "Resource → chunks join"],
            ["chunks_vector_hnsw", "chunks USING hnsw (vector_embedding vector_cosine_ops)", "Semantic retrieval (FR4, FR11) — see §7"],
            ["queries_student_time", "queries(student_id, timestamp)", "Analytics + evaluation replay"],
            ["posts_discussion_time", "discussion_posts(discussion_id, timestamp)", "Thread display order"],
            ["attempts_student_quiz", "quiz_attempts(student_id, quiz_id)", "Progress dashboard (FR16)"],
        ],
        col_widths=[45*mm, 55*mm, 70*mm]
    ))
    story.append(Paragraph("Table 3. Indexes. The pgvector index is the only one that needs tuning; the rest are standard B-tree.", sCaption))

    story.append(Paragraph("7. Embedding strategy (pgvector)", sH1))
    story.append(Paragraph("<b>Model and dimension.</b> Embeddings are generated by the same provider family as generation (Gemini / Groq / local Ollama). The column is vector(1536) — the dimension for the default embedding models. If the provider changes dimension, the column type and the HNSW index must be migrated together. Do not mix dimensions in one column.", sBody))
    story.append(Paragraph("<b>Chunking.</b> Section-aware chunking per the proposal (§3.6.1, Step 2, following KITE): split on document headers, keep headers in each chunk, preserve modest overlap (about 10–15 percent) between adjacent chunks so a single idea is not split across a retrieval boundary. Target chunk size is roughly 500–800 tokens. Each chunk stores its chunk_order so passages can be reassembled in document order.", sBody))
    story.append(Paragraph("<b>Index choice.</b> HNSW with cosine distance is the default for this scale (pilot: thousands to tens of thousands of chunks). IVFFlat is the alternative if memory becomes a constraint. Create the index after the first bulk load, not on an empty table — HNSW builds faster with data present. Retrieval uses top-k (k = 5–8) with a relevance threshold; below threshold, the system returns the no-match message and logs the Query with empty passages (UC-03 exception flow).", sBody))
    story.append(Paragraph("<b>Course-scoping in retrieval.</b> The similarity search always joins chunks → resources → enrolments and filters to the student's enrolled courses. That join is the NFR3 enforcement point. Never retrieve across courses and filter afterwards in application code — filter in the query.", sBody))

    story.append(Paragraph("8. Access control", sH1))
    story.append(Paragraph("Authentication is Supabase Auth. Authorisation is enrolment-based: every tRPC router that reads resources, chunks, discussions, quizzes or analytics joins through enrolments to verify the caller is a member of the course. Lecturers see only courses they teach (role_in_course = lecturer). Administrators see all courses but their actions are logged (NFR8). Row Level Security policies on Supabase mirror these checks as a second layer, so a direct database call cannot bypass them. Storage buckets follow the same rule: a resource file is readable only by members of its course.", sBody))

    story.append(Paragraph("9. Migration order (Drizzle)", sH1))
    story.append(Paragraph("Create tables in dependency order so foreign keys resolve: users → courses → semesters → enrolments → topics → resources → chunks → queries → discussions → discussion_posts → annotations → quizzes → quiz_questions → quiz_attempts → learning_analytics. Enable the pgvector extension before chunks. Create the HNSW index after the first chunk load. Seed one admin user, one course and one topic so Sprint 1 can be tested end to end.", sBody))

    story.append(Paragraph("10. Validation", sH1))
    story.append(Paragraph("Against the UML validation checklist: every class maps to exactly one table; every relationship has a foreign key and cardinality; every component has a single responsibility; every deployment node (Vercel, Render, Supabase) is reflected. Against the proposal: every FR traces to at least one table (FR1→users, FR2–FR3→resources, FR4/FR11→chunks, FR5–FR6→queries, FR7/FR15→resources.verification_status, FR8–FR10→quizzes/learning_analytics, FR12–FR14→discussions/posts/annotations, FR16–FR17→learning_analytics). Against NFRs: NFR1 (pgvector index + pagination), NFR3 (enrolment checks + RLS), NFR4 (Supabase Auth + RLS), NFR8 (queries/attempts/analytics logging).", sBody))
    story.append(Paragraph("This document is saved separately. The proposal and UML package in Drive were not modified. Next step: implement the Drizzle schema from Section 4 and start Sprint 1 (repository).", sBody))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

if __name__ == "__main__":
    build_ddd()
    print("DDD built.")
