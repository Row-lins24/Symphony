import { initTRPC, TRPCError } from "@trpc/server";
import type { RequestContext } from "./context.js";

const t = initTRPC.context<RequestContext>().create();

export const router = t.router;
export const publicProcedure = t.procedure;

export const protectedProcedure = t.procedure.use(({ ctx, next }) => {
  if (!ctx.userId || !ctx.accessToken) {
    throw new TRPCError({ code: "UNAUTHORIZED", message: "Sign-in required" });
  }
  return next({ ctx: { ...ctx, userId: ctx.userId, accessToken: ctx.accessToken } });
});
