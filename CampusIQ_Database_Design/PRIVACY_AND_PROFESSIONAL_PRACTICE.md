# CampusIQ privacy and professional-practice register

**Project team:** Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku  
**Institution:** Dedan Kimathi University of Technology  
**Supervisor:** Dr. George Musumba

**Applies to:** requirements gathering, system design, implementation, testing, deployment, AI/RAG operations, evaluation and project reporting. This is a working control register, not legal advice or a declaration of compliance. Before participant contact or production use, confirm requirements with the supervisor, university ethics route and the institution's data-protection contact.

## Principles and project decisions

1. **Ethics clearance comes first.** No student survey, interview, recording, or identifiable pilot data is collected before the required ethics approval and supervisor sign-off. Participation is voluntary and separate from grades, services and lecturer evaluation. Recruitment must not pressure students.
2. **Use data only for stated purposes.** Requirements-gathering data is for project analysis; platform data supports course learning and authorized operations. Do not reuse either set for unrelated research, marketing, model training or staff performance ranking without a separately approved purpose and consent/legal basis.
3. **Collect the minimum.** Survey instruments should not ask for names, student numbers, personal email, phone numbers or exact identifiers unless the approved research protocol demonstrates a need. Interview contact details and recordings, where approved, are stored separately from transcripts/analysis.
4. **Keep research and platform data separate.** Research survey/interview files must not be put into the CampusIQ production database or RAG corpus. Use restricted university-approved storage. Pseudonymize transcripts and keep any re-identification key separately with access limited to the approved research team.
5. **Supabase Auth is identity authority.** The R1 profile table stores only fields needed by the service. Auth credentials and provider identity remain in Supabase Auth. Do not copy access tokens, secrets, or full identity-provider payloads into application tables or logs. The browser sign-in scaffold uses session-scoped storage rather than durable local storage; this reduces persistence but does not eliminate XSS risk. Production still needs a restrictive Content Security Policy, dependency review and no unsafe HTML/script injection.
6. **Protect course membership.** A learner can access course data only with an active enrolment. Use RLS for user-scoped reads where supported and enforce authentication, membership, and role checks in every tRPC procedure. RLS is not a substitute for server authorization; service-role credentials bypass policies and must remain server-only.
7. **Protect uploaded materials.** Obtain permission/rights to upload and index materials; lecturer verification checks educational quality but does not itself grant copyright permission. Keep files private in Supabase Storage, use signed URLs, validate file type/size, scan uploads where practical, and exclude rejected/unindexed materials from RAG retrieval.
8. **Be transparent about AI.** Tell users when content is AI-generated, show retrieved sources and their page/slide anchors, and allow the assistant to abstain. It is a study aid, not an authoritative lecturer, grading decision or emergency/support service. Do not claim it is always accurate.
9. **Limit model-provider disclosure.** A RAG request may send the learner's question and selected course passages to an external model provider. Disclose the selected provider and relevant handling before pilot use; review its retention/training settings and the institution's terms. Avoid sending names, student IDs, contact data or unrelated course records. Never assume a provider's data practices without checking its current terms.
10. **Fairness and accessibility.** Test with varied years of study, device sizes and connectivity. Keep low-bandwidth paths, readable contrast, keyboard access and plain language. Report limitations and uneven participation; do not generalize a small DeKUT pilot to all Kenyan universities.
11. **Audit responsibly.** Record security-relevant events needed for investigation (who/what/when at the least necessary level). Do not log passwords, tokens, full private prompts, raw interview text or signed URLs. Restrict log access and apply a retention period approved by the university.
12. **Secure development practice.** Use least privilege, environment secrets, reviewed migrations, dependency updates, backups, access reviews and incident escalation. Never use real student records in local fixtures, screenshots, demos or source control. Test data must be synthetic.
13. **Human accountability.** Lecturer/admin decisions (verification, moderation, access changes) need an attributable audit event and a clear correction/appeal path. AI outputs must not silently make consequential decisions about students.

## Data inventory and retention decisions

Exact retention periods, data-controller/processor roles and deletion duties require institutional/ethics approval. Until approved, keep test data synthetic and research data in restricted storage; do not launch a production collection.

