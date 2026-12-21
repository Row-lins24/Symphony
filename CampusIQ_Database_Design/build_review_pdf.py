#!/usr/bin/env python3
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path

OUT='CampusIQ_Database_Design/CampusIQ_Database_Design_Review.pdf'
styles=getSampleStyleSheet()
title=ParagraphStyle('DocTitle',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=21,leading=25,alignment=TA_CENTER,textColor=HexColor('#173a5e'),spaceAfter=8)
sub=ParagraphStyle('Sub',parent=styles['Normal'],fontSize=11,leading=15,alignment=TA_CENTER,textColor=HexColor('#475569'),spaceAfter=4)
h1=ParagraphStyle('H1x',parent=styles['Heading1'],fontSize=14,leading=17,textColor=HexColor('#173a5e'),spaceBefore=12,spaceAfter=6)
h2=ParagraphStyle('H2x',parent=styles['Heading2'],fontSize=11.5,leading=14,textColor=HexColor('#244b70'),spaceBefore=8,spaceAfter=4)
body=ParagraphStyle('Bodyx',parent=styles['BodyText'],fontSize=9.5,leading=13,alignment=TA_JUSTIFY,spaceAfter=6)
bullet=ParagraphStyle('Bulletx',parent=body,leftIndent=14,firstLineIndent=-8,spaceAfter=4)
cell=ParagraphStyle('Cellx',parent=styles['BodyText'],fontSize=7.6,leading=9.5)
cellh=ParagraphStyle('CellHx',parent=cell,fontName='Helvetica-Bold',textColor=colors.white)
small=ParagraphStyle('Smallx',parent=body,fontSize=8.5,leading=11)

def P(txt,style=body): return Paragraph(txt,style)
def tbl(headers,rows,widths):
    data=[[P(x,cellh) for x in headers]]+[[P(str(x),cell) for x in r] for r in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
      ('BACKGROUND',(0,0),(-1,0),HexColor('#173a5e')),
      ('GRID',(0,0),(-1,-1),0.35,HexColor('#aab7c4')),
      ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f1f5f9')]),
      ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
      ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
    ]))
    return t

def hf(c,doc):
    c.saveState(); c.setFont('Helvetica',8); c.setFillColor(HexColor('#64748b'))
    c.drawString(20*mm,11*mm,'CampusIQ | Database Design Review and V2 Baseline')
    c.drawRightString(A4[0]-20*mm,11*mm,f'Page {doc.page}')
    c.restoreState()

story=[]
story += [Spacer(1,24*mm),P('CAMPUSIQ',title),P('Database Design Review and Proposal Stack',ParagraphStyle('s1',parent=title,fontSize=16,leading=20)),P('Comparison of the earlier design against the initial project proposal and supplied schema package',sub),Spacer(1,4*mm),HRFlowable(width='65%',thickness=1,color=HexColor('#173a5e')),Spacer(1,6*mm),P('Prepared for Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku',sub),P('Dedan Kimathi University of Technology | December 2026',sub),Spacer(1,16*mm),P('<b>Decision in brief.</b> Follow the initial proposal: React + TypeScript on Vercel; Node.js + tRPC on Render; Supabase PostgreSQL with pgvector, Auth and Storage; Drizzle ORM. The attached 31-table PERN schema is a useful logical reference, not the implementation stack or a production-ready migration. This review preserves supplied files, repairs the sample seed IDs separately, and identifies changes needed before Drizzle migrations.',body),PageBreak()]

