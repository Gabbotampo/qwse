```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (query === '') return result;

    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = value !== undefined
            ? decodeURIComponent(value.replace(/\+/g, ' '))
            : '';

        if (result.hasOwnProperty(decodedKey)) {
            const existing = result[decodedKey];
            if (Array.isArray(existing)) {
                existing.push(decodedValue);
            } else {
                result[decodedKey] = [existing, decodedValue];
            }
        } else {
            result[decodedKey] = decodedValue;
        }
    }

    return result;
}
```