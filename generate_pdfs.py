#!/usr/bin/env python3
"""Generate CampusIQ PDFs: Status report + Rewritten proposal + UML refined."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable, KeepTogether
from reportlab.lib import colors
import os

OUT_DIR = "CampusIQ_PDFs"
os.makedirs(OUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()

sTitle = ParagraphStyle('Title2', parent=styles['Title'], fontSize=20, leading=24, alignment=TA_CENTER, spaceAfter=6)
sSubtitle = ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=4)
sH1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=14, leading=17, spaceBefore=14, spaceAfter=6, textColor=HexColor('#1a3a5c'))
sH2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12, leading=15, spaceBefore=10, spaceAfter=4, textColor=HexColor('#1a3a5c'))
sH3 = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=11, leading=14, spaceBefore=8, spaceAfter=3)
sBody = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10.5, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
sBullet = ParagraphStyle('Bullet', parent=sBody, leftIndent=14, bulletIndent=6, spaceAfter=3)
sCell = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=9, leading=12)
sCellH = ParagraphStyle('CellH', parent=sCell, fontName='Helvetica-Bold', textColor=colors.white)
sCaption = ParagraphStyle('Caption', parent=styles['Normal'], fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8, textColor=HexColor('#444444'))

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HexColor('#666666'))
    canvas.drawString(20*mm, 12*mm, "CampusIQ — Dedan Kimathi University of Technology")
    canvas.drawRightString(A4[0]-20*mm, 12*mm, f"Page {doc.page}")
    canvas.restoreState()

def title_page(doc_title, subtitle, authors, date_str):
    story = []
    story.append(Spacer(1, 30*mm))
    story.append(Paragraph("CAMPUSIQ", sTitle))
    story.append(Paragraph(doc_title, sSubtitle))
    story.append(Paragraph(subtitle, sSubtitle))
    story.append(Spacer(1, 8*mm))
    story.append(Paragraph(authors, sSubtitle))
    story.append(Paragraph("Dedan Kimathi University of Technology — BSc. Computer Science", sSubtitle))
    story.append(Paragraph(date_str, sSubtitle))
    story.append(Spacer(1, 12*mm))
    story.append(HRFlowable(width="60%", thickness=1, color=HexColor('#1a3a5c')))
    story.append(Spacer(1, 6*mm))
    return story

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
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    return t

# ============================================================
# PDF 1: Project Status and Deliverables
# ============================================================
def build_status_pdf():
    path = os.path.join(OUT_DIR, "01_Project_Status_and_Deliverables.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Project Status and Deliverables", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = title_page("Project Status and Deliverables", "Where we stand in the project life cycle and what is due now",
                       "Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku", "December 2026")
    story.append(PageBreak())

    story.append(Paragraph("1. Where we stand", sH1))
    story.append(Paragraph("CampusIQ is a final-year BSc Computer Science project at Dedan Kimathi University of Technology. The team is two people — Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku — supervised by Dr. George Musumba. The system is a course-scoped resource repository with a retrieval-augmented study assistant: students upload and search course materials by course, topic and semester, and ask questions that are answered only from their own indexed course material, with source passages shown alongside every answer.", sBody))
    story.append(Paragraph("We are at the end of the <b>design phase</b> and about to start <b>implementation</b>. The proposal was submitted in July 2026. The UML design package followed in August 2026. Both have now been refined and aligned so the design matches the proposal word for word — same actors, same use cases, same data model, same hosting. Nothing has been built yet. The next step is the database design document, then the six Agile sprints in the Gantt chart.", sBody))
    story.append(Paragraph("In plain terms: the thinking and the blueprints are done. The building has not started. That is the normal order for this project, and it is where the proposal said we would be.", sBody))

    story.append(Paragraph("2. What we have now", sH1))
    story.append(Paragraph("The table below lists every project document that exists today, with its status. Originals are untouched. Refined and rewritten copies are saved separately so the supervisor can compare versions.", sBody))
    story.append(styled_table(
        ["Document", "Date", "Status", "Location"],
        [
            ["Project Proposal (original)", "July 2026", "Submitted. Unchanged in Drive.", "Drive: CampusIQ_Project_Proposal"],
            ["Project Proposal (refined, 6 corrections)", "Dec 2026", "Ready for supervisor review. Saved separately.", "Drive: CampusIQ_Project_Proposal_REFINED + PDF in this pack"],
            ["Project Proposal (rewritten, buildable)", "Dec 2026", "Tightened rewrite. Same structure, same features. Saved separately.", "PDF in this pack: 02_Project_Proposal_REWRITTEN.pdf"],
            ["UML Design Package (original x2)", "Aug / Nov 2026", "Two versions in Drive. Unchanged.", "Drive: CampusIQ_UML_Design_Package (x2)"],
            ["UML Design Package (refined, 19 fixes)", "Dec 2026", "Proposal-aligned. Saved separately.", "Drive: CampusIQ_UML_Design_Package_REFINED + PDF in this pack"],
            ["This status note", "Dec 2026", "Lifecycle position + due deliverables.", "PDF in this pack: 01_Project_Status_and_Deliverables.pdf"],
        ],
        col_widths=[52*mm, 24*mm, 52*mm, 42*mm]
    ))
    story.append(Paragraph("Table 1. Documents that exist today.", sCaption))

    story.append(Paragraph("3. What we are supposed to have now", sH1))
    story.append(Paragraph("The proposal (Chapter Three, Sections 3.3–3.10 and Appendix B) lays out a six-month implementation period. The table below maps each phase to its deliverable and marks where we are.", sBody))
    story.append(styled_table(
        ["Phase (per proposal)", "Deliverable", "Status"],
        [
            ["Literature review & proposal finalisation (M1)", "Approved proposal (Ch.1–3, refs, appendices)", "DONE — July 2026"],
            ["Requirements gathering: survey & interviews (M1–M2)", "Survey data + interview themes; final FR/NFR list", "PARTLY DONE — requirements written; fieldwork still to run"],
            ["System design & architecture planning (M2–M3)", "UML package (10 diagrams) + DDD schema", "UML DONE (refined). DDD NOT YET DONE — due next"],
            ["Sprint 1: Core repository (M3)", "Upload, tagging, search (FR2, FR3)", "NOT STARTED"],
            ["Sprint 2: RAG pipeline & retrieval (M3–M4)", "Chunking, embeddings, pgvector search (FR4, FR11)", "NOT STARTED"],
            ["Sprint 3: AI assistant & grounding (M4–M5)", "Grounded answers + source display (FR5, FR6)", "NOT STARTED"],
            ["Sprint 4: Collaborative features (M5)", "Discussions, Q&A, annotations, verification (FR12–FR15)", "NOT STARTED"],
            ["Sprint 5: Intelligent features (M5)", "Recommendations, quizzes, summaries (FR8–FR10)", "NOT STARTED"],
            ["Sprint 6: Learning analytics (M6)", "Student + lecturer dashboards (FR16, FR17)", "NOT STARTED"],
            ["Integration & system testing (M6)", "Test report TC01–TC12", "NOT STARTED"],
            ["Pilot evaluation & data collection (M6)", "Faithfulness / usability results (Table 8)", "NOT STARTED"],
            ["Report writing & finalisation (M6)", "Final project report + demo", "NOT STARTED"],
        ],
        col_widths=[62*mm, 68*mm, 40*mm]
    ))
    story.append(Paragraph("Table 2. Life-cycle phases and deliverables. We are at the boundary between design and Sprint 1.", sCaption))
    story.append(Paragraph("So the deliverables due <b>now</b> are: (1) the approved proposal, (2) the UML design package, and (3) the Database Design Document. We have the first two. The third — the full PostgreSQL schema normalised to 3NF with constraints, indexes and the pgvector strategy — is the immediate next task. It is built directly from Section 8 of the refined UML package, so it should be quick.", sBody))

    story.append(Paragraph("4. What the refined design changed (and why)", sH1))
    story.append(Paragraph("A short note, because the supervisor will ask. The original UML drafts and the proposal disagreed on a few things. The refined package follows the proposal wherever they differed. The main fixes were:", sBody))
    story.append(Paragraph("Hosting: UML said Railway; the proposal says Render. Now both say Render.", sBullet))
    story.append(Paragraph("Names: UML said CourseMember / Embedding / Reply / ai_conversations; the proposal says Enrolment / Chunk / DiscussionPost / Query. Now both use the proposal names, so the Drizzle schema will match the proposal.", sBullet))
    story.append(Paragraph("Coverage: UML described only 3 use cases; the proposal requires 17 functional requirements. The refined package adds UC-04 to UC-12 and a traceability matrix so every FR has a use case.", sBullet))
    story.append(Paragraph("Course-scoping: the old ERD allowed general AI chats with no course. That breaks FR5 and NFR3. Queries are now always tied to a course.", sBullet))
    story.append(Paragraph("Proposal fixes (6): two-person team wording, Postman/Jest alignment, scope clarification (two core components + supporting features), Administrator restored in §3.3.1, Semester + LearningAnalytics restored in the ERD list, and FR7/FR15 clarified.", sBullet))
    story.append(Paragraph("Full logs are in Section 13 of the refined UML package and Appendix D of the refined proposal. Nothing was invented — every fix is a correctness or alignment fix.", sBody))

    story.append(Paragraph("5. What happens next", sH1))
    story.append(Paragraph("The next two weeks should produce the Database Design Document, then Sprint 1 can start. Sprint 1 is deliberately boring — upload, tagging and search — because it does not depend on any AI service and can be tested on its own. The RAG pipeline (Sprint 2) comes only after the repository is solid. That order matters: the CyberBOT case study in the proposal showed that grounding failures usually come from gaps in the source material, not from the generation step. We build the foundation first.", sBody))
    story.append(Paragraph("Two things still need the supervisor's eye before Sprint 1: (a) confirm the pilot course units (the proposal says they will be chosen with the supervisor), and (b) confirm the survey sample size for the requirements fieldwork in M1–M2. Both are small decisions, but they affect the evaluation later.", sBody))
    story.append(Paragraph("This note and the rewritten proposal that follows are saved as PDFs for easy printing and submission. The rewritten proposal keeps the original structure, use cases and features — it is the same project, just tightened so it reads as one buildable plan.", sBody))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

# ============================================================
# PDF 2: Rewritten Proposal (humanized, buildable)
# ============================================================
def build_proposal_pdf():
    path = os.path.join(OUT_DIR, "02_Project_Proposal_REWRITTEN.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Project Proposal (Rewritten)", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = []
    story.append(Spacer(1, 25*mm))
    story.append(Paragraph("CAMPUSIQ", sTitle))
    story.append(Paragraph("Design and Development of a Course-Based Collaboration Platform<br/>with a Retrieval-Augmented Study Assistant", sSubtitle))
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("ODHIAMBO JERRY ROWLINS<br/>ALVIN NDIRITU WANJIKU", sSubtitle))
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("A proposal submitted to the Department of Computer Science,<br/>School of Computer Science and Information Technology,<br/>in partial fulfilment of the requirements for the award of the degree of<br/>Bachelor of Science in Computer Science of Dedan Kimathi University of Technology.", sSubtitle))
    story.append(Spacer(1, 8*mm))
    story.append(Paragraph("DECEMBER 2026 (REWRITTEN)", sSubtitle))
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width="60%", thickness=1, color=HexColor('#1a3a5c')))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("Note: This is a rewritten copy saved separately. The original proposal in Drive was not modified. Structure, use cases and features are kept. Wording has been tightened so the plan reads as one buildable whole.", sCaption))
    story.append(PageBreak())

    story.append(Paragraph("Declaration", sH1))
    story.append(Paragraph("<b>Candidate's Declaration.</b> This proposal is our original work and has not been presented for a degree at any other university.", sBody))
    story.append(Paragraph("Name: Odhiambo Jerry Rowlins &nbsp;&nbsp; Signature: _________________ &nbsp;&nbsp; Date: _________________", sBody))
    story.append(Paragraph("Name: Alvin Ndiritu Wanjiku &nbsp;&nbsp; Signature: _________________ &nbsp;&nbsp; Date: _________________", sBody))
    story.append(Paragraph("<b>Supervisor's Declaration.</b> This proposal has been submitted for examination with my approval as a university supervisor.", sBody))
    story.append(Paragraph("Name: Dr. George Musumba &nbsp;&nbsp; Signature: _________________ &nbsp;&nbsp; Date: _________________", sBody))

    story.append(Paragraph("Table of Contents", sH1))
    toc = [
        "Chapter One: Introduction — 1.1 Background, 1.2 Statement of the Problem, 1.3 Objectives, 1.4 Research Questions, 1.5 Justification, 1.6 Scope, 1.7 Limitations, 1.8 Assumptions and Implementation Constraints",
        "Chapter Two: Literature Review — 2.1 Introduction, 2.2 Case Studies (1–4), 2.3 Summary, 2.4 Research Gap, 2.5 Proposed Methodology",
        "Chapter Three: Methodology — 3.1 Introduction, 3.2 Fact Finding Techniques, 3.3 Software Design, 3.3.1 Preliminary System Design Diagrams, 3.4 Preliminary Data Processing and Analysis, 3.5 System Requirements, 3.6 Proposed System Architecture, 3.6.1 RAG Workflow, 3.7 Database Design Considerations, 3.8 Development Tools and Technologies, 3.9 Testing Strategy, 3.10 Evaluation Plan",
        "References",
        "Appendices — A: Resources, B: Gantt Chart, C: Budget",
    ]
    for t in toc:
        story.append(Paragraph(t, sBullet))
    story.append(Paragraph("List of Tables: Table 1 Functional Requirements; Table 2 Non-Functional Requirements; Table 3 Intelligent Features; Table 4 Collaborative Learning Features; Table 5 Learning Analytics Capabilities; Table 6 Development Tools and Technologies; Table 7 Test Cases; Table 8 Evaluation Metrics; Table 9 Resources; Table 10 Gantt Chart; Table 11 Budget. &nbsp; List of Figures: Figure 1 Proposed System Architecture; Figure 2 RAG Workflow.", sBody))
    story.append(Paragraph("Glossary of Terms", sH1))
    story.append(Paragraph("<b>Retrieval-Augmented Generation (RAG):</b> an approach where the model's answer is generated from passages retrieved from a curated body of text, not from general training knowledge alone. <b>Large Language Model (LLM):</b> an AI system trained on large volumes of text that generates responses by predicting likely word sequences. <b>Hallucination:</b> fluent, confident output that is factually wrong or unsupported. <b>Vector Embedding:</b> a numerical representation of text that captures meaning, so similar texts can be matched mathematically. <b>Semantic Search:</b> matching by meaning rather than exact keywords, usually via embeddings. <b>Metadata:</b> structured descriptive information (course, topic, semester, uploader) that supports search. <b>API:</b> defined rules letting one system request services or data from another. <b>LMS:</b> institutional software such as Moodle or Canvas for official content and grades. <b>ORM:</b> querying a relational database with code rather than raw SQL; here Drizzle ORM. <b>MVP:</b> the smallest usable, testable version of the system. <b>Agile:</b> iterative delivery in short cycles (Beck et al., 2001).", sBody))

    # ---- Chapter One ----
    story.append(Paragraph("Chapter One: Introduction", sH1))
    story.append(Paragraph("1.1 Background", sH2))
    story.append(Paragraph("A typical university course today is not supported by one system. It is supported by four or five. The learning management system holds the official notes and grades. WhatsApp or Telegram holds the day-to-day discussion. Google Drive holds the shared slides and past papers. A general AI chatbot holds the revision questions. Each tool was built for a broad audience, not for a student trying to revise one course. So the student has to assemble the picture themselves, moving between interfaces that each search differently and remember things differently.", sBody))
    story.append(Paragraph("The cost is not just inconvenience. Chat apps order things by time, not by topic. A good explanation posted three weeks ago is effectively gone once the conversation moves on. The same happens with files: a past-paper solution shared in a group is lost to anyone who was not there at the time. Over a full degree, each cohort rebuilds work that earlier cohorts already did and lost. That is the pattern this project starts from.", sBody))
    story.append(Paragraph("The second shift is the rise of general AI chatbots as informal tutors. Most students already use them for part of their work, because they are available at any hour and they always sound confident. The problem is that these models generate text by predicting likely words. They do not retrieve verified facts. So they can produce answers that read as authoritative and are partly or entirely wrong. Shoufan and Esmaeil (2026), studying senior computer engineering students, found that fabricated citations and confidently wrong explanations were the most common complaints, and that most students caught errors by gut feeling rather than by checking. In a subject like computer security, where a subtly wrong explanation of a cryptographic concept can mislead for weeks, that is a real risk. A chatbot's confident tone is not evidence that the answer matches what was actually taught in the student's own lectures.", sBody))
    story.append(Paragraph("Retrieval-augmented generation (RAG) is the standard response to that problem. Instead of answering from training knowledge alone, the system retrieves passages from a curated source and conditions the answer on those passages (Lewis et al., 2020). In education, the effect is consistent: when retrieval is limited to course material rather than the open web, answers are measurably better grounded. Li et al. (2025) surveyed the field and found applications ranging from short-answer tutoring to full-course management.", sBody))
    story.append(Paragraph("Two deployments show what this looks like in practice. KITE, built for an introductory AI course, retrieves over lecture slides and textbook content and was judged highly faithful against instructor reference answers (Jain et al., 2026). CyberBOT, deployed in a graduate cloud computing course at Arizona State, checks each answer against a cybersecurity ontology before the student sees it, because wrong advice there can have security consequences (Zhao et al., 2025). Both point the same way: grounding answers in a defined, course-specific body of material narrows the gap between what a chatbot can plausibly say and what a course actually teaches. CampusIQ applies that principle inside a broader repository, not a single course.", sBody))
    story.append(Paragraph("The Kenyan context makes the problem sharper. Kibuku, Ochieng and Wausi (2020) reviewed e-learning across Kenyan public universities and found internet access at roughly 69 percent and broadband coverage at only about 17 percent of landmass. Where learning management systems exist, use tends to be one-way: lecturers upload notes and tests, students download them alone. The systems were not built for structured group work, and students in the review cited lack of feedback and collaboration as a recurring barrier. So Kenyan students fill the gap informally — WhatsApp groups, shared Drive folders, Telegram channels — while also being less able to assume a fast connection will always be there to reach whichever platform holds the material.", sBody))
    story.append(Paragraph("At Dedan Kimathi University of Technology, in the School of Computer Science and Information Technology, this is ordinary student life. BSc Computer Science students carry several course units at once — theory-heavy subjects like computer security, maths-heavy subjects like machine learning, design subjects like human-computer interaction. Each generates slides, past papers, tutorial sheets and long discussion threads. The material ends up scattered. This project proposes one place to put it, organised by course, topic and semester, with an assistant that answers only from that material and shows its sources.", sBody))

    story.append(Paragraph("1.2 Statement of the Problem", sH2))
    story.append(Paragraph("Students coordinating coursework rely on general-purpose tools that were not designed for academic collaboration. Material is scattered by convention rather than by structure. Discussions are buried in chronological chat history. Good explanations are lost to anyone who missed the conversation. In the Kenyan setting, e-learning systems have been found to work largely as one-way repositories rather than spaces for structured collaboration (Kibuku, Ochieng, & Wausi, 2020).", sBody))
    story.append(Paragraph("At the same time, students turn to general AI chatbots for revision help. Those tools answer from broad training knowledge, not from the student's own lecture notes. They can hallucinate — produce fluent, confident answers that are fabricated. Shoufan and Esmaeil (2026) found fabricated citations and confidently wrong explanations were the most reported issues, and that students mostly detected errors by intuition, which fails exactly on the unfamiliar topics where help is most needed. For a student revising computer security, a plausible but wrong explanation of a crypto concept is not a minor error. It teaches the wrong thing.", sBody))
    story.append(Paragraph("No available tool fixes both halves together. Messaging and storage tools organise by time, not by course, topic or semester, so finding a resource means remembering where and when it was shared. General chatbots answer from unverifiable knowledge, so confidence is not accuracy. The problem, then, is the absence of a course-scoped system that both organises resources by the categories students actually use to find them and grounds AI revision help in the student's own indexed course material.", sBody))

    story.append(Paragraph("1.3 Objectives", sH2))
    story.append(Paragraph("<b>General objective.</b> To design, develop and evaluate a course-based collaboration platform that organises university course materials in a structured repository and provides a retrieval-augmented study assistant that answers questions from the student's own indexed course materials.", sBody))
    story.append(Paragraph("<b>Specific objectives.</b> (i) Investigate what goes wrong for undergraduates using general-purpose tools to organise, share and discuss course materials, through a structured survey and follow-up interviews. (ii) Build a repository that organises materials by course, topic and semester with searchable metadata. (iii) Build a RAG study assistant that retrieves relevant passages from the student's own indexed materials and grounds its answers in them. (iv) Add collaborative features — topic discussions, peer Q&A, shared annotations and lecturer verification — to distinguish the platform from conventional LMSs. (v) Add intelligent features — personalised recommendations, AI quizzes, summaries and semantic search. (vi) Add learning analytics for students and lecturers.", sBody))

    story.append(Paragraph("1.4 Research Questions", sH2))
    story.append(Paragraph("(i) What shortcomings do undergraduates experience with existing general-purpose tools? (ii) How can materials be organised by course, topic and semester with metadata that makes them findable? (iii) How can a RAG assistant be designed so answers are grounded in the student's own indexed materials? (iv) To what extent are answers grounded, and how do pilot users rate usability? (v) How can discussions, peer Q&A and annotations be integrated to improve engagement? (vi) How can analytics provide actionable insight into progress and resource use?", sBody))

    story.append(Paragraph("1.5 Justification", sH2))
    story.append(Paragraph("The study is justified on three grounds. First, it addresses a documented gap: Kenyan e-learning research describes the collaboration problem without proposing a grounded AI response, while RAG research in education is dominated by single-course, well-resourced deployments. No reviewed study combines cohort-scale organisation, RAG grounding and transparent answers in one evaluated prototype in a resource-constrained setting. Second, it is practical: the platform reuses free-tier infrastructure and a standard retrieve-then-generate architecture, so it can be built by a two-person team in one academic year. Third, it is verifiable: every answer shows its sources, and every Query is logged, so faithfulness and usability can be measured rather than asserted.", sBody))

    story.append(Paragraph("1.6 Scope", sH2))
    story.append(Paragraph("The prototype has two core components — the course-scoped repository and the RAG study assistant — plus the supporting collaborative, intelligent and analytics features in objectives (iv)–(vi), delivered incrementally across six sprints. It will be built and piloted within a defined subset of undergraduate course units in the School of Computer Science and Information Technology at DeKUT, chosen with the supervisor to give a manageable but representative mix of material types: lecture slides, past papers and tutorial notes. The target users for the survey, interviews and pilot evaluation are undergraduates in those units. Lecturer views will be sought informally during requirements gathering to check that uploaded material is accurate.", sBody))
    story.append(Paragraph("The repository covers organising and searching materials uploaded by students or authorised course representatives, tagged by course, topic and semester. It does not cover automated content generation, plagiarism detection or full version control. The assistant answers only from materials indexed for courses the student is enrolled in. It does not do open-ended general-knowledge answering, voice interaction, or integration with the official LMS. Those are future work. The architecture is modular — repository, assistant, collaboration, intelligence, analytics — so it can expand to other departments or institutions later without a redesign. Features considered and set aside for now include peer study-group matching, gamified reputation and automated quiz generation from indexed material as a standalone product; quiz generation inside the platform (FR9) remains in scope.", sBody))

    story.append(Paragraph("1.7 Limitations", sH2))
    story.append(Paragraph("Four limitations are noted upfront. Survey and interview data are self-reported, so they carry recall bias and may over- or under-state habits. The pilot is a subset of courses at one institution, so usability and accuracy findings should be read as bounded pilot evidence, not universal claims. Assistant performance depends on the quality and completeness of uploaded material during the pilot; gaps in the source material will limit answers regardless of how good the RAG design is. Finally, generation depends on a third-party LLM API, so availability, cost and quality are partly outside the project's control.", sBody))

    story.append(Paragraph("1.8 Assumptions and Implementation Constraints", sH2))
    story.append(Paragraph("<b>Assumptions.</b> Students and lecturers will contribute accurate materials (slides, notes, past papers, tutorial guides). Pilot participants will have sufficient internet access. The chosen LLM API (Gemini free tier, Groq, or local Ollama) will remain available with consistent performance. Pilot participants will engage meaningfully and give honest feedback.", sBody))
    story.append(Paragraph("<b>Constraints.</b> One academic year; two-person team with limited budget; DeKUT policies on privacy, authentication and information systems; connectivity and infrastructure limits documented in the Kenyan literature (so the design must be lightweight); Kenyan data protection law and institutional rules on student data, intellectual property and academic integrity.", sBody))

    # ---- Chapter Two ----
    story.append(Paragraph("Chapter Two: Literature Review", sH1))
    story.append(Paragraph("2.1 Introduction", sH2))
    story.append(Paragraph("This chapter reviews work relevant to the two core components: course-scoped organisation of resources and retrieval-augmented AI assistance. Four case studies structure the review. The first two examine deployed RAG tutoring systems. The third covers e-learning implementation in Kenyan universities. The fourth examines how students actually experience AI hallucination in a technical programme.", sBody))
    story.append(Paragraph("2.2 Case Studies", sH2))
    story.append(Paragraph("<b>Case Study 1: Retrieval-augmented tutoring for course-grounded instruction.</b> KITE (Jain et al., 2026) combines multi-stage retrieval over slides and textbook content with an intent-aware response strategy for an introductory AI course. Evaluated against instructor reference answers, it scored highly on faithfulness and context relevance. The lesson for CampusIQ is direct: section-aware chunking and retrieval quality matter more than generation cleverness.", sBody))
    story.append(Paragraph("<b>Case Study 2: Ontology-grounded RAG for a safety-critical domain.</b> CyberBOT (Zhao et al., 2025) validates each generated answer against a cybersecurity ontology before delivery in a graduate cloud computing course. It shows that grounding plus validation is workable where wrong advice has real consequences — the same reason CampusIQ surfaces sources and logs every Query.", sBody))
    story.append(Paragraph("<b>Case Study 3: e-Learning implementation challenges in Kenyan universities.</b> Kibuku, Ochieng and Wausi (2020) found a substantial digital divide (about 69 percent internet access, 17 percent broadband coverage), asynchronous content-centred LMS use, and lack of collaboration and lecturer feedback as recurring barriers. CampusIQ is designed around those findings: lightweight pages, course-scoped access, and collaboration built in rather than bolted on.", sBody))
    story.append(Paragraph("<b>Case Study 4: Student experiences of AI hallucination in a technical programme.</b> Shoufan and Esmaeil (2026) found fabricated citations and confidently wrong explanations were most common, students held an inaccurate mental model of how LLMs work, and verification relied on intuition. That last finding is the design brief for CampusIQ: show the passages, log the retrieval, and let the student check rather than trust tone.", sBody))
    story.append(Paragraph("2.3 Summary", sH2))
    story.append(Paragraph("The literature agrees on three points. Grounding answers in course material improves factual accuracy. Kenyan e-learning systems under-support collaboration. Students cannot reliably detect hallucinations by intuition. CampusIQ is built to satisfy all three at once.", sBody))
    story.append(Paragraph("2.4 Research Gap", sH2))
    story.append(Paragraph("No reviewed study combines a structured, metadata-searchable repository at cohort scale, a RAG assistant grounded in that same material, and transparent, verifiable answers, evaluated together in a resource-constrained Kenyan university. KITE and CyberBOT assume organisation is already solved. Kenyan e-learning research documents the organisation problem without a grounded AI response. Hallucination research explains why grounding matters without building the system. That combined gap is what this project fills.", sBody))
    story.append(Paragraph("2.5 Proposed Methodology", sH2))
    story.append(Paragraph("The proposed system pairs a repository (materials tagged by course, topic and semester, indexed with searchable metadata) with a retrieve-then-generate assistant: questions are embedded, matched against vector representations of the student's own indexed material, the most relevant passages are retrieved, and the LLM is prompted to answer using only those passages. Retrieved passages are shown alongside the answer. The prototype uses React and TypeScript, Node.js with tRPC, and PostgreSQL via Supabase with pgvector — a modest footprint that fits the connectivity constraints. Intelligent features (recommendations, quizzes, summaries, semantic search), collaborative features (discussions, peer Q&A, annotations, lecturer verification) and analytics are built on the same data model.", sBody))

    # ---- Chapter Three ----
    story.append(Paragraph("Chapter Three: Methodology", sH1))
    story.append(Paragraph("3.1 Introduction", sH2))
    story.append(Paragraph("This chapter describes how the research questions will be investigated and how the prototype will be designed, built and evaluated. It covers fact-finding, the Agile approach, requirements, architecture, database design, tools, testing and evaluation.", sBody))
    story.append(Paragraph("3.2 Fact Finding Techniques", sH2))
    story.append(Paragraph("Requirements will be gathered through a structured electronic survey of undergraduates in the pilot course units, plus follow-up interviews. The survey collects quantitative data (frequency of tool use, reported frustrations) and qualitative data (open-ended accounts of what goes wrong). Interviews probe the most common frustrations in depth. Results will be summarised with descriptive statistics and thematic analysis, following the coding-then-theme approach used in the hallucination case study (Shoufan & Esmaeil, 2026).", sBody))
    story.append(Paragraph("3.3 Software Design", sH2))
    story.append(Paragraph("Development follows Agile: short, time-boxed sprints (Beck et al., 2001). Each sprint plans a small set of features, implements and informally tests them, then reviews against its goals before the next sprint. The sequence is MVP-first: repository upload, tagging and search first (no AI dependency, testable on its own), then the retrieval and embedding pipeline, then the conversational interface once retrieval quality is checked against a small curated set of test questions. That order follows the CyberBOT lesson — grounding failures cluster around gaps in the source material, so the repository and retrieval must be solid before generation is layered on top. Git and GitHub track progress so the supervisor can review between milestones. Each sprint's output will be shown informally to a few pilot students where feasible, so usability problems surface early rather than only at formal evaluation.", sBody))
    story.append(Paragraph("3.3.1 Preliminary System Design Diagrams", sH2))
    story.append(Paragraph("<b>Context.</b> Four entities touch CampusIQ: Students (upload, search, ask, discuss, view analytics), Lecturers (verify resources, discuss, view aggregated analytics), Administrators (review/approve/remove materials, manage accounts, courses and permissions — FR7), and the External LLM API (receives grounded prompts, returns answers). Students and lecturers use the web interface; the LLM API receives retrieved passages plus the question and returns a grounded answer.", sBody))
    story.append(Paragraph("<b>Use cases.</b> Student: register and authenticate, upload materials, search and filter, ask the assistant, view grounded answers with sources, participate in discussions, create and view annotations, access recommendations, take AI quizzes, view progress analytics, request verification. Lecturer: verify resources, participate in discussions, view aggregated analytics, identify commonly accessed resources and difficult topics. System: generate recommendations, quizzes and summaries, perform semantic search. The full UML package (refined, December 2026) expands these into UC-01 to UC-12 with a traceability matrix covering FR1–FR17.", sBody))
    story.append(Paragraph("<b>ERD (core entities).</b> Student/User (id, name, email, role), Course (id, code, name, department, semester_offered), Enrolment (id, user_id, course_id, role_in_course, enrollment_date, status), Topic (id, course_id, name, description, display_order), Semester (id, name, year), Resource (id, course_id, topic_id, semester_id, uploader_id, file_type, title, description, upload_date, status, verification_status), Chunk (id, resource_id, content, vector_embedding, chunk_order), Query (id, student_id, course_id, question_text, timestamp, retrieved_passages, generated_answer, grounding_verified), Discussion (id, course_id, topic_id, title, created_by, created_date), DiscussionPost (id, discussion_id, author_id, content, timestamp, parent_post_id), Annotation (id, resource_id, student_id, content, location_reference, timestamp), Quiz (id, course_id, topic_id, title, created_by, created_date), QuizQuestion (id, quiz_id, question_text, correct_answer, options), QuizAttempt (id, student_id, quiz_id, score, attempt_date), LearningAnalytics (id, student_id, course_id, metric_type, metric_value, recorded_at). Additional sequence and activity diagrams for upload/indexing, question answering and discussion are in the UML package.", sBody))
    story.append(Paragraph("3.4 Preliminary Data Processing and Analysis", sH2))
    story.append(Paragraph("Survey data will be summarised with frequency counts and cross-tabulations by year of study. Interview and open-ended data will be thematically coded. Once the assistant is functional, answers will be assessed for grounding with a faithfulness-style check: test questions from the indexed pilot material will be answered, and each answer's claims will be compared against the passages retrieved to support them (fully supported, partially supported, unsupported). Pilot usability feedback will be summarised descriptively and thematically coded the same way.", sBody))

    story.append(Paragraph("3.5 System Requirements", sH2))
    story.append(Paragraph("3.5.1 Functional Requirements", sH3))
    story.append(styled_table(
        ["ID", "Requirement", "Obj."],
        [
            ["FR1", "Students can register and authenticate using university credentials.", "(i)"],
            ["FR2", "Authorised users can upload materials tagged with course, topic and semester metadata.", "(ii)"],
            ["FR3", "Students can search and filter by course, topic, semester and keyword.", "(ii)"],
            ["FR4", "The system indexes uploaded materials into vector representations for semantic retrieval.", "(iii)"],
            ["FR5", "Students can submit a natural-language question and receive an answer grounded in retrieved passages from their own indexed materials.", "(iii)"],
            ["FR6", "The system displays source passages alongside the generated answer.", "(iii)(iv)"],
            ["FR7", "Administrators can review, approve or remove uploaded materials.", "(ii)"],
            ["FR8", "The system provides personalised learning recommendations.", "(v)"],
            ["FR9", "The system generates AI quizzes from indexed materials.", "(v)"],
            ["FR10", "The system generates automated summaries of uploaded materials.", "(v)"],
            ["FR11", "The system performs semantic search by meaning, not keyword overlap.", "(v)"],
            ["FR12", "Students can participate in topic-based discussion forums by course and topic.", "(iv)"],
            ["FR13", "Students can ask and answer in peer Q&A spaces.", "(iv)"],
            ["FR14", "Students can create and share annotations on materials.", "(iv)"],
            ["FR15", "Lecturers can verify accuracy and appropriateness of uploaded resources.", "(iv)"],
            ["FR16", "Students can view personalised progress dashboards.", "(vi)"],
            ["FR17", "Lecturers can view aggregated analytics (commonly accessed resources, difficult topics).", "(vi)"],
        ],
        col_widths=[14*mm, 132*mm, 24*mm]
    ))
    story.append(Paragraph("Table 1. Functional Requirements.", sCaption))
    story.append(Paragraph("Note on FR7/FR15: lecturers are the primary verifiers of course resources (course-scoped); administrators act platform-wide for policy, accounts and courses. Both write to Resource.verification_status.", sBody))
    story.append(Paragraph("3.5.2 Non-Functional Requirements", sH3))
    story.append(styled_table(
        ["ID", "Requirement", "Category"],
        [
            ["NFR1", "Search results within 2 seconds under normal load.", "Performance"],
            ["NFR2", "Accessible via standard browsers on desktop and mobile.", "Usability"],
            ["NFR3", "Course-scoped access control — students see only enrolled courses.", "Security"],
            ["NFR4", "Data privacy per Kenyan data protection regulations.", "Security"],
            ["NFR5", "Operable on low-bandwidth connections (page loads under 3 seconds).", "Performance"],
            ["NFR6", "Uptime at least 99% during pilot evaluation.", "Reliability"],
            ["NFR7", "English UI with clear, accessible language.", "Usability"],
            ["NFR8", "All user interactions logged for audit and analytics.", "Maintainability"],
        ],
        col_widths=[14*mm, 116*mm, 40*mm]
    ))
    story.append(Paragraph("Table 2. Non-Functional Requirements.", sCaption))
    story.append(Paragraph("3.5.3 Intelligent Features", sH3))
    story.append(styled_table(
        ["Feature", "Description", "Approach"],
        [
            ["Personalised recommendations", "Suggest resources based on enrolment, past queries and progress.", "Collaborative filtering over behaviour and access history."],
            ["AI-generated quizzes", "Practice quizzes from indexed materials.", "RAG extracts key concepts; LLM builds Q&A pairs."],
            ["Automated summaries", "Concise summaries of uploaded materials.", "LLM summarisation prompts with material as context."],
            ["Semantic search", "Find resources by meaning.", "Vector similarity search via pgvector."],
        ],
        col_widths=[42*mm, 64*mm, 64*mm]
    ))
    story.append(Paragraph("Table 3. Intelligent Features.", sCaption))
    story.append(Paragraph("3.5.4 Collaborative Learning Features", sH3))
    story.append(styled_table(
        ["Feature", "Description", "Approach"],
        [
            ["Topic discussions", "Structured spaces by course and topic.", "Threaded model with moderation."],
            ["Peer Q&A", "Ask and answer with upvoting and best-answer selection.", "Stack Overflow-style model with validation."],
            ["Shared annotations", "Highlight and annotate materials for peers.", "Annotations linked to resource locations."],
            ["Lecturer verification", "Review, verify and endorse resources.", "Approval workflow with status indicators."],
        ],
        col_widths=[42*mm, 64*mm, 64*mm]
    ))
    story.append(Paragraph("Table 4. Collaborative Learning Features.", sCaption))
    story.append(Paragraph("3.5.5 Learning Analytics Capabilities", sH3))
    story.append(styled_table(
        ["Capability", "Student benefit", "Lecturer benefit"],
        [
            ["Personal progress", "Dashboard of engagement, quiz performance, topic mastery.", "—"],
            ["Resource access", "—", "Identify high-value resources and gaps."],
            ["Topic difficulty", "—", "Target support where students struggle."],
            ["Question frequency", "—", "Address common misunderstandings."],
        ],
        col_widths=[42*mm, 64*mm, 64*mm]
    ))
    story.append(Paragraph("Table 5. Learning Analytics Capabilities.", sCaption))

    story.append(Paragraph("3.6 Proposed System Architecture", sH2))
    story.append(Paragraph("Students use a React and TypeScript frontend. It talks to a Node.js application layer using tRPC, chosen because type definitions are shared between frontend and backend, which removes a common class of integration errors. The application layer exposes two primary services — the repository service (uploads, metadata, search) and the study assistant service (embedding, retrieval, LLM calls) — plus supporting services for collaboration, intelligence and analytics. Both primary services share one PostgreSQL database (Supabase) with pgvector, so embeddings sit alongside the relational tables for courses, topics, semesters and resource metadata. No separate vector database is needed at this scale.", sBody))
    story.append(Paragraph("When a student asks a question, the assistant embeds it, retrieves the most similar passages from that student's enrolled courses, and sends those passages plus the question to the LLM API with an instruction to answer only from the supplied passages. The passages are returned with the answer so the student can verify them. Intelligent features reuse the same RAG infrastructure. Collaboration builds on the core data model. Analytics combine database queries, event logging and visualisation.", sBody))
    story.append(Paragraph("Figure 1. Proposed System Architecture (see UML package for the rendered diagram).", sCaption))
    story.append(Paragraph("3.6.1 Retrieval-Augmented Generation Workflow", sH2))
    story.append(Paragraph("Step 1 — Upload and tagging: materials (PDFs, documents, presentations) are tagged with course, topic, semester and uploader; lecturer verification may be requested. Step 2 — Extraction: text is parsed, cleaned and segmented into overlapping semantic chunks (section-aware, per KITE). Step 3 — Embedding: each chunk is embedded and stored in pgvector with links to its resource, course, topic and semester. Step 4 — Question: the student submits a question; the system verifies enrolled courses to scope retrieval. Step 5 — Retrieval: the question is embedded and the top-k most relevant passages are retrieved, filtered by enrolment. Step 6 — Prompt: passages are assembled into grounding context with an explicit instruction to answer only from that context. Step 7 — Generation: the prompt goes to the LLM API (Gemini, Groq or local Ollama). Step 8 — Presentation: answer plus source passages are returned and the interaction is logged for analytics and evaluation.", sBody))
    story.append(Paragraph("Figure 2. RAG Workflow (see UML package for the rendered diagram).", sCaption))

    story.append(Paragraph("3.7 Database Design Considerations", sH2))
    story.append(Paragraph("The core entities are User (with Student/Lecturer/Administrator roles), Course, Enrolment, Topic, Semester, Resource and Chunk. Resource carries the search metadata (course, topic, semester, uploader, file type). Each Resource has one or more Chunks — the segmented, embedded portions the assistant retrieves against. Chunking keeps document headers and preserves modest overlap between adjacent chunks so a single idea is not split across a retrieval boundary.", sBody))
    story.append(Paragraph("Supporting entities cover collaboration and intelligence: Discussion and DiscussionPost for forums, Annotation for shared notes, Quiz, QuizQuestion and QuizAttempt for AI quizzes, and LearningAnalytics for progress tracking. A Query entity logs each question with the identifiers of the passages retrieved, which supports both faithfulness evaluation and aggregate insight into recurring questions. Access control is enforced at the database query level — retrieval and queries are always scoped to enrolled courses — implementing NFR3 directly rather than relying on frontend restrictions. The full schema (3NF, constraints, indexes, pgvector strategy) is the next deliverable after this proposal.", sBody))

    story.append(Paragraph("3.8 Development Tools and Technologies", sH2))
    story.append(styled_table(
        ["Layer", "Technology"],
        [
            ["Frontend hosting", "Vercel (free tier)"],
            ["Backend hosting", "Render (free tier)"],
            ["Database, Auth, Storage", "Supabase (free tier — PostgreSQL with pgvector)"],
            ["Frontend", "React, TypeScript"],
            ["Application / API", "Node.js, tRPC"],
            ["AI / Language Model", "Gemini free tier, Groq free tier, or local Ollama"],
            ["Version Control", "Git and GitHub"],
            ["Design", "Figma (mockups)"],
            ["Testing / API tooling", "Automated unit/integration tests (Jest/Vitest); manual API testing (Postman)"],
        ],
        col_widths=[55*mm, 115*mm]
    ))
    story.append(Paragraph("Table 6. Development Tools and Technologies. Free tiers remove paid LLM and hosting costs; remaining expenses are internet, printing and contingency.", sCaption))

    story.append(Paragraph("3.9 Testing Strategy", sH2))
    story.append(Paragraph("Testing runs at four levels. Unit tests cover individual functions — metadata tagging, chunking — in isolation. Integration tests cover end-to-end workflows: upload and retrieve, question and grounded answer, and course-scoped access control, since cross-component interactions are where most defects surface. System testing validates the full system against FR1–FR17 and NFR1–NFR8, including intelligent, collaborative and analytics features. Acceptance testing uses pilot users in structured usability sessions with observation and feedback.", sBody))
    story.append(styled_table(
        ["ID", "Test case", "Type", "Expected outcome"],
        [
            ["TC01", "Registration with valid credentials", "Functional", "Account created"],
            ["TC02", "Upload with complete metadata", "Functional", "Stored and indexed"],
            ["TC03", "Search by course/topic/semester", "Functional", "Relevant resources returned"],
            ["TC04", "Question to study assistant", "Functional", "Grounded answer with sources"],
            ["TC05", "Access control by enrolment", "Security", "No access to unenrolled courses"],
            ["TC06", "Semantic search", "Functional", "Meaning-matched resources returned"],
            ["TC07", "Discussion post and reply", "Functional", "Threaded display"],
            ["TC08", "Annotation create/view", "Functional", "Visible to authorised peers"],
            ["TC09", "Recommendation generation", "Functional", "Relevant suggestions"],
            ["TC10", "AI quiz generation", "Functional", "Relevant quiz generated"],
            ["TC11", "Analytics dashboard", "Functional", "Metrics displayed correctly"],
            ["TC12", "Performance under normal load", "Performance", "Search within 2 seconds"],
        ],
        col_widths=[14*mm, 58*mm, 28*mm, 70*mm]
    ))
    story.append(Paragraph("Table 7. Test Cases.", sCaption))

    story.append(Paragraph("3.10 Evaluation Plan", sH2))
    story.append(Paragraph("Evaluation runs in two strands, operationalising objective (iv) and its research question. Strand 1 assesses retrieval and answer accuracy: test questions from the indexed pilot material are submitted, and each answer is checked against its retrieved passages (fully, partially or unsupported), with causes recorded — retrieval failure, source gap, or generation error. Strand 2 assesses usability and trust via a structured questionnaire after supervised use: perceived usefulness, ease of locating resources, and confidence in answers given visible sources. Where time permits, trust in grounded answers will be compared with previously reported trust in general chatbots, testing whether visible grounding changes how students judge AI answers.", sBody))
    story.append(styled_table(
        ["Metric", "Target", "Method"],
        [
            ["Faithfulness Score", "≥ 0.85", "Manual check against passages"],
            ["Context Relevance Score", "≥ 0.90", "Manual assessment of passages"],
            ["Answer Completeness", "≥ 0.80", "Manual check vs test set"],
            ["Retrieval Precision", "≥ 0.85", "Manual relevance assessment"],
            ["Usability Score (1–5)", "≥ 4.0", "Questionnaire"],
            ["Trust Score (1–5)", "≥ 4.0", "Questionnaire"],
            ["Time to Locate Resource", "≤ 30 seconds", "Timed task completion"],
        ],
        col_widths=[55*mm, 30*mm, 85*mm]
    ))
    story.append(Paragraph("Table 8. Evaluation Metrics. Evaluation runs in three phases: technical verification, supervised pilot use, and questionnaire analysis.", sCaption))

    story.append(Paragraph("References", sH1))
    refs = [
        "Beck, K., Beedle, M., van Bennekum, A., Cockburn, A., Cunningham, W., Fowler, M., Grenning, J., Highsmith, J., Hunt, A., Jeffries, R., Kern, J., Marick, B., Martin, R. C., Mellor, S., Schwaber, K., Sutherland, J., & Thomas, D. (2001). Manifesto for agile software development. https://agilemanifesto.org/",
        "Jain, M., Bhatt, T., Pitts, G., Pandya, A., Brusilovsky, P., Norouzi, N., Hellas, A., Leinonen, J., & Akram, B. (2026). Retrieval-augmented tutoring for algorithm tracing and problem-solving in AI education. arXiv. https://arxiv.org/abs/2605.12988",
        "Kibuku, R. N., Ochieng, D. O., & Wausi, A. N. (2020). e-Learning challenges faced by universities in Kenya: A literature review. The Electronic Journal of e-Learning, 18(2), 150–161. https://doi.org/10.34190/EJEL.20.18.2.004",
        "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Kuttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474.",
        "Li, Z., Wang, Z., Wang, W., Hung, K., Xie, H., & Wang, F. L. (2025). Retrieval-augmented generation for educational application: A systematic survey. Computers and Education: Artificial Intelligence, 8, Article 100417.",
        "Shoufan, A., & Esmaeil, A.-A.-A. (2026). AI hallucination from students' perspective: A thematic analysis. arXiv. https://arxiv.org/abs/2602.17671",
        "Zhao, C., De Maria, R., Kumarage, T., Chaudhary, K. S., Agrawal, G., Li, Y., Park, J., Deng, Y., Chen, Y.-C., & Liu, H. (2025). CyberBOT: Towards reliable cybersecurity education via ontology-grounded retrieval augmented generation. arXiv. https://arxiv.org/abs/2504.00389",
    ]
    for r in refs:
        story.append(Paragraph(r, sBody))

    story.append(Paragraph("Appendices", sH1))
    story.append(Paragraph("Appendix A: Resources (Hardware and Software)", sH2))
    story.append(styled_table(
        ["Category", "Item", "Purpose"],
        [
            ["Hardware", "Personal laptop", "Development and testing"],
            ["Hardware", "Smartphone (Android)", "Mobile responsiveness testing"],
            ["Hardware", "Reliable internet connection", "Cloud access, API calls, version control"],
            ["Software", "Visual Studio Code", "Code editor"],
            ["Software", "Node.js runtime", "Application server"],
            ["Software", "Supabase (PostgreSQL + pgvector)", "Database, auth, storage"],
            ["Software", "Git and GitHub", "Version control"],
            ["Software", "Figma", "Interface design"],
            ["Software", "Postman", "API testing"],
            ["Software", "Gemini/Groq API or local Ollama", "RAG answer generation"],
            ["Software", "Vercel & Render", "Frontend and backend hosting"],
        ],
        col_widths=[30*mm, 60*mm, 80*mm]
    ))
    story.append(Paragraph("Table 9. Resources.", sCaption))
    story.append(Paragraph("Appendix B: Project Gantt Chart", sH2))
    story.append(Paragraph("Six-month implementation period. Each marked cell is the primary focus; minor overlap between adjacent phases (e.g. ongoing testing during a later sprint) is expected.", sBody))
    story.append(styled_table(
        ["Activity", "M1", "M2", "M3", "M4", "M5", "M6"],
        [
            ["Literature review & proposal", "X", "", "", "", "", ""],
            ["Requirements gathering", "X", "X", "", "", "", ""],
            ["System design & architecture", "", "X", "X", "", "", ""],
            ["Sprint 1: Repository", "", "", "X", "", "", ""],
            ["Sprint 2: RAG pipeline", "", "", "X", "X", "", ""],
            ["Sprint 3: AI assistant", "", "", "", "X", "X", ""],
            ["Sprint 4: Collaboration", "", "", "", "", "X", ""],
            ["Sprint 5: Intelligent features", "", "", "", "", "X", ""],
            ["Sprint 6: Analytics", "", "", "", "", "", "X"],
            ["Integration & testing", "", "", "", "", "", "X"],
            ["Pilot evaluation", "", "", "", "", "", "X"],
            ["Report writing", "", "", "", "", "", "X"],
        ],
        col_widths=[70*mm, 16*mm, 16*mm, 16*mm, 16*mm, 16*mm, 16*mm]
    ))
    story.append(Paragraph("Table 10. Project Gantt Chart.", sCaption))
    story.append(Paragraph("Appendix C: Budget", sH2))
    story.append(styled_table(
        ["Item", "Estimated Cost (KES)"],
        [
            ["Internet connectivity / data bundles", "2,000"],
            ["Printing and binding of proposal and final report", "2,500"],
            ["Miscellaneous / contingency", "1,000"],
            ["Total", "5,500"],
        ],
        col_widths=[110*mm, 60*mm]
    ))
    story.append(Paragraph("Table 11. Estimated Project Budget. Free-tier services keep costs to essentials.", sCaption))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

# ============================================================
# PDF 3: UML Refined (convert txt to PDF, humanized header)
# ============================================================
def build_uml_pdf():
    path = os.path.join(OUT_DIR, "03_UML_Design_Package_REFINED.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ UML Design Package (Refined)", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = title_page("UML Design Package — Refined", "Course-Scoped Resource Repository with a RAG-Based AI Study Assistant",
                       "Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku", "December 2026 (Refined)")
    story.append(PageBreak())
    with open("CampusIQ_UML_Design_Package_REFINED.txt", "r", encoding="utf-8") as f:
        text = f.read()
    # Split into paragraphs on blank lines, render as body
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    for p in paras:
        # Escape for reportlab
        esc = p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        # Headings: lines starting with number. or ALL CAPS short
        if len(p) < 80 and (p[0].isdigit() or p.isupper()):
            story.append(Paragraph(esc.replace("\n", "<br/>"), sH2))
        else:
            story.append(Paragraph(esc.replace("\n", "<br/>"), sBody))
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

if __name__ == "__main__":
    build_status_pdf()
    build_proposal_pdf()
    build_uml_pdf()
    print("All PDFs built.")
