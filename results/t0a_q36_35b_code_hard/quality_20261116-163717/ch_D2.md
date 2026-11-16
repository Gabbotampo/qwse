To determine the results of the function `run` for the given inputs, we will trace the execution of the code step-by-step for each case.

### Function Analysis

**Initialization:**
- `state = 'wait'`
- `acc = 1`
- `table` maps `(state, event)` to `(new_state, delta)`.
- `order = ['wait', 'fail', 'busy']` (Indices: 'wait'->0, 'fail'->1, 'busy'->2).

**Loop Logic:**
For each event `ev` in `events`:
1. Look up `(state, ev)` in `table`. If not found, default is `(state, -1)`.
2. Update `state` to the new state.
3. Update `acc`:
   - If `acc < 52`: `acc = acc * 3 + delta`
   - Else: `acc = acc // 2`

**Return Logic:**
- `return acc * 10 + order.index(state)`

---

### 1. `run('cabacba')`

**Initial:** `state = 'wait'`, `acc = 1`

1.  **Event 'c'**:
    - Lookup `('wait', 'c')` $\rightarrow$ `('wait', 5)`.
    - `state` becomes `'wait'`, `delta` is 5.
    - `acc < 52`, so `acc = 1 * 3 + 5 = 8`.
2.  **Event 'a'**:
    - Lookup `('wait', 'a')` $\rightarrow$ `('busy', 4)`.
    - `state` becomes `'busy'`, `delta` is 4.
    - `acc < 52`, so `acc = 8 * 3 + 4 = 28`.
3.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Not in table. Default `('busy', -1)`.
    - `state` becomes `'busy'`, `delta` is -1.
    - `acc < 52`, so `acc = 28 * 3 + (-1) = 83`.
4.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` becomes `'busy'`, `delta` is 1.
    - `acc >= 52`, so `acc = 83 // 2 = 41`.
5.  **Event 'c'**:
    - Lookup `('busy', 'c')` $\rightarrow$ `('busy', 1)`.
    - `state` becomes `'busy'`, `delta` is 1.
    - `acc < 52`, so `acc = 41 * 3 + 1 = 124`.
6.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` becomes `'busy'`, `delta` is -1.
    - `acc >= 52`, so `acc = 124 // 2 = 62`.
7.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` becomes `'busy'`, `delta` is 1.
    - `acc >= 52`, so `acc = 62 // 2 = 31`.

**Final Calculation:**
- `state` is `'busy'`. Index in `order` is 2.
- `acc` is 31.
- Result: `31 * 10 + 2 = 312`.

---

### 2. `run('ccbbbbbaaa')`

**Initial:** `state = 'wait'`, `acc = 1`

1.  **Event 'c'**:
    - Lookup `('wait', 'c')` $\rightarrow$ `('wait', 5)`.
    - `state` = `'wait'`, `delta` = 5.
    - `acc = 1 * 3 + 5 = 8`.
2.  **Event 'c'**:
    - Lookup `('wait', 'c')` $\rightarrow$ `('wait', 5)`.
    - `state` = `'wait'`, `delta` = 5.
    - `acc = 8 * 3 + 5 = 29`.
3.  **Event 'b'**:
    - Lookup `('wait', 'b')` $\rightarrow$ `('busy', 3)`.
    - `state` = `'busy'`, `delta` = 3.
    - `acc = 29 * 3 + 3 = 90`.
4.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` = `'busy'`, `delta` = -1.
    - `acc >= 52`, so `acc = 90 // 2 = 45`.
5.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` = `'busy'`, `delta` = -1.
    - `acc < 52`, so `acc = 45 * 3 + (-1) = 134`.
6.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` = `'busy'`, `delta` = -1.
    - `acc >= 52`, so `acc = 134 // 2 = 67`.
7.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` = `'busy'`, `delta` = -1.
    - `acc >= 52`, so `acc = 67 // 2 = 33`.
8.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc < 52`, so `acc = 33 * 3 + 1 = 100`.
9.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc >= 52`, so `acc = 100 // 2 = 50`.
10. **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc < 52`, so `acc = 50 * 3 + 1 = 151`.

**Final Calculation:**
- `state` is `'busy'`. Index in `order` is 2.
- `acc` is 151.
- Result: `151 * 10 + 2 = 1512`.

---

### 3. `run('cabaaaa')`

**Initial:** `state = 'wait'`, `acc = 1`

1.  **Event 'c'**:
    - Lookup `('wait', 'c')` $\rightarrow$ `('wait', 5)`.
    - `state` = `'wait'`, `delta` = 5.
    - `acc = 1 * 3 + 5 = 8`.
2.  **Event 'a'**:
    - Lookup `('wait', 'a')` $\rightarrow$ `('busy', 4)`.
    - `state` = `'busy'`, `delta` = 4.
    - `acc = 8 * 3 + 4 = 28`.
3.  **Event 'b'**:
    - Lookup `('busy', 'b')` $\rightarrow$ Default `('busy', -1)`.
    - `state` = `'busy'`, `delta` = -1.
    - `acc = 28 * 3 + (-1) = 83`.
4.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc >= 52`, so `acc = 83 // 2 = 41`.
5.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc < 52`, so `acc = 41 * 3 + 1 = 124`.
6.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc >= 52`, so `acc = 124 // 2 = 62`.
7.  **Event 'a'**:
    - Lookup `('busy', 'a')` $\rightarrow$ `('busy', 1)`.
    - `state` = `'busy'`, `delta` = 1.
    - `acc >= 52`, so `acc = 62 // 2 = 31`.

**Final Calculation:**
- `state` is `'busy'`. Index in `order` is 2.
- `acc` is 31.
- Result: `31 * 10 + 2 = 312`.

---

ANSWER: [312, 1512, 312]