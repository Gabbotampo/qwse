'use strict';
const { OPS } = require('./query');
const { coerce } = require('./values');

// 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
function parse(text) {
  const query = {};
  for (const clause of text.split(/\s+and\s+/)) {
    const m = clause.trim().match(/^\w+\s+(\w+)\s+(.+)$/);
    if (!m) throw new Error(`bad clause: ${clause}`);
    const [_, field, op, raw] = m;
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
    const values = raw.trim().split(/\s*,\s*/);
    query[field] = { ...(query[field] || {}), [op]: values.map(coerce) };
  }
  return query;
}

module.exports = { parse };