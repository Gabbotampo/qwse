To determine the output of the function `run` for the given inputs, we will trace the execution step-by-step for each case.

### Function Analysis

```python
def run(xs):
    out, seen = [], {}
    for i, x in enumerate(xs):
        k = (x * 2 + i) % 5
        if k in seen and (i - seen[k]) % 2 == 0:
            out.append(x - seen[k])
        else:
            out.insert(0 if x % 2 else len(out), x + k)
        seen[k] = i
    return sum(out[::2]) - max(out, default=0)
```

**Key Logic:**
1.  **`k`**: Calculated as `(2*x + i) % 5`.
2.  **`seen`**: Dictionary mapping `k` to the most recent index `i` where this `k` was encountered.
3.  **Condition**: If `k` is in `seen` AND the distance between current index `i` and previous index `seen[k]` is even (`(i - seen[k]) % 2 == 0`), then `x - seen[k]` is appended to `out`.
4.  **Else**: Insert `x + k` into `out`.
    *   If `x` is odd (`x % 2 != 0`), insert at index `0` (beginning).
    *   If `x` is even (`x % 2 == 0`), insert at index `len(out)` (end).
5.  **Return**: `sum(out[::2]) - max(out, default=0)`. This sums elements at even indices (0, 2, 4...) and subtracts the maximum value in `out`.

---

### Case 1: `run([14, 17, 17, 1, 13, 2])`

**Initialization:** `out = []`, `seen = {}`

**Iteration 0:** `i=0, x=14`
*   `k = (14*2 + 0) % 5 = 28 % 5 = 3`
*   `k=3` not in `seen`.
*   `x=14` is even. Insert `x+k = 14+3 = 17` at `len(out)=0`.
*   `out = [17]`
*   `seen = {3: 0}`

**Iteration 1:** `i=1, x=17`
*   `k = (17*2 + 1) % 5 = 35 % 5 = 0`
*   `k=0` not in `seen`.
*   `x=17` is odd. Insert `x+k = 17+0 = 17` at `0`.
*   `out = [17, 17]`
*   `seen = {3: 0, 0: 1}`

**Iteration 2:** `i=2, x=17`
*   `k = (17*2 + 2) % 5 = 36 % 5 = 1`
*   `k=1` not in `seen`.
*   `x=17` is odd. Insert `x+k = 17+1 = 18` at `0`.
*   `out = [18, 17, 17]`
*   `seen = {3: 0, 0: 1, 1: 2}`

**Iteration 3:** `i=3, x=1`
*   `k = (1*2 + 3) % 5 = 5 % 5 = 0`
*   `k=0` is in `seen` (`seen[0]=1`).
*   Check `(i - seen[k]) % 2 == 0`: `(3 - 1) % 2 = 2 % 2 = 0`. True.
*   Append `x - seen[k] = 1 - 1 = 0`.
*   `out = [18, 17, 17, 0]`
*   `seen = {3: 0, 0: 3, 1: 2}` (Update `seen[0]` to 3)

**Iteration 4:** `i=4, x=13`
*   `k = (13*2 + 4) % 5 = 30 % 5 = 0`
*   `k=0` is in `seen` (`seen[0]=3`).
*   Check `(i - seen[k]) % 2 == 0`: `(4 - 3) % 2 = 1 % 2 = 1`. False.
*   `x=13` is odd. Insert `x+k = 13+0 = 13` at `0`.
*   `out = [13, 18, 17, 17, 0]`
*   `seen = {3: 0, 0: 4, 1: 2}` (Update `seen[0]` to 4)

**Iteration 5:** `i=5, x=2`
*   `k = (2*2 + 5) % 5 = 9 % 5 = 4`
*   `k=4` not in `seen`.
*   `x=2` is even. Insert `x+k = 2+4 = 6` at `len(out)=5`.
*   `out = [13, 18, 17, 17, 0, 6]`
*   `seen = {3: 0, 0: 4, 1: 2, 4: 5}`

