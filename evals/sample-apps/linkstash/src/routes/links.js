'use strict';

const express = require('express');
const { getDb } = require('../db');
const cache = require('../cache');
const config = require('../config');
const { requireApiKey } = require('../auth');
const { generate, isValidSlug, isValidTargetUrl } = require('../shortcode');

const router = express.Router();

// POST /api/links — create a short link
router.post('/', requireApiKey('links:write'), (req, res) => {
  const { target_url: targetUrl, slug: requestedSlug, expires_at: expiresAt } = req.body || {};

  if (!isValidTargetUrl(targetUrl)) {
    return res.status(400).json({ error: 'target_url must be an http(s) URL' });
  }
  if (requestedSlug && !isValidSlug(requestedSlug)) {
    return res.status(400).json({ error: 'slug must match [A-Za-z0-9_-]{3,32}' });
  }

  const slug = requestedSlug || generate();

  const existing = getDb().prepare('SELECT id FROM links WHERE slug = ?').get(slug);
  if (existing) {
    return res.status(409).json({ error: `slug ${slug} already exists` });
  }

  const ttlDays = config.defaultLinkTtlDays;
  const computedExpiry =
    expiresAt ||
    (ttlDays > 0
      ? new Date(Date.now() + ttlDays * 86400000).toISOString()
      : null);

  const info = getDb()
    .prepare(
      `INSERT INTO links (slug, target_url, created_by, expires_at)
       VALUES (?, ?, ?, ?)`
    )
    .run(slug, targetUrl, req.apiKey.id, computedExpiry);

  res.status(201).json({
    id: info.lastInsertRowid,
    slug,
    target_url: targetUrl,
    short_url: `${config.baseUrl}/${slug}`,
    expires_at: computedExpiry,
  });
});

// GET /api/links — list links created by any key
router.get('/', requireApiKey('links:read'), (req, res) => {
  const limit = Math.min(Number(req.query.limit || 50), 200);
  const offset = Number(req.query.offset || 0);

  const rows = getDb()
    .prepare(
      `SELECT id, slug, target_url, created_at, expires_at, click_count, is_active
       FROM links ORDER BY id DESC LIMIT ? OFFSET ?`
    )
    .all(limit, offset);

  res.json({ links: rows, limit, offset });
});

// GET /api/links/:slug — single link with its click count
router.get('/:slug', requireApiKey('links:read'), (req, res) => {
  const row = getDb().prepare('SELECT * FROM links WHERE slug = ?').get(req.params.slug);
  if (!row) return res.status(404).json({ error: 'not found' });
  res.json(row);
});

// DELETE /api/links/:slug — soft delete, then drop the cached slug
router.delete('/:slug', requireApiKey('links:write'), async (req, res) => {
  const info = getDb()
    .prepare('UPDATE links SET is_active = 0 WHERE slug = ? AND is_active = 1')
    .run(req.params.slug);

  if (info.changes === 0) return res.status(404).json({ error: 'not found' });

  await cache.del(`slug:${req.params.slug}`);
  res.status(204).end();
});

module.exports = router;
