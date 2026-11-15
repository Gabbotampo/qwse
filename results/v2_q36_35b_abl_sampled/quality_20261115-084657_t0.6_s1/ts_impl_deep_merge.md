```typescript
export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
  const result: Record<string, unknown> = { ...a };

  for (const key of Object.keys(b)) {
    const valA = result[key];
    const valB = b[key];

    if (
      isPlainObject(valA) &&
      isPlainObject(valB)
    ) {
      result[key] = deepMerge(valA, valB);
    } else {
      result[key] = valB;
    }
  }

  return result;
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  if (value === null || typeof value !== 'object') {
    return false;
  }
  const proto = Object.getPrototypeOf(value);
  return proto === Object.prototype || proto === null;
}
```