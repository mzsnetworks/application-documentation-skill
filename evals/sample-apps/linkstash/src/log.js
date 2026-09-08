'use strict';

const config = require('./config');

const LEVELS = { error: 0, warn: 1, info: 2, debug: 3 };

function emit(level, message) {
  if (LEVELS[level] > (LEVELS[config.logLevel] ?? 2)) return;
  process.stdout.write(
    `${JSON.stringify({ ts: new Date().toISOString(), level, message })}\n`
  );
}

module.exports = {
  error: (m) => emit('error', m),
  warn: (m) => emit('warn', m),
  info: (m) => emit('info', m),
  debug: (m) => emit('debug', m),
};
