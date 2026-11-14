export function parseQuery(qs: string): Record<string, string | string[]> {
  let result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&');
  
  for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=', 2);
    let keyPart = parts[0];
    let valuePart = parts.length === 2 ? parts[1] : '';
    
    const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
    const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));
    
    if (result[key] === undefined) {
      result[key] = value;
    } else {
      if (Array.isArray(result[key])) {
        (result[key] as string[]).push(value);
      } else {
        result[key] = [result[key], value];
      }
    }
  }
  
  return result;
}
