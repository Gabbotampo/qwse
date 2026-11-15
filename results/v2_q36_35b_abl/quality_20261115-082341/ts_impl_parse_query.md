```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  // Remove leading '?' if present
  if (qs.startsWith('?')) {
    qs = qs.substring(1);
  }

  // If empty string, return empty object
  if (qs === '') {
    return {};
  }

  const result: Record<string, string | string[]> = {};

  // Split by '&'
  const pairs = qs.split('&');

  for (const pair of pairs) {
    // Skip empty pairs
    if (pair === '') {
      continue;
    }

    // Split by the first '='
    const eqIndex = pair.indexOf('=');
    let key: string;
    let value: string;

    if (eqIndex === -1) {
      // No '=' found, key is the whole string, value is ""
      key = pair;
      value = '';
    } else {
      key = pair.substring(0, eqIndex);
      value = pair.substring(eqIndex + 1);
    }

    // Decode key and value: replace '+' with space, then decodeURIComponent
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    // Check if key already exists
    if (decodedKey in result) {
      const existing = result[decodedKey];
      if (Array.isArray(existing)) {
        existing.push(decodedValue);
      } else {
        result[decodedKey] = [existing, decodedValue];
      }
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
```