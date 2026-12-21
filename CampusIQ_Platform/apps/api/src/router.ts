import { initTRPC, TRPCError } from "@trpc/server";
import { and, eq, ilike, or } from "drizzle-orm";
import { z } from "zod";
import type { ApiContext } from "./context.js";
import { withAuthenticatedDatabase } from "./db/client.js";
import { announcements as announcementTable, courses as courseTable, enrolments, resources as resourceTable, semesters, topics } from "./db/schema.js";

const t = initTRPC.context<ApiContext>().create();
const router = t.router;
const procedure = t.procedure;
const protectedProcedure = t.procedure.use(({ ctx, next }) => {
  if (!ctx.user) throw new TRPCError({ code: "UNAUTHORIZED", message: "DeKUT sign-in required" });
  return next({ ctx: { user: ctx.user } });
});

function requireUser(user: ApiContext["user"]) {
  if (!user) throw new TRPCError({ code: "UNAUTHORIZED", message: "DeKUT sign-in required" });
  return user;
}

function isProductionMode() {
  return process.env.APP_MODE === "production";
}

function formatFileType(mimeType: string) {
  if (mimeType === "application/pdf") return "PDF";
  if (mimeType.includes("wordprocessingml")) return "DOCX";
  if (mimeType.includes("presentationml")) return "PPTX";
  return "FILE";
}

function formatFileSize(size: number) {
  if (size < 1_000_000) return `${Math.max(1, Math.round(size / 1_000))} KB`;
  return `${(size / 1_000_000).toFixed(1)} MB`;
}

const courses = [
  { id: "cs-301", code: "CS 301", name: "Database Systems", term: "Semester 1 · 2026", color: "violet", progress: 68, unread: 3 },
  { id: "cs-302", code: "CS 302", name: "Software Engineering", term: "Semester 1 · 2026", color: "blue", progress: 42, unread: 1 },
  { id: "cs-303", code: "CS 303", name: "Artificial Intelligence", term: "Semester 1 · 2026", color: "amber", progress: 81, unread: 0 },
];

const resources = [
  { id: "r-1", courseId: "cs-301", title: "Relational Model — Lecture Notes", type: "PDF", topic: "Relational Model", updated: "Today", trust: "Verified", size: "2.4 MB" },
  { id: "r-2", courseId: "cs-301", title: "Normalization and Functional Dependencies", type: "PDF", topic: "Normalization", updated: "Yesterday", trust: "Verified", size: "1.8 MB" },
  { id: "r-3", courseId: "cs-301", title: "SQL Practice Questions", type: "DOCX", topic: "SQL", updated: "2 days ago", trust: "Unverified", size: "420 KB" },
  { id: "r-4", courseId: "cs-302", title: "Requirements Engineering — Week 3", type: "PDF", topic: "Requirements", updated: "Yesterday", trust: "Verified", size: "1.2 MB" },
  { id: "r-5", courseId: "cs-303", title: "Search Strategies and Heuristics", type: "PPTX", topic: "Search", updated: "Monday", trust: "Verified", size: "3.1 MB" },
];

const announcements = [
  { id: "a-1", courseId: "cs-301", title: "Week 4 materials are ready", body: "The normalization notes and practice set are in the course library.", author: "Course lecturer", time: "2 hours ago", pinned: true },
  { id: "a-2", courseId: "cs-302", title: "Project groups meet on Thursday", body: "Please check your group space and bring a first draft of your requirements list.", author: "Course lecturer", time: "Yesterday", pinned: false },
];

