// 按 keyFn 的返回值分组，返回 Map，组内保持原有顺序
function groupBy(items, keyFn) {
  const groups = new Map();
  for (const item of items) {
    const key = keyFn(item); // 计算分组键
    if (groups.has(key)) {
      groups.get(key).push(item);
    } else {
      groups.set(key, [item]);
    }
  }
  return groups;
}
module.exports = { groupBy };
