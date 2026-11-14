export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    if (query === '') return result;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const [keyStr, valueStr] = pair.split('=', 2);
        const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const value = valueStr === undefined ? '' : decodeURIComponent(valueStr.replace(/\+/g, ' '));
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
