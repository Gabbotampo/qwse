export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^[\?]/, '');
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};

    for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = valuePart !== undefined 
            ? decodeURIComponent(valuePart.replace(/\+/g, ' ')) 
            : '';
        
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
