'use strict';

const OPS = {
  eq: (a, b) => a === b,
  ne: (a, b) => a !== b,
  gt: (a, b) => a > b,
  lt: (a, b) => a < b,
  in: (a, [min, max]) => a >= min && a <= max,
  between: (a, [min, max]) => a >= min && a <= max,
};

function matches(row, query) {
  return Object.entries(query).every(([field, cond]) =>
    Object.entries(cond).every(([op, value]) => {
      const fn = OPS[op];
      if (!fn) throw new Error(`unknown operator ${op}`);
      return fn(row[field], value);
    })
  );
}

function filter(rows, query) {
  return rows.filter((r) => matches(r, query));
}

module.exports = { OPS, filter, matches };