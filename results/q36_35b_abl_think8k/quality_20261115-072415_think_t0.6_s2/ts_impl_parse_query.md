

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    qs = qs.replace(/^\?/, '');
    if (!qs) return {};

    const result: Record<string, string | string[]> = {};
    const decode = (str: string) => decodeURIComponent(str.replace(/\+/g, ' '));

    for (const pair of qs.split('&')) {
        if (pair === '') continue;

        const eqIndex = pair.indexOf('=');
        const key = eqIndex === -1 ? pair : pair.slice(0, eqIndex);
        const value = eqIndex === -1 ? '' : pair.slice(eqIndex + 1);

        const decodedKey = decode(key);
        const decodedValue = decode(value);

        if (decodedKey in result) {
            const existing = result[decodedKey];
            if (Array.isArray(existing)) {
                existing.push(decodedValue);
            } else {
                result[decodedKey] = [existing, decodedValue];
            }
        } else {
            result[decodedKey] = decodedValue;
        }
    }

    return result;
}
```