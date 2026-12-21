import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import { db } from "./db.js";

export type RequestContext = {
  db: typeof db;
  userId: string | null;
  accessToken: string | null;
};

let authClient: SupabaseClient | undefined;
function getAuthClient(): SupabaseClient {
  if (authClient) return authClient;
  const url = process.env.SUPABASE_URL;
  const anonKey = process.env.SUPABASE_ANON_KEY;
  if (!url || !anonKey) throw new Error("SUPABASE_URL and SUPABASE_ANON_KEY are required");
  authClient = createClient(url, anonKey, {
    auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
  });
  return authClient;
}

export async function createRequestContext(request: Request): Promise<RequestContext> {
  const authorization = request.headers.get("authorization");
  const match = authorization?.match(/^Bearer\s+(.+)$/i);
  const accessToken = match?.[1] ?? null;
  if (!accessToken) return { db, userId: null, accessToken: null };

  // getUser validates the token with Supabase Auth; never trust an unverified
  // user ID from request input or user-editable JWT metadata.
  const { data, error } = await getAuthClient().auth.getUser(accessToken);
  if (error || !data.user) return { db, userId: null, accessToken: null };
  return { db, userId: data.user.id, accessToken };
}
