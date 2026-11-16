## 问题原因

原代码在每次循环中调用 `groups.set(key, [item])`，这会**覆盖**之前同组的所有元素，只保留当前元素。例如，如果前两个元素属于同一组，第二个元素会替换第一个，导致每组只剩下最后一个元素。

正确的做法是：如果键已存在，则将当前元素**追加**到该组的数组中；如果键不存在，则创建一个新的数组并放入当前元素。

## 修复后的代码

```javascript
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
```