# tpl

`render(template, data)` from `src/render.js`.

- `{{name}}` inserts a value, HTML-escaped (`&`, `<`, `>`, `"` and `'` become `&amp;`, `&lt;`, `&gt;`,
  `&quot;` and `&#39;`). `{{{name}}}` inserts it unescaped. Dotted names (`{{user.name}}`) walk into
  objects. A missing value inserts nothing; `0` inserts `0`.
- `{{#name}}...{{/name}}` is a section. An array repeats the body once per item, with the item as the
  innermost context. A non-empty object renders the body once with the object as innermost context.
  Another truthy value renders the body once; a falsy value or an empty array renders nothing.
- A name is looked up from the innermost context outwards: the first context that has the first part
  of the name is used. Sections nest. An unclosed section is an error.
