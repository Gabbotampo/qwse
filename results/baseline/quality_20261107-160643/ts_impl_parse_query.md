```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (!query) return result;

    const pairs = query.split('&');
    for (const pair of pairs) {
        if (!pair) continue;
        const [key, value] = pair.split('=', 2);
        if (!key) continue;

        if (value === undefined) {
            result[key] = '';
        } else {
            if (result[key] === undefined) {
                result[key] = [value];
            } else {
                (result[key] as string[]).push(value);
            }
        }
    }

    for (const key in result) {
        const value = result[key];
        if (Array.isArray(value)) {
            result[key] = value.map(v => decodeURIComponent(v.replace('+', ' ')));
        } else {
            result[key] = decodeURIComponent(value.replace('+', ' '));
        }
    }

    return result;
}
```