```javascript
function parseQuery(qs) {
  // Remove leading '?' if present
  if (qs.startsWith('?')) {
    qs = qs.substring(1);
  }

  // If empty string, return empty object
  if (qs === '') {
    return {};
  }

  const result = {};

  // Split by '&'
  const pairs = qs.split('&');

  for (const pair of pairs) {
    // Skip empty fragments (e.g., from '&&')
    if (pair === '') {
      continue;
    }

    // Split by first '='
    const eqIndex = pair.indexOf('=');
    let key, value;

    if (eqIndex === -1) {
      // No '=' found
      key = decodeURIComponent(pair.replace(/\+/g, ' '));
      value = '';
    } else {
      key = decodeURIComponent(pair.substring(0, eqIndex).replace(/\+/g, ' '));
      value = decodeURIComponent(pair.substring(eqIndex + 1).replace(/\+/g, ' '));
    }

    // Check if key already exists
    if (result.hasOwnProperty(key)) {
      // If it's already an array, push; otherwise convert to array
      if (Array.isArray(result[key])) {
        result[key].push(value);
      } else {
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