import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import dotenv from "dotenv";
import { nodeHTTPRequestHandler } from "@trpc/server/adapters/node-http";

dotenv.config({ path: fileURLToPath(new URL("../../../.env", import.meta.url)) });
import { appRouter } from "./router.js";
import { createContext } from "./context.js";
import { assertProductionConfiguration } from "./db/client.js";

assertProductionConfiguration();

const port = Number(process.env.API_PORT ?? 4000);
const allowedOrigins = new Set((process.env.WEB_ALLOWED_ORIGINS ?? "http://localhost:5173")
  .split(",").map((origin) => origin.trim()).filter(Boolean));

createServer((req, res) => {
  const origin = req.headers.origin;
  if (origin && process.env.APP_MODE === "production" && !allowedOrigins.has(origin)) {
    res.writeHead(403).end();
    return;
  }
  if (origin && allowedOrigins.has(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
    res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "authorization, content-type, trpc-accept, trpc-batch-mode");
  }
  if (req.method === "OPTIONS") {
    res.writeHead(204).end();
    return;
  }

  if (req.url === "/health") {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ ok: true, mode: process.env.APP_MODE === "production" ? "production" : "demo" }));
    return;
  }

  const path = new URL(req.url ?? "/", "http://localhost").pathname.replace(/^\/trpc\/?/, "");
  nodeHTTPRequestHandler({
    path,
    req,
    res,
    router: appRouter,
    createContext: ({ req }) => createContext(req),
    maxBodySize: 64 * 1024,
  });
}).listen(port, "0.0.0.0", () => {
  console.log(`CampusIQ demo API listening on port ${port}`);
});
