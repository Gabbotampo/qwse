'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { Bus } = require('../src/bus');
const { Store } = require('../src/store');
const { attachLogger } = require('../src/logger');

test('two once listeners in a row', () => {
  const b = new Bus();
  const seen = [];
  b.once('x', () => seen.push(1));
  b.once('x', () => seen.push(2));
  b.on('x', () => seen.push(3));
  b.emit('x');
  b.emit('x');
  assert.deepStrictEqual(seen, [1, 2, 3, 3]);
  assert.strictEqual(b.count('x'), 1);
});

test('unsubscribe removes its own registration', () => {
  const b = new Bus();
  const seen = [];
  const f = (v) => seen.push(v);
  b.on('x', f);
  const offOnce = b.once('x', f);
  offOnce();
  b.emit('x', 'a');
  b.emit('x', 'b');
  assert.deepStrictEqual(seen, ['a', 'b']);
});

test('same function twice, remove one', () => {
  const b = new Bus();
  let n = 0;
  const f = () => n++;
  const off1 = b.on('x', f);
  b.on('x', f);
  off1();
  b.emit('x');
  assert.strictEqual(n, 1);
});

test('logger sees every change', () => {
  const s = new Store();
  const sink = [];
  attachLogger(s, sink);
  s.set('a', 1);
  s.set('b', 2);
  assert.deepStrictEqual(sink, ['first change: a', 'a=1', 'b=2']);
});

test('listener removing itself during emit', () => {
  const b = new Bus();
  const seen = [];
  let off;
  off = b.on('x', () => { seen.push('self'); off(); });
  b.on('x', () => seen.push('next'));
  b.emit('x');
  b.emit('x');
  assert.deepStrictEqual(seen, ['self', 'next', 'next']);
});