story += [P('1. What changed',h1),P('The earlier DDD reflected the narrower first proposal: 15 tables, Supabase/PostgreSQL with Drizzle, a single query log and a simpler course model. Proposal V2 expands the product into five releases: identity and course hub, verified-source assistant, collaboration, coursework, then insight and polish. The attachment reflects much more of that scope with 31 tables, separate platform/course roles, terms and course weeks, resource tags, trust states, hybrid retrieval, conversation history, citations, collaboration and coursework.',body)]
story.append(tbl(['Area','Earlier DDD','Attached baseline / V2','Direction'],[
 ['Scope','15-table course hub + assistant','31 tables across hub, RAG, collaboration, coursework, evaluation','Use the wider model; phase implementation by release.'],
 ['Academic structure','semesters, topics','terms, course_weeks','Use V2 terms/week-topic vocabulary; avoid parallel models.'],
 ['Identity','app credential/profile table','Google OAuth subject, platform role, per-course enrolment role','Supabase Auth owns identity; profile UUID references auth.users; roles remain separate.'],
 ['Assistant','queries table with JSON retrieval data','conversations, messages, citations, feedback, rate limits','Prefer normalized message/citation model; define one source of truth.'],
 ['Search','vector plus proposed HNSW','vector + generated tsvector, IVFFlat + GIN, RRF','Keep hybrid retrieval; benchmark vector index on real data.'],
 ['Architecture','React/TS, Node/tRPC, Supabase, Drizzle, Vercel + Render','PERN / Express framing in explanation; PostgreSQL DDL still reusable','Follow proposal; use attached DDL as logical reference and convert to Drizzle.'], 
], [29*mm,42*mm,56*mm,45*mm]))
story += [Spacer(1,5),P('<b>Conclusion:</b> treat the old PDF as superseded for feature coverage, not as another schema to merge wholesale. Keep its sound principles (course scoping, normalized relationships, UUIDs, vector retrieval and evaluation), use the attached 31-table model as a logical feature reference, and implement the accepted relational design with the initial proposal stack: Drizzle and Supabase.',body)]

story += [P('2. Revised target model: 31 tables',h1),P('The attached schema has 31 tables in six groups. This provides a solid base for R1-R4 and the RAG evaluation harness. Proposal V2 also lists summaries, quizzes, recommendations and offline downloads in R5; their persistence is not yet represented and must be decided before R5 implementation.',body)]
story.append(tbl(['Group','Tables','Purpose / release'],[
 ['Identity and tenancy','institutions, platform_roles, users, enrolments','Institutional sign-in, platform roles and course membership (R1).'],
 ['Academic structure','programmes, terms, courses, course_weeks','Course units, term, programme and week/topic organization (R1).'],
 ['Library and retrieval','resource_tags, resources, resource_tag_map, chunks','File metadata, tags, verification, processing, passages and embeddings (R1-R2).'],
 ['Course communication','announcements, discussion_threads, thread_posts, study_groups, group_memberships, group_files, group_messages, meet_links','Announcements, peer discussion, groups and meeting links (R1/R3).'],
 ['Coursework and operations','assignments, submissions, resource_views, notifications','Assignments, submissions, view events and student notifications (R4).'],
 ['Assistant and evaluation','conversations, messages, message_citations, message_feedback, rate_limits, gold_questions, gold_passages','History, source citations, feedback, cost controls and locked gold set (R2).'],
], [35*mm,91*mm,46*mm]))
story += [P('Design interpretation',h2),P('Use `terms` and `course_weeks` instead of the earlier `semesters` and `topics`. Use `conversations` and `messages` as the interaction record, with `message_citations` for queryable source links and feedback for evaluation. Keep resource trust status distinct from pipeline processing status. Retrieval must always be filtered to the selected course and the requesting user\'s active enrolment; verified material should be preferred, rejected material excluded, and any unverified fallback governed by an explicit threshold and policy.',body)]

story += [P('3. Findings to close before implementation',h1),P('High-priority architecture and integrity items',h2)]
issues=[
 ('Stack alignment','The initial proposal explicitly selects React + TypeScript on Vercel, Node.js + tRPC on Render, Supabase PostgreSQL + pgvector, Supabase Auth/Storage, and Drizzle ORM. Keep the attachment’s PERN/Express wording as explanatory mismatch only; implement through Drizzle and Supabase.'),
 ('Tenant and course integrity','Current FKs do not guarantee that a course, programme, term, user, enrolment and week belong to the same institution/course. Add composite unique keys/FKs or equivalent validated constraints for cross-tenant consistency.'),
 ('Supabase Auth/RLS not implemented','The file only shows commented example RLS. Verify Supabase Auth JWTs in tRPC, enforce course membership in routers, and implement/test Supabase RLS policies wherever user-scoped direct access is allowed. Never expose the service-role key to browser code.'),
 ('R5 is incomplete','The proposal names summaries, quizzes, recommendations and offline downloads. The current schema has no persistence model for those. Decide which are real scope, then add only the required entities or obtain a scope change.'),
 ('Invalid sample identifiers','The original seed has 54 distinct malformed values in UUID fields. The reviewed copy replaces them deterministically, but its identity rows must be adapted to local Supabase Auth user UUIDs. Seed is development-only.'),
 ('Constraint gaps','Add CHECKs for role/status vocabularies, nonnegative file/count values, score bounds, and date ordering. The explanation claims stronger validation than the DDL currently enforces.'),
 ('Citation and thread integrity','A citation can pair a chunk with a different resource; a reply can point to a post in another thread. Add constraints or redesign the references to prevent these mismatches.'),
 ('Vector index and model','`vector(1536)` and IVFFlat `lists=100` assume a model and dataset size. Fix the embedding model/dimension first; benchmark exact search, HNSW and IVFFlat using the deployed pgvector version and representative corpus.'),
 ('Analytics and privacy','`resource_views` is event data. Set an access/retention policy and decide whether R5 analytics are derived from events or need aggregate tables. Minimize identifiable data and document deletion/retention behavior.'),
]
for i,(head,desc) in enumerate(issues,1): story.append(P(f'<b>{i}. {head}.</b> {desc}',bullet))

