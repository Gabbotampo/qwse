```ts
function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
  const result = { ...a };
  for (const [key, value] of Object.entries(b)) {
    if (typeof value === 'object' && value !== null) {
      if (result[key] === null || typeof result[key] !== 'object') {
        result[key] = { ...value };
      } else {
        result[key] = deepMerge(result[key] as Record<string, unknown>, value);
      }
    } else {
      result[key] = value;
    }
  }
  return result;
}
```