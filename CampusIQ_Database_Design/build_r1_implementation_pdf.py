#!/usr/bin/env python3
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from pathlib import Path

OUT='CampusIQ_Database_Design/CampusIQ_R1_Drizzle_Schema_Baseline.pdf'
S=getSampleStyleSheet()
title=ParagraphStyle('t',parent=S['Title'],fontSize=20,leading=24,alignment=TA_CENTER,textColor=HexColor('#173a5e'),spaceAfter=6)
sub=ParagraphStyle('st',parent=S['Normal'],fontSize=10,leading=14,alignment=TA_CENTER,textColor=HexColor('#475569'),spaceAfter=4)
h1=ParagraphStyle('h1x',parent=S['Heading1'],fontSize=14,leading=17,textColor=HexColor('#173a5e'),spaceBefore=11,spaceAfter=5)
h2=ParagraphStyle('h2x',parent=S['Heading2'],fontSize=11,leading=14,textColor=HexColor('#244b70'),spaceBefore=8,spaceAfter=4)
body=ParagraphStyle('b',parent=S['BodyText'],fontSize=9.2,leading=13,alignment=TA_JUSTIFY,spaceAfter=6)
small=ParagraphStyle('sm',parent=body,fontSize=8.2,leading=11)
bullet=ParagraphStyle('bl',parent=body,leftIndent=14,firstLineIndent=-8,spaceAfter=4)
cell=ParagraphStyle('c',parent=S['BodyText'],fontSize=7.5,leading=9.5)
cellh=ParagraphStyle('ch',parent=cell,fontName='Helvetica-Bold',textColor=colors.white)
def p(t,sty=body): return Paragraph(t,sty)
def table(heads,rows,widths):
 d=[[p(x,cellh) for x in heads]]+[[p(str(x),cell) for x in row] for row in rows]
 t=Table(d,colWidths=widths,repeatRows=1)
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#173a5e')),('GRID',(0,0),(-1,-1),0.4,HexColor('#aab7c4')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f1f5f9')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
 return t
def hf(c,d):
 c.saveState();c.setFont('Helvetica',8);c.setFillColor(HexColor('#64748b'));c.drawString(19*mm,10*mm,'CampusIQ | R1 Database Implementation');c.drawRightString(A4[0]-19*mm,10*mm,f'Page {d.page}');c.restoreState()

