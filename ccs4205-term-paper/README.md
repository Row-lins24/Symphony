# CCS 4205 Term Paper — CampusIQ (individual)

Built from Dr George Musumba's brief, *CCS 4205 Weeks 11–14 Term Paper* (PDF attached to his
17 December 2026 email), and grounded in your own CampusIQ documents in Google Drive.

## Files

| File | What it is |
|---|---|
| `CCS4205_TermPaper_REGISTRATIONNUMBER.docx` | The report. Editable Word, Times New Roman 12 pt, 1.5 line spacing, numbered pages, APA 7th. |
| `CCS4205_TermPaper_Financials_REGISTRATIONNUMBER.xlsx` | The required editable spreadsheet. 8 sheets, live formulas. |
| `build_paper.py` | The generator. Edit and re-run if you want to regenerate. |

## DO THESE FOUR THINGS BEFORE YOU SUBMIT

1. **Rename both files** and replace the placeholder in the title page.
   The brief says the report must be named `CCS4205_TermPaper_<RegistrationNumber>.docx`.
   Find-and-replace `REGISTRATIONNUMBER` with your actual registration number in both filenames
   and on the title page (your reg. number is not anywhere in your Gmail or Drive, so I could not
   fill it in for you).

2. **Read it end to end, and change what is not yours.** The paper is written in the first person
   about your venture, but the judgements are mine. Replace any recommendation you would not
   defend in a viva. Section comments in yellow in Word are not included — add your own notes as
   you go.

3. **Check every reference.** All 15 are real, but you must be able to say you have consulted
   them. Delete any you have not read and replace it with one you have (Week 11–14 slides count
   as course material and are cited in-text as such).

4. **Keep the AI Use Disclosure Statement (Appendix D).** The brief is explicit: *failure to
   disclose the use of AI tools results in a score of zero*. Read it and make it accurate for
   your actual workflow — if you also used another tool (Grammarly, a paraphraser, Copilot in
   Word), add it. If you rewrite sections yourself, say so.

## Submission

- **Deadline:** on or before **Tuesday 5 January 2027**
- **To:** `george.musumba@hotmail.com` (note: *hotmail*, not the dkut.ac.ke address he sends from)
- **Attach:** the .docx **and** the .xlsx

## What the paper actually argues

CampusIQ is pre-implementation: design complete, nothing built, no users, no revenue, fieldwork
not yet run. The paper treats that as a finding rather than hiding it, and every financial figure
is labelled an *illustrative planning assumption* — which is exactly what the brief permits
("use hypothetical figures only when clearly labelled and justified"; "never invent interviews,
customer feedback or financial records").

The analysis converges on three claims:

- **The binding constraint is not technology, it is the cost of grounding and of trust** — content
  acquisition, inference spend and credibility compete for the same scarce resource.
- **CampusIQ does not have a funding problem, it has a timing-and-buffer problem.** Base case never
  goes negative, but the downside case (grant two months late, inference +50%, marketing +25%) puts
  cash at **−KES 3,850 in March 2027**, roughly **2.8 months** of runway. Hence the recommendation:
  hold KES 30,600 (three months of recurring cost), cap prepaid inference, and gate marketing on the
  grant landing.
- **Growth should be gated on retrieval quality, not user numbers.** Recall@10 ≥ 0.80 before any
  expansion; penetration before market development.

## Numbers, so you can defend them

| Metric | Value |
|---|---|
| Six-month gross spend (base) | KES 85,700 |
| Six-month receipts (base) | KES 80,000 |
| Lowest closing cash (base) | KES 32,300 (Jan) — only KES 1,700 above buffer |
| Peak funding requirement | KES 22,700 (month one, before the grant) |
| Cash buffer target (3 × KES 10,200) | KES 30,600 |
| Downside trough | −KES 3,850 (March 2027) |
| Downside runway | 2.8 months |
| Marketing experiment | KES 3,000 ÷ 54.6 registrations = **CAC KES 55** |
| Cost per *activated* user | KES 183 (the number that actually matters) |
| 12-month scale-up ask | KES 544,500 |

All of these recalculate if you change a yellow cell in the workbook.

## Word count — read this

**Body text is ~3,840 words** excluding tables, references and appendices, so it sits inside the
3,000–4,000 band. Note that the **12 tables add ~1,470 words**, which Word's own counter will
include. If your lecturer counts tables, the total reads ~5,300 and you would need to cut. The
brief says "excluding references and appendices" and is silent on tables; standard practice
excludes them, but **confirm with him or a classmate who has submitted** if you want certainty.

## Deliverables map to the marking scheme

| Brief requirement | Marks | Where |
|---|---|---|
| A. Resources: prioritise; make/buy/rent/partner ×4; financing compare; 6-month cash flow + downside + runway; controls | 25 | §2, Tables 1–5 |
| B. Workforce plan; recruitment/onboarding/performance; leadership & soft skills; one repeatable process | 20 | §3, Tables 6–7 |
| C. Segments, target, positioning, value prop, brand; objective + mix + 3 channels; 2-week experiment with CAC & decision rule | 20 | §4, Table 8 |
| D. Readiness; Ansoff ×4; expansion modes; 6+ risk register; exit comparison; 12-month roadmap with gates | 25 | §5, Tables 9–12 |
| E. Synthesis, trade-offs, limitations; literature, citations, APA 7th | 10 | §6, References |
