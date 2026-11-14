async function fetchAll(ids, fetchOne) {
  const results = await Promise.all(ids.map(fetchOne));
  return results;
}

module.exports = { fetchAll };
