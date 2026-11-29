To determine the output of the function `run` for the three given inputs, we will trace the execution step-by-step for each case.

The function logic is as follows:
1.  Initialize `out` as an empty list and `seen` as an empty dictionary.
2.  Iterate through the input list `xs` with index `i` and value `x`.
3.  Calculate `k = (x * 2 + i) % 5`.
4.  Check if `k` is in `seen` and if `(i - seen[k])` is even.
    *   If **True**: Append `x - seen[k]` to `out`.
    *   If **False**: Insert `x + k` into `out`. The position is `0` if `x` is even, otherwise `len(out)` (which effectively appends to the end).
5.  Update `seen[k] = i`.
6.  After the loop, return `sum(out[::2]) - max(out, default=0)`.

---

### Case 1: `run([14, 17, 17, 1, 13, 2])`

**Initialization:** `out = []`, `seen = {}`

1.  **i=0, x=14**
    *   `k = (14 * 2 + 0) % 5 = 28 % 5 = 3`
    *   `k=3` not in `seen`.
    *   `x=14` is even, so insert at index `0`.
    *   `out = [14 + 3] = [17]`
    *   `seen = {3: 0}`

2.  **i=1, x=17**
    *   `k = (17 * 2 + 1) % 5 = 35 % 5 = 0`
    *   `k=0` not in `seen`.
    *   `x=17` is odd, so insert at index `len(out)=1` (append).
    *   `out = [17, 17 + 0] = [17, 17]`
    *   `seen = {3: 0, 0: 1}`

3.  **i=2, x=17**
    *   `k = (17 * 2 + 2) % 5 = 36 % 5 = 1`
    *   `k=1` not in `seen`.
    *   `x=17` is odd, so insert at index `len(out)=2` (append).
    *   `out = [17, 17, 17 + 1] = [17, 17, 18]`
    *   `seen = {3: 0, 0: 1, 1: 2}`

4.  **i=3, x=1**
    *   `k = (1 * 2 + 3) % 5 = 5 % 5 = 0`
    *   `k=0` is in `seen` (`seen[0]=1`).
    *   Check condition: `(i - seen[k]) % 2 == (3 - 1) % 2 == 2 % 2 == 0`. True.
    *   Append `x - seen[k] = 1 - 1 = 0`.
    *   `out = [17, 17, 18, 0]`
    *   `seen = {3: 0, 0: 3, 1: 2}` (Update `seen[0]` to 3)

5.  **i=4, x=13**
    *   `k = (13 * 2 + 4) % 5 = 30 % 5 = 0`
    *   `k=0` is in `seen` (`seen[0]=3`).
    *   Check condition: `(i - seen[k]) % 2 == (4 - 3) % 2 == 1 % 2 == 1`. False.
    *   `x=13` is odd, so insert at index `len(out)=4` (append).
    *   `out = [17, 17, 18, 0, 13 + 0] = [17, 17, 18, 0, 13]`
    *   `seen = {3: 0, 0: 4, 1: 2}` (Update `seen[0]` to 4)

6.  **i=5, x=2**
    *   `k = (2 * 2 + 5) % 5 = 9 % 5 = 4`
    *   `k=4` not in `seen`.
    *   `x=2` is even, so insert at index `0`.
    *   `out = [2 + 4, 17, 17, 18, 0, 13] = [6, 17, 17, 18, 0, 13]`
    *   `seen = {3: 0, 0: 4, 1: 2, 4: 5}`

**Final Calculation:**
*   `out = [6, 17, 17, 18, 0, 13]`
*   `out[::2]` (elements at indices 0, 2, 4): `[6, 17, 0]`
*   `sum(out[::2]) = 6 + 17 + 0 = 23`
*   `max(out) = 18`
*   Result: `23 - 18 = 5`

**Result 1: 5**

---

### Case 2: `run([-5, 13, 8, 0, 12, 15, 1, 18])`

**Initialization:** `out = []`, `seen = {}`

1.  **i=0, x=-5**
    *   `k = (-5 * 2 + 0) % 5 = -10 % 5 = 0`
    *   `k=0` not in `seen`.
    *   `x=-5` is odd, insert at `len(out)=0` (append).
    *   `out = [-5 + 0] = [-5]`
    *   `seen = {0: 0}`

2.  **i=1, x=13**
    *   `k = (13 * 2 + 1) % 5 = 27 % 5 = 2`
    *   `k=2` not in `seen`.
    *   `x=13` is odd, insert at `len(out)=1` (append).
    *   `out = [-5, 13 + 2] = [-5, 15]`
    *   `seen = {0: 0, 2: 1}`

3.  **i=2, x=8**
    *   `k = (8 * 2 + 2) % 5 = 18 % 5 = 3`
    *   `k=3` not in `seen`.
    *   `x=8` is even, insert at `0`.
    *   `out = [8 + 3, -5, 15] = [11, -5, 15]`
    *   `seen = {0: 0, 2: 1, 3: 2}`

4.  **i=3, x=0**
    *   `k = (0 * 2 + 3) % 5 = 3 % 5 = 3`
    *   `k=3` is in `seen` (`seen[3]=2`).
    *   Check condition: `(3 - 2) % 2 == 1`. False.
    *   `x=0` is even, insert at `0`.
    *   `out = [0 + 3, 11, -5, 15] = [3, 11, -5, 15]`
    *   `seen = {0: 0, 2: 1, 3: 3}`

