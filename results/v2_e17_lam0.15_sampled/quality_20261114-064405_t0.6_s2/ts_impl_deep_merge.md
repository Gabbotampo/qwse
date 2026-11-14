```typescript
export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
    const result = { ...a };
    for (const [key, value] of Object.entries(b)) {
        if (key in result && typeof result[key] === 'object' && typeof value === 'object') {
            result[key] = deepMerge(result[key] as Record<string, unknown>, value as Record<string, unknown>);
        } else {
            result[key] = value;
        }
    }
    return result;
}
```