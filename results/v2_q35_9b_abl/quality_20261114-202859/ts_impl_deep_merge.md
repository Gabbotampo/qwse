```typescript
export function deepMerge<T extends Record<string, unknown>, U extends Record<string, unknown>>(
  a: T,
  b: U
): Record<string, unknown> {
  const result: Record<string, unknown> = { ...a };

  for (const key in b) {
    const valueB = b[key];
    const valueA = result[key];

    if (
      typeof valueA === 'object' &&
      typeof valueB === 'object' &&
      valueA !== null &&
      valueB !== null &&
      !Array.isArray(valueA) &&
      !Array.isArray(valueB)
    ) {
      result[key] = deepMerge(valueA, valueB);
    } else {
      result[key] = valueB;
    }
  }

  return result;
}
```