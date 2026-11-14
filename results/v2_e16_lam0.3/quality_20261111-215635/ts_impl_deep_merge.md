```ts
function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
  const result = { ...a };
  for (const [key, value] of Object.entries(b)) {
    if (value instanceof Object && !(value instanceof Array)) {
      if (result[key] instanceof Object && !(result[key] instanceof Array)) {
        result[key] = deepMerge(result[key] as Record<string, unknown>, value as Record<string, unknown>);
      } else {
        result[key] = { ...value };
      }
    } else {
      result[key] = value;
    }
  }
  return result;
}
```