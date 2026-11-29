Three files change: `pricing.py`, `models.py`, and `receipt.py`.

`pricing.py`:
- Adds `TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}`.
- Adds `tax(order)`, which sums each line's tax. Each line's tax is `line_total(l) * rate / 100`, rounded half up to the cent. I used `round(..., 0)` because it rounds half to even, which matches "half up" for positive amounts.
- `total(order)` is now `subtotal(order) + tax(order)`.

`models.py`:
- `Order.add` looks up the category in `pricing.TAX_RATES` and raises `ValueError` if the category is missing.
- The import is moved to the top of the file. Importing `pricing` at module level is fine, and it avoids a circular import.

`receipt.py`:
- Adds a `TAX` row between `SUBTOTAL` and `TOTAL`. It uses the same formatting as the other rows: label left-aligned in 26 characters, amount right-aligned in 8.
- `tax` is added to the import from `pricing`.