| Data category | Minimum use | Proposed handling / decision still required |
|---|---|---|
| Supabase Auth account | Sign-in and account security | Supabase Auth is source of truth; confirm institution-approved provider and account lifecycle. Define deletion/deactivation with university policy. |
| Application profile + role | Display identity and authorization | Store display name, avatar only if needed, role, status and timestamps. Define account/profile deletion process and role-change audit. |
| Enrolment and course records | Course-scoped access | Restrict to authorized staff and enrolled users. Preserve only as long as needed for course operations and approved academic records. |
| Uploaded resources and derived chunks | Course library and retrieval | Confirm uploader rights, lecturer review and course owner. Retain/delete according to course policy; delete derived chunks/embeddings when source is deleted or access revoked. |
| Assistant conversations, prompts, citations and feedback | User history, quality evaluation | Avoid sensitive personal content; disclose model transfer. Set user-facing history deletion and project retention window before R2 pilot; do not retain prompts indefinitely by default. |
| Operational/security logs | Reliability and incident response | Minimize content and identifiers. Set access controls and retention with supervisor/DPO before deployment. |
| Survey responses | Requirements and evaluation | Anonymous where feasible; aggregate report. No direct identifiers; keep raw exports in approved restricted storage for the ethics-approved period. |
| Interview notes/audio/contact data | Qualitative analysis | Audio only with explicit consent and approval; pseudonymize promptly, separate contact key, delete recordings after approved transcription/check period. Exact dates TBD with ethics approval. |
| Pilot metrics | Usability/adoption evaluation | Prefer aggregated/pseudonymous measures; no grading or disciplinary use; report sample limitations. |

## Lifecycle review gates

### Requirements and research
- Get ethics approval before inviting participants; use the approved information sheet and consent wording.
- Explain purpose, voluntary participation, withdrawal, recording, confidentiality limits, data location, access, retention and contact for concerns.
- Provide an accessible alternative for people who cannot use the web form; do not collect names in an anonymous survey.
- Avoid recruiting students over whom a researcher/lecturer has direct grading authority, or add safeguards approved by ethics.

### Design and implementation
- Threat-model account takeover, IDOR/cross-course access, malicious uploads, signed-URL leakage, prompt injection in uploaded material, model-provider exposure and administrator misuse.
- Keep course filtering in SQL/vector retrieval, not only in UI. Ensure the chosen course is explicitly required for each assistant request.
- Add privacy-safe logging and data deletion with the feature that creates each data category.
- Document storage location/region and subprocessors before real student data is used.

### Test and deployment
- Use synthetic fixtures; do not use real names or credentials from attachments.
- Test student/lecturer/admin authorization, inactive enrolments, rejected resources, Storage URL expiration and account deletion.
- Use separate development/test/production Supabase projects and secrets. Review RLS/grants and backup restore before pilot.
- Publish a plain-language privacy notice and AI notice before pilot enrollment.

### Evaluation and reporting
- Report methods, dates, sample counts, exclusions, limitations and failures honestly; do not fabricate responses or performance.
- Use de-identified quotations only when permitted and not readily re-identifiable; avoid naming lecturers/students without explicit approval.
- Keep results separate from grades and individual staff/student evaluation.

## Legal and institutional review

The proposal identifies Kenya's Data Protection Act, 2019 and university policy as constraints. The team must ask the university ethics route/data-protection contact to confirm the applicable lawful basis, controller/processor roles, cross-border model/storage processing, notices, rights requests, retention, breach procedures and any additional approvals. This register does not substitute for that review.

## Related technical artifacts

- R1 schema and RLS policies: `implementation/src/schema.ts`
- Supabase token validation / tRPC guards: `implementation/src/context.ts`, `trpc.ts`, `course-access.ts`
- User-token Storage download helper: `implementation/src/storage.ts` (not production-ready until bucket RLS is configured)
- R1 RLS tests: `implementation/test/r1-rls.test.ts`
- Stack decision: `ADR-001-Technology-Stack.md`
- Database implementation notes: `implementation/README.md`
