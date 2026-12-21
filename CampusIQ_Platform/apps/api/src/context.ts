import type { IncomingMessage } from "node:http";
import { verifyInstitutionalToken, type AuthenticatedUser } from "./auth.js";

export type ApiContext = { user: AuthenticatedUser | null };

export async function createContext(req: IncomingMessage): Promise<ApiContext> {
  const header = req.headers.authorization;
  const authorization = Array.isArray(header) ? header[0] : header;
  const match = authorization?.match(/^Bearer\s+(.+)$/i);
  if (!match?.[1]) return { user: null };

  // Invalid, unconfirmed or non-institutional accounts fail closed. Do not log tokens.
  return { user: await verifyInstitutionalToken(match[1]) };
}
