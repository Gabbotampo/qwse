```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  // Remove optional leading '?'
  if (qs.startsWith('?')) {
    qs = qs.substring(1);
  }

  // Split by '&'
  const pairs = qs.split('&');
  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    // Skip empty pairs
    if (pair === '') {
      continue;
    }

    // Split by first '='
    const eqIndex = pair.indexOf('=');
    let key: string;
    let value: string;

    if (eqIndex === -1) {
      key = pair;
      value = '';
    } else {
      key = pair.substring(0, eqIndex);
      value = pair.substring(eqIndex + 1);
    }

    // Decode: replace '+' with space, then decodeURIComponent
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    // Add to result
    if (result[decodedKey] !== undefined) {
      // If it's already an array, push; if it's a string, convert to array
      if (Array.isArray(result[decodedKey])) {
        (result[decodedKey] as string[]).push(decodedValue);
      } else {
        result[decodedKey] = [result[decodedKey] as string, decodedValue];
      }
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
```