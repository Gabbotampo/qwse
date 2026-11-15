

```javascript
async function fetchAll(ids, fetchOne) {
  const results = await Promise.all(
    ids.map(async (id) => {
      return await fetchOne(id);
    })
  );
  return results;
}

module.exports = { fetchAll };
```