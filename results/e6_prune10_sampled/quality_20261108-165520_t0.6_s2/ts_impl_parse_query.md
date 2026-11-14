```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let parts = qs.replace(/^\?/, '');

    if (parts) {
        parts.split('&').forEach(pair => {
            const [key, value] = pair.split('=', 2);
            if (key) {
                if (value === undefined) {
                    result[key] = "";
                } else {
                    if (result[key] === undefined) {
                        result[key] = value;
                    } else {
                        result[key] = [...(Array.isArray(result[key]) ? result[key] : [result[key]] , value];
                    }
                }
            }
        });
    }

    return result;
}
```