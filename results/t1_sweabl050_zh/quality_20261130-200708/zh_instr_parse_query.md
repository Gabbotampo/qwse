```javascript
function parseQuery(qs) {
  if (!qs || qs.length === 0) {
    return {};
  }

  // Remove leading '?' if present
  if (qs.startsWith('?')) {
    qs = qs.substring(1);
  }

  const result = {};

  // Split by '&'
  const pairs = qs.split('&');

  for (const pair of pairs) {
    // Skip empty segments (e.g., from '&&')
    if (pair === '') {
      continue;
    }

    // Split by first '='
    const eqIndex = pair.indexOf('=');
    let key, value;

    if (eqIndex === -1) {
      // No '=' found, key is the whole string, value is empty string
      key = pair;
      value = '';
    } else {
      key = pair.substring(0, eqIndex);
      value = pair.substring(eqIndex + 1);
    }

    // URL decode key and value
    // + represents space in query strings
    key = decodeURIComponent(key.replace(/\+/g, ' '));
    value = decodeURIComponent(value.replace(/\+/g, ' '));

    // Handle existing key
    if (key in result) {
      // If it's already an array, push
      if (Array.isArray(result[key])) {
        result[key].push(value);
      } else {
        // Convert to array
        result[key] = [result[key], value];
      }
    } else {
      result[key] = value;
    }
  }

  return result;
}

module.exports = { parseQuery };
```