

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  const str = qs.startsWith('?') ? qs.slice(1) : qs;
  if (str === '') return {};

  const result: Record<string, string | string[]> = {};
  for (const part of str.split('&')) {
    if (part === '') continue;

    const eqIdx = part.indexOf('=');
    const rawKey = eqIdx === -1 ? part : part.slice(0, eqIdx);
    const rawValue = eqIdx === -1 ? '' : part.slice(eqIdx + 1);

    const key = decodeURIComponent(rawKey.replace(/\+/g, ' '));
    const value = decodeURIComponent(rawValue.replace(/\+/g, ' '));

    if (key in result) {
      const existing = result[key];
      if (Array.isArray(existing)) {
        existing.push(value);
      } else {
        result[key] = [existing, value];
      }
    } else {
      result[key] = value;
    }
  }

  return result;
}
```