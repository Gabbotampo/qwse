```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (query === '') return result;

    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        if (key === undefined) continue;

        if (result[key] === undefined) {
            result[key] = value === undefined ? '' : decodeURIComponent(value.replace(/\+/g, ' '));
        } else {
            if (Array.isArray(result[key])) {
                result[key] = [...result[key], value === undefined ? '' : decodeURIComponent(value.replace(/\+/g, ' '))];
            } else {
                result[key] = [result[key], value === undefined ? '' : decodeURIComponent(value.replace(/\+/g, ' '))];
            }
        }
    }

    return result;
}
```