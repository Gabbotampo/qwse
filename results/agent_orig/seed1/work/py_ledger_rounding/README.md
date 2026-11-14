# ledger

Tiny invoicing library. Amounts are given as decimal strings (e.g. `"19.99"`) and stored as
integer cents. Conversions round half up to the cent.

Rules:
- `subtotal` = sum of quantity * unit price;
- `discount` = `discount_percent` of the subtotal, rounded half up to the cent;
- discounts are applied **before** tax: `tax` = `tax_percent` of (subtotal - discount), rounded half up;
- `total` = subtotal - discount + tax.
