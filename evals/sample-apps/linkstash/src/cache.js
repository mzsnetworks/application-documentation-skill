'use strict';

const { createClient } = require('redis');
const config = require('./config');
const { getDb } = require('./db');
const log = require('./log');

/**
 * Slug cache with two interchangeable backends.
 *
 * Redis is used when REDIS_URL is set and the connection succeeds. Otherwise —
 * including when Redis is configured but unreachable at boot — the cache falls
 * back to the cache_entries table in SQLite. Redis is a performance option, never
 * a hard dependency: every code path works with the fallback.
 */

let redis = null;
let backend = 'sqlite';

async function init() {
  if (!config.redisUrl) {
    log.info('cache: REDIS_URL unset, using SQLite cache_entries table');
    return backend;
  }

  try {
    redis = createClient({ url: config.redisUrl });
    redis.on('error', (err) => log.warn(`cache: redis error ${err.message}`));
    await redis.connect();
    backend = 'redis';
    log.info(`cache: connected to redis at ${config.redisUrl}`);
  } catch (err) {
    redis = null;
    backend = 'sqlite';
    log.warn(`cache: redis unavailable (${err.message}), falling back to SQLite`);
  }

  return backend;
}

async function get(key) {
  if (backend === 'redis') {
    return redis.get(key);
  }

  const row = getDb()
    .prepare('SELECT value, expires_at FROM cache_entries WHERE key = ?')
    .get(key);

  if (!row) return null;
  if (row.expires_at < Date.now()) {
    getDb().prepare('DELETE FROM cache_entries WHERE key = ?').run(key);
    return null;
  }
  return row.value;
}

async function set(key, value, ttlSeconds = config.cacheTtlSeconds) {
  if (backend === 'redis') {
    await redis.set(key, value, { EX: ttlSeconds });
    return;
  }

  getDb()
    .prepare(
      `INSERT INTO cache_entries (key, value, expires_at) VALUES (?, ?, ?)
       ON CONFLICT(key) DO UPDATE SET value = excluded.value, expires_at = excluded.expires_at`
    )
    .run(key, value, Date.now() + ttlSeconds * 1000);
}

async function del(key) {
  if (backend === 'redis') {
    await redis.del(key);
    return;
  }
  getDb().prepare('DELETE FROM cache_entries WHERE key = ?').run(key);
}

function currentBackend() {
  return backend;
}

module.exports = { init, get, set, del, currentBackend };
