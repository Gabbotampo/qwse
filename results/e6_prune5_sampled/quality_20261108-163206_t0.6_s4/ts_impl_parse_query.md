```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const parts = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = parts.split('&');

    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        if (key === undefined) continue;

        const decodedKey = decodeURIComponent(key.replace('+', ' '));
        let decodedValue = '';

        if (value !== undefined) {
            decodedValue = decodeURIComponent(value.replace('+', ' '));
        }

        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey].push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }

    return result;
}
```