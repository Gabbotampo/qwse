export function parseQuery(qs: string): Record<string, string | string[]> {
  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&').filter(pair => pair.length > 0);
  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    const [keyPart, valuePart] = pair.split('=', 2);
    const key = keyPart;
    const value = valuePart || '';
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[decodedKey]) {
      if (Array.isArray(result[decodedKey])) {
        result[decodedKey].push(decodedValue);
      } else {
        result[decodedKey] = [result[decodedKey], decodedValue];
      }
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
