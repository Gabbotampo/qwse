```javascript
async function fetchAll(ids, fetchOne) {
  const results = [];
  const promises = ids.map(async (id) => {
    const result = await fetchOne(id);
    results.push(result);
  });
  await Promise.all(promises);
  return results;
}

module.exports = { fetchAll };
```