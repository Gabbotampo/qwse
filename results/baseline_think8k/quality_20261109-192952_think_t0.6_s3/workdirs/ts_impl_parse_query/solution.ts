export function parseQuery(qs: string): Record<string, string | string[]> {
  function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&').filter(part => part !== '');

  const result: Record<string, string | string[]> = {};

  for (const part of parts) {
    const [keyPart, valuePart] = part.split('=', 2);
    const key = decode(keyPart);
    const value = decode(valuePart || '');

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
