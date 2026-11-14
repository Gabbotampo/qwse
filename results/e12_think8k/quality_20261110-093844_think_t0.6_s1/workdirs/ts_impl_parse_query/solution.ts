export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.replace(/^[\?]/, '');
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const eqIdx = pair.indexOf('=');
        const keyPart = pair.slice(0, eqIdx);
        const valuePart = pair.slice(eqIdx + 1);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));
        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                (result[key] as string[]).push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }
    return result;
}
