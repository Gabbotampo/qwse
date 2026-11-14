```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const parts = qs.replace(/^\?/, '').split('&');
    
    for (const part of parts) {
        if (part === '') continue;
        const [key, value] = part.split('=', 2);
        if (key === undefined) continue;
        
        if (value === undefined) {
            result[key] = "";
        } else {
            if (result[key] instanceof Array) {
                result[key].push(value);
            } else {
                result[key] = [value];
            }
        }
    }
    
    for (const key in result) {
        const val = result[key];
        if (val instanceof Array) {
            result[key] = val.map(v => decodeURIComponent(v.replace(/\+/g, ' ')));
        } else {
            result[key] = decodeURIComponent(result[key].replace(/\+/g, ' '));
        }
    }
    
    return result;
}
```