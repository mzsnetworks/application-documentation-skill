import postgres from 'postgres';

// One pool for the process. The dashboard is read-only against the rollups table; writes
// only ever come from the analytics worker.
export const db = postgres(process.env.DATABASE_URL!, {
  max: Number(process.env.PG_POOL_MAX ?? 10),
  idle_timeout: 30,
});
