async function fetchAll(ids, fetchOne) {
  const promises = ids.map(id => fetchOne(id));
  return await Promise.all(promises);
}

module.exports = { fetchAll };
