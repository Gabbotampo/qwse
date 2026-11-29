I'll trace through each call step by step.

**Initial state:** `state='busy'`, `acc=1`, `order=['busy', 'idle', 'done']`

---

### 1. `run('acaccbaaa')`

| ev | state→ | delta | acc (before) | acc (after) |
|----|--------|-------|-------------|-------------|
| a | busy→done | 4 | 1 | 1×3+4=7 |
| c | done→(no entry) | -1 | 7 | 7×3-1=20 |
| a | done→(no entry) | -1 | 20 | 20×3-1=59 |
| c | done→(no entry) | -1 | 59 | 59//3=19 |
| c | done→(no entry) | -1 | 19 | 19×3-1=56 |
| b | done→idle | 4 | 56 | 56//3=18 |
| a | idle→busy | -1 | 18 | 18×3-1=53 |
| a | busy→done | 4 | 53 | 53//3=17 |
| a | done→(no entry) | -1 | 17 | 17×3-1=50 |

Final: `acc=50`, `state='done'`, index=2 → **50×10+2 = 502**

---

### 2. `run('cbaaabbaa')`

| ev | state→ | delta | acc (before) | acc (after) |
|----|--------|-------|-------------|-------------|
| c | busy→done | -3 | 1 | 1×3-3=0 |
| b | done→idle | 4 | 0 | 0×3+4=4 |
| a | idle→busy | -1 | 4 | 4×3-1=11 |
| a | busy→done | 4 | 11 | 11×3+4=37 |
| b | done→idle | 4 | 37 | 37×3+4=115 |
| b | idle→busy | 1 | 115 | 115//3=38 |
| a | busy→done | 4 | 38 | 38×3+4=118 |
| a | done→(no entry) | -1 | 118 | 118//3=39 |

Final: `acc=39`, `state='done'`, index=2 → **39×10+2 = 392**

---

### 3. `run('bbcbaaa')`

| ev | state→ | delta | acc (before) | acc (after) |
|----|--------|-------|-------------|-------------|
| b | busy→busy | -3 | 1 | 1×3-3=0 |
| b | busy→busy | -3 | 0 | 0×3-3=-3 |
| c | busy→done | -3 | -3 | -3×3-3=-12 |
| b | done→idle | 4 | -12 | -12×3+4=-32 |
| a | idle→busy | -1 | -32 | -32×3-1=-97 |
| a | busy→done | 4 | -97 | -97×3+4=-287 |
| a | done→(no entry) | -1 | -287 | -287×3-1=-862 |

Final: `acc=-862`, `state='done'`, index=2 → **-862×10+2 = -8618**

---

ANSWER: [502, 392, -8618]