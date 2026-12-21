import { createClient } from "@supabase/supabase-js";

export type AuthenticatedUser = { id: string; email: string };

export function isAllowedInstitutionalEmail(email: string, domains: readonly string[]): boolean {
  const normalizedEmail = email.trim().toLowerCase();
  const at = normalizedEmail.lastIndexOf("@");
  if (at < 1) return false;
  const emailDomain = normalizedEmail.slice(at + 1);
  return domains.some((domain) => emailDomain === domain.trim().toLowerCase().replace(/^@/, ""));
}

/** Validates the bearer token with Supabase Auth and applies the configured institutional domain allowlist. */
export async function verifyInstitutionalToken(token: string): Promise<AuthenticatedUser | null> {
  const url = process.env.SUPABASE_URL;
  const anonKey = process.env.SUPABASE_ANON_KEY;
  const domains = (process.env.DEKUT_ALLOWED_EMAIL_DOMAINS ?? "")
    .split(",")
    .map((domain) => domain.trim().toLowerCase().replace(/^@/, ""))
    .filter(Boolean);
  if (!url || !anonKey || domains.length === 0) return null;

  const supabase = createClient(url, anonKey, {
    auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
  });
  const { data, error } = await supabase.auth.getUser(token);
  const email = data.user?.email?.trim().toLowerCase();
  if (error || !data.user || !email || !data.user.email_confirmed_at) return null;

  return isAllowedInstitutionalEmail(email, domains) ? { id: data.user.id, email } : null;
}
