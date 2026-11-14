'use strict';
const { OPS } = require('./query');
const { coerce } = require('./values');

// 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
function parse(text) {
  const OPS = require('./query').OPS;

  const query = {};
  for (const clause of text.split(/\s+and\s+/)) {
    const m = clause.trim().match(/^(\w+)\s+(\w+)\s+(.+)$/);
    if (!m) throw new Error(`bad clause: ${clause}`);
    const [, field, op, raw] = m;
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
  if (op === 'in') {
    const values = raw.split(',').map(v => coerce(v.trim()));
    query[field] = { ...(query[field] || {}), [op]: values };
  } else if (op === 'between') {
    const [v1, v2] = raw.split(',').map(v => coerce(v.trim()));
    query[field] = { ...(query[field] || {}), [op]: [v1, v2] };
  } else {
    query[field] = { ...(query[field] || {}), [op]: coerce(raw.trim()) };
  }
  }
  return query;
}

module.exports = { parse };
