export function parseQuery(qs: string): Record<string, string | string[]> {
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts.slice(1).join('=');
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = [decodedValue];
        } else {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey].push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }
    return result;
}
