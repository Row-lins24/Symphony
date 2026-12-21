import postgres from "postgres";
import { drizzle, type PostgresJsDatabase } from "drizzle-orm/postgres-js";
import { sql } from "drizzle-orm";
import * as schema from "./schema.js";

export type CampusIqDatabase = PostgresJsDatabase<typeof schema>;
export type UserTransaction = Parameters<Parameters<CampusIqDatabase["transaction"]>[0]>[0];

let client: ReturnType<typeof postgres> | undefined;
let database: CampusIqDatabase | undefined;

export function getDatabase(): CampusIqDatabase {
  if (database) return database;
  const connectionString = process.env.DATABASE_URL;
  if (!connectionString) throw new Error("DATABASE_URL is required when APP_MODE=production");
  client = postgres(connectionString, {
    max: 5,
    idle_timeout: 20,
    connect_timeout: 10,
    prepare: false,
    ssl: process.env.NODE_ENV === "production" ? "require" : false,
  });
  database = drizzle(client, { schema });
  return database;
}

export async function withAuthenticatedDatabase<T>(
  userId: string,
  work: (tx: UserTransaction) => Promise<T>,
): Promise<T> {
  return getDatabase().transaction(async (tx) => {
    await tx.execute(sql`SET LOCAL ROLE authenticated`);
    const claims = JSON.stringify({ sub: userId, role: "authenticated" });
    await tx.execute(sql`SELECT set_config('request.jwt.claim.sub', ${userId}, true)`);
    await tx.execute(sql`SELECT set_config('request.jwt.claims', ${claims}, true)`);
    return work(tx);
  });
}

export function assertProductionConfiguration(): void {
  if (process.env.APP_MODE !== "production") return;
  const required = [
    "SUPABASE_URL",
    "SUPABASE_ANON_KEY",
    "DEKUT_ALLOWED_EMAIL_DOMAINS",
    "DATABASE_URL",
    "WEB_ALLOWED_ORIGINS",
  ];
  const missing = required.filter((key) => !process.env[key]);
  if (missing.length) throw new Error(`Production mode requires server configuration: ${missing.join(", ")}`);
}
