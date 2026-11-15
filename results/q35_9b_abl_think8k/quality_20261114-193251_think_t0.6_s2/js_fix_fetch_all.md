<think>

</think>

```javascript
async function fetchAll(ids, fetchOne) {
  const results = new Array(ids.length);
  for (let i = 0; i < ids.length; i++) {
    results[i] = await fetchOne(ids[i]);
  }
  return results;
}

module.exports = { fetchAll };
```