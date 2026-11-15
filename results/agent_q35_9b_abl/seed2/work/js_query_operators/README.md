# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `in`: The field value is one of a list. In strings, the list is comma-separated (e.g., `status in open,blocked`).
- `between`: An inclusive range of two values. In strings, it's two comma-separated values (e.g., `age between 18,30`).

Numbers in strings are automatically converted (via `coerce`): `'42'` → `42`, `'3.5'` → `3.5`.
