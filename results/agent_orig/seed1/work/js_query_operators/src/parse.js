'use strict';
const { OPS } = require('./query');

// Handle 'in' and 'between' operators
const { coerce } = require('./values');

// Process 'in' and 'between' operators

// 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
function parse(text) {
  const query = {};
  for (const clause of text.split(/\s+and\s+/)) {
    const m = clause.trim().match(/^(\w+)\s+(\w+)\s+(.+)$/);
    if (!m) throw new Error(`bad clause: ${clause}`);
    const [, field, op, raw] = m;
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
    query[field] = { ...(query[field] || {}), [op]: coerce(raw.trim()) };
  }
  return query;
}

module.exports = { parse };
