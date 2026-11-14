```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (query) {
        const pairs = query.split('&');
        for (const pair of pairs) {
            const [key, value] = pair.split('=', 2);
            if (!key) continue;

            if (value === undefined) {
                result[key] = "";
            } else {
                const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
                if (result[key] === undefined) {
                    result[key] = decodedValue;
                } else {
                    const existing = result[key] as string[];
                    existing.push(decodedValue);
                    result[key] = existing;
                }
            }
        }
    }

    return result;
}
```