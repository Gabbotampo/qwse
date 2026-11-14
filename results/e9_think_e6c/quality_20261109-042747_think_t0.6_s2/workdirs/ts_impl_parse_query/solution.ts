export function parseQuery(qs: string): Record<string, string | string[]> {
    let queryStr = qs;
    if (queryStr.startsWith('?')) {
        queryStr = queryStr.slice(1);
    }
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyPart, valuePart] = part.split('=', 2);
        let key = keyPart;
        let value = valuePart || '';

        key = key.replace('+', ' ');
        value = value.replace('+', ' ');

        key = decodeURIComponent(key);
        value = decodeURIComponent(value);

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
