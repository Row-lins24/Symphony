#!/usr/bin/env python3
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from pathlib import Path

OUT = Path(__file__).parent / "CampusIQ_Platform_Starter_Guide.pdf"
S = getSampleStyleSheet()
TITLE = ParagraphStyle('GuideTitle', parent=S['Title'], fontSize=22, leading=26, alignment=TA_CENTER, textColor=HexColor('#243458'), spaceAfter=7)
SUB = ParagraphStyle('GuideSub', parent=S['Normal'], fontSize=10, leading=14, alignment=TA_CENTER, textColor=HexColor('#68748a'), spaceAfter=4)
H1 = ParagraphStyle('GuideH1', parent=S['Heading1'], fontSize=14, leading=17, textColor=HexColor('#243458'), spaceBefore=10, spaceAfter=5)
H2 = ParagraphStyle('GuideH2', parent=S['Heading2'], fontSize=10.5, leading=13, textColor=HexColor('#3e5381'), spaceBefore=7, spaceAfter=4)
BODY = ParagraphStyle('GuideBody', parent=S['BodyText'], fontSize=9, leading=13, spaceAfter=5)
CELL = ParagraphStyle('GuideCell', parent=S['BodyText'], fontSize=8, leading=10.5)
CELLH = ParagraphStyle('GuideCellH', parent=CELL, fontName='Helvetica-Bold', textColor=colors.white)
SMALL = ParagraphStyle('GuideSmall', parent=BODY, fontSize=8, leading=11)

def p(text, style=BODY): return Paragraph(text, style)
def table(headers, rows, widths):
    data = [[p(value, CELLH) for value in headers]] + [[p(str(value), CELL) for value in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),HexColor('#243458')), ('GRID',(0,0),(-1,-1),0.35,HexColor('#cad1dd')),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f4f6fa')]), ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
        ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),
    ]))
    return t
def footer(canvas, doc):
    canvas.saveState(); canvas.setFont('Helvetica',8); canvas.setFillColor(HexColor('#788397'))
    canvas.drawString(19*mm,10*mm,'CampusIQ | Platform Scaffold')
    canvas.drawRightString(A4[0]-19*mm,10*mm,f'Page {doc.page}')
    canvas.restoreState()

