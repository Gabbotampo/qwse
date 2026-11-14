export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        const [keyStr, valueStr] = pair.split('=', 1);
        let value = valueStr !== undefined ? valueStr : '';
        const processedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = [processedValue];
        } else {
            const existing = result[processedKey] as string[];
            existing.push(processedValue);
        }
    }
    return result;
}
