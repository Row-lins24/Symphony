import {
  boolean,
  check,
  date,
  foreignKey,
  index,
  integer,
  pgEnum,
  pgPolicy,
  pgTable,
  primaryKey,
  text,
  timestamp,
  unique,
  uniqueIndex,
  uuid,
} from "drizzle-orm/pg-core";
import { sql } from "drizzle-orm";
import { pgSchema } from "drizzle-orm/pg-core";

// Supabase owns this table. It is declared only as an external FK target;
// drizzle.config.ts filters generated migrations to the public schema.
const auth = pgSchema("auth");
const authUsers = auth.table("users", {
  id: uuid("id").primaryKey(),
});

export const userRole = pgEnum("user_role", ["student", "lecturer", "administrator"]);
export const enrolmentRole = pgEnum("enrolment_role", ["student", "lecturer"]);
export const enrolmentStatus = pgEnum("enrolment_status", ["active", "withdrawn"]);
export const resourceTrustStatus = pgEnum("resource_trust_status", ["unverified", "verified", "rejected"]);
export const resourceProcessingStatus = pgEnum("resource_processing_status", ["uploaded", "processing", "indexed", "failed"]);
export const resourceKind = pgEnum("resource_kind", ["document", "link", "other"]);

const createdAt = () => timestamp("created_at", { withTimezone: true, mode: "date" }).notNull().defaultNow();
const updatedAt = () => timestamp("updated_at", { withTimezone: true, mode: "date" }).notNull().defaultNow();
const appId = () => uuid("id").primaryKey().defaultRandom();

// Minimal app profile only. Credentials/provider identity stay in Supabase Auth;
// research participant data is never stored in this profile table.
export const users = pgTable("users", {
  id: uuid("id").primaryKey().references(() => authUsers.id, { onDelete: "cascade" }),
  displayName: text("display_name").notNull(),
  role: userRole("role").notNull().default("student"),
  avatarUrl: text("avatar_url"),
  isActive: boolean("is_active").notNull().default(true),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  pgPolicy("users_select_self", { for: "select", to: "authenticated", using: sql`auth.uid() = ${table.id}` }),
]).enableRLS();

export const semesters = pgTable("semesters", {
  id: appId(),
  name: text("name").notNull(),
  academicYear: text("academic_year").notNull(),
  startsOn: date("starts_on", { mode: "string" }).notNull(),
  endsOn: date("ends_on", { mode: "string" }).notNull(),
  isCurrent: boolean("is_current").notNull().default(false),
  createdAt: createdAt(),
}, (table) => [
  unique("semesters_name_year_uq").on(table.name, table.academicYear),
  check("semesters_date_order_ck", sql`${table.endsOn} >= ${table.startsOn}`),
  uniqueIndex("semesters_one_current_uq").on(table.isCurrent).where(sql`${table.isCurrent} = true`),
  pgPolicy("semesters_select_authenticated", { for: "select", to: "authenticated", using: sql`auth.uid() IS NOT NULL` }),
]).enableRLS();

export const courses = pgTable("courses", {
  id: appId(),
  semesterId: uuid("semester_id").notNull().references(() => semesters.id, { onDelete: "restrict" }),
  unitCode: text("unit_code").notNull(),
  title: text("title").notNull(),
  description: text("description"),
  isActive: boolean("is_active").notNull().default(true),
  createdBy: uuid("created_by").notNull().references(() => users.id, { onDelete: "restrict" }),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  unique("courses_semester_unit_code_uq").on(table.semesterId, table.unitCode),
  unique("courses_id_semester_uq").on(table.id, table.semesterId),
  index("courses_semester_active_idx").on(table.semesterId, table.isActive),
  pgPolicy("courses_select_enrolled", {
    for: "select",
    to: "authenticated",
    using: sql`EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = ${table.id} AND e.user_id = auth.uid() AND e.status = 'active')`,
  }),
]).enableRLS();

export const enrolments = pgTable("enrolments", {
  courseId: uuid("course_id").notNull().references(() => courses.id, { onDelete: "cascade" }),
  userId: uuid("user_id").notNull().references(() => users.id, { onDelete: "cascade" }),
  role: enrolmentRole("role").notNull().default("student"),
  status: enrolmentStatus("status").notNull().default("active"),
  enrolledAt: timestamp("enrolled_at", { withTimezone: true, mode: "date" }).notNull().defaultNow(),
  updatedAt: updatedAt(),
}, (table) => [
  primaryKey({ name: "enrolments_course_user_pk", columns: [table.courseId, table.userId] }),
  index("enrolments_user_active_idx").on(table.userId, table.status),
  pgPolicy("enrolments_select_self", { for: "select", to: "authenticated", using: sql`auth.uid() = ${table.userId}` }),
]).enableRLS();

