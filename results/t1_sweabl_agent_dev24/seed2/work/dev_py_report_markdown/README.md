# report

Prints a JSON list of objects as a table: `python -m report.cli data.json --columns name,qty`.

## Formats

`--format text` (default): columns padded with two spaces, trailing spaces removed.

`--format markdown` (planned):
- first line `| col1 | col2 |`: the column names joined with ` | `, wrapped in `| ` and ` |`;
- second line: the same shape with `---` for a text column and `---:` for a numeric column. A column is
  numeric when it has at least one non-missing value and every non-missing value is an int or a float
  (booleans are not numbers);
- then one line per object, same shape; a missing key or `null` is an empty cell;
- inside a cell, `|` is written as `\|` and a newline as a single space.
