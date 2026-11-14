const assert = require('node:assert/strict');
const { fetchAll } = require('./solution.cjs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const got = await fetchAll([1, 2, 3], async (id) => { await sleep(40 - id * 10); return id * 10; });
  assert.deepEqual(got, [10, 20, 30]);
  assert.deepEqual(await fetchAll([], async () => 1), []);
  console.log('OK');
})().catch((e) => { console.error(e); process.exit(1); });
