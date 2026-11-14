export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts[1] || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result.hasOwnProperty(key)) {
            if (Array.isArray(result[key])) {
                result[key].push(decodedValue);
            } else {
                result[key] = [result[key], decodedValue];
            }
        } else {
            result[key] = decodedValue;
        }
    }
    return result;
}
