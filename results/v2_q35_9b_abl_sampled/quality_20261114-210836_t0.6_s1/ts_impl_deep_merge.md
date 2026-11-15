```typescript
type DeepMerge = <T extends Record<string, unknown>, U extends Record<string, unknown>>(
  a: T,
  b: U
) => Record<string, unknown>;

export function deepMerge<T extends Record<string, unknown>, U extends Record<string, unknown>>(
  a: T,
  b: U
): Record<string, unknown> {
  const result: Record<string, unknown> = {};

  function merge(current: Record<string, unknown>, next: Record<string, unknown>) {
    for (const key in next) {
      if (Object.prototype.hasOwnProperty.call(next, key)) {
        const nextVal = next[key];
        const currentVal = current[key];

        if (
          typeof currentVal === 'object' &&
          !Array.isArray(currentVal) &&
          typeof nextVal === 'object' &&
          !Array.isArray(nextVal) &&
          currentVal !== null &&
          nextVal !== null
        ) {
          result[key] = merge(currentVal, nextVal);
        } else {
          result[key] = nextVal;
        }
      }
    }

    return result;
  }

  if (Object.keys(b).length > 0) {
    return merge(a, b);
  }

  return a;
}
```