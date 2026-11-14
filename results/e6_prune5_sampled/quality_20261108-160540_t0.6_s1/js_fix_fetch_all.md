```javascript
async function fetchAll(ids, fetchOne) {
  const results = [];
  const promises = [];
  ids.forEach((id) => {
    promises.push(fetchOne(id));
  });
  for (const promise of promises) {
    results.push(await promise);
  }
  return results;
}

module.exports = { fetchAll };
```