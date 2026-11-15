# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `in`: checks if the field value is one of a list (comma-separated in strings). Example: `status in open,blocked` or `{ status: { in: ['open', 'blocked'] } }`.
- `between`: checks if the field value is in an inclusive range (two values, comma-separated in strings). Example: `age between 18,30` or `{ age: { between: [18, 30] } }`.
