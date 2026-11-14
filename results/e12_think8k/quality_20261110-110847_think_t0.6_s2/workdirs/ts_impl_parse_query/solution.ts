export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^?/,'');
    const parts = query.split('&').filter(p => p !== '');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        const key = keyPart;
        const value = valuePart !== undefined ? valuePart : '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                (result[decodedKey] as string[]).push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }

    return result;
}
