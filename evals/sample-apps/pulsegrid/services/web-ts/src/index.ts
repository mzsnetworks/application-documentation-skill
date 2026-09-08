import Fastify from 'fastify';

import { registerRoutes } from './api.js';
import { db } from './db.js';

const app = Fastify({ logger: { level: process.env.LOG_LEVEL ?? 'info' } });

registerRoutes(app);

app.get('/healthz', async () => {
  const [row] = await db`SELECT count(*)::int AS devices FROM devices`;
  return { status: 'ok', devices: row.devices };
});

const port = Number(process.env.PORT ?? 3000);

app.listen({ port, host: '0.0.0.0' }).catch((err) => {
  app.log.error(err);
  process.exit(1);
});
