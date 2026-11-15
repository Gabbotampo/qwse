```typescript
function decodeURIComponentSafe(str: string): string {
  try {
    return decodeURIComponent(str);
  } catch {
    return str;
  }
}

export function parseQuery(qs: string): Record<string, string | string[]> {
  if (!qs) {
    return {};
  }

  // Remove optional leading '?'
  let query = qs.startsWith('?') ? qs.slice(1) : qs;

  if (!query) {
    return {};
  }

  const result: Record<string, string | string[]> = {};

  const pairs = query.split('&');

  for (const pair of pairs) {
    if (!pair) {
      continue;
    }

    // Split on the first '=' only
    const eqIndex = pair.indexOf('=');
    let key: string;
    let value: string;

    if (eqIndex === -1) {
      // Key without '=' gets empty value
      key = pair;
      value = "";
    } else {
      key = pair.slice(0, eqIndex);
      value = pair.slice(eqIndex + 1);
    }

    // Decode both parts
    const decodedKey = decodeURIComponentSafe(key);
    const decodedValue = decodeURIComponentSafe(value);

    // Handle mapping logic
    if (decodedKey in result) {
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