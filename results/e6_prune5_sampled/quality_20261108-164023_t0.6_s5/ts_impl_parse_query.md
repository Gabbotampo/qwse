```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const parts = qs.replace(/^\?/, '').split('&');

    for (const part of parts) {
        if (part === '') continue;
        const [key, value] = part.split('=', 2);
        if (key == null) continue;

        if (value === undefined) {
            result[key] = "";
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