```javascript
async function fetchAll(ids, fetchOne) {
  const results = [];
  const promises = ids.map(async (id) => {
    results.push(await fetchOne(id));
  });
  await Promise.all(promises);
  return results;
}

module.exports = { fetchAll };
```