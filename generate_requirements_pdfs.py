#!/usr/bin/env python3
"""Generate Requirements Gathering PDFs for CampusIQ."""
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
sCell = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=9, leading=12)
sCellH = ParagraphStyle('CellH', parent=sCell, fontName='Helvetica-Bold', textColor=colors.white)
sCaption = ParagraphStyle('Caption', parent=styles['Normal'], fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8, textColor=HexColor('#444444'))

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HexColor('#666666'))
    canvas.drawString(20*mm, 12*mm, "CampusIQ — Requirements Gathering")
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
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    return t

def title_block(title, subtitle, date_str):
    story = []
    story.append(Spacer(1, 30*mm))
    story.append(Paragraph("CAMPUSIQ", sTitle))
    story.append(Paragraph(title, sSubtitle))
    story.append(Paragraph(subtitle, sSubtitle))
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku", sSubtitle))
    story.append(Paragraph("Dedan Kimathi University of Technology — BSc. Computer Science", sSubtitle))
    story.append(Paragraph(date_str, sSubtitle))
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width="60%", thickness=1, color=HexColor('#1a3a5c')))
    story.append(Spacer(1, 4*mm))
    return story

# ============ PDF 1: Plan ============
def build_plan():
    path = os.path.join(OUT_DIR, "04_Requirements_Gathering_Plan.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Requirements Gathering Plan", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = title_block("Requirements Gathering Plan", "How the phase will be conducted for CampusIQ", "December 2026")
    story.append(PageBreak())

    story.append(Paragraph("1. What this phase is for", sH1))
    story.append(Paragraph("Requirements gathering is the work that turns the proposal's draft requirements (FR1–FR17, NFR1–NFR8) into a confirmed list you can actually build against. The proposal already wrote the requirements from literature and from your own experience as DeKUT students. This phase checks them against real student experience: what tools students use now, where it breaks down, how they use AI chatbots, and which CampusIQ features would actually get used.", sBody))
    story.append(Paragraph("The output is not a new proposal. It is a short findings note — survey results, interview themes, and a revised FR/NFR list with priorities — that the supervisor signs off before Sprint 1 starts. If the survey says a feature nobody wants, you cut it or push it to future work. That is the point of doing this before building.", sBody))

    story.append(Paragraph("2. How it will be conducted", sH1))
    story.append(Paragraph("Two methods, in sequence. First a structured electronic survey to a representative sample of undergraduates in the pilot course units. Then follow-up interviews with a smaller group to dig into the most common frustrations. The survey gives you numbers (how many students hit each problem). The interviews explain why (what the workaround is, what a good fix would look like).", sBody))
    story.append(styled_table(
        ["Step", "What happens", "When"],
        [
            ["1. Confirm pilot units with supervisor", "Pick 3–5 BSc CS course units with mixed material types (slides, past papers, tutorial notes).", "Week 1"],
            ["2. Finalise instruments", "Supervisor reviews the questionnaire and interview guide in this pack.", "Week 1"],
            ["3. Pilot the questionnaire", "Run it with 5–8 students. Check wording, timing (should take 8–10 minutes), and mobile display.", "Week 1"],
            ["4. Launch survey", "Google Forms link via class reps / course WhatsApp groups. One reminder after 3 days.", "Weeks 2–3"],
            ["5. Interviews", "6–10 interviews, 20–30 minutes each, with consent. Record only with permission; otherwise take notes.", "Weeks 3–4"],
            ["6. Analysis", "Descriptive stats for survey; thematic coding for interviews and open-ended answers.", "Week 4"],
            ["7. Findings note + revised FR/NFR", "One short document: what students said, what changes to the requirements, what is cut or deferred.", "Week 4"],
            ["8. Supervisor sign-off", "Supervisor approves the revised list. Sprint 1 starts.", "Week 4"],
        ],
        col_widths=[48*mm, 82*mm, 40*mm]
    ))
    story.append(Paragraph("Table 1. Requirements gathering steps (fits M1–M2 in the Gantt chart).", sCaption))

    story.append(Paragraph("3. Who to ask (sampling)", sH1))
    story.append(Paragraph("The proposal scopes this to undergraduates in the selected pilot course units in the School of Computer Science and Information Technology — not the whole university, not postgraduates. That is deliberate. A small, well-chosen sample from the actual pilot courses is more useful than a large, vague sample from everywhere.", sBody))
    story.append(Paragraph("Aim for <b>80–120 survey responses</b>. That is enough to see which frustrations are widespread rather than one-off, and to break results down by year of study. For interviews, <b>6–10 participants</b> is enough — you will start hearing the same themes by interview six or seven. Pick interviewees from survey respondents who volunteered, plus one or two lecturers informally to check that uploaded material is accurate (the proposal allows this; lecturers are not survey respondents, just a sanity check).", sBody))
    story.append(Paragraph("Stratify by year of study if you can. First-years and fourth-years use tools differently, and the proposal's analysis plan calls for cross-tabulations by year. If one year dominates the responses, note it as a limitation rather than pretending the sample is balanced.", sBody))

    story.append(Paragraph("4. The instruments (in this pack)", sH1))
    story.append(Paragraph("<b>Student Survey Questionnaire (05)</b> — 22 questions, 8–10 minutes. Sections: (A) background, (B) current tools and frustrations, (C) AI chatbot use and hallucination experience, (D) CampusIQ feature preferences, (E) connectivity and access. Mix of multiple-choice, Likert scales and two open-ended questions. Copy it straight into Google Forms — question types are marked for each item.", sBody))
    story.append(Paragraph("<b>Interview Guide + Consent Form (06)</b> — semi-structured guide with 10 core questions plus probes, and a one-page consent form covering purpose, voluntariness, recording, anonymisation and data handling under Kenyan data protection law. Print the consent form for in-person interviews; for online interviews, read it aloud and record verbal consent.", sBody))
    story.append(Paragraph("Both instruments map directly to the research questions. Every survey section traces to a research question, and every FR in the proposal traces to at least one survey or interview item. That traceability is what makes the findings note credible.", sBody))

    story.append(Paragraph("5. Ethics and data handling", sH1))
    story.append(Paragraph("Keep it simple and honest. Tell students what the study is, that participation is voluntary, that they can skip any question or stop at any time, and that responses are anonymous (survey) or anonymised (interviews). Do not collect names, student IDs or emails in the survey unless you need them for interview follow-up — and if you do, keep that separate from the answers. Store responses in a restricted folder, not a shared link. Report results in aggregate; do not quote anyone in a way that identifies them. The consent form in this pack covers all of this — get the supervisor to check it before you launch.", sBody))

    story.append(Paragraph("6. How the data will be analysed", sH1))
    story.append(Paragraph("Survey: descriptive statistics — frequency counts, percentages, and simple cross-tabulations by year of study. That answers research questions (i) and (ii) with numbers. Open-ended answers and interviews: thematic analysis — read through, assign descriptive codes, group codes into themes, compare across participants until the themes stabilise. That follows the approach in the hallucination case study (Shoufan & Esmaeil, 2026) and answers research questions (i) and (v) with explanation. The findings note should quote short, anonymised excerpts to show where each theme came from.", sBody))
    story.append(Paragraph("Then, and only then, revise the requirements. For each FR, mark it as <b>keep</b>, <b>adjust</b> or <b>defer</b> based on evidence. Example: if 70 percent of students say they already find materials easily by course/topic, FR3 (search/filter) stays but its priority drops. If students say lecturer verification matters more than recommendations, FR15 moves ahead of FR8 in the sprint order. Record every change and why. That revised list becomes the baseline for Sprint 1 planning.", sBody))

    story.append(Paragraph("7. Deliverables from this phase", sH1))
    story.append(styled_table(
        ["Deliverable", "Format", "Done when"],
        [
            ["Survey dataset (anonymised)", "Google Forms + CSV export", "80+ responses, cleaned"],
            ["Interview notes / transcripts", "Notes or transcripts, anonymised", "6–10 interviews complete"],
            ["Findings note (3–5 pages)", "PDF", "Survey numbers + interview themes + quotes"],
            ["Revised FR/NFR list with priorities", "Table (keep / adjust / defer)", "Supervisor signed off"],
            ["Updated sprint backlog", "Sprint 1–6 feature order", "Reflects revised priorities"],
        ],
        col_widths=[55*mm, 55*mm, 60*mm]
    ))
    story.append(Paragraph("Table 2. What this phase must produce.", sCaption))
    story.append(Paragraph("One practical tip: do the pilot run of the questionnaire before you launch. Five students will find every confusing question in ten minutes. Fix the wording, then launch. It saves you from collecting 100 responses you cannot use.", sBody))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

# ============ PDF 2: Questionnaire ============
def build_questionnaire():
    path = os.path.join(OUT_DIR, "05_Student_Survey_Questionnaire.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Student Survey Questionnaire", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = title_block("Student Survey Questionnaire", "CampusIQ requirements gathering — copy into Google Forms", "December 2026")
    story.append(PageBreak())

    story.append(Paragraph("Instructions for the team", sH1))
    story.append(Paragraph("This questionnaire is written for Google Forms. Question types are marked in brackets: [MC] multiple-choice, [Likert] 5-point scale, [Text] short/long answer, [Check] tick all that apply. Estimated time: 8–10 minutes. Do not collect names or student IDs. Add this intro text at the top of the form:", sBody))
    story.append(Paragraph("<i>\"You are invited to take part in a short survey for a final-year project (CampusIQ) at Dedan Kimathi University of Technology. The project is building a course-based platform that organises course materials by course, topic and semester, with an AI study assistant that answers only from your own course material and shows its sources. This survey asks about your current study tools and what would help you most. It takes about 8–10 minutes. Participation is voluntary and anonymous. You may skip any question. Results will be reported in aggregate. Thank you. — Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku, BSc Computer Science.\"</i>", sBody))

    story.append(Paragraph("Section A — Background [maps to sampling / cross-tabs]", sH1))
    qs_a = [
        ("A1. Year of study [MC]", "1st year / 2nd year / 3rd year / 4th year"),
        ("A2. Programme [MC]", "BSc Computer Science / Other (please specify)"),
        ("A3. How many course units are you taking this semester? [MC]", "1–2 / 3–4 / 5–6 / 7+"),
    ]
    for q, opts in qs_a:
        story.append(Paragraph(f"<b>{q}</b> — {opts}", sBullet))

    story.append(Paragraph("Section B — Current tools and frustrations [RQ(i), RQ(ii) → FR2, FR3]", sH1))
    qs_b = [
        ("B1. Which tools do you currently use to find and share course materials? [Check]", "LMS (Moodle/Canvas/e-learning portal), WhatsApp groups, Telegram channels, Google Drive (shared folders), Classmate notes / handouts, Other"),
        ("B2. How often do you struggle to find a specific past resource (e.g. a past paper or slide from a few weeks ago)? [Likert]", "Never / Rarely / Sometimes / Often / Always"),
        ("B3. What is the biggest frustration when looking for course material? [MC — pick one]", "Cannot remember where/when it was shared; Too many files with unclear names; No search by course/topic; Files scattered across apps; Other"),
        ("B4. How often do you lose a useful explanation or solution shared in a chat group? [Likert]", "Never / Rarely / Sometimes / Often / Always"),
        ("B5. When you need past papers or tutorial notes, where do you look first? [MC]", "LMS portal / WhatsApp or Telegram group / Shared Drive / Classmate / I cannot find them"),
        ("B6. In your own words: describe a recent time you could not find course material you needed. What happened? [Text — long]", "(open-ended; 2–3 sentences is enough)"),
    ]
    for q, opts in qs_b:
        story.append(Paragraph(f"<b>{q}</b> — {opts}", sBullet))

    story.append(Paragraph("Section C — AI chatbot use and hallucination experience [RQ(iii) → FR5, FR6]", sH1))
    qs_c = [
        ("C1. How often do you use general AI chatbots (e.g. ChatGPT, Gemini) for revision or homework help? [Likert]", "Never / Rarely / Sometimes / Often / Always"),
        ("C2. Have you ever received an AI answer that sounded confident but was wrong or made up (e.g. fake citation, wrong fact)? [MC]", "Yes, often / Yes, once or twice / No, not that I noticed / Not sure"),
        ("C3. How do you usually check whether an AI answer is correct? [Check]", "I check against my lecture notes/slides; I ask a classmate or lecturer; I search the web; I rely on my own judgement; I do not check"),
        ("C4. If an AI assistant showed you the exact lecture slides or notes it used to answer, would that increase your trust in the answer? [Likert]", "Strongly disagree / Disagree / Neutral / Agree / Strongly agree"),
        ("C5. In your own words: give an example of an AI answer you doubted. What made you doubt it? [Text — long]", "(open-ended)"),
    ]
    for q, opts in qs_c:
        story.append(Paragraph(f"<b>{q}</b> — {opts}", sBullet))

    story.append(Paragraph("Section D — CampusIQ feature preferences [RQ(v), RQ(vi) → FR8–FR17]", sH1))
    story.append(Paragraph("For each feature, ask: <i>How useful would this be to you?</i> [Likert: Not useful / Slightly useful / Useful / Very useful / Essential].", sBody))
    feats = [
        "D1. Search and filter materials by course, topic and semester (FR3)",
        "D2. Ask questions and get answers grounded in your own course material, with sources shown (FR5, FR6)",
        "D3. Topic-based discussion forums by course and topic (FR12)",
        "D4. Peer Q&A with upvoting and best-answer selection (FR13)",
        "D5. Shared annotations on course materials (FR14)",
        "D6. Lecturer verification badge on uploaded resources (FR15)",
        "D7. Personalised recommendations based on your progress (FR8)",
        "D8. AI-generated practice quizzes from your course material (FR9)",
        "D9. Automatic summaries of uploaded materials (FR10)",
        "D10. Personal progress dashboard (FR16)",
    ]
    for f in feats:
        story.append(Paragraph(f"<b>{f}</b>", sBullet))
    story.append(Paragraph("<b>D11. Which ONE feature would help you most? [MC — pick one]</b> — Search/filter / Grounded AI assistant / Discussions / Peer Q&A / Annotations / Lecturer verification / Recommendations / Quizzes / Summaries / Progress dashboard", sBullet))

    story.append(Paragraph("Section E — Connectivity and access [NFR2, NFR5]", sH1))
    qs_e = [
        ("E1. What device do you mainly use for studying? [MC]", "Laptop / Smartphone / Both equally"),
        ("E2. How would you rate your internet connection for studying? [Likert]", "Very poor / Poor / Fair / Good / Very good"),
        ("E3. How important is it that the platform works well on a slow connection? [Likert]", "Not important / Slightly important / Important / Very important / Essential"),
    ]
    for q, opts in qs_e:
        story.append(Paragraph(f"<b>{q}</b> — {opts}", sBullet))

    story.append(Paragraph("Closing", sH1))
    story.append(Paragraph("<b>F1. Anything else you would like the CampusIQ team to know about how you study? [Text — long]</b>", sBullet))
    story.append(Paragraph("<b>F2. Would you be willing to take part in a short follow-up interview (20–30 minutes)? [MC]</b> — Yes / No. <i>If Yes, add a separate optional contact field (email/phone) on a second form section so contact details stay separate from answers.</i>", sBullet))
    story.append(Paragraph("Thank-you text for the end of the form: <i>\"Thank you for your time. Your answers will help shape CampusIQ. If you would like to see the finished prototype, please watch for the pilot announcement.\"</i>", sBody))
    story.append(Paragraph("Analysis note: B2–B4, C2, C4, D1–D10, E2–E3 are Likert items — report as percentages and cross-tabulate B2/B4/C2 by year of study (A1). B6, C5, F1 are open-ended — code them thematically. D11 forces a single priority choice; use it to order the sprint backlog.", sBody))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

# ============ PDF 3: Interview Guide + Consent ============
def build_interview():
    path = os.path.join(OUT_DIR, "06_Interview_Guide_and_Consent.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=20*mm, bottomMargin=18*mm, leftMargin=20*mm, rightMargin=20*mm,
                            title="CampusIQ Interview Guide and Consent Form", author="Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku")
    story = title_block("Interview Guide and Consent Form", "Semi-structured follow-up interviews (20–30 minutes)", "December 2026")
    story.append(PageBreak())

    story.append(Paragraph("Consent Form (print or read aloud)", sH1))
    story.append(Paragraph("Title: Requirements gathering for CampusIQ — a course-based collaboration platform with a retrieval-augmented study assistant. Researchers: Odhiambo Jerry Rowlins & Alvin Ndiritu Wanjiku, BSc Computer Science, Dedan Kimathi University of Technology. Supervisor: Dr. George Musumba.", sBody))
    story.append(Paragraph("Purpose: to understand how undergraduates currently organise, share and discuss course materials, and how they use AI chatbots, so the CampusIQ design matches real needs. You are invited because you are an undergraduate in a pilot course unit.", sBody))
    story.append(Paragraph("What is involved: a 20–30 minute interview about your study tools and habits. With your permission, the interview will be audio-recorded so we do not miss anything. If you prefer not to be recorded, we will take written notes instead.", sBody))
    story.append(Paragraph("Voluntariness: participation is voluntary. You may skip any question or stop at any time without giving a reason. Stopping will not affect your studies or standing in any way.", sBody))
    story.append(Paragraph("Confidentiality: your name will not be used. Recordings and notes will be stored in a restricted folder accessible only to the two researchers and the supervisor. Results will be reported in aggregate, and any quotes will be anonymised. Data will be handled in line with Kenyan data protection law. Recordings will be deleted after the findings note is approved.", sBody))
    story.append(Paragraph("Questions: contact the researchers or the supervisor if you have questions about this study or your rights as a participant.", sBody))
    story.append(Paragraph("Consent: <i>\"I have read (or had read to me) the information above. I understand what is involved and that participation is voluntary. I agree to take part in the interview.\"</i> &nbsp; Name (print): _________________ &nbsp; Signature: _________________ &nbsp; Date: _________________ &nbsp; Recording consent (circle): Yes / No", sBody))

    story.append(Paragraph("Interview Guide", sH1))
    story.append(Paragraph("How to run it: keep it conversational. Ask the core questions in order, use the probes only when the participant's answer opens the door. Do not lead. If the participant mentions a tool or problem you did not expect, follow it — that is often the most useful part. Aim for 20–30 minutes. Take notes on what was said, not what you think it means.", sBody))
    qs = [
        ("1. Walk me through the last time you tried to find a specific course resource (slide, past paper, tutorial note). What did you do, step by step?", "Probes: Which apps did you open? How long did it take? Did you find it? Who helped?"),
        ("2. Where do your course materials live right now? (LMS, WhatsApp, Drive, elsewhere?)", "Probes: Who controls each space? What is easy / hard about each?"),
        ("3. Tell me about a useful explanation or solution that was shared in a group and then lost. What happened?", "Probes: Did you save it? Could you find it again?"),
        ("4. How do you use general AI chatbots for revision? Give a recent example.", "Probes: What did you ask? Did the answer help?"),
        ("5. Have you ever gotten an AI answer that sounded confident but was wrong? What made you doubt it, and what did you do?", "Probes: Fake citation? Wrong concept? How did you check?"),
        ("6. If an AI assistant answered only from your own lecture slides and showed you the exact passages it used, how would that change your trust? Why?", "Probes: Would you check the passages? When would you not?"),
        ("7. Which of these would help you most, and why? (Search by course/topic; grounded AI assistant; discussions; peer Q&A; annotations; lecturer verification; recommendations; quizzes; summaries; progress dashboard.)", "Probes: Rank top 3. What would you cut?"),
        ("8. How do you currently get lecturer feedback or verification that a resource is correct? Does it matter to you?", "Probes: Would a verification badge change which resources you trust?"),
        ("9. What device and connection do you study on? What frustrates you on a slow connection?", "Probes: Phone vs laptop? Data costs?"),
        ("10. Is there anything about how you study that we have not asked about, that CampusIQ should know?", "Probes: (open)"),
    ]
    for q, probe in qs:
        story.append(Paragraph(f"<b>{q}</b>", sBody))
        story.append(Paragraph(f"<i>{probe}</i>", sBullet))
    story.append(Paragraph("Closing: thank the participant, confirm what happens next (findings note, pilot invitation), and ask if they are willing to try the prototype later. Record year of study and pilot course unit (no name) on the notes sheet.", sBody))
    story.append(Paragraph("After each interview: write up notes within 24 hours while memory is fresh. Code them thematically (see Plan §6). Look for themes that repeat across participants — those become the findings note's main sections.", sBody))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {path}")

if __name__ == "__main__":
    build_plan()
    build_questionnaire()
    build_interview()
    print("All requirements PDFs built.")
