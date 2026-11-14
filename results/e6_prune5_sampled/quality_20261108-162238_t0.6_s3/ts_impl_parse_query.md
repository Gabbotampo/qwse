```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const parts = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = parts.split('&');

    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        if (key === undefined) continue;

        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        let decodedValue: string;

        if (value === undefined) {
            decodedValue = '';
        } else {
            decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        }

        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            const existing = result[decodedKey] as string[];
            existing.push(decodedValue);
            result[decodedKey] = existing;
        }
    }

    return result;
}
```