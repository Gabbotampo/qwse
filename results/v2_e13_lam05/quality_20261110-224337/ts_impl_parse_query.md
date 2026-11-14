```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    // Remove optional leading '?'
    if (qs.startsWith('?')) {
        qs = qs.slice(1);
    }
    
    const result: Record<string, string | string[]> = {};
    
    // Split by '&' to get each key-value pair
    const pairs = qs.split('&');
    
    for (const pair of pairs) {
        // Skip empty pairs
        if (!pair) {
            continue;
        }
        
        // Split by '=' to get key and value
        const [keyPart, valuePart] = pair.split('=', 1);
        
        // Decode key and value
        let key = decodeURIComponent(keyPart.replace('+', ' '));
        let value = decodeURIComponent(valuePart.replace('+', ' '));
        
        // If no value, set to empty string
        if (valuePart === undefined) {
            value = '';
        }
        
        // If key already exists, append to array
        if (key in result) {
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