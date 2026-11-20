const assert = require('node:assert/strict');
const { parseQuery } = require('./solution.cjs');
assert.deepEqual(parseQuery('?a=1&b=2&a=3'), { a: ['1', '3'], b: '2' });
assert.deepEqual(parseQuery('q=hello+world&city=%E5%8C%97%E4%BA%AC'), { q: 'hello world', city: '北京' });
assert.deepEqual(parseQuery('flag&&x=&y=a%3Db'), { flag: '', x: '', y: 'a=b' });
assert.deepEqual(parseQuery(''), {});
assert.deepEqual(parseQuery('?'), {});
console.log('OK');