story += [PageBreak(),P('4. Seed and validation status',h1),P('A separate development fixture is available at `CampusIQ_Database_Design/seed_reviewed.sql`. It preserves sample relationships but repairs invalid UUID values using stable UUIDv5 replacements. Before using with Supabase, seed test identities through local Supabase Auth and use those actual auth user UUIDs in profile rows; do not include OAuth credentials or production identities.',body),P('A proposed integrity patch adds vocabulary/range checks and same-course constraints, but it is only a review aid against the supplied baseline. It does not adapt the profile table to Supabase Auth and is not the final migration; translate its approved constraints into Drizzle migrations.',body),P('Validation performed: PostgreSQL grammar parsing of the supplied DDL, reviewed seed and proposed patch with pglast. All parse successfully. This is <b>not</b> an integration test: no PostgreSQL instance was used, so extension availability, type resolution, foreign-key satisfaction, index construction, RLS, or complete seed execution have not been verified.',body),P('Specific query correction',h2),P('The sample retrieval SQL in the explanation joins enrolments but can search across every course a student belongs to. The assistant is course-scoped. Add a selected `course_id` predicate and verify active enrolment for that exact user/course in the same query. Filter out rejected resources and null embeddings. Prefer verified resources; use unverified content only under the approved fallback rule.',body),P('5. Proceeding plan',h1),tbl(['Step','Work','Acceptance check'],[
 ['1','Record the already-selected proposal stack in ADR-001: React/TypeScript, Node/tRPC, Supabase PostgreSQL/Auth/Storage, Drizzle, Vercel and Render.','The project docs and implementation plan no longer describe PERN/Express as the chosen stack.'],
 ['2','Convert the logical entity model to Drizzle; profile UUIDs reference Supabase auth.users; storage fields keep object keys.','Drizzle schema is typed and migration-generated; credentials are not stored in application tables.'],
 ['3','Revise constraints and Supabase access control for tenant/course integrity, statuses, citations, threads and scores.','Negative tests reject cross-course data; tRPC and RLS access tests pass.'],
 ['4','Decide R5 persistence scope and analytics retention.','Approved entity list matches the release scope.'],
 ['5','Apply ordered migrations on local/disposable Supabase with pgvector; seed Auth test users first.','Migrations and isolated test fixtures work; no demo identity reaches production.'],
 ['6','Deliver R1 schema first; layer R2 retrieval/evaluation then R3/R4.','Each release has tests and acceptance checks before next release.'],
], [15*mm,82*mm,75*mm]),Spacer(1,5),P('Source files remain separate: `schema_reference.sql` and `EXPLANATION_reference.md` are copies of the supplied references. `seed_reviewed.sql` is the repaired development fixture. The earlier proposal, UML and database-design PDFs have not been overwritten.',small),P('Reviewed deliverable: CampusIQ Database Design Review and Proposal Stack | December 2026',small)]

doc=SimpleDocTemplate(OUT,pagesize=A4,leftMargin=19*mm,rightMargin=19*mm,topMargin=18*mm,bottomMargin=18*mm,title='CampusIQ Database Design Review and V2 Baseline',author='Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku')
doc.build(story,onFirstPage=hf,onLaterPages=hf)
print(OUT)
