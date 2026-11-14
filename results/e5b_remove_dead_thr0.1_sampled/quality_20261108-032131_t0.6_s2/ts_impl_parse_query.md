```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (!query) return result;

    const pairs = query.split('&');
    for (const pair of pairs) {
        if (!pair) continue;
        const [key, value] = pair.split('=', 2);
        if (!key) continue;

        if (value === undefined) {
            result[key] = "";
        } else {
            if (!result[key]) {
                result[key] = [decodeURIComponent(value.replace(/\+/g, ' '))];
            } else {
                const existing = result[key] as string[];
                existing.push(decodeURIComponent(value.replace(/\+/g, ' ')));
                result[key] = existing;
            }
        }
    }

    return result;
}
```