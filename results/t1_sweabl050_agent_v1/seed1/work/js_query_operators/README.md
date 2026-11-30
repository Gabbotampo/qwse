# query

Filter arrays of objects.

Object form: `filter(rows, { age: { gt: 30 }, name: { eq: 'bob' } })` (all conditions must hold).

String form: `filter(rows, parse('age gt 30 and name eq bob'))`.

Operators: `eq`, `ne`, `gt`, `lt`, `in`, `between`.

- `eq`: field equals value
- `ne`: field not equals value
- `gt`: field greater than value
- `lt`: field less than value
- `in`: field is one of a list (in strings, comma separated, e.g. `status in open,blocked`)
- `between`: field is in an inclusive range of two values (in strings, e.g. `age between 18,30`)
