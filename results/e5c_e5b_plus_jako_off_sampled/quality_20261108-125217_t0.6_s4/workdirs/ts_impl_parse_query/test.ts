import { parseQuery } from './solution.ts';
import assert from 'node:assert/strict';
assert.deepEqual(parseQuery('?a=1&b=hello+world&a=2&c'), { a: ['1', '2'], b: 'hello world', c: '' });
assert.deepEqual(parseQuery(''), {});
assert.deepEqual(parseQuery('x=%E2%9C%93&&y=a=b'), { x: '\u2713', y: 'a=b' });
assert.deepEqual(parseQuery('k=1&k=2&k=3'), { k: ['1', '2', '3'] });
console.log('OK');
