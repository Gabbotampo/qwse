const assert = require('node:assert/strict');
const { groupBy } = require('./solution.cjs');
const g = groupBy([1, 2, 3, 4, 5, 6], (x) => x % 3);
assert.deepEqual([...g.entries()], [[1, [1, 4]], [2, [2, 5]], [0, [3, 6]]]);
assert.equal(groupBy([], (x) => x).size, 0);
const w = groupBy(['苹果', '香蕉', '梨'], (s) => s.length);
assert.deepEqual(w.get(2), ['苹果', '香蕉']);
console.log('OK');
