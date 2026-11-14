export function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};

  const query = qs.replace(/^?/,'');

  const parts = query.split('&').filter(part => part.length > 0);

  for (const part of parts) {
    const [key, value] = part.split('=', 2);
    const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (typeof result[processedKey] === 'string') {
        result[processedKey] = [result[processedKey], processedValue];
      } else {
        (result[processedKey] as string[]).push(processedValue);
      }
    }
  }

  return result;
}
