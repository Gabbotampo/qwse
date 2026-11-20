## 问题原因

原代码在每次遍历到元素时，都使用 `groups.set(key, [item])` 将元素放入 Map。`set` 方法会**覆盖**该 key 对应的值，而不是追加。因此，无论前面有多少个元素属于同一个 key，最终 Map 中每个 key 只保留**最后一个**被处理的元素（以单元素数组形式存在）。

正确的做法是：如果 key 已存在，则将新元素**追加**到已有的数组中；如果 key 不存在，则创建一个新的数组并放入该元素。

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