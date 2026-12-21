import { defineConfig } from "drizzle-kit";

export default defineConfig({
  schema: "./src/schema.ts",
  out: "./drizzle",
  dialect: "postgresql",
  dbCredentials: {
    // `generate` does not connect. Supply DATABASE_URL only for push/migrate tooling.
    url: process.env.DATABASE_URL ?? "postgres://localhost/campusiq_dev",
  },
  schemaFilter: ["public"],
  strict: true,
  verbose: true,
});
