```typescript
function isPlainObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
  const result: Record<string, unknown> = {};

  // Copy all properties from a
  for (const key in a) {
    if (Object.prototype.hasOwnProperty.call(a, key)) {
      result[key] = a[key];
    }
  }

  // Merge/replace properties from b
  for (const key in b) {
    if (Object.prototype.hasOwnProperty.call(b, key)) {
      const aValue = a[key];
      const bValue = b[key];

      if (isPlainObject(aValue) && isPlainObject(bValue)) {
        result[key] = deepMerge(aValue, bValue);
      } else {
        result[key] = bValue;
      }
    }
  }

  return result;
}
```