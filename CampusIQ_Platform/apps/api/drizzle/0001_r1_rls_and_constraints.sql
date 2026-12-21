ALTER TABLE "announcements" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "courses" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "enrolments" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "resource_tag_map" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "resource_tags" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "resources" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "semesters" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "topics" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
ALTER TABLE "users" ENABLE ROW LEVEL SECURITY;--> statement-breakpoint
CREATE POLICY "announcements_select_enrolled" ON "announcements" AS PERMISSIVE FOR SELECT TO "authenticated" USING (EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = "announcements"."course_id" AND e.user_id = auth.uid() AND e.status = 'active'));--> statement-breakpoint
CREATE POLICY "courses_select_enrolled" ON "courses" AS PERMISSIVE FOR SELECT TO "authenticated" USING (EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = "courses"."id" AND e.user_id = auth.uid() AND e.status = 'active'));--> statement-breakpoint
CREATE POLICY "enrolments_select_self" ON "enrolments" AS PERMISSIVE FOR SELECT TO "authenticated" USING (auth.uid() = "enrolments"."user_id");--> statement-breakpoint
CREATE POLICY "resource_tag_map_select_via_resource" ON "resource_tag_map" AS PERMISSIVE FOR SELECT TO "authenticated" USING (EXISTS (SELECT 1 FROM public.resources r WHERE r.id = "resource_tag_map"."resource_id"));--> statement-breakpoint
CREATE POLICY "resource_tags_select_authenticated" ON "resource_tags" AS PERMISSIVE FOR SELECT TO "authenticated" USING (auth.uid() IS NOT NULL);--> statement-breakpoint
CREATE POLICY "resources_select_course_members" ON "resources" AS PERMISSIVE FOR SELECT TO "authenticated" USING (EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = "resources"."course_id" AND e.user_id = auth.uid() AND e.status = 'active' AND ("resources"."trust_status" <> 'rejected' OR e.role = 'lecturer')));--> statement-breakpoint
CREATE POLICY "semesters_select_authenticated" ON "semesters" AS PERMISSIVE FOR SELECT TO "authenticated" USING (auth.uid() IS NOT NULL);--> statement-breakpoint
CREATE POLICY "topics_select_enrolled" ON "topics" AS PERMISSIVE FOR SELECT TO "authenticated" USING (EXISTS (SELECT 1 FROM public.enrolments e WHERE e.course_id = "topics"."course_id" AND e.user_id = auth.uid() AND e.status = 'active'));--> statement-breakpoint
CREATE POLICY "users_select_self" ON "users" AS PERMISSIVE FOR SELECT TO "authenticated" USING (auth.uid() = "users"."id");