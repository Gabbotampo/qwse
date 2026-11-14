```typescript
function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
    const result = { ...a };
    for (const key in b) {
        if (b.hasOwnProperty(key)) {
            if (typeof result[key] === 'object' && result[key] !== null && typeof b[key] === 'object' && b[key] !== null) {
                result[key] = deepMerge(result[key] as Record<string, unknown>, b[key] as Record<string, unknown>);
            } else {
                result[key] = b[key];
            }
        }
    }
    return result;
}
```