story = [Spacer(1,24*mm), p('CAMPUSIQ',TITLE), p('Platform Scaffold & Team Setup Guide',ParagraphStyle('GuideTitle2',parent=TITLE,fontSize=16,leading=20)), p('Proposal-aligned starting point for the working platform | 21 December 2026',SUB), Spacer(1,5*mm), HRFlowable(width='60%',thickness=1,color=HexColor('#243458')), Spacer(1,8*mm), p('<b>Project authors:</b> Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku',SUB), p('<b>Institution:</b> Dedan Kimathi University of Technology | <b>Supervisor:</b> Dr. George Musumba',SUB), Spacer(1,11*mm), p('This repository now contains a working local scaffold: a React/TypeScript workspace, Node/tRPC API, typed demo data, a course library, an assistant demo state, optional institutional sign-in scaffolding, and a server-side Ollama adapter. It is designed to grow into the full proposal scope; it is not yet the student-facing production platform.',BODY), p('<b>Stack selected from the initial project proposal:</b> React + TypeScript (Vercel), Node.js + tRPC (Render), Supabase PostgreSQL + pgvector, Supabase Auth/Storage, Drizzle ORM.',BODY), p('<b>Important:</b> no real service accounts, course catalogue, student records, database or AI model are connected. Demo course rows are synthetic and all user-facing screens clearly indicate demo mode.',BODY), PageBreak(), p('1. What works in the scaffold',H1), table(['Area','Current behavior'],[
 ['Web app','Responsive dashboard, course selector, resource library/search, assistant workflow preview, and roadmap placeholders for discussions/assignments.'],
 ['API','Typed tRPC routes. Demo mode uses synthetic fixtures; explicit production mode connects the R1 Drizzle schema and exposes authenticated, enrolment-scoped reads for courses/resources/announcements. Writes and RAG remain disabled.'], 
 ['Authentication','Optional Supabase Google sign-in scaffold. Server validates a bearer token through Supabase Auth, checks verified email and exact configured domain. Protected API test route returns the signed-in user ID only.'],
 ['AI','Ollama adapter accepts retrieved evidence, abstains when evidence is empty, treats passages as untrusted text, and does not store prompts. It is not connected to retrieval.'],
 ['Data','Current demo uses synthetic sample content only. The production-mode database path is scaffolded but no Supabase project or real course material is connected.'], 
], [34*mm,136*mm]), p('Run from `CampusIQ_Platform/` with `npm ci` then `npm run dev`. The Vite app proxies `/trpc` to the Node API; browser requests use relative URLs. `npm test` (including PGlite RLS checks against the app migration copies), `npm run typecheck` and `npm run build` pass. This does not replace a real Supabase integration test.',BODY), p('2. Decisions from the team',H1), p('Authentication: use Supabase Auth with institutional Google sign-in to avoid a separate CampusIQ password store and align with DeKUT account lifecycle. The team says it is authorized to register an OAuth client. The project user supplied `dkut.ac.ke` and `students.dkut.ac.ke` as candidate email domains; DeKUT IT should confirm exact eligibility before production. API enforcement uses a server-side exact-domain allowlist; a Google `hd` parameter is not authorization.',BODY), p('AI: prefer local Ollama to limit recurring model charges and avoid sending prompts to a hosted model provider. A team laptop is only a development candidate; its compute and uptime are not yet known. Do not plan production around a personal laptop or expose Ollama to the public internet.',BODY), p('Courses: the team has not yet supplied the official pilot course list. Keep all sample records clearly synthetic until course code/title/semester are provided and lecturers authorize material upload.',BODY), p('3. Service setup that the team must do',H1), table(['Service / decision','Team action'],[
 ['Supabase','Create a team-owned project, configure Auth and a private Storage bucket, then apply Drizzle migrations to a disposable project (`npm run db:migrate -w @campusiq/api`). Verify RLS and the managed Auth FK before production.'],
 ['Google OAuth','Create/register the client under an approved account, enable Google in Supabase Auth, and configure the project callback/redirect URLs. Keep client secrets in the provider dashboard or server secret store, never in chat/Git.'],
 ['Local environment','Copy `.env.example` to ignored `.env`; enter service values locally. Never commit `.env`, service-role keys or database URLs. Browser uses only the Supabase public anon key plus RLS.'],
 ['Ollama','Check laptop OS/RAM/CPU/GPU/VRAM and availability; then select chat and embedding models. The adapter stays unused until retrieval, model and host are ready.'],
 ['Courses / content','Send official course codes, titles and semester only. Get lecturer permission/rights before uploading or indexing real files.'],
 ['Hosting','Create team-controlled Vercel/Render projects and server-side secrets only after cost, uptime, data location and institutional approval are reviewed.'],
], [33*mm,137*mm]), p('4. Professional and privacy gates',H1), p('Do not collect survey, interview or pilot data until ethics clearance and supervisor approval. Keep research files separate from platform data. Publish a privacy notice and AI/provider notice before any student pilot. Decide data retention, deletion and incident handling with the university ethics/data-protection contact. Do not treat this guide as legal compliance certification.',BODY), p('Use least privilege, synthetic fixtures, verified course membership, private Storage, short-lived signed URLs, safe logs, course-scoped retrieval, human review and an abstention path. Never include student identifiers, credentials, private prompts or signed URLs in source control or reports.',BODY), p('Full setup list: `CampusIQ_Platform/SETUP_CHECKLIST.md`. Full project-wide privacy register and decision log are in `CampusIQ_Database_Design/`.',SMALL)]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=19*mm, rightMargin=19*mm, topMargin=18*mm, bottomMargin=17*mm, title='CampusIQ Platform Scaffold and Team Setup Guide', author='Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
