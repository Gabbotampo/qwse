```typescript
export function deepMerge<T extends Record<string, unknown>>(
  a: T,
  b: T
): T {
  if (a === b) {
    return a;
  }

  if (
    typeof a === 'object' &&
    a !== null &&
    typeof b === 'object' &&
    b !== null &&
    !Array.isArray(a) &&
    !Array.isArray(b)
  ) {
    const result = { ...a };
    for (const key in b) {
      if (Object.prototype.hasOwnProperty.call(b, key)) {
        result[key] = deepMerge(result[key], b[key]);
      }
    }
    return result;
  }

  return { ...b };
}
```