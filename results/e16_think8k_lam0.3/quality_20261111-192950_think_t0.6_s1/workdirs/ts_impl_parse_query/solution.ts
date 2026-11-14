export function parseQuery(qs: string): Record<string, string | string[]> {
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        const parts = pair.split('=', 2);
        let key = parts[0];
        let value = parts[1] || '';
        key = key.replace(/\+/g, ' ').decodeURIComponent();
        value = value.replace(/\+/g, ' ').decodeURIComponent();
        if (result[key] === undefined) {
            result[key] = [value];
        } else {
            (result[key] as string[]).push(value);
        }
    }
    return result;
}
