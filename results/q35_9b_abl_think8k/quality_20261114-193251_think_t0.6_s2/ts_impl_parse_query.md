<think>

</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  if (!qs) return {};

  const result: Record<string, string | string[]> = {};
  let currentKey = '';
  let currentValue = '';
  let inKey = true;
  let foundEquals = false;

  for (let i = 0; i < qs.length; i++) {
    const char = qs[i];

    if (inKey) {
      if (char === '=') {
        currentKey = decodeURIComponent(currentKey.replace(/\+/g, ' '));
        currentValue = '';
        foundEquals = true;
        inKey = false;
      } else if (char === '&') {
        const decodedKey = decodeURIComponent(currentKey.replace(/\+/g, ' '));
        const decodedValue = currentValue || '';

        if (decodedKey) {
          if (result[decodedKey]) {
            result[decodedKey].push(decodedValue);
          } else {
            result[decodedKey] = decodedValue;
          }
        }

        currentKey = '';
        currentValue = '';
        foundEquals = false;
        inKey = true;
      } else {
        currentKey += char;
      }
    } else {
      if (char === '&') {
        const decodedKey = decodeURIComponent(currentKey.replace(/\+/g, ' '));
        const decodedValue = currentValue || '';

        if (decodedKey) {
          if (result[decodedKey]) {
            result[decodedKey].push(decodedValue);
          } else {
            result[decodedKey] = decodedValue;
          }
        }

        currentKey = '';
        currentValue = '';
        foundEquals = false;
        inKey = true;
      } else if (char === '=') {
        currentValue = '';
        foundEquals = true;
      } else {
        currentValue += char;
      }
    }
  }

  // Handle the last pair if the string doesn't end with '&'
  if (currentKey !== '') {
    const decodedKey = decodeURIComponent(currentKey.replace(/\+/g, ' '));
    const decodedValue = currentValue || '';

    if (decodedKey) {
      if (result[decodedKey]) {
        result[decodedKey].push(decodedValue);
      } else {
        result[decodedKey] = decodedValue;
      }
    }
  }

  return result;
}
```