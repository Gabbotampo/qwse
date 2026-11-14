```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};

  if (qs.startsWith('?')) {
    qs = qs.slice(1);
  }

  const parts = qs.split('&');
  for (const part of parts) {
    if (part === '') continue;

    const [key, ...rest] = part.split('=', 2);
    if (key === undefined) continue;

    if (rest.length === 0) {
      result[key] = '';
    } else {
      const value = rest[0];
      if (result[key] === undefined) {
        result[key] = [value];
      } else {
        result[key] = [...result[key], value];
      }
    }
  }

  for (const key in result) {
    const value = result[key];
    if (Array.isArray(value)) {
      result[key] = value.map(v => decodeURIComponent(v.replace('+', ' ')));
    } else {
      result[key] = decodeURIComponent(result[key].replace('+', ' '));
    }
  }

  return result;
}
```