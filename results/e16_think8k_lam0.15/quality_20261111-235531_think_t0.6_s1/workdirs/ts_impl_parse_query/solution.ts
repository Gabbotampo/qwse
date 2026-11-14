export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const qsWithoutQuestion = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = qsWithoutQuestion.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const parts = pair.split('=', 2);
        const key = parts[0];
        const value = parts[1] || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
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
