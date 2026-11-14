```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    
    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=');
        if (key === undefined) continue;
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        let decodedValue: string;
        if (value === undefined) {
            decodedValue = '';
        } else {
            decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        }
        
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey] = [...result[decodedKey], decodedValue];
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }
    
    return result;
}
```