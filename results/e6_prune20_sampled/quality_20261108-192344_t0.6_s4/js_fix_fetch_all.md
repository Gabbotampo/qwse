```javascript
async function fetchAll(ids, fetchOne) {
  const results = [];
  const promises = [];
  ids.forEach((id) => {
    promises.push(fetchOne(id));
  });
  const resultsArray = await Promise.all(promises);
  return resultsArray;
}

module.exports = { fetchAll };
```