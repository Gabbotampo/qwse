# units

Length parsing and conversion. `parse("3.5 km")` returns metres; `convert("250 cm", "m")` converts;
`describe("1500 m", "km")` formats with 4 significant digits.

`parse` also accepts compound lengths such as `5 ft 3 in` or `1 km 20 m`: a sequence of
non-negative parts, each a number followed by a unit, with optional spaces; a single leading
`-` negates the whole length.

| unit | metres | aliases |
|---|---:|---|
| m | 1 | meter, meters, metre, metres |
| km | 1000 | kilometer, kilometers |
| cm | 0.01 | centimeter, centimeters |
| mm | 0.001 | millimeter, millimeters |
| in | 0.0254 | inch, inches |
| ft | 0.3048 | foot, feet |
| yd | 0.9144 | yard, yards |
| mi | 1609.344 | mile, miles |
