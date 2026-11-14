```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.startsWith('?') ? qs.slice(1) : qs;

    if (query === '') return result;

    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        let decodedValue: string | string[];
        if (value === undefined) {
            decodedValue = '';
        } else {
            decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        }

        if (result.hasOwnProperty(decodedKey)) {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey].push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        } else {
            result[decodedKey] = decodedValue;
        }
    }

    return result;
}
```