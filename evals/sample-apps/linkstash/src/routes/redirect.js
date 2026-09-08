'use strict';

const express = require('express');
const { getDb } = require('../db');
const cache = require('../cache');
const log = require('../log');

const router = express.Router();

/**
 * GET /:slug — public redirect.
 *
 * Deliberately unauthenticated: short links have to work for anyone with the URL.
 * The target is whatever the link's creator stored, and it is not checked against
 * a host allowlist, so any authenticated key holder can point a LinkStash URL at
 * an arbitrary external site.
 */
router.get('/:slug', async (req, res) => {
  const { slug } = req.params;
  const cacheKey = `slug:${slug}`;

  const cached = await cache.get(cacheKey);
  if (cached) {
    countClick(slug);
    return res.redirect(302, cached);
  }

  const row = getDb()
    .prepare('SELECT target_url, expires_at FROM links WHERE slug = ? AND is_active = 1')
    .get(slug);

  if (!row) return res.status(404).json({ error: 'unknown link' });

  if (row.expires_at && new Date(row.expires_at) < new Date()) {
    return res.status(410).json({ error: 'link expired' });
  }

  await cache.set(cacheKey, row.target_url);
  countClick(slug);
  res.redirect(302, row.target_url);
});

function countClick(slug) {
  try {
    getDb()
      .prepare('UPDATE links SET click_count = click_count + 1 WHERE slug = ?')
      .run(slug);
  } catch (err) {
    log.warn(`click count failed for ${slug}: ${err.message}`);
  }
}

module.exports = router;
