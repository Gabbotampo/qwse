Let's trace the function `run` for each input string.

The function maintains a `state` and an accumulator `acc`.
Initial state: `state = 'busy'`, `acc = 1`.
The `table` defines transitions. If a `(state, event)` pair is not in the table, it defaults to `(state, -1)`.
The update rule for `acc`:
- If `acc < 49`: `acc = acc * 3 + delta`
- Else (`acc >= 49`): `acc = acc // 3`

The final return value is `acc * 10 + order.index(state)`, where `order = ['busy', 'idle', 'done']`.
So:
- If final state is `'busy'`, add 0.
- If final state is `'idle'`, add 1.
- If final state is `'done'`, add 2.

Let's trace each call.

### 1. `run('acaccbaaa')`

Initial: `state = 'busy'`, `acc = 1`.

| Event | Current State | Transition (state, ev) -> (new_state, delta) | New State | acc update (acc < 49? yes) | New acc |
|-------|---------------|-----------------------------------------------|-----------|----------------------------|---------|
| 'a'   | 'busy'        | ('busy','a') -> ('done', 4)                   | 'done'    | 1 * 3 + 4 = 7              | 7       |
| 'c'   | 'done'        | ('done','c') -> ('idle', 2)                   | 'idle'    | 7 * 3 + 2 = 23             | 23      |
| 'a'   | 'idle'        | ('idle','a') -> ('busy', -1)                  | 'busy'    | 23 * 3 - 1 = 68            | 68      |
| 'c'   | 'busy'        | ('busy','c') -> ('done', -3)                  | 'done'    | 68 >= 49? yes -> 68 // 3 = 22 | 22   |
| 'c'   | 'done'        | ('done','c') -> ('idle', 2)                   | 'idle'    | 22 * 3 + 2 = 68            | 68      |
| 'b'   | 'idle'        | ('idle','b') -> ('busy', 1)                   | 'busy'    | 68 >= 49? yes -> 68 // 3 = 22 | 22   |
| 'a'   | 'busy'        | ('busy','a') -> ('done', 4)                   | 'done'    | 22 * 3 + 4 = 70            | 70      |
| 'a'   | 'done'        | ('done','a') -> NOT in table -> ('done', -1) | 'done'    | 70 >= 49? yes -> 70 // 3 = 23 | 23   |
| 'a'   | 'done'        | ('done','a') -> NOT in table -> ('done', -1) | 'done'    | 23 * 3 - 1 = 68            | 68      |

Final state: `'done'`, final acc: `68`.
Return: `68 * 10 + order.index('done') = 680 + 2 = 682`.

### 2. `run('cbaaabbaa')`

Initial: `state = 'busy'`, `acc = 1`.

| Event | Current State | Transition (state, ev) -> (new_state, delta) | New State | acc update | New acc |
|-------|---------------|-----------------------------------------------|-----------|------------|---------|
| 'c'   | 'busy'        | ('busy','c') -> ('done', -3)                  | 'done'    | 1 * 3 - 3 = 0 | 0       |
| 'b'   | 'done'        | ('done','b') -> ('idle', 4)                   | 'idle'    | 0 * 3 + 4 = 4 | 4       |
| 'a'   | 'idle'        | ('idle','a') -> ('busy', -1)                  | 'busy'    | 4 * 3 - 1 = 11 | 11      |
| 'o'? No, 'a'  | 'busy'        | ('busy','a') -> ('done', 4)                   | 'done'    | 11 * 3 + 4 = 37 | 37      |
| 'b'   | 'done'        | ('done','b') -> ('idle', 4)                   | 'idle'    | 37 * 3 + 4 = 115 | 115     |
| 'b'   | 'idle'        | ('idle','b') -> ('busy', 1)                   | 'busy'    | 115 >= 49? yes -> 115 // 3 = 38 | 38   |
| 'a'   | 'busy'        | ('busy','a') -> ('done', 4)                   | 'done'    | 38 * 3 + 4 = 118 | 118     |
| 'a'   | 'done'        | ('done','a') -> NOT in table -> ('done', -1) | 'done'    | 118 >= 49? yes -> 118 // 3 = 39 | 39   |
| 'a'   | 'done'        | ('done','a') -> NOT in table -> ('done', -1) | 'done'    | 39 * 3 - 1 = 116 | 116     |

Final state: `'done'`, final acc: `116`.
Return: `116 * 10 + order.index('done') = 1160 + 2 = 1162`.

### 3. `run('bbcbaaa')`

Initial: `state = 'busy'`, `acc = 1`.

| Event | Current State | Transition (state, ev) -> (new_state, delta) | New State | acc update | New acc |
|-------|---------------|-----------------------------------------------|-----------|------------|---------|
| 'b'   | 'busy'        | ('busy','b') -> ('busy', -3)                  | 'busy'    | 1 * 3 - 3 = 0 | 0       |
| 'b'   | 'busy'        | ('busy','b') -> ('busy', -3)                  | 'busy'    | 0 * 3 - 3 = -3 | -3      |
| 'c'   | 'busy'        | ('busy','c') -> ('done', -3)                  | 'done'    | -3 * 3 - 3 = -12 | -12     |
| 'b'   | 'done'        | ('done','b') -> ('idle', 4)                   | 'idle'    | -12 * 3 + 4 = -32 | -32     |
| 'a'   | 'idle'        | ('idle','a') -> ('busy', -1)                  | 'busy'    | -32 * 3 - 1 = -97 | -97     |
| 'a'   | 'busy'        | ('busy','a') -> ('done', 4)                   | 'done'    | -97 * 3 + 4 = -287 | -287    |
| 'a'   | 'done'        | ('done','a') -> NOT in table -> ('done', -1) | 'done'    | -287 * 3 - 1 = -862 | -862    |

Final state: `'done'`, final acc: `-862`.
Return: `-862 * 10 + order.index('done') = -8620 + 2 = -8618`.

ANSWER: [682, 1162, -8618]