export const topics = pgTable("topics", {
  id: appId(),
  courseId: uuid("course_id").notNull().references(() => courses.id, { onDelete: "cascade" }),
  title: text("title").notNull(),
  description: text("description"),
  displayOrder: integer("display_order").notNull().default(0),
  createdAt: createdAt(),
}, (table) => [
  unique("topics_course_title_uq").on(table.courseId, table.title),
  unique("topics_id_course_uq").on(table.id, table.courseId),
  check("topics_display_order_ck", sql`${table.displayOrder} >= 0`),
  index("topics_course_order_idx").on(table.courseId, table.displayOrder),
  pgPolicy("topics_select_enrolled", {
    for: "select",
    to: "authenticated",
    using: sql`EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = ${table.courseId} AND e.user_id = auth.uid() AND e.status = 'active')`,
  }),
]).enableRLS();

// Persist private Storage object keys only. Signed URLs are generated after server-side authorization and are never stored here.
export const resources = pgTable("resources", {
  id: appId(),
  courseId: uuid("course_id").notNull().references(() => courses.id, { onDelete: "cascade" }),
  topicId: uuid("topic_id"),
  uploadedBy: uuid("uploaded_by").notNull().references(() => users.id, { onDelete: "restrict" }),
  title: text("title").notNull(),
  description: text("description"),
  originalFilename: text("original_filename").notNull(),
  storageBucket: text("storage_bucket").notNull().default("course-resources"),
  storageObjectKey: text("storage_object_key").notNull(),
  mimeType: text("mime_type").notNull(),
  fileSizeBytes: integer("file_size_bytes").notNull(),
  kind: resourceKind("kind").notNull().default("document"),
  trustStatus: resourceTrustStatus("trust_status").notNull().default("unverified"),
  verifiedBy: uuid("verified_by").references(() => users.id, { onDelete: "set null" }),
  verifiedAt: timestamp("verified_at", { withTimezone: true, mode: "date" }),
  processingStatus: resourceProcessingStatus("processing_status").notNull().default("uploaded"),
  processingError: text("processing_error"),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  foreignKey({ columns: [table.topicId, table.courseId], foreignColumns: [topics.id, topics.courseId], name: "resources_topic_course_fk" }),
  unique("resources_bucket_object_uq").on(table.storageBucket, table.storageObjectKey),
  check("resources_file_size_ck", sql`${table.fileSizeBytes} >= 0`),
  check("resources_verified_fields_ck", sql`(${table.trustStatus} <> 'verified') OR (${table.verifiedBy} IS NOT NULL AND ${table.verifiedAt} IS NOT NULL)`),
  index("resources_course_created_idx").on(table.courseId, table.createdAt),
  index("resources_topic_idx").on(table.topicId),
  index("resources_trust_processing_idx").on(table.trustStatus, table.processingStatus),
  pgPolicy("resources_select_course_members", {
    for: "select",
    to: "authenticated",
    using: sql`EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = ${table.courseId} AND e.user_id = auth.uid() AND e.status = 'active' AND (${table.trustStatus} <> 'rejected' OR e.role = 'lecturer'))`,
  }),
]).enableRLS();

export const resourceTags = pgTable("resource_tags", {
  id: appId(),
  name: text("name").notNull(),
  createdAt: createdAt(),
}, (table) => [
  unique("resource_tags_name_uq").on(table.name),
  pgPolicy("resource_tags_select_authenticated", { for: "select", to: "authenticated", using: sql`auth.uid() IS NOT NULL` }),
]).enableRLS();

export const resourceTagMap = pgTable("resource_tag_map", {
  resourceId: uuid("resource_id").notNull().references(() => resources.id, { onDelete: "cascade" }),
  tagId: uuid("tag_id").notNull().references(() => resourceTags.id, { onDelete: "cascade" }),
}, (table) => [
  primaryKey({ name: "resource_tag_map_pk", columns: [table.resourceId, table.tagId] }),
  index("resource_tag_map_tag_idx").on(table.tagId),
  pgPolicy("resource_tag_map_select_via_resource", {
    for: "select",
    to: "authenticated",
    using: sql`EXISTS (SELECT 1 FROM public.resources r WHERE r.id = ${table.resourceId})`,
  }),
]).enableRLS();

export const announcements = pgTable("announcements", {
  id: appId(),
  courseId: uuid("course_id").notNull().references(() => courses.id, { onDelete: "cascade" }),
  authorId: uuid("author_id").notNull().references(() => users.id, { onDelete: "restrict" }),
  title: text("title").notNull(),
  content: text("content").notNull(),
  isPinned: boolean("is_pinned").notNull().default(false),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  index("announcements_course_created_idx").on(table.courseId, table.createdAt),
  pgPolicy("announcements_select_enrolled", {
    for: "select",
    to: "authenticated",
    using: sql`EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = ${table.courseId} AND e.user_id = auth.uid() AND e.status = 'active')`,
  }),
]).enableRLS();
