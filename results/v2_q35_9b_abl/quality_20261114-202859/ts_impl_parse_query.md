```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  if (!qs) return {};

  // Remove optional leading '?'
  let query = qs.startsWith('?') ? qs.slice(1) : qs;

  // Split by '&'
  const pairs = query.split('&');

  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    if (pair.length === 0) continue;

    // Split by the first '='
    const index = pair.indexOf('=');
    const key = index === -1 ? pair : pair.slice(0, index);
    let value = index === -1 ? '' : pair.slice(index + 1);

    // Decode function: replace '+' with space, then decode URI component
    const decode = (s: string) => decodeURIComponent(s.replace(/\+/g, ' '));

    const decodedKey = decode(key);
    const decodedValue = decode(value);

    if (result.hasOwnProperty(decodedKey)) {
      const current = result[decodedKey];
      if (Array.isArray(current)) {
        current.push(decodedValue);
      } else {
        result[decodedKey] = [current, decodedValue];
      }
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
```