**Final Calculation:**
*   `out = [13, 18, 17, 17, 0, 6]`
*   `out[::2]` (indices 0, 2, 4) = `[13, 17, 0]`
*   `sum(out[::2]) = 13 + 17 + 0 = 30`
*   `max(out) = 18`
*   Result: `30 - 18 = 12`

**Result 1: 12**

---

### Case 2: `run([-5, 13, 8, 0, 12, 15, 1, 18])`

**Initialization:** `out = []`, `seen = {}`

**Iteration 0:** `i=0, x=-5`
*   `k = (-5*2 + 0) % 5 = -10 % 5 = 0`
*   `k=0` not in `seen`.
*   `x=-5` is odd. Insert `x+k = -5+0 = -5` at `0`.
*   `out = [-5]`
*   `seen = {0: 0}`

**Iteration 1:** `i=1, x=13`
*   `k = (13*2 + 1) % 5 = 27 % 5 = 2`
*   `k=2` not in `seen`.
*   `x=13` is odd. Insert `x+k = 13+2 = 15` at `0`.
*   `out = [15, -5]`
*   `seen = {0: 0, 2: 1}`

**Iteration 2:** `i=2, x=8`
*   `k = (8*2 + 2) % 5 = 18 % 5 = 3`
*   `k=3` not in `seen`.
*   `x=8` is even. Insert `x+k = 8+3 = 11` at `len(out)=2`.
*   `out = [15, -5, 11]`
*   `seen = {0: 0, 2: 1, 3: 2}`

**Iteration 3:** `i=3, x=0`
*   `k = (0*2 + 3) % 5 = 3 % 5 = 3`
*   `k=3` is in `seen` (`seen[3]=2`).
*   Check `(i - seen[k]) % 2 == 0`: `(3 - 2) % 2 = 1`. False.
*   `x=0` is even. Insert `x+k = 0+3 = 3` at `len(out)=3`.
*   `out = [15, -5, 11, 3]`
*   `seen = {0: 0, 2: 1, 3: 3}`

**Iteration 4:** `i=4, x=12`
*   `k = (12*2 + 4) % 5 = 28 % 5 = 3`
*   `k=3` is in `seen` (`seen[3]=3`).
*   Check `(i - seen[k]) % 2 == 0`: `(4 - 3) % 2 = 1`. False.
*   `x=12` is even. Insert `x+k = 12+3 = 15` at `len(out)=4`.
*   `out = [15, -5, 11, 3, 15]`
*   `seen = {0: 0, 2: 1, 3: 4}`

**Iteration 5:** `i=5, x=15`
*   `k = (15*2 + 5) % 5 = 35 % 5 = 0`
*   `k=0` is in `seen` (`seen[0]=0`).
*   Check `(i - seen[k]) % 2 == 0`: `(5 - 0) % 2 = 1`. False.
*   `x=15` is odd. Insert `x+k = 15+0 = 15` at `0`.
*   `out = [15, 15, -5, 11, 3, 15]`
*   `seen = {0: 5, 2: 1, 3: 4}`

**Iteration 6:** `i=6, x=1`
*   `k = (1*2 + 6) % 5 = 8 % 5 = 3`
*   `k=3` is in `seen` (`seen[3]=4`).
*   Check `(i - seen[k]) % 2 == 0`: `(6 - 4) % 2 = 0`. True.
*   Append `x - seen[k] = 1 - 4 = -3`.
*   `out = [15, 15, -5, 11, 3, 15, -3]`
*   `seen = {0: 5, 2: 1, 3: 6}`

**Iteration 7:** `i=7, x=18`
*   `k = (18*2 + 7) % 5 = 43 % 5 = 3`
*   `k=3` is in `seen` (`seen[3]=6`).
*   Check `(i - seen[k]) % 2 == 0`: `(7 - 6) % 2 = 1`. False.
*   `x=18` is even. Insert `x+k = 18+3 = 21` at `len(out)=7`.
*   `out = [15, 15, -5, 11, 3, 15, -3, 21]`
*   `seen = {0: 5, 2: 1, 3: 7}`

