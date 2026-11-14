export function parseQuery(qs: string): Record<string, string | string[]> {
  function process(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&');
  for (const part of parts) {
    if (part === '') continue;
    const [key, value] = part.split('=', 2);
    const processedKey = process(key);
    const processedValue = value !== undefined ? process(value) : '';
    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (Array.isArray(result[processedKey])) {
        (result[processedKey] as string[]).push(processedValue);
      } else {
        result[processedKey] = [result[processedKey], processedValue];
      }
    }
  }
  return result;
}
