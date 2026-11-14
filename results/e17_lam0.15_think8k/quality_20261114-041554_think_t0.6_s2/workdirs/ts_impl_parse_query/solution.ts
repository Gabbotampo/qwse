export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.replace(/^[\?]/, '');
    const parts = query.split('&');

    for (const part of parts) {
        if (part === '') continue;
        const [keyStr, valueStr] = part.split('=', 2);
        const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const value = valueStr 
            ? decodeURIComponent(valueStr.replace(/\+/g, ' ')) 
            : '';
        if (result[key] === undefined) {
            result[key] = value;
        } else if (Array.isArray(result[key])) {
            result[key].push(value);
        } else {
            result[key] = [result[key], value];
        }
    }
    return result;
}
