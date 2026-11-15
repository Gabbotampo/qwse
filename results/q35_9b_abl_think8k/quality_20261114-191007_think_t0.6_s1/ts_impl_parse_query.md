<think>

</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  if (!qs) return {};

  // Remove optional leading '?'
  let query = qs.startsWith('?') ? qs.slice(1) : qs;

  // Split by '&'
  const pairs = query.split('&');

  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    // Skip empty pairs
    if (pair.length === 0) continue;

    // Split by the first '='
    const index = pair.indexOf('=');
    let key: string;
    let value: string;

    if (index === -1) {
      // Key without '=' gets empty string value
      key = pair;
      value = "";
    } else {
      key = pair.slice(0, index);
      value = pair.slice(index + 1);
    }

    // Decode key and value: replace '+' with space, then decode URI component
    const decodedKey = decodeURIComponent(value.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    // Assign to result, handling existing values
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