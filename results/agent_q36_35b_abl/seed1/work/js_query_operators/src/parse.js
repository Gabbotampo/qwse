'use strict';
const { OPS } = require('./query');
const { coerce } = require('./values');

// 'age gt 30 and name eq bob' -> { age: { gt: 30 }, name: { eq: 'bob' } }
function parse(text) {
  const query = {};
  for (const clause of text.split(/\s+and\s+/)) {
    const m = clause.trim().match(/^(\w+)\s+(\w+)\s+(.+)$/);
    if (!m) throw new Error(`bad clause: ${clause}`);
    const [, field, op, raw] = m;
    if (!OPS[op]) throw new Error(`unknown operator ${op}`);
    let value = coerce(raw.trim());
    if (op === 'in') {
      value = raw.trim().split(',').map(v => coerce(v.trim()));
    } else if (op === 'between') {
      const parts = raw.trim().split(',').map(v => coerce(v.trim()));
      value = [parts[0], parts[1]];
    }
    query[field] = { ...(query[field] || {}), [op]: value };
  }
  return query;
}

module.exports = { parse };
