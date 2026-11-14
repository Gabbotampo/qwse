```typescript
export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
    const result: Record<string, unknown> = { ...a };

    for (const key in b) {
        const value = b[key];
        if (value !== undefined) {
            if (typeof value === 'object' && value !== null && typeof a[key] === 'object' && a[key] !== null) {
                result[key] = deepMerge(a[key] as Record<string, unknown>, value);
            } else {
                result[key] = value;
            }
        }
    }

    return result;
}
```