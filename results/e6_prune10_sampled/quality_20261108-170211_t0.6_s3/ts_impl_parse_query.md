```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const parts = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = parts.split('&');

    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        if (key === undefined) continue;

        if (value === undefined) {
            result[key] = "";
        } else {
            if (result[key] instanceof Array) {
                result[key].push(value);
            } else {
                result[key] = value;
            }
        }
    }

    for (const key in result) {
        const val = result[key];
        if (typeof val === 'string') {
            result[key] = decodeURIComponent(val.replace(/\+/g, ' '));
        } else {
            result[key] = val.map(val => decodeURIComponent(val.replace(/\+/g, ' ')));
        }
    }

    return result;
}
```