'use strict';

// '42' -> 42, '3.5' -> 3.5, '18,30' -> [18, 30], anything else stays a string
function coerce(text) {
  if (/^-?\d+(\.\d+)?$/.test(text)) return Number(text);
  const parts = text.split(',');
  if (parts.length === 1) return parts[0];
  return parts.map(p => /^-?\d+(\.\d+)?$/.test(p) ? Number(p) : p);
}

module.exports = { coerce };
