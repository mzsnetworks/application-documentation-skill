import type { FastifyInstance } from 'fastify';
import { z } from 'zod';

import { db } from './db.js';
import { checkQuota } from './billing.js';

const seriesQuery = z.object({
  device_id: z.string().min(1),
  metric: z.string().min(1),
  from: z.string().datetime(),
  to: z.string().datetime(),
});

export function registerRoutes(app: FastifyInstance) {
  app.get('/api/devices', async () => {
    return db`SELECT id, label, fleet, last_seen_at FROM devices ORDER BY label`;
  });

  app.get('/api/series', async (request, reply) => {
    const parsed = seriesQuery.safeParse(request.query);
    if (!parsed.success) {
      return reply.code(400).send({ error: parsed.error.flatten() });
    }
    const { device_id, metric, from, to } = parsed.data;

    const quota = await checkQuota(request.headers['x-tenant-id'] as string);
    if (!quota.allowed) {
      return reply.code(402).send({ error: 'query quota exhausted', resets_at: quota.resetsAt });
    }

    return db`
      SELECT bucket_start, sample_count, min_value, max_value, avg_value
      FROM rollups
      WHERE device_id = ${device_id} AND metric = ${metric}
        AND bucket_start >= ${from} AND bucket_start < ${to}
      ORDER BY bucket_start
    `;
  });

  app.get('/api/fleets/:fleet/summary', async (request) => {
    const { fleet } = request.params as { fleet: string };
    return db`
      SELECT d.fleet,
             count(DISTINCT d.id) AS devices,
             max(r.bucket_start) AS latest_bucket
      FROM devices d
      LEFT JOIN rollups r ON r.device_id = d.id
      WHERE d.fleet = ${fleet}
      GROUP BY d.fleet
    `;
  });
}
