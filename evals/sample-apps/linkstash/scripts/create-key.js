'use strict';

const crypto = require('node:crypto');
const { getDb } = require('../src/db');
const { hashKey } = require('../src/auth');

// Usage: npm run keys:create -- "ci-pipeline" links:read,links:write
const name = process.argv[2];
const scopes = process.argv[3] || 'links:read,links:write';

if (!name) {
  console.error('usage: node scripts/create-key.js <name> [scopes]');
  process.exit(1);
}

const plaintext = `ls_${crypto.randomBytes(24).toString('hex')}`;

getDb()
  .prepare('INSERT INTO api_keys (name, key_hash, scopes) VALUES (?, ?, ?)')
  .run(name, hashKey(plaintext), scopes);

console.log(`created key "${name}" with scopes ${scopes}`);
console.log(`x-api-key: ${plaintext}`);
console.log('This is the only time the key is shown. Store it now.');
