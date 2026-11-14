```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    
    for (const pair of pairs) {
        if (pair === '') continue;
        const [key, value] = pair.split('=', 2);
        const decodedKey = decodeURIComponent(key.replace('+', ' '));
        let decodedValue: string;
        
        if (value === undefined) {
            decodedValue = '';
        } else {
            decodedValue = decodeURIComponent(value.replace('+', ' '));
        }
        
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            const existing = result[decodedKey] as string[];
            existing.push(decodedValue);
            result[decodedKey] = existing;
        }
    }
    
    return result;
}
```