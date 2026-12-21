import { and, eq, sql } from "drizzle-orm";
import { TRPCError } from "@trpc/server";
import { db, type CampusIqDb } from "./db.js";
import { enrolments, type enrolmentRole } from "./schema.js";

export type CourseRole = (typeof enrolmentRole.enumValues)[number];
type Transaction = Parameters<Parameters<CampusIqDb["transaction"]>[0]>[0];

/** Run user-scoped queries as the Supabase `authenticated` role in one transaction. */
export async function withUserRlsContext<T>(userId: string, work: (tx: Transaction) => Promise<T>): Promise<T> {
  return db.transaction(async (tx) => {
    await tx.execute(sql`SET LOCAL ROLE authenticated`);
    const claims = JSON.stringify({ sub: userId, role: "authenticated" });
    await tx.execute(sql`SELECT set_config('request.jwt.claim.sub', ${userId}, true)`);
    await tx.execute(sql`SELECT set_config('request.jwt.claims', ${claims}, true)`);
    return work(tx);
  });
}

/** Check membership and role inside the RLS-scoped transaction, not in UI state. */
export async function requireCourseRole(
  tx: Transaction,
  userId: string,
  courseId: string,
  allowedRoles?: readonly CourseRole[],
): Promise<CourseRole> {
  const [membership] = await tx
    .select({ role: enrolments.role })
    .from(enrolments)
    .where(and(
      eq(enrolments.courseId, courseId),
      eq(enrolments.userId, userId),
      eq(enrolments.status, "active"),
    ))
    .limit(1);

  if (!membership || (allowedRoles && !allowedRoles.includes(membership.role))) {
    // Do not reveal whether a course exists to a non-member.
    throw new TRPCError({ code: "FORBIDDEN", message: "Course access denied" });
  }
  return membership.role;
}
