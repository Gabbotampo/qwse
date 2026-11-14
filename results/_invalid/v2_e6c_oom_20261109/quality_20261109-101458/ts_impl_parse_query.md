```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (query) {
        const pairs = query.split('&');
        for (const pair of pairs) {
            const [key, value] = pair.split('=', 2);
            if (key === undefined) continue;

            if (value === undefined) {
                result[key] = "";
            } else {
                const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
                const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

                if (result[decodedKey] === undefined) {
                    result[decodedKey] = decodedValue;
                } else {
                    const existing = result[decodedKey] as string[];
                    existing.push(decodedValue);
                    result[decodedKey] = existing;
                }
            }
        }
    }

    return result;
}
```