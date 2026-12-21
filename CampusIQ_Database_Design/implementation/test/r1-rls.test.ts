import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { PGlite } from "@electric-sql/pglite";

const uuid = {
  student: "10000000-0000-4000-8000-000000000001",
  lecturer: "10000000-0000-4000-8000-000000000002",
  outsider: "10000000-0000-4000-8000-000000000003",
  admin: "10000000-0000-4000-8000-000000000004",
  semester: "20000000-0000-4000-8000-000000000001",
  courseA: "30000000-0000-4000-8000-000000000001",
  courseB: "30000000-0000-4000-8000-000000000002",
  resourceVerified: "40000000-0000-4000-8000-000000000001",
  resourceUnverified: "40000000-0000-4000-8000-000000000002",
  resourceRejected: "40000000-0000-4000-8000-000000000003",
  resourceOtherCourse: "40000000-0000-4000-8000-000000000004",
};

const migrations = [
  new URL("../drizzle/0000_0001_r1_foundation.sql", import.meta.url),
  new URL("../drizzle/0001_r1_rls_and_constraints.sql", import.meta.url),
];

function splitStatements(sql: string): string[] {
  return sql
    .split("--> statement-breakpoint")
    .map((statement) => statement.trim())
    .filter(Boolean);
}

const db = new PGlite();
try {
  // Small stand-in for Supabase-managed auth objects. This is not the Supabase
  // runtime; it supplies only auth.uid() and auth.users needed by the migration.
  await db.exec(`
    CREATE ROLE authenticated;
    CREATE SCHEMA auth;
    CREATE TABLE auth.users (id uuid PRIMARY KEY);
    CREATE FUNCTION auth.uid() RETURNS uuid
      LANGUAGE sql STABLE
      AS $$ SELECT nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
    GRANT USAGE ON SCHEMA auth TO authenticated;
    GRANT EXECUTE ON FUNCTION auth.uid() TO authenticated;
  `);

  for (const migrationUrl of migrations) {
    const sql = await readFile(fileURLToPath(migrationUrl), "utf8");
    for (const statement of splitStatements(sql)) await db.exec(statement);
  }

  await db.exec(`
    GRANT USAGE ON SCHEMA public TO authenticated;
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO authenticated;

    INSERT INTO auth.users (id) VALUES
      ('${uuid.student}'), ('${uuid.lecturer}'), ('${uuid.outsider}'), ('${uuid.admin}');
    INSERT INTO public.users (id, display_name, role) VALUES
      ('${uuid.student}', 'Test Student', 'student'),
      ('${uuid.lecturer}', 'Test Lecturer', 'lecturer'),
      ('${uuid.outsider}', 'Unenrolled User', 'student'),
      ('${uuid.admin}', 'Test Administrator', 'administrator');
    INSERT INTO public.semesters (id, name, academic_year, starts_on, ends_on, is_current)
      VALUES ('${uuid.semester}', 'Semester 1', '2026', '2026-01-01', '2026-06-30', true);
    INSERT INTO public.courses (id, semester_id, unit_code, title, created_by) VALUES
      ('${uuid.courseA}', '${uuid.semester}', 'CS 301', 'Database Systems', '${uuid.lecturer}'),
      ('${uuid.courseB}', '${uuid.semester}', 'CS 302', 'Software Engineering', '${uuid.lecturer}');
    INSERT INTO public.enrolments (course_id, user_id, role, status) VALUES
      ('${uuid.courseA}', '${uuid.student}', 'student', 'active'),
      ('${uuid.courseA}', '${uuid.lecturer}', 'lecturer', 'active'),
      ('${uuid.courseB}', '${uuid.outsider}', 'student', 'withdrawn');
    INSERT INTO public.resources
      (id, course_id, uploaded_by, title, original_filename, storage_bucket, storage_object_key, mime_type, file_size_bytes, trust_status, verified_by, verified_at)
    VALUES
      ('${uuid.resourceVerified}', '${uuid.courseA}', '${uuid.lecturer}', 'Verified notes', 'verified.pdf', 'course-resources', 'cs301/verified.pdf', 'application/pdf', 100, 'verified', '${uuid.lecturer}', now()),
      ('${uuid.resourceUnverified}', '${uuid.courseA}', '${uuid.student}', 'Draft notes', 'draft.pdf', 'course-resources', 'cs301/draft.pdf', 'application/pdf', 120, 'unverified', NULL, NULL),
      ('${uuid.resourceRejected}', '${uuid.courseA}', '${uuid.lecturer}', 'Rejected notes', 'rejected.pdf', 'course-resources', 'cs301/rejected.pdf', 'application/pdf', 80, 'rejected', '${uuid.lecturer}', now()),
      ('${uuid.resourceOtherCourse}', '${uuid.courseB}', '${uuid.lecturer}', 'Other course notes', 'other.pdf', 'course-resources', 'cs302/other.pdf', 'application/pdf', 90, 'verified', '${uuid.lecturer}', now());
  `);

  async function asUser<T>(userId: string, query: () => Promise<T>): Promise<T> {
    await db.exec(`SET request.jwt.claim.sub = '${userId}'; SET ROLE authenticated;`);
    try {
      return await query();
    } finally {
      await db.exec("RESET ROLE; RESET request.jwt.claim.sub;");
    }
  }

  const studentCourses = await asUser(uuid.student, async () =>
    db.query<{ id: string }>("SELECT id FROM public.courses ORDER BY id"),
  );
  assert.deepEqual(studentCourses.rows.map((row) => row.id), [uuid.courseA]);

  const studentEnrolments = await asUser(uuid.student, async () =>
    db.query<{ course_id: string }>("SELECT course_id FROM public.enrolments"),
  );
  assert.deepEqual(studentEnrolments.rows.map((row) => row.course_id), [uuid.courseA]);

  const studentResources = await asUser(uuid.student, async () =>
    db.query<{ id: string }>("SELECT id FROM public.resources ORDER BY id"),
  );
  assert.deepEqual(studentResources.rows.map((row) => row.id), [uuid.resourceUnverified, uuid.resourceVerified].sort());
  assert(!studentResources.rows.some((row) => row.id === uuid.resourceRejected));
  assert(!studentResources.rows.some((row) => row.id === uuid.resourceOtherCourse));

  const lecturerResources = await asUser(uuid.lecturer, async () =>
    db.query<{ id: string }>("SELECT id FROM public.resources ORDER BY id"),
  );
  assert(lecturerResources.rows.some((row) => row.id === uuid.resourceRejected));
  assert(!lecturerResources.rows.some((row) => row.id === uuid.resourceOtherCourse));

  const ownProfile = await asUser(uuid.student, async () =>
    db.query<{ id: string }>("SELECT id FROM public.users"),
  );
  assert.deepEqual(ownProfile.rows.map((row) => row.id), [uuid.student]);

  let deniedWrite = false;
  try {
    await asUser(uuid.student, async () =>
      db.exec(`INSERT INTO public.announcements (course_id, author_id, title, content)
        VALUES ('${uuid.courseA}', '${uuid.student}', 'Unauthorized', 'Should be denied')`),
    );
  } catch {
    deniedWrite = true;
  }
  assert(deniedWrite, "R1 client-side writes should remain denied until explicit policies are added");

  console.log("R1 migration/RLS tests passed: membership isolation, trust visibility, profile isolation, write denial.");
} finally {
  await db.close();
}
