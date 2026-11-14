'use strict';

// '42' -> 42, '3.5' -> 3.5, anything else stays a string
function coerce(text) {
  return /^-?\d+(\.\d+)?$/.test(text) ? Number(text) : text;
}

module.exports = { coerce };
