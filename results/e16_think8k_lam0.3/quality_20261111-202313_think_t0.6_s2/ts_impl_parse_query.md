```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let pairs: string[] = [];
    let start = 0;
    let i = 0;
    let length = qs.length;

    // Skip leading '?'
    if (qs.startsWith('?')) {
        start = 1;
    }

    // Split into pairs
    while (i < length) {
        if (qs[i] === '&') {
            pairs.push(qs.slice(start, i));
            start = i + 1;
        } else if (i === length - 1) {
            pairs.push(qs.slice(start, i + 1));
        }
        i++;
    }

    // Process each pair
    for (const pair of pairs) {
        if (pair === '') continue;
        const equalIndex = pair.indexOf('=');
        let key = pair.slice(0, equalIndex);
        let value = equalIndex === -1 ? '' : pair.slice(equalIndex + 1);

        // Decode key and value
        key = decodeURIComponent(key.replace(/\+/g, ' '));
        value = decodeURIComponent(value.replace(/\+/g, ' '));

        if (result.hasOwnProperty(key)) {
            const existing = result[key];
            if (Array.isArray(existing)) {
                existing.push(value);
            } else {
                result[key] = [existing, value];
            }
        } else {
            result[key] = value;
        }
    }

    return result;
}
```