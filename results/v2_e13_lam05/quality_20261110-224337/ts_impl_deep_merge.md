```ts
export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {
    const result = { ...a };
    
    for (const key in b) {
        if (b.hasOwnProperty(key)) {
            const aVal = a[key];
            const bVal = b[key];
            
            if (aVal !== undefined && typeof aVal === 'object' && aVal !== null &&
                bVal !== undefined && typeof bVal === 'object' && bVal !== null) {
                // Both are objects, merge recursively
                result[key] = deepMerge(aVal, bVal);
            } else {
                // Replace with b's value
                result[key] = bVal;
            }
        }
    }
    
    return result;
}
```