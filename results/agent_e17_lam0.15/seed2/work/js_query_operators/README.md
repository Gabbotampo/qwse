# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `in`: The field value is one of a list. In strings, the list is comma-separated, e.g. `status in open,blocked`.
- `between`: Inclusive range of two values. In strings, `age between 18,30`.