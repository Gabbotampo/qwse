'use strict';
const { OPS } = require('./query');
const { coerce } = require('./values');

// 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
function parse(text) {
  const OPS = { eq: 1, ne: 1, gt: 1, lt: 1, in: 1, between: 1 };

  const query = {};
  for (const clause of text.split(/\s+and\s+/)) {
    const m = clause.trim().match(/^(\w+)\s+(\w+)\s+(.+)$/);
    if (!m) throw new Error(`bad clause: ${clause}`);
    const [, field, op, raw] = m;
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
    if (op === 'in') {
      query[field] = {
        ...query[field],
        [op]: raw.trim().split(/\s*,\s*/).map(coerce)
      };
    } else if (op === 'between') {
      const parts = raw.trim().split(/\s*,\s*/);
      if (parts.length !== 2) {
        throw new Error(`invalid between clause: ${raw}`);
      }
      const [min, max] = parts.map(coerce);
      query[field] = {
        ...query[field],
        [op]: [min, max]
      };
    } else {
      query[field] = { ...(query[field] || {}), [op]: coerce(raw.trim()) };
    }
  }
  return query;
}

module.exports = { parse };
