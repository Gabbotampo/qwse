# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `eq`: equal to value
- `ne`: not equal to value
- `gt`: greater than value
- `lt`: less than value
- `in`: value is one of a list (object form: array; string form: comma-separated, e.g. `status in open,blocked`)
- `between`: inclusive range of two values (object form: `[min, max]`; string form: `age between 18,30`)
