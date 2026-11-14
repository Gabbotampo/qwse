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
            result[key] = '';
        } else {
            if (!result[key]) {
                result[key] = [value];
            } else {
                result[key] = [...result[key], value];
            }
        }
    }

    for (const key in result) {
        const val = result[key];
        if (Array.isArray(val)) {
            result[key] = val.map(v => decodeURIComponent(v.replace('+', ' ')));
        } else {
            result[key] = decodeURIComponent(result[key] as string).replace('+', ' ');
        }
    }

    return result;
}
```