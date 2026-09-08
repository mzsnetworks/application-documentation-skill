'use strict';

const express = require('express');
const { getDb } = require('../db');
const cache = require('../cache');

const router = express.Router();

router.get('/healthz', (req, res) => {
  const linkCount = getDb().prepare('SELECT COUNT(*) AS n FROM links').get().n;
  res.json({
    status: 'ok',
    cache_backend: cache.currentBackend(),
    links: linkCount,
  });
});

module.exports = router;
