# router

`new Router().add(method, pattern, handler)`; `handle(method, url)` returns the handler's result.

- Patterns contain literal text and `:name` parameters; a parameter matches one non-empty path segment.
  Literal text matches exactly (characters such as `.` have no special meaning).
- Parameter values are URL-decoded (`%20` becomes a space; an encoded `/` stays inside the value).
- The query string (from `?`) is ignored, and a single trailing slash is optional.
- Methods are case-insensitive. The first matching route wins.
- No route matches the path: `{ status: 404 }`. A route matches the path but not the method:
  `{ status: 405 }`.