**Final Calculation:**
*   `out = [15, 15, -5, 11, 3, 15, -3, 21]`
*   `out[::2]` (indices 0, 2, 4, 6) = `[15, -5, 3, -3]`
*   `sum(out[::2]) = 15 - 5 + 3 - 3 = 10`
*   `max(out) = 21`
*   Result: `10 - 21 = -11`

**Result 2: -11**

---

### Case 3: `run([6, 9, 18, 8, 19, -3, 0, 8])`

**Initialization:** `out = []`, `seen = {}`

**Iteration 0:** `i=0, x=6`
*   `k = (6*2 + 0) % 5 = 12 % 5 = 2`
*   `k=2` not in `seen`.
*   `x=6` is even. Insert `x+k = 6+2 = 8` at `0`.
*   `out = [8]`
*   `seen = {2: 0}`

**Iteration 1:** `i=1, x=9`
*   `k = (9*2 + 1) % 5 = 19 % 5 = 4`
*   `k=4` not in `seen`.
*   `x=9` is odd. Insert `x+k = 9+4 = 13` at `0`.
*   `out = [13, 8]`
*   `seen = {2: 0, 4: 1}`

**Iteration 2:** `i=2, x=18`
*   `k = (18*2 + 2) % 5 = 38 % 5 = 3`
*   `k=3` not in `seen`.
*   `x=18` is even. Insert `x+k = 18+3 = 21` at `len(out)=2`.
*   `out = [13, 8, 21]`
*   `seen = {2: 0, 4: 1, 3: 2}`

**Iteration 3:** `i=3, x=8`
*   `k = (8*2 + 3) % 5 = 19 % 5 = 4`
*   `k=4` is in `seen` (`seen[4]=1`).
*   Check `(i - seen[k]) % 2 == 0`: `(3 - 1) % 2 = 0`. True.
*   Append `x - seen[k] = 8 - 1 = 7`.
*   `out = [13, 8, 21, 7]`
*   `seen = {2: 0, 4: 3, 3: 2}`

**Iteration 4:** `i=4, x=19`
*   `k = (19*2 + 4) % 5 = 42 % 5 = 2`
*   `k=2` is in `seen` (`seen[2]=0`).
*   Check `(i - seen[k]) % 2 == 0`: `(4 - 0) % 2 = 0`. True.
*   Append `x - seen[k] = 19 - 0 = 19`.
*   `out = [13, 8, 21, 7, 19]`
*   `seen = {2: 4, 4: 3, 3: 2}`

**Iteration 5:** `i=5, x=-3`
*   `k = (-3*2 + 5) % 5 = -1 % 5 = 4`
*   `k=4` is in `seen` (`seen[4]=3`).
*   Check `(i - seen[k]) % 2 == 0`: `(5 - 3) % 2 = 0`. True.
*   Append `x - seen[k] = -3 - 3 = -6`.
*   `out = [13, 8, 21, 7, 19, -6]`
*   `seen = {2: 4, 4: 5, 3: 2}`

**Iteration 6:** `i=6, x=0`
*   `k = (0*2 + 6) % 5 = 6 % 5 = 1`
*   `k=1` not in `seen`.
*   `x=0` is even. Insert `x+k = 0+1 = 1` at `len(out)=6`.
*   `out = [13, 8, 21, 7, 19, -6, 1]`
*   `seen = {2: 4, 4: 5, 3: 2, 1: 6}`

**Iteration 7:** `i=7, x=8`
*   `k = (8*2 + 7) % 5 = 23 % 5 = 3`
*   `k=3` is in `seen` (`seen[3]=2`).
*   Check `(i - seen[k]) % 2 == 0`: `(7 - 2) % 2 = 1`. False.
*   `x=8` is even. Insert `x+k = 8+3 = 11` at `len(out)=7`.
*   `out = [