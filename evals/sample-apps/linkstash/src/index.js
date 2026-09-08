'use strict';

const config = require('./config');
const log = require('./log');
const cache = require('./cache');
const { getDb } = require('./db');
const { createApp } = require('./app');

async function main() {
  getDb(); // opens the SQLite file and applies the schema
  const backend = await cache.init();

  const app = createApp();
  const server = app.listen(config.port, () => {
    log.info(`linkstash listening on ${config.port} (cache: ${backend}, env: ${config.env})`);
  });

  for (const signal of ['SIGINT', 'SIGTERM']) {
    process.on(signal, () => {
      log.info(`${signal} received, shutting down`);
      server.close(() => process.exit(0));
    });
  }
}

main().catch((err) => {
  log.error(`startup failed: ${err.stack || err.message}`);
  process.exit(1);
});
