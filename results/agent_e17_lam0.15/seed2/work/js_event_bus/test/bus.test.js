'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { Bus } = require('../src/bus');

test('on and off', () => {
  const b = new Bus();
  const seen = [];
  const off = b.on('x', (v) => seen.push(v));
  b.emit('x', 1);
  off();
  b.emit('x', 2);
  assert.deepStrictEqual(seen, [1]);
});

test('once does not skip the next listener', () => {
  const b = new Bus();
  const seen = [];
  b.once('x', () => seen.push('once'));
  b.on('x', () => seen.push('on'));
  b.emit('x');
  b.emit('x');
  assert.deepStrictEqual(seen, ['once', 'on', 'on']);
});
