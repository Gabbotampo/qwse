# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `in`: field value is one of a list (comma-separated in strings).
  Object: `{ status: { in: ['open', 'blocked'] } }`
  String: `status in open,blocked`
- `between`: inclusive range of two values (comma-separated in strings).
  Object: `{ age: { between: [18, 30] } }`
  String: `age between 18,30`
