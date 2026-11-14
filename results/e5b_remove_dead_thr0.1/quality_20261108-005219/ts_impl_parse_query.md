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
                result[key] = value;
            } else {
                if (Array.isArray(result[key])) {
                    result[key] = [...result[key], value];
                } else {
                    result[key] = [result[key], value];
                }
            }
        }
    }

    for (const key in result) {
        const val = result[key];
        if (typeof val === 'string') {
            result[key] = decodeURIComponent(val.replace(/\+/g, ' '));
        } else {
            result[key] = val.map(v => decodeURIComponent(v.replace(/\+/g, ' ')));
        }
    }

    return result;
}
```