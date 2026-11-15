'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { filter } = require('../src/query');
const { parse } = require('../src/parse');

const ROWS = [
  { name: 'ann', age: 31, status: 'open' },
  { name: 'bob', age: 17, status: 'closed' },
  { name: 'cy', age: 45, status: 'blocked' },
  { name: 'dee', age: 18, status: 'open' },
];
const names = (q) => filter(ROWS, q).map((r) => r.name);

test('in, object form', () => {
  assert.deepStrictEqual(names({ status: { in: ['open', 'blocked'] } }), ['ann', 'cy', 'dee']);
  assert.deepStrictEqual(names({ age: { in: [17, 45] } }), ['bob', 'cy']);
});

test('between, object form, inclusive', () => {
  assert.deepStrictEqual(names({ age: { between: [18, 31] } }), ['ann', 'dee']);
});

test('string form', () => {
  assert.deepStrictEqual(names(parse('status in open,blocked')), ['ann', 'cy', 'dee']);
  assert.deepStrictEqual(names(parse('age in 17,45')), ['bob', 'cy']);
  assert.deepStrictEqual(names(parse('age between 18,31')), ['ann', 'dee']);
  assert.deepStrictEqual(names(parse('age between 18,40 and status in open')), ['ann', 'dee']);
  assert.deepStrictEqual(parse('age between 1,2'), { age: { between: [1, 2] } });
});

test('old operators and errors unchanged', () => {
  assert.deepStrictEqual(names(parse('name eq bob')), ['bob']);
  assert.throws(() => parse('age like 3'));
  assert.throws(() => filter(ROWS, { age: { near: 3 } }));
});
