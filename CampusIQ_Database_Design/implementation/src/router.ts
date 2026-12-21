import { eq } from "drizzle-orm";
import { z } from "zod";
import { resources } from "./schema.js";
import { requireCourseRole, withUserRlsContext } from "./course-access.js";
import { createResourceDownloadUrl } from "./storage.js";
import { protectedProcedure, router } from "./trpc.js";

export const appRouter = router({
  listCourseResources: protectedProcedure
    .input(z.object({ courseId: z.string().uuid() }))
    .query(async ({ ctx, input }) => withUserRlsContext(ctx.userId, async (tx) => {
      await requireCourseRole(tx, ctx.userId, input.courseId);
      return tx
        .select({
          id: resources.id,
          title: resources.title,
          description: resources.description,
          topicId: resources.topicId,
          mimeType: resources.mimeType,
          fileSizeBytes: resources.fileSizeBytes,
          trustStatus: resources.trustStatus,
          processingStatus: resources.processingStatus,
          createdAt: resources.createdAt,
        })
        .from(resources)
        .where(eq(resources.courseId, input.courseId));
    })),

  getResourceDownloadUrl: protectedProcedure
    .input(z.object({ resourceId: z.string().uuid() }))
    .mutation(({ ctx, input }) => createResourceDownloadUrl(ctx, input.resourceId)),
});

export type AppRouter = typeof appRouter;
