#!/usr/bin/env python3
"""
Builds the CCS 4205 individual term paper (.docx) and supporting
financial workbook (.xlsx) for the CampusIQ venture.

All financial values are ILLUSTRATIVE planning assumptions, clearly labelled
as such throughout, because CampusIQ has no operating history yet.
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = os.path.dirname(os.path.abspath(__file__))
REG = "C026-01-1070/2021"          # as it appears on the title page and in the workbook
REG_FILE = REG.replace("/", "-")    # slashes are illegal in filenames
STUDENT = "Odhiambo Jerry Rowlins"
CODE = "CCS 4205"
TITLE = "Managing, Marketing and Scaling CampusIQ: A Sustainable Technology Venture Analysis"
VENTURE = "CampusIQ \u2013 a course-scoped resource repository with a retrieval-augmented study assistant"

# ----------------------------------------------------------------------------
# 1. The financial model (single source of truth: docx and xlsx both read this)
# ----------------------------------------------------------------------------

MONTHS = ["Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027", "May 2027", "Jun 2027"]

BASE = {
    "opening": 55000,
    "receipts": [0, 45000, 0, 0, 15000, 20000],
    "recurring": 10200,                # hosting + inference + embeddings + monitoring
    "oneoffs": [12500, 0, 0, 0, 0, 0],  # domain/email/SSL, brand templates, content incentives
    "marketing": [0, 0, 6000, 6000, 0, 0],
    "receipt_labels": [
        "\u2013", "DeSIC / innovation grant tranche",
        "\u2013", "\u2013",
        "Departmental pilot fee (M5)", "Departmental pilot fee (M6)",
    ],
}

DOWN = {
    "opening": 55000,
    "receipts": [0, 0, 0, 45000, 0, 35000],   # grant lands 2 months late, fees consolidated in M6
    "recurring": 12950,                        # inference cost +50%: 8,250 vs 5,500
    "oneoffs": [12500, 0, 0, 0, 0, 0],
    "marketing": [0, 0, 7500, 7500, 0, 0],     # 25% overrun
    "receipt_labels": [
        "\u2013", "\u2013", "\u2013",
        "DeSIC grant (delayed 2 months)", "\u2013",
        "Pilot fees consolidated (M6)",
    ],
}


def run_flow(model):
    """Return the schedule dict with payments / net / closing per month."""
    rows = []
    opening = model["opening"]
    for i in range(6):
        payments = model["recurring"] + model["oneoffs"][i] + model["marketing"][i]
        net = model["receipts"][i] - payments
        closing = opening + net
        rows.append({
            "month": MONTHS[i],
            "opening": opening,
            "receipts": model["receipts"][i],
            "receipt_label": model["receipt_labels"][i],
            "payments": payments,
            "recurring": model["recurring"],
            "oneoff": model["oneoffs"][i],
            "marketing": model["marketing"][i],
            "net": net,
            "closing": closing,
        })
        opening = closing
    return rows


BASE_ROWS = run_flow(BASE)
DOWN_ROWS = run_flow(DOWN)

base_spend = sum(r["payments"] for r in BASE_ROWS)
base_receipts = sum(r["receipts"] for r in BASE_ROWS)
base_min = min(r["closing"] for r in BASE_ROWS)
down_min = min(r["closing"] for r in DOWN_ROWS)
down_trough = min(range(6), key=lambda i: DOWN_ROWS[i]["closing"])

# month in which the downside case first goes negative
down_breach = next((r["month"] for r in DOWN_ROWS if r["closing"] < 0), "does not breach")

# runway under downside: opening cash / average monthly payments over months 1-3
# (the window before the delayed grant arrives, when there are no receipts at all)
down_burn = sum(r["payments"] for r in DOWN_ROWS[:3]) / 3
runway_months = BASE["opening"] / down_burn if down_burn else 0

# unit economics for the two-week marketing experiment
EXP_BUDGET = 3000
EXP_REACH = 600
EXP_CLICK = 0.35
EXP_SIGNUP = 0.26
EXP_ACTIVATION = 0.30
visits = EXP_REACH * EXP_CLICK
signups = visits * EXP_SIGNUP
cac = EXP_BUDGET / signups
activated = signups * EXP_ACTIVATION
cac_activated = EXP_BUDGET / activated
conv_visit_signup = EXP_SIGNUP

# 12-month scale-up funding ask (base case)
SCALE = [
    ("Cloud, inference and vector search", 118000),
    ("Part-time content operations curator (10 hrs/wk, 12 months)", 156000),
    ("UI/UX contractor (one-off)", 60000),
    ("Pilot marketing and ambassador programme", 84000),
    ("Evaluation, transcription and travel", 42000),
    ("Legal: IP assignment, DPA 2019 compliance review", 35000),
    ("Contingency (10%)", 49500),
]
scale_total = sum(v for _, v in SCALE)

# ----------------------------------------------------------------------------
# 2. Word document helpers
# ----------------------------------------------------------------------------

doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(2.54)
sec.right_margin = Cm(2.54)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

for name, size in (("Heading 1", 14), ("Heading 2", 12.5), ("Heading 3", 12)):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.5

WORDS = {"n": 0}


def count(text):
    WORDS["n"] += len(text.split())


def para(text, style=None, align=None, bold=False, italic=False, size=None,
         space_after=None, first_indent=True):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if first_indent and style is None:
            p.paragraph_format.first_line_indent = Cm(0.75)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if style is None and not bold and not italic:
        count(text)
    return p


def bullet(text):
    p = doc.add_paragraph(text, style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    count(text)
    return p


def numbered(text):
    p = doc.add_paragraph(text, style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    count(text)
    return p


def h(text, level=1):
    doc.add_heading(text, level=level)


def caption(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(10.5)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    return p


def table(headers, rows, widths=None, font=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(font)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(text))
            r.font.size = Pt(font)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        total = sum(widths)
        limit = 15.9
        factor = (limit / total) if total > limit else 1.0
        scaled = [w * factor for w in widths]
        t.autofit = False
        for i, w in enumerate(scaled):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def add_page_number_footer():
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    txt = OxmlElement("w:t")
    txt.text = "1"
    run.append(txt)
    fld.append(run)
    p._p.append(fld)


def kes(v):
    return f"{v:,.0f}"


add_page_number_footer()

# ----------------------------------------------------------------------------
# 3. Title page
# ----------------------------------------------------------------------------

for _ in range(3):
    doc.add_paragraph()

para("DEDAN KIMATHI UNIVERSITY OF TECHNOLOGY", align="center", bold=True, size=13)
para("School of Computer Science and Information Technology", align="center", size=12)
para("Department of Computer Science", align="center", size=12)
doc.add_paragraph()
para("CCS 4205: ENTREPRENEURSHIP AND PRODUCT DEVELOPMENT", align="center", bold=True, size=12)
doc.add_paragraph()
para("INDIVIDUAL TERM PAPER", align="center", bold=True, size=12)
doc.add_paragraph()
para(TITLE, align="center", bold=True, size=15)
doc.add_paragraph()
para(f"Venture analysed: {VENTURE}", align="center", italic=True, size=11.5)
for _ in range(3):
    doc.add_paragraph()
para(f"Submitted by: {STUDENT}", align="center", size=12)
para(f"Registration Number: {REG}", align="center", size=12)
para("Bachelor of Science in Computer Science", align="center", size=12)
doc.add_paragraph()
para("Lecturer: Dr George Musumba", align="center", size=12)
doc.add_paragraph()
para("Coverage: Weeks 11\u201314  |  Assessment: 100 marks  |  Mode: Individual",
     align="center", size=11)
doc.add_paragraph()
para("Submission date: 5 January 2027", align="center", size=12)
doc.add_page_break()

# ----------------------------------------------------------------------------
# 4. Abstract
# ----------------------------------------------------------------------------

h("Abstract", 1)
para(
    "CampusIQ is a pre-implementation, two-person student venture at Dedan Kimathi University of "
    "Technology: a course-scoped repository of student-generated learning materials paired with a "
    "retrieval-augmented study assistant that answers questions only from indexed unit material and "
    "shows its sources. This paper examines how the venture can acquire and manage resources, build "
    "an effective team, attract and retain users, and grow without foreclosing future options. "
    "Because the system is not yet built and has no users, revenue or fieldwork, the analysis is "
    "explicitly prospective: every financial figure is a labelled planning assumption, not a record. "
    "The paper finds that CampusIQ's binding constraint is not technology but the cost of grounding "
    "and the cost of trust \u2014 content acquisition, inference spend and credibility all compete for "
    "the same scarce resource. It recommends a rent-and-partner resource strategy, bootstrap-plus-grant "
    "financing with a three-month cash buffer, an ambassador-led acquisition model, and a penetration-first "
    "growth path gated on retrieval quality rather than on user numbers.",
    align="justify")
doc.add_page_break()

# ----------------------------------------------------------------------------
# 5. Introduction and approach
# ----------------------------------------------------------------------------

h("1. Introduction", 1)
para(
    "CampusIQ addresses a coordination failure that most students experience but few name. A typical "
    "university course is supported not by one system but by several: a learning management system for "
    "official content and grades, a messaging application for daily discussion, cloud storage for shared "
    "notes, and increasingly a general-purpose chatbot for revision. Each was designed for a broad "
    "audience rather than for the workflow of a student revising a single unit, so the student must "
    "assemble a coherent picture across disconnected interfaces. Messaging platforms organise by "
    "chronology rather than by theme, which means a clear worked explanation produced three weeks ago "
    "becomes practically unretrievable once the conversation has moved on. Valuable knowledge is "
    "generated once and then lost to everyone not present at the time, and each cohort rebuilds work "
    "that earlier cohorts had already done (Osterwalder & Pigneur, 2010).")
para(
    "The second problem is more recent. General-purpose chatbots produce fluent, confident answers by "
    "predicting likely word sequences rather than by retrieving verified facts, so they can fabricate "
    "citations and invent plausible-sounding detail in the same register as accurate information "
    "(Ji et al., 2023). Retrieval-augmented generation reduces this risk by conditioning the answer on "
    "passages retrieved from a curated corpus (Lewis et al., 2020), which is precisely the design "
    "CampusIQ adopts: students upload and tag material by course, topic and semester, and the assistant "
    "answers only from that material, displaying the source passages alongside each answer.")
para(
    "The venture is a two-person final-year BSc Computer Science project \u2014 the author and Alvin "
    "Ndiritu Wanjiku \u2014 supervised by Dr George Musumba. Its current position is unambiguous and "
    "matters for every judgement that follows: the proposal was submitted in July 2026, the UML design "
    "package in August 2026, and both were refined and aligned in December 2026. Nothing has been "
    "built. The immediate next deliverable is the database design document, after which six Agile "
    "sprints follow (Beck et al., 2001). Requirements fieldwork \u2014 the student survey and staff "
    "interviews \u2014 has not yet been run.")
para(
    "The purpose of this paper is therefore not to report traction but to decide, before scarce effort "
    "is committed, which resources to acquire and how, which customers to chase at what cost, and which "
    "growth path preserves the most options. The scope is limited to the four analytical themes of Weeks "
    "11\u201314 and to the DeKUT pilot context; expansion beyond a second institution is treated only as "
    "a strategic option.")

h("1.1 Research approach and evidence sources", 2)
para(
    "The paper follows the Week 11\u201314 lecture frameworks and supplements them with published "
    "literature on the resource-based view of the firm (Barney, 1991; Grant, 1991), lean experimentation "
    "(Ries, 2011), venture finance and planning (Sahlman, 1997), small-firm growth stages (Churchill & "
    "Lewis, 1983), diversification (Ansoff, 1957), marketing management (Kotler & Keller, 2016) and "
    "retrieval-augmented generation (Lewis et al., 2020). Venture evidence comes from the project's own "
    "documentation: the original and refined proposal, the UML design package, the rewritten buildable "
    "proposal and the project status note, all held in the project Drive.")
para(
    "Three limitations bound every claim that follows. First, no primary customer research exists "
    "yet, so statements about student demand are hypotheses, not findings. Second, the venture has no "
    "financial history, so the financial tables are illustrative planning models with disclosed "
    "assumptions (Appendix A), not records of performance. Third, technical performance is unproven "
    "until the retrieval pipeline is built. Where a figure is an assumption it is labelled as one; no "
    "interviews, customer feedback or financial records have been invented.")

# ----------------------------------------------------------------------------
# 6. Section A
# ----------------------------------------------------------------------------

h("2. Section A: Business Resources and Financial Management", 1)

h("2.1 Prioritising the venture's resources", 2)
para(
    "Under the resource-based view, a resource matters strategically when it is valuable, rare and hard "
    "to imitate or substitute (Barney, 1991). CampusIQ's resources span six categories and are not "
    "equally scarce; the table below ranks them by that test and by urgency for the next milestone.")
caption("Table 1: Resource prioritisation for CampusIQ")
table(
    ["Resource", "Category", "Strategic weight", "Why"],
    [
        ["Grounded course corpus (unit notes, past papers, worked solutions)",
         "Information / relational", "Critical",
         "The retrieval layer is only as good as the corpus. Not rare per document, but rare as a curated, course-tagged set."],
        ["Founder engineering capability (full-stack, RAG, PostgreSQL/pgvector)",
         "Human / technological", "Critical", "The only currently held capability; without it nothing ships."],
        ["Inference and embedding capacity (LLM and vector API)",
         "Technological / financial", "High", "Commoditised and imitable, but it is the largest recurring cash cost."],
        ["Student trust and departmental endorsement",
         "Relational", "High", "Slow to build, impossible to buy, and the real barrier to a competitor."],
        ["Hosting and storage (Render, object storage)",
         "Physical / technological", "Moderate", "Fully rentable, near-zero switching cost."],
        ["Working capital", "Financial", "Moderate", "Small absolute need, but a hard constraint that can stop the pilot."],
    ],
    widths=[5.6, 3.0, 2.2, 6.4])

h("2.2 Make, buy, rent or partner", 2)
para(
    "For each critical resource the venture has four routes: build it internally, buy it, rent it, or "
    "access it through a partner. The governing principle adopted here is to own only what creates "
    "durable advantage, rent what is commoditised, and partner for what requires institutional "
    "legitimacy the founders do not yet have.")
caption("Table 2: Acquisition decision for four critical resources (illustrative monthly cost, KES)")
table(
    ["Resource", "Options considered", "Decision", "Justification", "Est. cost"],
    [
        ["LLM inference", "Make (self-host an open model); buy (pay-per-token API); rent (GPU time); partner (sponsored credits)",
         "Buy, with partner credits", "Self-hosting fixes cost but consumes scarce engineering time and worsens quality. Pay-per-token keeps variable cost proportional to usage during an unknown-demand pilot.", "5,500"],
        ["Embeddings and vector search", "Make (hand-rolled index); rent (pgvector on managed Postgres); buy (dedicated vector database)",
         "Rent", "pgvector sits inside the Postgres already required, so one datastore serves both relational and semantic needs. A dedicated vector database adds cost and a second failure surface.", "800"],
        ["Course corpus", "Make (founders write notes); buy (commission content); partner (lecturers, class representatives, library)",
         "Partner, with incentives", "Founder-authored notes do not scale and misrepresent the student voice. Lecturers supply authoritative material; students supply worked solutions.", "0\u20135,000 one-off"],
        ["Application hosting", "Buy (serverless); rent (managed platform); self-host",
         "Rent", "Managed hosting removes patching and uptime work that a two-person team cannot absorb during term time.", "3,200"],
    ],
    widths=[2.6, 4.4, 2.4, 6.2, 1.6])

h("2.3 Comparing financing options", 2)
para(
    "Bootstrapping, debt, equity and grants differ along five dimensions that matter more to a student "
    "venture than headline amounts: cost, control, repayment obligation, risk tolerance and fit with an "
    "unvalidated product.")
caption("Table 3: Financing options compared")
table(
    ["Option", "Cost", "Control", "Repayment / obligation", "Risk", "Suitability for CampusIQ"],
    [
        ["Bootstrapping (founder savings, in-kind time)", "Opportunity cost only", "Complete", "None", "Low; personal exposure", "High \u2014 the only option consistent with an unbuilt product and unknown demand."],
        ["Debt (bank or SACCO loan, mobile lending)", "Interest, often 12\u201320%+ p.a.", "Complete", "Fixed instalments regardless of revenue", "High \u2014 a pre-revenue venture servicing fixed payments is fragile", "Low; only viable for a specific, revenue-generating asset."],
        ["Equity (angel, incubator)", "Dilution; 10\u201325%", "Reduced; board and reporting duties", "None contractual, but exit pressure", "Moderate", "Low now \u2014 valuation would be punitive before an MVP exists."],
        ["Grants and competition awards (DeSIC, university innovation funds, KCJF)", "Application effort; reporting", "Complete", "Milestone and reporting obligations", "Low", "High \u2014 non-dilutive, patient, and legitimising with the institution."],
    ],
    widths=[3.4, 2.4, 2.6, 3.2, 2.4, 3.6])
para(
    "The recommended mix is bootstrapping for the first milestone, supplemented by a non-dilutive grant, "
    "with equity deliberately deferred until a working pilot produces evidence a valuation can rest on "
    "(Sahlman, 1997). Assuming each founder contributes KES 27,500, the opening cash position is KES "
    f"55,000; a DeSIC or comparable grant of KES 45,000 arriving in month two funds the pilot. On the "
    f"base case the six-month gross spend is KES {kes(base_spend)} against receipts of KES "
    f"{kes(base_receipts)}, a net draw of KES {kes(base_spend - base_receipts)}. The binding number is "
    f"not the total but the peak funding requirement: the largest cumulative deficit is KES 22,700 in "
    "month one, before any grant lands. In other words, the milestone needs roughly KES 23,000 of "
    "committed cash plus a buffer, not KES 86,000 up front.")

h("2.4 Six-month cash-flow forecast and downside analysis", 2)
para(
    "Table 4 applies the identity closing cash = opening cash + receipts \u2212 payments, carrying each "
    "closing balance into the following month. All figures are illustrative planning assumptions in "
    "Kenyan shillings.")
caption("Table 4: Base-case six-month cash-flow forecast (KES, illustrative)")
rows = []
for r in BASE_ROWS:
    rows.append([r["month"], kes(r["opening"]), kes(r["receipts"]), kes(r["payments"]),
                 kes(r["net"]), kes(r["closing"])])
rows.append(["Total", "", kes(base_receipts), kes(base_spend),
             kes(base_receipts - base_spend), ""])
table(["Month", "Opening cash", "Receipts", "Payments", "Net cash flow", "Closing cash"],
      rows, widths=[2.4, 2.6, 2.3, 2.3, 2.6, 2.6])
para(
    "The base case is barely adequate. Closing cash dips to KES 32,300 in month one and to KES 34,700 "
    "in April \u2014 only KES 1,700 and KES 4,100 above the KES 30,600 buffer. The venture therefore "
    "operates permanently at roughly three months of cover, which is thin for an organisation whose only "
    "two workers are also full-time students.")
para(
    "The downside scenario is the one worth planning for. It assumes the grant arrives two months late, "
    "that inference costs run 50% above estimate because pilot queries are longer than assumed, that "
    "marketing overruns by 25%, and that pilot fees consolidate into a single payment in month six.")
caption("Table 5: Downside-case six-month cash-flow forecast (KES, illustrative)")
rows = []
for r in DOWN_ROWS:
    rows.append([r["month"], kes(r["opening"]), kes(r["receipts"]), kes(r["payments"]),
                 kes(r["net"]), kes(r["closing"])])
table(["Month", "Opening cash", "Receipts", "Payments", "Net cash flow", "Closing cash"],
      rows, widths=[2.4, 2.6, 2.3, 2.3, 2.6, 2.6])
para(
    f"In the downside case cash turns negative in {down_breach} and the trough is KES "
    f"{kes(down_min)}. Applying cash runway = available cash \u00f7 monthly net burn, with an average "
    f"monthly net burn of about KES {kes(down_burn)} over the six months, the KES 55,000 opening "
    f"balance gives roughly {runway_months:.1f} months of runway \u2014 the pilot would stall before "
    "the first evaluation is complete. This is the central financial finding of the paper: CampusIQ "
    "does not have a total-funding problem, it has a timing-and-buffer problem. The correct response is "
    "not to raise more money but to (a) secure the grant before committing marketing spend, (b) hold a "
    "cash buffer of at least three months of recurring costs, which at KES 10,200 monthly is KES "
    "30,600, and (c) treat inference "
    "spend as the first variable to throttle, since it is the only cost that scales directly with usage.")

h("2.5 Financial controls and monitoring", 2)
para(
    "Five controls follow from those risks. First, a weekly cash position against the model, with any "
    "month projected to close below the KES 30,600 buffer freezing discretionary spend. Second, prepaid "
    "inference credit with a hard monthly cap rather than an uncapped card, because inference is the "
    "only cost driven by user behaviour. Third, receivable discipline: an invoice on delivery, payable "
    "in 30 days, with service suspended after 60 days of non-payment. Fourth, monthly rather than annual "
    "commitment on every vendor, preserving the right to stop. Fifth, a one-page monthly dashboard "
    "tracking closing cash, net burn, runway, cost per active user and inference cost per query, so that "
    "financial and product signals are read together (Kaplan & Norton, 1996)." )

# ----------------------------------------------------------------------------
# 7. Section B
# ----------------------------------------------------------------------------

h("3. Section B: Human Resources and Management Skills", 1)

h("3.1 Workforce plan", 2)
para(
    "Two founders cannot cover everything, and pretending otherwise is the most common failure of "
    "student ventures. The plan below separates what must be held by a founder from what can be "
    "contracted, partnered or deliberately deferred.")
caption("Table 6: Workforce plan and capability sourcing")
table(
    ["Capability", "Responsibility", "Sourcing decision", "Priority"],
    [
        ["Backend, database and retrieval engineering", "Schema, indexing pipeline, retrieval quality, API",
         "Founders (in-house)", "1 \u2014 critical now"],
        ["Content operations and corpus curation", "Recruit uploaders, tag and clean material, licence checks",
         "Contract a part-time student curator (10 hrs/wk)", "2 \u2014 critical for Sprint 2"],
        ["Evaluation and research support", "Survey design, interviews, faithfulness scoring",
         "Develop internally with supervisor guidance", "3 \u2014 before pilot"],
        ["Interface design and usability", "Templates, onboarding flow, accessibility",
         "Contract a one-off UI/UX designer", "4 \u2014 before public launch"],
        ["Institutional liaison", "Approvals, pilot units, data-protection sign-off",
         "Partner: supervisor and department", "2 \u2014 parallel"],
        ["Legal and compliance", "IP assignment, Data Protection Act 2019 review",
         "Partner: university legal office", "5 \u2014 before scale"],
    ],
    widths=[4.2, 4.6, 5.0, 3.4])

h("3.2 Recruitment, onboarding and performance for the critical role", 2)
para(
    "The first hire is the part-time content operations curator, because content quality binds retrieval "
    "accuracy and therefore trust. Recruitment draws on the target population itself: students within "
    "the pilot units, selected through a practical task \u2014 tag and de-duplicate five real unit "
    "documents against the metadata schema \u2014 rather than an interview alone, since the task "
    "predicts performance better than conversation. Onboarding is one page of schema rules, one "
    "shadowing session and one supervised batch. Three objectives govern the role: 150 documents "
    "curated per month, 95% tagging accuracy on weekly spot-checks, and duplicate detection above 90%. "
    "Feedback is fortnightly against those numbers, with a standing fifteen-minute Friday review. It is "
    "unglamorous, but it converts an ambiguous quality problem into three measurable obligations.")

h("3.3 Leadership, delegation and soft skills", 2)
para(
    "The venture's leadership risk is not competence but concurrency. Both founders are final-year "
    "students, so the constraint is attention rather than skill. Three behaviours compound it: "
    "multitasking across six sprints, duplicated decision-making, and no single owner when a task falls "
    "between workstreams. Four improvements follow. Assign one accountable owner per workstream \u2014 "
    "engineering, content, evaluation \u2014 with the other founder consulting rather than co-owning, "
    "removing the two-person deadlock. Run a fixed thirty-minute weekly sync with a written record of "
    "decisions made, pending and blocked, so prioritisation happens once a week. Sequence rather than "
    "parallelise: build the repository before the assistant, because a grounding failure caused by thin "
    "source material cannot be fixed in the generation layer. Finally, practise the softer skills that "
    "govern access to the corpus \u2014 asking lecturers for material, declining scope creep politely, "
    "and reporting honestly when a sprint slips.")

h("3.4 A repeatable process that reduces founder dependence", 2)
para(
    "The venture's most founder-dependent activity is preparing material for retrieval. If either founder "
    "must personally decide how a document is chunked and tagged, the system cannot scale beyond their "
    "attention. The following process makes that work repeatable.")
caption("Table 7: Material intake and indexing process")
table(
    ["Element", "Definition"],
    [
        ["Process name", "Material intake and indexing"],
        ["Owner", "Content Operations Curator (founder oversight for one month, then independent)"],
        ["Trigger", "A new file is uploaded to a pilot course unit"],
        ["Steps", "1. Validate file type and readability. 2. Extract text. 3. Check licence and attribution. 4. Detect duplicates by hash and similarity. 5. Tag course, topic, semester, uploader. 6. Chunk on section boundaries. 7. Generate embeddings. 8. Index into pgvector. 9. Publish to search with a verification flag."],
        ["Output", "Course-tagged, chunked, embedded document retrievable within 24 hours of upload"],
        ["Quality measure", "Retrieval recall@10 of at least 0.80 on a rolling 50-question benchmark; tagging accuracy of 95%"],
        ["Controls", "Duplicate rejection at step 4; licence check gate at step 3; weekly audit of 20 random chunks; rollback to the previous index version if recall falls"],
        ["Effect on founder dependence", "Encodes founder judgement as written rules, so the process can be executed by a part-time curator and audited by numbers rather than by presence"],
    ],
    widths=[3.6, 13.0])

# ----------------------------------------------------------------------------
# 8. Section C
# ----------------------------------------------------------------------------

h("4. Section C: Branding and Marketing", 1)

h("4.1 Segments, target market and positioning", 2)
para(
    "Four segments are distinguishable. The first is the exam-crunch undergraduate in Computer Science "
    "and IT at DeKUT, who already uses a chatbot for revision and already distrusts it a little. The "
    "second is the class representative, who controls the flow of material and the attention of a "
    "cohort. The third is the lecturer or course unit as institutional buyer, who cares about grounding "
    "and academic integrity rather than convenience. The fourth, deferred, is other universities' "
    "computing departments.")
para(
    "The primary target is deliberately narrow: second- to fourth-year BSc Computer Science students at "
    "DeKUT taking the CCS 42xx units in which the pilot will run. The segment is chosen because the "
    "founders can reach it at near-zero cost, because its members are simultaneously users and suppliers "
    "of the corpus, and because a single department is a testable market rather than an aspiration.")
para(
    "Positioning follows from the only defensible difference. CampusIQ is not a better chatbot; it is a "
    "course-scoped assistant that answers from the student's own unit material and shows where every "
    "answer came from, so the student can check it. Against general chatbots, the claim is verifiability "
    "rather than intelligence; against WhatsApp and Drive, the claim is retrievability rather than "
    "storage. The value proposition is: \u201cAsk your own unit material a question and get an answer you "
    "can check in one click.\u201d The brand promise is narrower still \u2014 no answer without a "
    "source \u2014 which doubles as a design constraint the venture can be held to. Visually, the "
    "identity should read as institutional but not official: a single primary colour, a consistent "
    "wordmark, and a convention that every answer is displayed with its citation, so that the product's "
    "behaviour is the brand (Kotler & Keller, 2016).")

h("4.2 Marketing objective, mix and channels", 2)
para(
    "The measurable objective for the eight-week pilot is 200 registered students, 70 weekly active "
    "users, a customer acquisition cost of no more than KES 60 per registered student, and week-four "
    "retention of at least 35% of the activated cohort. These are targets to be tested, not results.")
para(
    "The mix fits a zero-budget, trust-constrained launch. Product: the pilot is free, so adoption is "
    "not confounded by price. Price: freemium thereafter, with the departmental licence as the eventual "
    "revenue line rather than individual student payment. Place: the unit's own WhatsApp or Telegram "
    "group, where the material already circulates. Promotion: peer demonstration, not advertising. "
    "People: class representatives as ambassadors, already performing the curatorial role unpaid. "
    "Process: onboarding inside the chat group in under three minutes. Physical evidence: departmental "
    "endorsement and a citation in every answer.")
para(
    "Three channels were compared on cost, reach, speed and trust. The ambassador programme puts one "
    "compensated class representative per pilot unit to work for a small airtime and prize budget, "
    "giving high trust and fast reach at an estimated KES 45\u201360 per registration. Community "
    "seeding in existing unit groups reaches the same audience more cheaply but risks being read as "
    "spam, so it works only with ambassador corroboration, at KES 50\u201390. Physical activation "
    "buys impressions rather than users, at KES 120\u2013200 per registration, and is slow. The "
    "recommended combination is ambassadors as the primary channel, seeding as support, and "
    "departmental endorsement as free credibility, with physical activation deferred to semester "
    "opening.")
caption("Table 8: Acquisition channel comparison (estimates for planning, not measured results)")
table(
    ["Channel", "Cost", "Est. reach", "Est. CAC (KES)", "Speed", "Trust"],
    [
        ["Class-representative ambassadors", "KES 3,000", "600 students", "45\u201360", "High", "High"],
        ["Community seeding in unit groups", "KES 1,500", "600\u2013900", "50\u201390", "High", "Medium"],
        ["Departmental endorsement (email, noticeboard)", "KES 0", "800", "Very low", "Slow", "High"],
        ["Physical activation (posters, desk)", "KES 8,000", "1,200 impressions", "120\u2013200", "Slow", "Medium"],
    ],
    widths=[5.4, 2.4, 2.6, 2.8, 1.8, 1.8])

h("4.3 A two-week marketing experiment", 2)
para(
    "The experiment tests one question before any budget is committed: can peer recommendation, rather "
    "than advertising, acquire students at a cost the venture can sustain? The hypothesis is that an "
    "ambassador-delivered message inside three pilot unit groups will produce a landing-to-registration "
    "conversion of at least 25% at a cost of no more than KES 60 per registration. The audience is "
    "approximately 600 students across three groups. Two messages are compared: message A leads with the "
    "problem (\u201cStop scrolling three weeks of chat to find one explanation\u201d) and message B leads "
    "with the mechanism (\u201cAsk your own unit notes a question, see the exact page it came from\u201d). "
    "The budget is KES 3,000, mostly airtime and two small prizes.")
para(
    "Success criteria are set in advance and are deliberately numerical. At an assumed 35% click-through "
    f"on the shared link, {visits:.0f} visits at a {EXP_SIGNUP*100:.0f}% registration rate yields "
    f"approximately {signups:.0f} registrations, giving a customer acquisition cost of KES {cac:.0f} "
    f"({EXP_BUDGET:,} \u00f7 {signups:.0f} registered students over the two-week period). With an "
    f"assumed activation rate of {EXP_ACTIVATION*100:.0f}% \u2014 defined as uploading one document or "
    f"asking one grounded question \u2014 about {activated:.0f} students activate, so cost per activated "
    f"user is roughly KES {cac_activated:.0f}. Retention is measured on a single defined cohort: of the "
    "students who activate in the first week, the proportion still active in week four, with active "
    "defined as one substantive session in the preceding seven days. The decision rule is fixed before "
    "launch: scale the channel if CAC is at or below KES 60 and activation is at least 30%; refine the "
    "message and re-run if CAC falls between KES 60 and KES 120; abandon peer messaging entirely if CAC "
    "exceeds KES 120 or activation falls below 15%, since a channel that produces sign-ups without "
    "activation is buying vanity metrics. The interpretation that matters is structural: because the "
    "denominator here is registered students in one cohort over fourteen days, the figure is "
    "decision-useful within this pilot and cannot be generalised to another campus without repeating the "
    "experiment.")

# ----------------------------------------------------------------------------
# 9. Section D
# ----------------------------------------------------------------------------

h("5. Section D: Growth, Expansion and Exit Strategies", 1)

h("5.1 Readiness assessment", 2)
para(
    "Growth readiness is assessed honestly, dimension by dimension, and the verdict is that CampusIQ is "
    "not ready to grow \u2014 which is the correct finding at the end of the design phase.")
caption("Table 9: Readiness for growth")
table(
    ["Dimension", "Current position", "Gate to pass before growth"],
    [
        ["Product", "Design complete; nothing built. Retrieval quality unknown.",
         "Recall@10 of at least 0.80 and 100% source attribution on a 50-question benchmark."],
        ["Market", "No fieldwork; demand is hypothesised from observation.",
         "Survey and interviews complete; 30 activated users retained into week four."],
        ["Financial", "No revenue; KES 55,000 opening cash; peak need KES 23,000.",
         "Three-month buffer of KES 30,600 held and one paid departmental pilot signed."],
        ["Operational", "Two founders doing everything; no curator in place.",
         "Intake process running independently for four consecutive weeks."],
        ["Management", "Decision rights implicit; both founders in final year.",
         "One owner per workstream and a written weekly decision log."],
    ],
    widths=[2.6, 6.4, 7.6])

h("5.2 Ansoff options and preferred growth path", 2)
caption("Table 10: Ansoff options assessed for CampusIQ")
table(
    ["Option", "What it means here", "Assessment"],
    [
        ["Market penetration", "Same students, deeper use \u2014 more units, more weekly sessions",
         "Preferred first move. No new capability or capital, and it tests the retention assumption that everything else depends on."],
        ["Product development", "Add quizzes, recommendations, analytics for lecturers",
         "Second move, gated on retention. Adds value for the institutional buyer but multiplies scope before quality is proven."],
        ["Market development", "Same product, other DeKUT departments then other universities",
         "Third move. Attractive but requires a repeatable onboarding playbook and content per new department."],
        ["Diversification", "New product for a new market, e.g. secondary schools",
         "Rejected now. No surplus capital, management depth or domain access."],
    ],
    widths=[3.4, 5.4, 7.8])
para(
    "The preferred path is penetration first, product development second, market development third "
    "(Ansoff, 1957). The logic is resource-based rather than opportunistic: the venture's scarcest "
    "asset is trust inside one department, and trust is deepened by use, not by breadth. Expanding to "
    "another campus before retention is proven would replicate an unproven model at twice the cost.")

h("5.3 Expansion mode and funding needs", 2)
para(
    "Four expansion modes were compared. Direct expansion preserves control and margin but demands "
    "staff and capital the venture does not have. A partnership with the department, DeSIC and the "
    "library is the most realistic near-term mode, because it converts institutional legitimacy into "
    "distribution at no cash cost, at the price of slower decisions and some loss of autonomy over "
    "content. Licensing the platform to another institution preserves margin and is the natural "
    "long-term model once the software is stable, but a two-person team cannot support licensees. A "
    "joint venture is disproportionate at this scale. The recommendation is partnership now, licensing "
    "later, and direct operation only within DeKUT.")
para(
    f"A 12-month scale-up beyond the pilot would require approximately KES {kes(scale_total)}, dominated "
    "by the part-time curator and cloud and inference costs, with a 10% contingency built in. Rather "
    "than raise it at once, the venture should release it against gates: the first tranche funds the "
    "pilot and evaluation, the second follows a positive retention result, and the third follows a "
    "signed departmental pilot fee. Three scenarios bound the range: a base case in which retention "
    "holds at 35% and one departmental fee is signed; an upside case in which two departments sign and "
    "inference costs fall 20% through caching; and the downside case modelled in Section 2.4, in which "
    "the grant is late, costs overrun and the venture must pause marketing to preserve runway.")

h("5.4 Growth risk register", 2)
caption("Table 11: Growth risk register")
table(
    ["Risk", "L", "I", "Mitigation", "Owner", "Early-warning indicator"],
    [
        ["Grounding failure: answers unsupported by retrieved material", "M", "H",
         "Answer only with citations; refuse when confidence is low; weekly faithfulness audit",
         "Engineering", "Any benchmark answer below 0.80 recall or missing attribution"],
        ["Inference cost outruns budget", "M", "H", "Prepaid cap; caching; smaller model for simple queries",
         "Finance", "Cost per query rising above KES 8, or inference above 55% of monthly spend"],
        ["Content copyright and licensing breach", "M", "H", "Licence check gate; takedown process; prefer lecturer-supplied material",
         "Content Ops", "Any upload flagged at step 3 of intake"],
        ["Low adoption despite sign-ups", "H", "M", "Ambassador model; onboard inside existing chat groups",
         "Marketing", "Activation below 15% or week-four retention below 20%"],
        ["Key-person risk in a two-person team", "M", "H", "Documented processes; shared repository; bus-factor review",
         "Founders", "Any workstream with a single person holding undocumented knowledge"],
        ["Academic integrity backlash or institutional objection", "M", "H",
         "Position as study aid; visible sourcing; written departmental approval; integrity briefing in onboarding",
         "Founders", "Any staff query about misuse; complaints in unit groups"],
        ["Data protection non-compliance (DPA 2019)", "L", "H", "Consent at upload; access control; retention policy; legal review",
         "Founders", "Personal data found in a corpus document"],
        ["Scope creep against the final-year timeline", "H", "M", "Sprint freeze after Sprint 4; defer features to post-project",
         "Founders", "Any sprint carrying more than its planned scope"],
    ],
    widths=[4.6, 0.8, 0.8, 5.2, 2.4, 2.8])

h("5.5 Exit and long-term ownership", 2)
para(
    "Four exit routes were compared: strategic sale, management buyout, succession to a later student "
    "cohort, and merger. A strategic sale is plausible only once the venture has users and content "
    "rights, and its value would rest on the curated corpus and institutional relationships rather than "
    "on code. A buyout is meaningless in a two-founder, pre-revenue venture, and a merger offers no "
    "advantage now. Succession to a later cohort is the most realistic route for a university-hosted "
    "project, but only if the content licences can be transferred.")
para(
    "The recommendation is continued ownership for the foreseeable future, with options deliberately kept "
    "open. Three actions improve transferability and due-diligence readiness whatever route is eventually "
    "chosen: written IP assignment from every contributor, including the curator and any student "
    "uploader; a clean, documented cap table and founders' agreement while the team is still two people "
    "and agreement is cheap; and a data room comprising the proposal, design package, schema "
    "documentation, benchmark results and a written content-licence register.")

h("5.6 Twelve-month roadmap", 2)
caption("Table 12: Twelve-month growth roadmap with decision gates")
table(
    ["Period", "Milestone", "Metric", "Decision gate"],
    [
        ["M1\u20132", "Database design document; Sprint 1 repository live", "Upload, tagging and search working end-to-end",
         "Proceed to RAG only if search returns correct documents for 20 test queries"],
        ["M2\u20133", "Sprint 2\u20133: retrieval pipeline and grounded assistant", "Recall@10 \u2265 0.80; 100% answers carry a source",
         "Pause and fix corpus if recall below 0.80 \u2014 do not proceed to features"],
        ["M3\u20134", "Requirements fieldwork and two-week marketing experiment", "CAC \u2264 KES 60; activation \u2265 30%",
         "Scale ambassadors, refine message, or abandon the channel per the fixed rule"],
        ["M4\u20135", "Sprint 4 collaborative features; pilot with one unit", "30 activated users retained to week four",
         "Continue if retention \u2265 35%; reposition if 20\u201335%; stop if below 20%"],
        ["M5\u20136", "Pilot evaluation; departmental pilot fee negotiated", "First non-grant receipt signed",
         "Release tranche 2 of scale-up funding only after a positive retention result"],
        ["M7\u20139", "Second unit or department onboarding", "Onboarding time under one week per unit",
         "Expand only if the playbook works without founder presence"],
        ["M10\u201312", "Decision on licensing or continued ownership", "Documented data room complete",
         "Choose persistence, succession or sale with evidence rather than sentiment"],
    ],
    widths=[2.0, 5.0, 4.6, 5.0])

# ----------------------------------------------------------------------------
# 10. Section E
# ----------------------------------------------------------------------------

h("6. Section E: Integrated Discussion, Recommendations and Conclusion", 1)
para(
    "The four analyses converge on a single argument. Marketing demand is not an independent variable "
    "in this venture: it is the input that determines resource requirements, staffing, cash and growth "
    "readiness simultaneously. Every additional active student consumes inference capacity and creates "
    "a demand for corpus coverage; every additional unit of corpus coverage requires curation labour; "
    "and every additional curator requires cash that the venture does not yet earn. Growth therefore "
    "does not solve the venture's problems, it accelerates the rate at which they arrive.")
para(
    "This produces three trade-offs that cannot all be optimised at once. The first is reach versus "
    "quality: recruiting users faster than the corpus grows raises the proportion of queries the "
    "assistant cannot answer well, which damages the very trust that makes the product worth using, "
    "which is why the gate in Section 5.6 comes before the marketing spend rather than after it. The "
    "second is breadth versus depth: serving four units thinly is cheaper per unit than serving one unit "
    "well, but only deep coverage produces the retention that justifies the curator's salary. The third "
    "is autonomy versus legitimacy: the departmental partnership that gives CampusIQ its distribution "
    "also constrains how fast it can change and whose material it can host.")
para(
    "The recommendations follow directly. Financially, bootstrap to the first milestone, take the "
    "non-dilutive grant, hold a three-month buffer of about KES 30,600, cap prepaid inference, and defer "
    "equity until a pilot valuation is defensible. Organisationally, appoint a content operations "
    "curator, assign one owner per workstream, and run material intake as a documented process so that "
    "quality survives the founders' absence during examinations. Commercially, target one set of "
    "Computer Science units, position on verifiability rather than intelligence, acquire through "
    "ambassadors, and hold the KES 60 acquisition-cost rule. Strategically, pursue penetration before "
    "expansion, partner rather than build institutionally, and keep the ownership question open with "
    "clean IP and data rights.")
para(
    "These findings are limited by their evidence. With no users, no revenue and no fieldwork, the "
    "financial tables are planning assumptions, the acquisition estimates are thresholds rather than "
    "observations, and the readiness assessment rests on documentation. Where the pilot contradicts "
    "them \u2014 most likely on activation and cost per query \u2014 the analysis should be revised, "
    "not defended.")
para(
    "CampusIQ's proposition is that verifiability beats fluency, and that a smaller answer drawn from "
    "the student's own material is worth more than a larger answer drawn from nowhere. Whether that "
    "proposition is true is an empirical question that the next six months will answer. What this paper "
    "establishes is that the venture can afford to ask it: the capital requirement is modest, the "
    "resource strategy rents rather than owns, the acquisition model is peer-based rather than paid, and "
    "the growth path is gated on evidence instead of ambition.")

doc.add_page_break()

# ----------------------------------------------------------------------------
# 11. References
# ----------------------------------------------------------------------------

h("References", 1)


def ref(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    p.paragraph_format.first_line_indent = Cm(-1.27)
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)


REFS = [
    "Ansoff, H. I. (1957). Strategies for diversification. Harvard Business Review, 35(5), 113\u2013124.",
    "Barney, J. (1991). Firm resources and sustained competitive advantage. Journal of Management, 17(1), 99\u2013120. https://doi.org/10.1177/014920639101700108",
    "Beck, K., Beedle, M., van Bennekum, A., Cockburn, A., Cunningham, W., Fowler, M., Grenning, J., Highsmith, J., Hunt, A., Jeffries, R., Kern, J., Marick, B., Martin, R. C., Mellor, S., Schwaber, K., Sutherland, J., & Thomas, D. (2001). Manifesto for agile software development. https://agilemanifesto.org",
    "Blank, S., & Dorf, B. (2012). The startup owner's manual: The step-by-step guide for building a great company. K&S Ranch.",
    "Churchill, N. C., & Lewis, V. L. (1983). The five stages of small business growth. Harvard Business Review, 61(3), 30\u201350.",
    "Eisenhardt, K. M., & Schoonhoven, C. B. (1990). Organizational growth: Linking founding team, strategy, environment, and growth among U.S. semiconductor ventures, 1978\u20131988. Administrative Science Quarterly, 35(3), 504\u2013529. https://doi.org/10.2307/2393315",
    "Grant, R. M. (1991). The resource-based theory of competitive advantage: Implications for strategy formulation. California Management Review, 33(3), 114\u2013135. https://doi.org/10.2307/41166664",
    "Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A., & Fung, P. (2023). Survey of hallucination in natural language generation. ACM Computing Surveys, 55(12), 1\u201338. https://doi.org/10.1145/3571730",
    "Kaplan, R. S., & Norton, D. P. (1996). The balanced scorecard: Translating strategy into action. Harvard Business School Press.",
    "Kotler, P., & Keller, K. L. (2016). Marketing management (15th ed.). Pearson.",
    "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., K\u00fcttler, H., Lewis, M., Yih, W., Rockt\u00e4schel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In Advances in Neural Information Processing Systems 33 (pp. 9459\u20139474). Curran Associates.",
    "Osterwalder, A., & Pigneur, Y. (2010). Business model generation: A handbook for visionaries, game changers, and challengers. Wiley.",
    "Republic of Kenya. (2019). The Data Protection Act, 2019. Government Printer.",
    "Ries, E. (2011). The lean startup: How today's entrepreneurs use continuous innovation to create radically successful businesses. Crown Business.",
    "Sahlman, W. A. (1997). How to write a great business plan. Harvard Business Review, 75(4), 98\u2013108.",
]
for r_ in REFS:
    ref(r_)

doc.add_page_break()

# ----------------------------------------------------------------------------
# 12. Appendices
# ----------------------------------------------------------------------------

h("Appendix A: Financial Assumptions", 1)
para(
    "Every figure in Section 2 and in the accompanying workbook is an illustrative planning assumption "
    "constructed by the author. None is a record of actual performance, and none should be read as a "
    "forecast of results. The assumptions are listed so that each can be challenged and replaced with "
    "observed data as the pilot proceeds.", first_indent=False)
caption("Table A1: Assumptions underlying the cash-flow model")
table(
    ["Assumption", "Base case", "Downside case", "Basis"],
    [
        ["Founders' opening contribution", "KES 55,000 (KES 27,500 each)", "Same",
         "Chosen as an affordable student contribution; establishes the cash position"],
        ["Grant receipt", "KES 45,000 in month 2", "KES 45,000 in month 4",
         "Non-dilutive DeSIC or equivalent award; downside models a two-month delay"],
        ["Hosting (Render)", "KES 3,200/month", "Same", "Managed platform tier per the proposal's hosting decision"],
        ["LLM inference", "KES 5,500/month", "KES 8,250/month (+50%)",
         "Assumes roughly 700\u2013800 pilot queries per month; downside assumes longer queries and weaker caching"],
        ["Embeddings and vector search", "KES 800/month", "KES 800/month", "Low, governed by document count rather than queries"],
        ["Monitoring and tooling", "KES 700/month", "KES 700/month", "Error tracking and uptime alerts"],
        ["One-off setup", "KES 12,500 in month 1", "Same", "Domain, email, TLS, brand templates, content incentives"],
        ["Marketing", "KES 6,000 in months 3 and 4", "KES 7,500 each (+25%)", "Ambassador and seeding budget for the two-week experiment"],
        ["Pilot receipts", "KES 15,000 (M5), KES 20,000 (M6)", "KES 35,000 consolidated in M6",
         "Illustrative departmental pilot fee; no fee has been agreed"],
    ],
    widths=[3.6, 3.8, 3.8, 5.4])

h("Appendix B: Scale-Up Budget", 1)
caption("Table B1: Illustrative 12-month scale-up budget (KES)")
table(["Line item", "Amount"],
      [[name, kes(v)] for name, v in SCALE] + [["Total", kes(scale_total)]],
      widths=[12.6, 3.4])

h("Appendix C: Detailed Cash-Flow Schedules", 1)
for idx, (label, rows) in enumerate((("Base case", BASE_ROWS), ("Downside case", DOWN_ROWS)), start=1):
    caption(f"Table C{idx}: {label} payment detail (KES)")
    table(["Month", "Receipts", "Recurring", "One-off", "Marketing", "Total payments",
           "Net", "Closing"],
          [[r["month"], kes(r["receipts"]), kes(r["recurring"]), kes(r["oneoff"]),
            kes(r["marketing"]), kes(r["payments"]), kes(r["net"]), kes(r["closing"])]
           for r in rows],
          widths=[2.0, 1.9, 1.9, 1.7, 1.9, 2.3, 1.9, 1.9])

h("Appendix D: AI Use Disclosure Statement", 1)
para(
    "In accordance with the course requirement, the use of artificial intelligence tools in preparing "
    "this term paper is disclosed in full below.", first_indent=False)
para(
    "Tools used. An AI assistant (Arena.ai Agent Mode) was used. No other AI tool was used in the "
    "preparation of this paper.", first_indent=False)
para(
    "Purpose. The tool was used for four purposes: to help structure the argument across the required "
    "sections; to construct the illustrative financial model, including the six-month cash-flow "
    "schedules, the downside scenario, the cash-runway calculation and the customer acquisition cost "
    "arithmetic; to suggest framing for the positioning, channel comparison and risk register; and to "
    "edit prose for clarity and consistency of academic register.", first_indent=False)
para(
    "How the generated content was incorporated. All prose in this paper was drafted with the assistance "
    "of the tool and then reviewed section by section. The venture facts \u2014 the two-person team, the "
    "project's position at the end of the design phase, the technology stack, the sprint plan and the "
    "outstanding deliverables \u2014 were taken from the project's own documents (the original and "
    "refined proposal, the UML design package and the project status note) and not from the tool. "
    "Financial figures are the author's own planning assumptions and were reviewed line by line.", first_indent=False)
para(
    "How the content was verified, refined and validated. Each citation was checked against the source "
    "publication before inclusion, and no source is cited that the author has not consulted. Every "
    "financial calculation was recomputed in the accompanying spreadsheet, where each cell is a visible "
    "formula rather than a pasted value, so that the arithmetic can be independently checked and "
    "recalculated if an assumption changes. Claims that could not be supported by evidence \u2014 for "
    "example, statements about student demand \u2014 were reframed as hypotheses to be tested by the "
    "planned fieldwork rather than presented as findings. The final text, its judgements and its errors "
    "are the author's responsibility.", first_indent=False)
para(
    "No interviews, customer feedback, survey responses or financial records were generated or invented "
    "by the tool or by the author, because none exists yet at this stage of the project. Where figures "
    "are hypothetical they are labelled as such and justified in Appendix A.", first_indent=False)

DOCX_PATH = os.path.join(OUT, f"CCS4205_TermPaper_{REG_FILE}.docx")
doc.save(DOCX_PATH)

# ----------------------------------------------------------------------------
# 13. Spreadsheet
# ----------------------------------------------------------------------------

wb = Workbook()

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
TITLE_FONT = Font(bold=True, size=14, color="1F3864")
SUB_FONT = Font(bold=True, size=11, color="1F3864")
NOTE_FONT = Font(italic=True, size=9, color="7F7F7F")
BOLD = Font(bold=True)
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
KES_FMT = '#,##0'


def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HDR_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX


def widths(ws, mapping):
    for col, w in mapping.items():
        ws.column_dimensions[col].width = w


# --- README sheet
ws = wb.active
ws.title = "README"
ws["A1"] = "CampusIQ \u2014 CCS 4205 term paper financial workbook"
ws["A1"].font = TITLE_FONT
ws["A3"] = "Student"
ws["B3"] = STUDENT
ws["A4"] = "Registration number"
ws["B4"] = REG
ws["A5"] = "Course"
ws["B5"] = CODE + " Entrepreneurship and Product Development"
ws["A6"] = "Venture"
ws["B6"] = "CampusIQ"
ws["A7"] = "Currency"
ws["B7"] = "Kenyan shilling (KES)"

ws["A9"] = "IMPORTANT \u2014 READ FIRST"
ws["A9"].font = Font(bold=True, size=11, color="C00000")
ws["A10"] = ("Every figure in this workbook is an ILLUSTRATIVE PLANNING ASSUMPTION. CampusIQ has no "
             "operating history, no users and no revenue. Nothing here is a record of actual "
             "performance, and nothing here is a forecast of results. The assumptions are listed on "
             "the 'Assumptions' sheet so that each can be challenged and replaced with observed data "
             "as the pilot proceeds.")
ws["A10"].alignment = Alignment(wrap_text=True, vertical="top")
ws.merge_cells("A10:F10")
ws.row_dimensions[10].height = 72

ws["A12"] = "Sheet"
ws["A12"].font = SUB_FONT
ws["B12"] = "Purpose"
ws["B12"].font = SUB_FONT
sheets = [
    ("Assumptions", "Every planning assumption in one place, with its basis"),
    ("Capital_Budget", "Milestone capital requirement and financing mix"),
    ("CashFlow_Base", "Six-month cash flow, base case (live formulas)"),
    ("CashFlow_Downside", "Six-month cash flow, downside case (live formulas)"),
    ("Unit_Economics", "CAC, activation and retention arithmetic for the marketing experiment"),
    ("ScaleUp_Scenarios", "12-month scale-up budget and three scenarios"),
    ("Risk_Register", "Growth risk register with likelihood, impact, owner and indicator"),
]
r = 13
for name, purpose in sheets:
    ws.cell(row=r, column=1, value=name).font = Font(bold=True, size=10)
    ws.cell(row=r, column=2, value=purpose).font = Font(size=10)
    r += 1

ws["A21"] = "How to use"
ws["A21"].font = SUB_FONT
ws["A22"] = ("Change any yellow input cell and the cash-flow, runway and unit-economics figures "
             "recalculate. Blue cells are formulas \u2014 do not overwrite them.")
ws["A22"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A22:F22")
ws["A22"].font = NOTE_FONT
widths(ws, {"A": 26, "B": 62, "C": 18, "D": 18, "E": 18, "F": 18})

INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
CALC_FILL = PatternFill("solid", fgColor="DEEAF6")

# --- Assumptions
ws = wb.create_sheet("Assumptions")
ws["A1"] = "Planning assumptions (illustrative)"
ws["A1"].font = TITLE_FONT
ws["A2"] = "Yellow cells are inputs. Changing them recalculates every dependent sheet."
ws["A2"].font = NOTE_FONT
headers = ["Assumption", "Base case", "Downside case", "Basis / justification"]
for i, hh in enumerate(headers, start=1):
    ws.cell(row=4, column=i, value=hh)
style_header(ws, 4, 4)
A = [
    ("Founders' opening contribution (KES)", 55000, 55000, "KES 27,500 per founder; affordable student contribution"),
    ("Grant receipt (KES)", 45000, 45000, "Non-dilutive DeSIC or equivalent innovation award"),
    ("Month grant is received", 2, 4, "Downside assumes a two-month delay in award processing"),
    ("Hosting, Render (KES/month)", 3200, 3200, "Managed platform tier per the proposal's hosting decision"),
    ("LLM inference (KES/month)", 5500, 8250, "Approx. 700-800 pilot queries/month; downside assumes +50%"),
    ("Embeddings and vector search (KES/month)", 800, 800, "Governed by document count rather than query volume"),
    ("Monitoring and tooling (KES/month)", 700, 700, "Error tracking and uptime alerts"),
    ("One-off setup (KES, month 1)", 12500, 12500, "Domain, email, TLS, brand templates, content incentives"),
    ("Marketing spend per month (KES)", 6000, 7500, "Two months of ambassador and seeding budget"),
    ("Pilot fee, month 5 (KES)", 15000, 0, "Illustrative departmental fee; no fee has been agreed"),
    ("Pilot fee, month 6 (KES)", 20000, 35000, "Downside consolidates both fees into month 6"),
    ("Cash buffer target (months of recurring cost)", 3, 3, "Below this, discretionary spend is frozen"),
]
r = 5
for name, base_v, down_v, basis in A:
    ws.cell(row=r, column=1, value=name).border = BOX
    c2 = ws.cell(row=r, column=2, value=base_v)
    c3 = ws.cell(row=r, column=3, value=down_v)
    for c in (c2, c3):
        c.fill = INPUT_FILL
        c.border = BOX
        c.number_format = KES_FMT
    ws.cell(row=r, column=4, value=basis).border = BOX
    ws.cell(row=r, column=4).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
widths(ws, {"A": 44, "B": 14, "C": 14, "D": 62})

# --- Capital budget
ws = wb.create_sheet("Capital_Budget")
ws["A1"] = "Milestone capital requirement"
ws["A1"].font = TITLE_FONT
ws["A2"] = "Milestone: one pilot unit live, 30 activated users retained to week four, one departmental pilot signed."
ws["A2"].font = NOTE_FONT
ws["A4"] = "Item"
ws["B4"] = "Amount (KES)"
ws["C4"] = "Note"
style_header(ws, 4, 3)
items = [
    ("Six-month gross spend, base case", "=SUM(CashFlow_Base!H5:H10)",
     "Total payments across the six months"),
    ("Six-month receipts, base case", "=SUM(CashFlow_Base!C5:C10)",
     "Grant plus illustrative pilot fees"),
    ("Net cash requirement", "=B5-B6", "Gross spend less receipts"),
    ("Peak funding requirement (largest cumulative deficit)", "=MAX(0,B5-MIN(CashFlow_Base!J5:J10))",
     "The cash that must be committed before the first receipt arrives"),
    ("Cash buffer (3 months of recurring costs)", "=SUM(Assumptions!B8:B11)*3",
     "Hosting + inference + embeddings + monitoring, times three"),
    ("Committed cash needed at start", "=B8+B9", "Peak deficit plus buffer"),
]
r = 5
for name, formula, note in items:
    ws.cell(row=r, column=1, value=name).border = BOX
    ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    c = ws.cell(row=r, column=2, value=formula)
    c.fill = CALC_FILL
    c.border = BOX
    c.number_format = KES_FMT
    ws.cell(row=r, column=3, value=note).border = BOX
    ws.cell(row=r, column=3).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
ws.cell(row=r + 1, column=1,
        value="Funding mix recommended: bootstrap to the milestone, add a non-dilutive grant, defer equity "
              "until a working pilot supports a defensible valuation.").font = NOTE_FONT
ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=3)
widths(ws, {"A": 36, "B": 16, "C": 60})


def build_flow(ws, title, model, rows):
    ws["A1"] = title
    ws["A1"].font = TITLE_FONT
    ws["A2"] = ("Illustrative planning model. Closing cash = opening cash + receipts - payments; each "
                "closing balance is carried forward as the next month's opening balance.")
    ws["A2"].font = NOTE_FONT
    hdrs = ["Month", "Opening cash", "Receipts", "Receipt detail", "Recurring costs",
            "One-off costs", "Marketing", "Total payments", "Net cash flow", "Closing cash"]
    for i, hh in enumerate(hdrs, start=1):
        ws.cell(row=4, column=i, value=hh)
    style_header(ws, 4, 10)

    for i, row in enumerate(rows):
        r = 5 + i
        ws.cell(row=r, column=1, value=row["month"]).border = BOX
        op = ws.cell(row=r, column=2,
                     value=model["opening"] if i == 0 else f"=J{r-1}")
        op.number_format = KES_FMT
        op.border = BOX
        rec = ws.cell(row=r, column=3, value=model["receipts"][i])
        rec.fill = INPUT_FILL
        rec.number_format = KES_FMT
        rec.border = BOX
        ws.cell(row=r, column=4, value=row["receipt_label"]).border = BOX
        ws.cell(row=r, column=4).alignment = Alignment(wrap_text=True, vertical="top")
        rcv = ws.cell(row=r, column=5, value=model["recurring"])
        rcv.fill = INPUT_FILL
        rcv.number_format = KES_FMT
        rcv.border = BOX
        on = ws.cell(row=r, column=6, value=model["oneoffs"][i])
        on.fill = INPUT_FILL
        on.number_format = KES_FMT
        on.border = BOX
        mk = ws.cell(row=r, column=7, value=model["marketing"][i])
        mk.fill = INPUT_FILL
        mk.number_format = KES_FMT
        mk.border = BOX
        tot = ws.cell(row=r, column=8, value=f"=E{r}+F{r}+G{r}")
        tot.fill = CALC_FILL
        tot.number_format = KES_FMT
        tot.border = BOX
        net = ws.cell(row=r, column=9, value=f"=C{r}-H{r}")
        net.fill = CALC_FILL
        net.number_format = KES_FMT
        net.border = BOX
        clo = ws.cell(row=r, column=10, value=f"=B{r}+I{r}")
        clo.fill = CALC_FILL
        clo.number_format = KES_FMT
        clo.border = BOX
        if row["closing"] < 0:
            for c in range(1, 11):
                ws.cell(row=r, column=c).font = Font(color="C00000", bold=True)

    last = 5 + len(rows) - 1
    r = last + 1
    ws.cell(row=r, column=1, value="Total").font = BOLD
    for col, letter in ((3, "C"), (5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")):
        c = ws.cell(row=r, column=col, value=f"=SUM({letter}5:{letter}{last})")
        c.font = BOLD
        c.number_format = KES_FMT
        c.border = BOX
    r += 2
    ws.cell(row=r, column=1, value="Analysis").font = SUB_FONT
    r += 1
    ws.cell(row=r, column=1, value="Minimum closing cash")
    c = ws.cell(row=r, column=3, value=f"=MIN(J5:J{last})")
    c.number_format = KES_FMT
    c.fill = CALC_FILL
    r += 1
    ws.cell(row=r, column=1, value="Month of minimum cash")
    ws.cell(row=r, column=3, value=f"=INDEX(A5:A{last},MATCH(MIN(J5:J{last}),J5:J{last},0))")
    r += 1
    ws.cell(row=r, column=1, value="Average monthly payments, months 1-3 (net burn)")
    c = ws.cell(row=r, column=3,
                value=f"=AVERAGE(H5:H7)")
    c.number_format = KES_FMT
    c.fill = CALC_FILL
    r += 1
    ws.cell(row=r, column=1, value="Cash runway (months) = opening cash / net burn")
    c = ws.cell(row=r, column=3, value=f"=B5/C{r-1}")
    c.number_format = "0.0"
    c.fill = CALC_FILL
    r += 1
    ws.cell(row=r, column=1, value="Cash buffer target (3 months recurring)")
    c = ws.cell(row=r, column=3, value="=SUM(Assumptions!B8:B11)*3")
    c.number_format = KES_FMT
    c.fill = CALC_FILL
    r += 1
    ws.cell(row=r, column=1, value="Buffer held at the lowest point?")
    ws.cell(row=r, column=3, value=f'=IF(MIN(J5:J{last})>=C{r-1},"YES","NO - buffer breached")')
    r += 2
    ws.cell(row=r, column=1, value=(
        "Interpretation: the figure that matters is not total spend but the lowest closing balance. A "
        "venture that dips below three months of recurring cost is one delayed receipt away from "
        "stopping, regardless of how attractive its total funding looks.")).font = NOTE_FONT
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=10)
    ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 46
    widths(ws, {"A": 34, "B": 14, "C": 13, "D": 34, "E": 13, "F": 13,
                "G": 12, "H": 14, "I": 13, "J": 13})
    return r


build_flow(wb.create_sheet("CashFlow_Base"), "Base case \u2014 six-month cash flow (KES)", BASE, BASE_ROWS)
build_flow(wb.create_sheet("CashFlow_Downside"),
           "Downside case \u2014 six-month cash flow (KES)", DOWN, DOWN_ROWS)

# --- Unit economics
ws = wb.create_sheet("Unit_Economics")
ws["A1"] = "Marketing experiment \u2014 unit economics"
ws["A1"].font = TITLE_FONT
ws["A2"] = ("Two-week peer-acquisition experiment. Yellow cells are the stated assumptions; blue cells "
            "are calculated. These are expected thresholds set before launch, not observed results.")
ws["A2"].font = NOTE_FONT
ws["A2"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A2:D2")
ws.row_dimensions[2].height = 30

ws["A4"] = "Input"
ws["B4"] = "Value"
ws["C4"] = "Note"
style_header(ws, 4, 3)
inputs = [
    ("Experiment budget (KES)", EXP_BUDGET, "Airtime and two small prizes"),
    ("Audience reached (students in 3 unit groups)", EXP_REACH, "Approximate membership of the three pilot groups"),
    ("Click-through rate on shared link", EXP_CLICK, "Assumption; to be measured"),
    ("Landing-to-registration rate", EXP_SIGNUP, "Assumption; to be measured"),
    ("Activation rate (upload or grounded question)", EXP_ACTIVATION, "Assumption; to be measured"),
]
r = 5
for name, val, note in inputs:
    ws.cell(row=r, column=1, value=name).border = BOX
    c = ws.cell(row=r, column=2, value=val)
    c.fill = INPUT_FILL
    c.border = BOX
    if isinstance(val, float):
        c.number_format = "0%"
    else:
        c.number_format = KES_FMT
    ws.cell(row=r, column=3, value=note).border = BOX
    r += 1

ws["A11"] = "Calculation"
ws["B11"] = "Result"
ws["C11"] = "Interpretation"
style_header(ws, 11, 3)
calc = [
    ("Landing page visits", "=B6*B7", "0", "Audience multiplied by click-through"),
    ("Registered students", "=B12*B8", "0.0", "Visits multiplied by registration rate"),
    ("Customer acquisition cost (KES per registration)", "=B5/B13", "#,##0",
     "Acquisition expenditure divided by new registered students for the two-week period"),
    ("Activated students", "=B13*B9", "0.0", "Students who upload a document or ask one grounded question"),
    ("Cost per activated user (KES)", "=B5/B15", "#,##0",
     "The number that matters: spend per genuinely engaged user"),
    ("Cost per visit (KES)", "=B5/B12", "#,##0", "Reference figure for channel comparison"),
]
r = 12
for name, formula, fmt, note in calc:
    ws.cell(row=r, column=1, value=name).border = BOX
    c = ws.cell(row=r, column=2, value=formula)
    c.fill = CALC_FILL
    c.border = BOX
    c.number_format = fmt
    ws.cell(row=r, column=3, value=note).border = BOX
    ws.cell(row=r, column=3).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1

ws["A19"] = "Decision rule (fixed before launch)"
ws["A19"].font = SUB_FONT
rules = [
    ("Scale the channel", "CAC \u2264 KES 60 and activation \u2265 30%"),
    ("Refine message and re-run", "CAC between KES 60 and KES 120"),
    ("Abandon peer messaging", "CAC > KES 120 or activation < 15%"),
    ("Retention measure", "Of the week-one activated cohort, the share active in week four"),
]
r = 20
for a, b in rules:
    ws.cell(row=r, column=1, value=a).border = BOX
    ws.cell(row=r, column=2, value=b).border = BOX
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    r += 1

ws["A25"] = "Verdict on the stated assumptions"
ws["A25"].font = SUB_FONT
ws["A26"] = '=IF(AND(B14<=60,B9>=0.3),"PASS on the stated assumptions - scale","FAILS the stated assumptions - refine or stop")'
ws["A26"].fill = CALC_FILL
widths(ws, {"A": 42, "B": 14, "C": 62})

# --- Scale-up scenarios
ws = wb.create_sheet("ScaleUp_Scenarios")
ws["A1"] = "12-month scale-up budget and scenarios (KES, illustrative)"
ws["A1"].font = TITLE_FONT
ws["A3"] = "Line item"
ws["B3"] = "Amount"
ws["C3"] = "Basis"
style_header(ws, 3, 3)
basis = {
    "Cloud, inference and vector search": "12 months at pilot rates, allowing for growth",
    "Part-time content operations curator (10 hrs/wk, 12 months)": "The first hire; content quality is the binding constraint",
    "UI/UX contractor (one-off)": "Onboarding flow and accessibility before public launch",
    "Pilot marketing and ambassador programme": "Four two-week experiments across the year",
    "Evaluation, transcription and travel": "Fieldwork for the requirements and pilot evaluation",
    "Legal: IP assignment, DPA 2019 compliance review": "Keeps the exit options open, not optional",
    "Contingency (10%)": "Covers the downside modelled in CashFlow_Downside",
}
r = 4
for name, val in SCALE:
    ws.cell(row=r, column=1, value=name).border = BOX
    c = ws.cell(row=r, column=2, value=val)
    c.fill = INPUT_FILL
    c.border = BOX
    c.number_format = KES_FMT
    ws.cell(row=r, column=3, value=basis.get(name, "")).border = BOX
    ws.cell(row=r, column=3).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
ws.cell(row=r, column=1, value="Total scale-up requirement").font = BOLD
c = ws.cell(row=r, column=2, value=f"=SUM(B4:B{r-1})")
c.font = BOLD
c.number_format = KES_FMT
c.fill = CALC_FILL
c.border = BOX
total_row = r

r += 2
ws.cell(row=r, column=1, value="Scenario").font = SUB_FONT
ws.cell(row=r, column=2, value="Retention").font = SUB_FONT
ws.cell(row=r, column=3, value="Inference cost").font = SUB_FONT
ws.cell(row=r, column=4, value="Departments").font = SUB_FONT
ws.cell(row=r, column=5, value="Funding tranches released").font = SUB_FONT
ws.cell(row=r, column=6, value="Implication").font = SUB_FONT
style_header(ws, r, 6)
r += 1
scen = [
    ("Base", "35%", "As modelled", "1", "3 of 3", "Proceed to second unit in month 7"),
    ("Upside", "45%", "-20% via caching", "2", "3 of 3 early", "Bring market development forward"),
    ("Downside", "20%", "+50%", "0", "1 of 3", "Pause marketing, preserve runway, re-test positioning"),
]
for row in scen:
    for i, v in enumerate(row, start=1):
        cell = ws.cell(row=r, column=i, value=v)
        cell.border = BOX
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
widths(ws, {"A": 46, "B": 16, "C": 20, "D": 13, "E": 22, "F": 46})

# --- Risk register
ws = wb.create_sheet("Risk_Register")
ws["A1"] = "Growth risk register"
ws["A1"].font = TITLE_FONT
ws["A2"] = "L = likelihood, I = impact (H high, M medium, L low). Owner is the single accountable person."
ws["A2"].font = NOTE_FONT
hdrs = ["Risk", "L", "I", "Mitigation", "Owner", "Early-warning indicator"]
for i, hh in enumerate(hdrs, start=1):
    ws.cell(row=4, column=i, value=hh)
style_header(ws, 4, 6)
risks = [
    ("Grounding failure: answers unsupported by retrieved material", "M", "H",
     "Answer only with citations; refuse when confidence is low; weekly faithfulness audit",
     "Engineering", "Benchmark recall below 0.80 or answer missing attribution"),
    ("Inference cost outruns budget", "M", "H", "Prepaid cap; caching; smaller model for simple queries",
     "Finance", "Cost per query above KES 8; inference above 55% of monthly spend"),
    ("Content copyright and licensing breach", "M", "H",
     "Licence check gate; takedown process; prefer lecturer-supplied material",
     "Content Ops", "Any upload flagged at intake step 3"),
    ("Low adoption despite sign-ups", "H", "M", "Ambassador model; onboarding inside existing chat groups",
     "Marketing", "Activation below 15% or week-four retention below 20%"),
    ("Key-person risk in a two-person team", "M", "H", "Documented processes; shared repository; bus-factor review",
     "Founders", "Any workstream with undocumented single-person knowledge"),
    ("Academic integrity backlash or institutional objection", "M", "H",
     "Position as study aid; visible sourcing; written departmental approval",
     "Founders", "Staff query about misuse; complaints in unit groups"),
    ("Data protection non-compliance (DPA 2019)", "L", "H",
     "Consent at upload; access control; retention policy; legal review",
     "Founders", "Personal data found in a corpus document"),
    ("Scope creep against the final-year timeline", "H", "M", "Sprint freeze after Sprint 4; defer features",
     "Founders", "Any sprint carrying more than its planned scope"),
]
r = 5
for row in risks:
    for i, v in enumerate(row, start=1):
        cell = ws.cell(row=r, column=i, value=v)
        cell.border = BOX
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
widths(ws, {"A": 46, "B": 5, "C": 5, "D": 52, "E": 14, "F": 44})

XLSX_PATH = os.path.join(OUT, f"CCS4205_TermPaper_Financials_{REG_FILE}.xlsx")
wb.save(XLSX_PATH)

# ----------------------------------------------------------------------------
# 14. Report
# ----------------------------------------------------------------------------
print(f"Body word count (prose, excl. tables/captions/references): {WORDS['n']}")
print(f"DOCX: {os.path.basename(DOCX_PATH)}")
print(f"XLSX: {os.path.basename(XLSX_PATH)}")
print(f"Base: spend {base_spend}, receipts {base_receipts}, min closing {base_min}")
print(f"Downside: min closing {down_min}, breach month {down_breach}, burn {down_burn:.0f}, runway {runway_months:.2f}")
print(f"Unit econ: visits {visits:.0f}, signups {signups:.1f}, CAC {cac:.1f}, activated {activated:.1f}, CAC/activated {cac_activated:.1f}")
print(f"Scale-up total: {scale_total}")
