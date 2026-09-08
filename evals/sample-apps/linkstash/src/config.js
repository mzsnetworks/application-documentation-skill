'use strict';

require('dotenv').config();

const config = {
  env: process.env.NODE_ENV || 'development',
  port: Number(process.env.PORT || 8080),
  baseUrl: process.env.BASE_URL || 'http://localhost:8080',
  databasePath: process.env.DATABASE_PATH || './data/linkstash.db',

  // Redis is optional. Empty REDIS_URL means "use the SQLite cache table".
  redisUrl: process.env.REDIS_URL || '',
  cacheTtlSeconds: Number(process.env.CACHE_TTL_SECONDS || 300),

  defaultLinkTtlDays: Number(process.env.DEFAULT_LINK_TTL_DAYS || 0),
  logLevel: process.env.LOG_LEVEL || 'info',
};

module.exports = config;
