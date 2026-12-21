import { createClient } from "@supabase/supabase-js";
import { eq } from "drizzle-orm";
import { TRPCError } from "@trpc/server";
import type { RequestContext } from "./context.js";
import { withUserRlsContext } from "./course-access.js";
import { resources } from "./schema.js";

const SIGNED_URL_SECONDS = 60;

/**
 * Return a short-lived URL only after the database RLS scope confirms the
 * resource is visible to this authenticated user. Storage RLS must also be
 * configured to verify matching course membership before enabling this route.
 */
export async function createResourceDownloadUrl(ctx: RequestContext, resourceId: string): Promise<string> {
  if (!ctx.userId || !ctx.accessToken) {
    throw new TRPCError({ code: "UNAUTHORIZED", message: "Sign-in required" });
  }

  const [resource] = await withUserRlsContext(ctx.userId, async (tx) =>
    tx.select({ bucket: resources.storageBucket, objectKey: resources.storageObjectKey })
      .from(resources)
      .where(eq(resources.id, resourceId))
      .limit(1),
  );
  if (!resource) throw new TRPCError({ code: "NOT_FOUND", message: "Resource not found" });

  const url = process.env.SUPABASE_URL;
  const anonKey = process.env.SUPABASE_ANON_KEY;
  if (!url || !anonKey) throw new Error("Supabase Storage is not configured");

  // Use the verified user's JWT so Storage RLS applies. Never use the service
  // role for user downloads and never log the bearer token or signed URL.
  const supabase = createClient(url, anonKey, {
    global: { headers: { Authorization: `Bearer ${ctx.accessToken}` } },
    auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
  });
  const { data, error } = await supabase.storage
    .from(resource.bucket)
    .createSignedUrl(resource.objectKey, SIGNED_URL_SECONDS);

  if (error || !data?.signedUrl) {
    throw new TRPCError({ code: "FORBIDDEN", message: "Resource download is not available" });
  }
  return data.signedUrl;
}
