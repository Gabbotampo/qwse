```javascript
async function fetchAll(ids, fetchOne) {
  const promises = ids.map(async (id) => {
    return fetchOne(id);
  });
  const results = await Promise.all(promises);
  return results;
}

module.exports = { fetchAll };
```