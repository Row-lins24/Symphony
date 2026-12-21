# CampusIQ team setup checklist

Project authors: Odhiambo Jerry Rowlins and Alvin Ndiritu Wanjiku. The team should coordinate account creation and keep service access under team/institution control rather than a single developer's personal account where possible.

## Team choices already recorded

- Supabase project: the team will create a team-owned project.
- Authentication direction: Supabase Auth with DeKUT institutional Google sign-in. The team says it is authorized to register the OAuth client. The project user supplied `dkut.ac.ke` and `students.dkut.ac.ke` as domain candidates; verify exact eligibility with DeKUT IT before production. The backend enforces the configured domain allowlist after Supabase validates the token; do not rely on Google's `hd` hint or a browser-only check.
- AI direction: local Ollama, preferred for cost control and keeping prompts off external model providers. The team laptop is a possible development host, but its specifications are not yet known. It is not production-ready until compute, uptime, backup and network access are confirmed. Render cannot rely on a private laptop being online.
- Course catalogue: the team will provide official course codes, titles and semester later. Current app fixtures remain synthetic.

## Still needed (non-secret information)

- Confirm with DeKUT IT that `dkut.ac.ke` and `students.dkut.ac.ke` are the correct eligible Google Workspace domains for student/staff sign-in.
- The team/institution owner who will create the Supabase project and Google OAuth client (the team has said it is authorized to register OAuth).
- Ollama laptop specs (OS, RAM, CPU/GPU/VRAM) and always-on availability; then choose chat/embedding models.
- Official pilot course code, title and semester list; which synthetic student/lecturer/admin test roles to create. Do not send real passwords or student IDs.
- DeKUT-approved storage region, retention rule, privacy contact, ethics reference and participant information sheet requirements.

## Account/service work the team must do

1. **Supabase:** create a project controlled by the team, enable `vector` only when R2 is ready, configure Auth provider/redirect URLs, create a private Storage bucket, and set database/network access. Add the values to the ignored root `.env`, then run `npm run db:migrate -w @campusiq/api` against a disposable project first. Confirm the managed `auth.users` foreign key, RLS and grants before connecting real users.
2. **Auth provider registration:** an authorized project owner registers the Google OAuth client, enables Google in Supabase Auth, and configures the exact callback URI shown in that Supabase project's Auth provider settings in Google Cloud. Add local development (`http://localhost:5173/`) and the final Vercel origin to Supabase's allowed redirect URLs. Do not guess the project callback URL or paste OAuth secrets into chat/Git.
3. **AI provider:** the account owner must choose/register the selected provider and confirm acceptable retention/training terms before sending student prompts or course materials. Store keys only in server-side environment secrets.
4. **Hosting:** create team-owned Vercel and Render projects if these services remain available under the proposal's budget/terms. Store secrets in their dashboards, not in browser variables.
5. **Institutional process:** supervisor approval, research ethics clearance and data-protection review must occur before student recruitment, real course file upload, or pilot launch.

## Secret handling

- Never send passwords, API keys, OAuth secrets, Supabase service-role keys, connection strings or student credentials through chat, source control, issue trackers or screenshots.
- Add actual local values only to ignored `.env` files. Verify `git status` does not list them before sharing code.
- Use separate test and production projects/keys. Restrict and rotate keys after suspected exposure.

## Current blocker summary

The scaffold runs in demo mode without services. It cannot authenticate a real student, persist platform data, upload real materials, or produce actual AI answers until the service and institutional steps above are completed. Demo fixture rows are synthetic examples and must not be treated as actual DeKUT course catalogue data.
