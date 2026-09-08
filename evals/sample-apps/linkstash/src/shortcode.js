'use strict';

const { customAlphabet } = require('nanoid');

// Unambiguous alphabet: no 0/O or 1/l/I, so slugs survive being read aloud.
const ALPHABET = '23456789abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ';
const SLUG_PATTERN = /^[A-Za-z0-9_-]{3,32}$/;

const generate = customAlphabet(ALPHABET, 7);

function isValidSlug(slug) {
  return SLUG_PATTERN.test(slug);
}

function isValidTargetUrl(url) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === 'http:' || parsed.protocol === 'https:';
  } catch {
    return false;
  }
}

module.exports = { generate, isValidSlug, isValidTargetUrl, SLUG_PATTERN };
