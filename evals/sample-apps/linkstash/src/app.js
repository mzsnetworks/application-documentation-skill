'use strict';

const express = require('express');
const log = require('./log');
const healthRoutes = require('./routes/health');
const linkRoutes = require('./routes/links');
const redirectRoutes = require('./routes/redirect');

function createApp() {
  const app = express();

  app.disable('x-powered-by');
  app.use(express.json({ limit: '32kb' }));

  app.use((req, res, next) => {
    const started = Date.now();
    res.on('finish', () => {
      log.info(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - started}ms`);
    });
    next();
  });

  // Health first, then the authenticated management API, then the public
  // catch-all redirect. Order matters: /api/* must not be swallowed by /:slug.
  app.use(healthRoutes);
  app.use('/api/links', linkRoutes);
  app.use(redirectRoutes);

  app.use((req, res) => res.status(404).json({ error: 'not found' }));

  app.use((err, req, res, next) => {
    log.error(`unhandled: ${err.stack || err.message}`);
    res.status(500).json({ error: 'internal error' });
  });

  return app;
}

module.exports = { createApp };
