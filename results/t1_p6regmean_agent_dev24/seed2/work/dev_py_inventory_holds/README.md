# stock

In-memory inventory with time-limited reservations ("holds"). Time comes from an injected clock.

- `receive(sku, qty)` adds stock on hand.
- `available(sku)` = on hand minus the quantity of the **active holds for that sku**.
- `reserve(sku, qty, ttl)` creates a hold that is active while `now < created + ttl` (a hold whose
  expiry time has been reached is expired). Reserving more than is available raises `ValueError`.
- `release(hold_id)` cancels an active hold. `commit(hold_id)` turns an active hold into a sale:
  the quantity leaves stock on hand and the hold disappears.
- Releasing or committing an unknown, already used or expired hold raises `KeyError`.