export const appRouter = router({
  systemStatus: procedure.query(() => {
    const authConfigured = Boolean(
      process.env.SUPABASE_URL && process.env.SUPABASE_ANON_KEY && process.env.DEKUT_ALLOWED_EMAIL_DOMAINS,
    );
    const databaseConfigured = Boolean(process.env.DATABASE_URL);
    return {
      mode: isProductionMode() ? "production" as const : "demo" as const,
      authConfigured,
      databaseConfigured,
      message: isProductionMode()
        ? "Production mode is active. Access requires institutional sign-in and course enrolment."
        : "Demo course data only. Synthetic fixtures are shown; no student records are stored.",
    };
  }),
  getMySession: protectedProcedure.query(({ ctx }) => ({ userId: ctx.user.id })),
  listCourses: procedure.query(async ({ ctx }) => {
    if (!isProductionMode()) return courses;
    const user = requireUser(ctx.user);
    const rows = await withAuthenticatedDatabase(user.id, (tx) => tx
      .select({
        id: courseTable.id,
        code: courseTable.unitCode,
        name: courseTable.title,
        semester: semesters.name,
        academicYear: semesters.academicYear,
      })
      .from(courseTable)
      .innerJoin(semesters, eq(semesters.id, courseTable.semesterId))
      .innerJoin(enrolments, eq(enrolments.courseId, courseTable.id))
      .where(and(eq(enrolments.userId, user.id), eq(enrolments.status, "active"), eq(courseTable.isActive, true)))
      .orderBy(courseTable.unitCode));
    return rows.map((course, index) => ({
      ...course,
      term: `${course.semester} · ${course.academicYear}`,
      color: (["violet", "blue", "amber"] as const)[index % 3]!,
      progress: 0,
      unread: 0,
    }));
  }),
  listResources: procedure
    .input(z.object({ courseId: z.string().min(1), search: z.string().trim().max(100).optional() }))
    .query(async ({ ctx, input }) => {
      const search = input.search?.trim() ?? "";
      if (!isProductionMode()) {
        const normalizedSearch = search.toLowerCase();
        return resources.filter((resource) => resource.courseId === input.courseId &&
          (!normalizedSearch || `${resource.title} ${resource.topic}`.toLowerCase().includes(normalizedSearch)));
      }
      const user = requireUser(ctx.user);
      return withAuthenticatedDatabase(user.id, async (tx) => {
        const conditions = [eq(resourceTable.courseId, input.courseId)];
        if (search) conditions.push(or(ilike(resourceTable.title, `%${search}%`), ilike(topics.title, `%${search}%`))!);
        const rows = await tx
          .select({
            id: resourceTable.id,
            courseId: resourceTable.courseId,
            title: resourceTable.title,
            mimeType: resourceTable.mimeType,
            topic: topics.title,
            updatedAt: resourceTable.updatedAt,
            trustStatus: resourceTable.trustStatus,
            fileSizeBytes: resourceTable.fileSizeBytes,
          })
          .from(resourceTable)
          .leftJoin(topics, eq(topics.id, resourceTable.topicId))
          .where(and(...conditions))
          .orderBy(resourceTable.createdAt);
        return rows.map((resource) => ({
          id: resource.id,
          courseId: resource.courseId,
          title: resource.title,
          type: formatFileType(resource.mimeType),
          topic: resource.topic ?? "General",
          updated: resource.updatedAt.toISOString().slice(0, 10),
          trust: resource.trustStatus[0]!.toUpperCase() + resource.trustStatus.slice(1),
          size: formatFileSize(resource.fileSizeBytes),
        }));
      });
    }),
  listAnnouncements: procedure.query(async ({ ctx }) => {
    if (!isProductionMode()) return announcements;
    const user = requireUser(ctx.user);
    const rows = await withAuthenticatedDatabase(user.id, (tx) => tx
      .select({
        id: announcementTable.id,
        courseId: announcementTable.courseId,
        title: announcementTable.title,
        body: announcementTable.content,
        createdAt: announcementTable.createdAt,
        pinned: announcementTable.isPinned,
      })
      .from(announcementTable)
      .orderBy(announcementTable.createdAt));
    return rows.map((item) => ({
      id: item.id,
      courseId: item.courseId,
      title: item.title,
      body: item.body,
      author: "Course team",
      time: item.createdAt.toISOString().slice(0, 10),
      pinned: item.pinned,
    }));
  }),
  askAssistant: procedure
    .input(z.object({ courseId: z.string().min(1), question: z.string().trim().min(1).max(1200) }))
    .mutation(({ ctx, input }) => {
      if (isProductionMode()) {
        requireUser(ctx.user);
        throw new TRPCError({
          code: "PRECONDITION_FAILED",
          message: "Course retrieval is not installed yet. Your question was not saved or sent to a model.",
        });
      }
      if (!courses.some((course) => course.id === input.courseId)) {
        throw new TRPCError({ code: "NOT_FOUND", message: "Course not found" });
      }
      return {
        mode: "demo" as const,
        answer: "The study assistant is not connected yet. When the team configures an approved model and course materials, CampusIQ will retrieve relevant passages and show their source before answering.",
        citations: [],
      };
    }),
});

export type AppRouter = typeof appRouter;
