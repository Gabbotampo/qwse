```ts
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    if (!query) return result;
    
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (!pair) continue;
        let [key, value] = pair.split('=', 2);
        key = key.replace(/\+/g, ' ').replace(/%20/g, ' ');
        value = value ? value.replace(/\+/g, ' ').replace(/%20/g, ' ') : '';
        if (key.includes('=')) {
            key = key.split('=')[0];
            value = value ? value.replace(/\+/g, ' ').replace(/%20/g, ' ') : '';
        }
        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }
    return result;
}
```