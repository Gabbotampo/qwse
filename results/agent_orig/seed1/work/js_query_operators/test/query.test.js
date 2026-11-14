'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { filter } = require('../src/query');
const { parse } = require('../src/parse');

const ROWS = [
  { name: 'ann', age: 31, status: 'open' },
  { name: 'bob', age: 17, status: 'closed' },
  { name: 'cy', age: 45, status: 'blocked' },
];

test('existing operators', () => {
  assert.deepStrictEqual(filter(ROWS, parse('age gt 30')).map((r) => r.name), ['ann', 'cy']);
  assert.deepStrictEqual(filter(ROWS, parse('age gt 30 and name ne cy')).map((r) => r.name), ['ann']);
  assert.throws(() => parse('age like 3'));
});
