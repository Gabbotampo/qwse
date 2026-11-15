```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  if (!qs) return {};

  // Remove optional leading '?'
  let query = qs.startsWith('?') ? qs.slice(1) : qs;

  const result: Record<string, string | string[]> = {};

  // Split by '&'
  const pairs = query.split('&');

  for (const pair of pairs) {
    if (!pair) continue; // Skip empty pairs

    // Split by first '=' only
    const eqIndex = pair.indexOf('=');
    const key = eqIndex === -1 ? pair : pair.slice(0, eqIndex);
    const value = eqIndex === -1 ? '' : pair.slice(eqIndex + 1);

    // Decode key and value
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    // Map to array if exists, otherwise assign directly
    if (result.hasOwnProperty(decodedKey)) {
      result[decodedKey].push(decodedValue);
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
```