# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `in`: field value is one of a list; in strings the list is comma separated, e.g. `status in open,blocked`.
- `between`: inclusive range of two values; in strings `age between 18,30`.

Numbers in strings must be converted like the existing operators do. Unknown operators must still throw.