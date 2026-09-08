'use strict';

const crypto = require('node:crypto');
const { getDb } = require('./db');

/**
 * API key authentication.
 *
 * Clients send their key in the `x-api-key` request header. Keys are stored as
 * SHA-256 hashes in the api_keys table; the plaintext key is shown once, at
 * creation time, and never persisted.
 */

function hashKey(plaintext) {
  return crypto.createHash('sha256').update(plaintext).digest('hex');
}

function requireApiKey(...requiredScopes) {
  return function apiKeyMiddleware(req, res, next) {
    const presented = req.get('x-api-key');

    if (!presented) {
      return res.status(401).json({ error: 'missing x-api-key header' });
    }

    const key = getDb()
      .prepare('SELECT * FROM api_keys WHERE key_hash = ? AND revoked_at IS NULL')
      .get(hashKey(presented));

    if (!key) {
      return res.status(401).json({ error: 'invalid or revoked api key' });
    }

    const scopes = key.scopes.split(',').map((s) => s.trim());
    const missing = requiredScopes.filter((s) => !scopes.includes(s));
    if (missing.length > 0) {
      return res.status(403).json({ error: `missing scope: ${missing.join(', ')}` });
    }

    getDb()
      .prepare("UPDATE api_keys SET last_used_at = datetime('now') WHERE id = ?")
      .run(key.id);

    req.apiKey = { id: key.id, name: key.name, scopes };
    next();
  };
}

module.exports = { requireApiKey, hashKey };
