Let me trace through each call carefully.

**Key observations:**
- `state` starts as `'busy'`, `acc` starts as `1`
- `table` maps `(state, event)` to `(new_state, delta)`
- `order = ['busy', 'idle', 'done']`, so `order.index('busy')=0`, `order.index('idle')=1`, `order.index('done')=2`
- Update rule: if `acc < 49`, then `acc = acc * 3 + delta`; else `acc = acc // 3`
- Final result: `acc * 10 + order.index(state)`

---

### 1. `run('acaccbaaa')`

Events: a, c, a, c, c, b, a, a, a

| Step | ev | state | delta | acc (before) | acc (after) |
|------|----|-------|-------|-------------|-------------|
| 0 | - | busy | - | 1 | - |
| 1 | a | busy→done | 4 | 1 | 1*3+4=7 |
| 2 | c | done→idle | 2 | 7 | 7*3+2=23 |
| 3 | a | idle→busy | -1 | 23 | 23*3-1=68 |
| 4 | c | busy→done | -3 | 68 | 68//3=22 |
| 5 | c | done→idle | 2 | 22 | 22*3+2=68 |
| 6 | b | idle→busy | 1 | 68 | 68//3=22 |
| 7 | a | busy→done | 4 | 22 | 22*3+4=70 |
| 8 | a | done→idle | 2 | 70 | 70//3=23 |
| 9 | a | idle→busy | -1 | 23 | 23*3-1=68 |

Final: `acc=68`, `state='busy'`, `order.index('busy')=0`
Result: `68*10 + 0 = 680`

---

### 2. `run('cbaaabbaa')`

Events: c, b, a, a, a, b, b, a, a

| Step | ev | state | delta | acc (before) | acc (after) |
|------|----|-------|-------|-------------|-------------|
| 0 | - | busy | - | 1 | - |
| 1 | c | busy→done | -3 | 1 | 1*3-3=0 |
| 2 | b | done→idle | 4 | 0 | 0*3+4=4 |
| 3 | a | idle→busy | -1 | 4 | 4*3-1=11 |
| 4 | a | busy→done | 4 | 11 | 11*3+4=37 |
| 5 | a | done→idle | 2 | 37 | 37*3+2=113 |
| 6 | b | idle→busy | 1 | 113 | 113//3=37 |
| 7 | b | busy→busy | -3 | 37 | 37*3-3=108 |
| 8 | a | busy→done | 4 | 108 | 108//3=36 |
| 9 | a | done→idle | 2 | 36 | 36*3+2=110 |

Final: `acc=110`, `state='idle'`, `order.index('idle')=1`
Result: `110*10 + 1 = 1101`

---

### 3. `run('bbcbaaa')`

Events: b, b, c, b, a, a, a

| Step | ev | state | delta | acc (before) | acc (after) |
|------|----|-------|-------|-------------|-------------|
| 0 | - | busy | - | 1 | - |
| 1 | b | busy→busy | -3 | 1 | 1*3-3=0 |
| 2 | b | busy→busy | -3 | 0 | 0*3-3=-3 |
| 3 | c | busy→done | -3 | -3 | -3*3-3=-12 |
| 4 | b | done→idle | 4 | -12 | -12*3+4=-32 |
| 5 | a | idle→busy | -1 | -32 | -32*3-1=-97 |
| 6 | a | busy→done | 4 | -97 | -97*3+4=-287 |
| 7 | a | done→idle | 2 | -287 | -287*3+2=-859 |

Final: `acc=-859`, `state='idle'`, `order.index('idle')=1`
Result: `-859*10 + 1 = -8589`

---

ANSWER: [680, 1101, -8589]