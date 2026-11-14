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
            if (result[key] === undefined) {
                result[key] = value;
            } else {
                const existing = result[key] as string[];
                existing.push(value);
                result[key] = existing;
            }
        }
    }

    for (const key in result) {
        const val = result[key];
        if (typeof val === 'string') {
            result[key] = decodeURIComponent(val.replace(/\+/g, ' '));
        } else {
            for (let i = 0; i < val.length; i++) {
                val[i] = decodeURIComponent(val[i].replace(/\+/g, ' '));
            }
        }
    }

    return result;
}
```