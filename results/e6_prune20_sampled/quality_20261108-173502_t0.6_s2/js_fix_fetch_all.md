```javascript
async function fetchAll(ids, fetchOne) {
  const results = [];
  const promises = [];
  ids.forEach((id) => {
    promises.push(fetchOne(id));
  });
  const resolved = await Promise.all(promises);
  return resolved;
}

module.exports = { fetchAll };
```