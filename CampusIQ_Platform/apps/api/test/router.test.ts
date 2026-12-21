import assert from "node:assert/strict";
import { appRouter } from "../src/router.js";
import { generateGroundedAnswer } from "../src/ai/ollama.js";
import { isAllowedInstitutionalEmail } from "../src/auth.js";
import { assertProductionConfiguration } from "../src/db/client.js";

const caller = appRouter.createCaller({ user: null });

assert(isAllowedInstitutionalEmail("Student@students.dkut.ac.ke", ["dkut.ac.ke", "students.dkut.ac.ke"]));
assert(!isAllowedInstitutionalEmail("student@notdkut.ac.ke", ["dkut.ac.ke", "students.dkut.ac.ke"]));
assert(!isAllowedInstitutionalEmail("not-an-email", ["dkut.ac.ke"]));

const courses = await caller.listCourses();
assert.equal(courses.length, 3);
assert(courses.every((course) => course.id.startsWith("cs-")));
await assert.rejects(() => caller.getMySession(), { code: "UNAUTHORIZED" });
const signedInCaller = appRouter.createCaller({ user: { id: "synthetic-auth-user", email: "test@students.dkut.ac.ke" } });
assert.deepEqual(await signedInCaller.getMySession(), { userId: "synthetic-auth-user" });

const originalMode = process.env.APP_MODE;
const originalDatabaseUrl = process.env.DATABASE_URL;
process.env.APP_MODE = "production";
delete process.env.DATABASE_URL;
assert.deepEqual(await caller.systemStatus(), {
  mode: "production",
  authConfigured: false,
  databaseConfigured: false,
  message: "Production mode is active. Access requires institutional sign-in and course enrolment.",
});
assert.throws(() => assertProductionConfiguration(), /DATABASE_URL/);
const productionAssistant = appRouter.createCaller({ user: { id: "synthetic-auth-user", email: "test@students.dkut.ac.ke" } });
await assert.rejects(() => productionAssistant.askAssistant({ courseId: "course-uuid", question: "A private test question" }), { code: "PRECONDITION_FAILED" });
if (originalMode === undefined) delete process.env.APP_MODE; else process.env.APP_MODE = originalMode;
if (originalDatabaseUrl === undefined) delete process.env.DATABASE_URL; else process.env.DATABASE_URL = originalDatabaseUrl;

const resources = await caller.listResources({ courseId: "cs-301", search: "normalization" });
assert.equal(resources.length, 1);
assert.equal(resources[0]?.trust, "Verified");

const assistant = await caller.askAssistant({ courseId: "cs-301", question: "Explain normalization" });
assert.equal(assistant.mode, "demo");
assert.deepEqual(assistant.citations, []);
assert.match(assistant.answer, /not connected yet/i);

const noEvidence = await generateGroundedAnswer("Explain the topic", []);
assert.equal(noEvidence.status, "abstained");
assert.deepEqual(noEvidence.sourceIds, []);

console.log("Demo API tests passed: course list, search and transparent assistant stub.");
