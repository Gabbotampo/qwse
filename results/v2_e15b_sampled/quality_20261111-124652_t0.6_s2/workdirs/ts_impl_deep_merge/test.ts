import { deepMerge } from './solution.ts';
import assert from 'node:assert/strict';
const a = { x: 1, o: { p: 1, q: { r: 1 } }, arr: [1, 2] }; const b = { o: { q: { s: 2 } }, arr: [3], y: null };
const m = deepMerge(a, b);
assert.deepEqual(m, { x: 1, o: { p: 1, q: { r: 1, s: 2 } }, arr: [3], y: null });
assert.deepEqual(a, { x: 1, o: { p: 1, q: { r: 1 } }, arr: [1, 2] });
assert.notEqual(m.o, a.o);
console.log('OK');