5.  **i=4, x=12**
    *   `k = (12 * 2 + 4) % 5 = 28 % 5 = 3`
    *   `k=3` is in `seen` (`seen[3]=3`).
    *   Check condition: `(4 - 3) % 2 == 1`. False.
    *   `x=12` is even, insert at `0`.
    *   `out = [12 + 3, 3, 11, -5, 15] = [15, 3, 11, -5, 15]`
    *   `seen = {0: 0, 2: 1, 3: 4}`

6.  **i=5, x=15**
    *   `k = (15 * 2 + 5) % 5 = 35 % 5 = 0`
    *   `k=0` is in `seen` (`seen[0]=0`).
    *   Check condition: `(5 - 0) % 2 == 1`. False.
    *   `x=15` is odd, insert at `len(out)=5` (append).
    *   `out = [15, 3, 11, -5, 15, 15 + 0] = [15, 3, 11, -5, 15, 15]`
    *   `seen = {0: 5, 2: 1, 3: 4}`

7.  **i=6, x=1**
    *   `k = (1 * 2 + 6) % 5 = 8 % 5 = 3`
    *   `k=3` is in `seen` (`seen[3]=4`).
    *   Check condition: `(6 - 4) % 2 == 0`. True.
    *   Append `x - seen[k] = 1 - 4 = -3`.
    *   `out = [15, 3, 11, -5, 15, 15, -3]`
    *   `seen = {0: 5, 2: 1, 3: 6}`

8.  **i=7, x=18**
    *   `k = (18 * 2 + 7) % 5 = 43 % 5 = 3`
    *   `k=3` is in `seen` (`seen[3]=6`).
    *   Check condition: `(7 - 6) % 2 == 1`. False.
    *   `x=18` is even, insert at `0`.
    *   `out = [18 + 3, 15, 3, 11, -5, 15, 15, -3] = [21, 15, 3, 11, -5, 15, 15, -3]`
    *   `seen = {0: 5, 2: 1, 3: 7}`

**Final Calculation:**
*   `out = [21, 15, 3, 11, -5, 15, 15, -3]`
*   `out[::2]` (indices 0, 2, 4, 6): `[21, 3, -5, 15]`
*   `sum(out[::2]) = 21 + 3 - 5 + 15 = 34`
*   `max(out) = 21`
*   Result: `34 - 21 = 13`

**Result 2: 13**

---

### Case 3: `run([6, 9, 18, 8, 19, -3, 0, 8])`

**Initialization:** `out = []`, `seen = {}`

1.  **i=0, x=6**
    *   `k = (6 * 2 + 0) % 5 = 12 % 5 = 2`
    *   `k=2` not in `seen`.
    *   `x=6` is even, insert at `0`.
    *   `out = [6 + 2] = [8]`
    *   `seen = {2: 0}`

2.  **i=1, x=9**
    *   `k = (9 * 2 + 1) % 5 = 19 % 5 = 4`
    *   `k=4` not in `seen`.
    *   `x=9` is odd, insert at `len(out)=1` (append).
    *   `out = [8, 9 + 4] = [8, 13]`
    *   `seen = {2: 0, 4: 1}`

3.  **i=2, x=18**
    *   `k = (18 * 2 + 2) % 5 = 38 % 5 = 3`
    *   `k=3` not in `seen`.
    *   `x=18` is even, insert at `0`.
    *   `out = [18 + 3, 8, 13] = [21, 8, 13]`
    *   `seen = {2: 0, 4: 1, 3: 2}`

4.  **i=3, x=8**
    *   `k = (8 * 2 + 3) % 5 = 19 % 5 = 4`
    *   `k=4` is in `seen` (`seen[4]=1`).
    *   Check condition: `(3 - 1) % 2 == 0`. True.
    *   Append `x - seen[k] = 8 - 1 = 7`.
    *   `out = [21, 8, 13, 7]`
    *   `seen = {2: 0, 4: 3, 3: 2}`

5.  **i=4, x=19**
    *   `k = (19 * 2 + 4) % 5 = 42 % 5 = 2`
    *   `k=2` is in `seen` (`seen[2]=0`).
    *   Check condition: `(4 - 0) % 2 == 0`. True.
    *   Append `x - seen[k] = 19 - 0 = 19`.
    *   `out = [21, 8, 13, 7, 19]`
    *   `seen = {2: 4, 4: 3, 3: 2}`

6.  **i=5, x=-3**
    *   `k = (-3 * 2 + 5) % 5 = -1 % 5 = 4`
    *   `k=4` is in `seen` (`seen[4]=3`).
    *   Check condition: `(5 - 3) % 2 == 0`. True.
    *   Append `x - seen[k] = -3 - 3 = -6`.
    *   `out = [21, 8, 13, 7, 19, -6]`
    *   `seen = {2: 4, 4: 5, 3: 2}`

7.  **i=6, x=0**
    *   `k = (0 * 2 + 6) % 5 = 6 % 5 = 1`
    *   `k=1` not in `seen`.
    *   `x=0` is even, insert at `0`.
    *   `out = [0 + 1, 21, 8, 13, 7, 19, -6] = [1, 21, 8, 13, 7, 19, -6]`
    *   `seen = {2: 4, 4: 5, 3: 2, 1: 6}`

8.  **i=7, x=8**
    *   `k = (8 * 2 + 7) % 5 = 23 % 5 = 3`
    *   `k=3` is in `seen` (`seen[3]=2`).
    *   Check condition: `(7 - 2) % 2 == 1`. False.
    *   `x=8` is even, insert at `0`.
    *   `out = [8 + 3, 1, 21, 8, 13, 7, 19, -6] = [11, 1, 21, 8, 13, 7, 19, -6]`
    *   `seen = {2: 4, 4: 5, 3: 7, 1: 6}`

**Final Calculation:**
*  