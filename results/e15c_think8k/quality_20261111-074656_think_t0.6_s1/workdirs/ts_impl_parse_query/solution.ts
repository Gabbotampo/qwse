export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const [key, value] = pair.split('=', 2);
        const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = processedValue;
        } else {
            if (Array.isArray(result[processedKey])) {
                result[processedKey].push(processedValue);
            } else {
                result[processedKey] = [result[processedKey], processedValue];
            }
        }
    }
    return result;
}