story=[Spacer(1,22*mm),p('CAMPUSIQ',title),p('R1 Drizzle Schema Baseline',ParagraphStyle('t2',parent=title,fontSize=16,leading=20)),p('Proposal-aligned implementation slice | December 2026',sub),p('Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku',sub),p('Dedan Kimathi University of Technology | Supervisor: Dr. George Musumba',sub),Spacer(1,5*mm),HRFlowable(width='60%',thickness=1,color=HexColor('#173a5e')),Spacer(1,7*mm),p('This deliverable moves the database design from comparison into implementation. It creates a typed Drizzle schema for the first course-hub release and generated PostgreSQL migrations. It follows the initial project proposal; it does not deploy or modify a database.',body),Spacer(1,3*mm),p('<b>Chosen stack:</b> React + TypeScript on Vercel; Node.js + tRPC on Render; Supabase PostgreSQL with pgvector, Supabase Auth and Supabase Storage; Drizzle ORM and migrations.',body),p('The attached PERN SQL remains a useful logical reference only. Its Express framing and independent Google OAuth identity table are not the selected implementation.',body),PageBreak(),p('1. R1 scope',h1),p('The first schema slice supports identity profiles, semesters, course offerings, enrolment, topics, uploaded resource metadata, resource tags and course announcements. It intentionally defers vector chunks, assistant conversations, quizzes, analytics, collaboration and coursework to later migrations rather than creating unused tables before those releases.',body),table(['Table','Purpose'],[
 ['users','Application profile row keyed to Supabase Auth user UUID; no passwords or provider secrets.'],
 ['semesters','Academic period, date range and current-term flag.'],
 ['courses','A unit offering within a semester; unique unit code per semester.'],
 ['enrolments','User-to-course membership with course role and active/withdrawn status.'],
 ['topics','Course-local topics, ordered for display.'],
 ['resources','File metadata, storage bucket/object key, trust status and processing status.'],
 ['resource_tags','Reusable tag labels.'],
 ['resource_tag_map','Many-to-many resource/tag link.'],
 ['announcements','Course announcements with author, pin and timestamps.'],
], [36*mm,134*mm]),p('2. Decisions made',h1)]
for text in [
 '<b>Authentication:</b> Supabase Auth is authoritative. `public.users.id` references `auth.users.id`; profile data is separate from credentials.',
 '<b>Single-institution pilot:</b> no `institutions`/`programmes` tables in R1 because the initial proposal scopes the prototype to DeKUT. Multi-tenant columns are not added speculatively.',
 '<b>Academic model:</b> a course is a semester-scoped offering, unique on `(semester_id, unit_code)`. Topics belong to courses; the resource/topic composite foreign key prevents assigning a topic from another course.',
 '<b>Storage:</b> rows keep a Supabase Storage bucket and object key. The API creates signed URLs only after authorization; no local paths or permanent public URLs are persisted.',
 '<b>Trust vs. processing:</b> lecturer review (`unverified/verified/rejected`) is independent from indexing (`uploaded/processing/indexed/failed`). Verified rows require reviewer and timestamp.',
 '<b>Role scopes:</b> global profile role (`student/lecturer/administrator`) differs from course enrolment role (`student/lecturer`). Enrolment is unique per user/course.',
 '<b>Search dimension:</b> R1 has no vector column. The proposal specifies pgvector but not the embedding model/dimension; R2 will choose and document one before generating vector DDL.',
 '<b>RLS:</b> enabled for R1 reads. Authenticated users can read their own profile/enrolments; course content is limited to active course members. Client write policies are deliberately withheld until tRPC role checks and write use-cases are designed.',
 '<b>Current semester:</b> a partial unique index allows at most one current semester for the single-institution pilot. Revisit if concurrent calendars are required.',
]: story.append(p('• '+text,bullet))
story += [PageBreak(),p('3. Generated implementation artifacts',h1),table(['Path','Use'],[
 ['implementation/src/schema.ts','Typed Drizzle table definitions, constraints, indexes and RLS policies.'],
 ['implementation/drizzle/0000_0001_r1_foundation.sql','Generated PostgreSQL types, nine tables, foreign keys, checks and indexes.'],
 ['implementation/drizzle/0001_r1_rls_and_constraints.sql','Generated row-level security enablement and select policies.'],
 ['implementation/drizzle/meta/','Drizzle snapshots and migration journal.'],
 ['implementation/drizzle.config.ts','Drizzle config restricted to public schema; auth.users is referenced as an external Supabase object.'],
 ['implementation/README.md','Decision log, commands, limitations and deployment prerequisites.'],
 ['ADR-001-Technology-Stack.md','Accepted stack decision.'],
 ['Drizzle_Supabase_Implementation_Plan.md','R1–R5 database implementation sequence.'],
], [76*mm,94*mm]),p('4. Authorization boundary',h1),p('The scaffold validates Supabase tokens with `auth.getUser`, provides protected tRPC procedures, checks active course membership inside a transaction-scoped `authenticated` RLS context, and requests a 60-second signed URL using the user JWT. R1 database policies are select-only; the metadata list and signed-URL route are the only example procedures. Writes remain blocked until explicit role-aware procedures/policies exist. If a server-side service-role key is used, it bypasses RLS; privileged procedures must enforce authorization and keep that key server-only.',body),p('Storage is separate from table RLS. The download helper is not ready to expose until Supabase Storage bucket policies are configured and tested against the user JWT. Storage policy definitions and real Supabase integration are still pending.',body),p('5. Privacy and professional practice',h1),p('The project-wide control register is `PRIVACY_AND_PROFESSIONAL_PRACTICE.md`. It applies from requirements gathering through deployment and evaluation: ethics clearance before participant contact; voluntary consent; separation of research files from platform data; minimum collection; synthetic-only development fixtures; source permission before indexing; clear AI/provider disclosure; privacy-safe logs; accountable human review; accessible low-bandwidth testing; and defined account/data deletion.',body),p('Retention periods, controller/processor roles, cross-border model processing and incident duties remain subject to supervisor and university ethics/data-protection review. This implementation is not authorization to collect real student data or launch a pilot.',body),p('6. Verification status',h1),p('<b>Passed:</b> strict TypeScript check (`npm run db:check`); Drizzle schema generation found nine tables and produced two migrations; both SQL files parsed with pglast; `npm run test:rls` passed using PGlite against the generated migrations. Synthetic checks cover membership isolation, profile self-read, lecturer visibility of rejected resources, and denied direct writes.',body),p('<b>Not verified:</b> PGlite uses a minimal stand-in for Supabase Auth; it is not a Supabase integration. The migrations have not been applied to Supabase. FK resolution against managed `auth.users`, real JWT claims, Supabase grants, Storage policies and deployed-version behavior remain pending.',body),p('7. Next database step',h1),p('Apply the migrations to a disposable local/test Supabase project, create local Supabase Auth users and insert profiles with their Auth UUIDs. Verify the Render-style database role can `SET ROLE authenticated`; rerun the access tests with real JWTs; complete admin/lecturer role guards; and add/test bucket policies before enabling signed downloads. R2 should add chunks, vectors, assistant conversation/message/citation records and the gold evaluation set only after selecting an embedding model and dimension.',body),p('No production database was touched; no secrets or `.env` files are included.',small)]

doc=SimpleDocTemplate(OUT,pagesize=A4,leftMargin=19*mm,rightMargin=19*mm,topMargin=18*mm,bottomMargin=17*mm,title='CampusIQ R1 Drizzle Schema Baseline',author='Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku')
doc.build(story,onFirstPage=hf,onLaterPages=hf)
print(OUT)
