```ts
function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
  const result: Record<string, unknown> = { ...a };
  for (const key in b) {
    if (b.hasOwnProperty(key)) {
      const value = b[key];
      if (typeof value === 'object' && value !== null) {
        result[key] = deepMerge(a[key] as Record<string, unknown>, value);
      } else {
        result[key] = value;
      }
    }
  }
  return result;
}
```