# pricing

`price_cart(lines)` prices `(unit_cents, qty, region, tier)` lines with a rate multiplier per
(region, tier), looked up remotely by `rates.fetch_rate(region, tier)` (slow: cache it).
`report.rate_table(regions, tiers)` lists the rates. `memo.memoize` caches a function's results by
its arguments.
