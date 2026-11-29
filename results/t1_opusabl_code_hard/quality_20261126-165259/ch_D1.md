Let me trace through each call carefully.

## Call 1: `run([14, 17, 17, 1, 13, 2])`

Initialize: `out = []`, `seen = {}`

**i=0, x=14:**
- k = (14*2 + 0) % 5 = 28 % 5 = 3
- 3 not in seen → else branch
- x % 2 = 0 (even), so insert at len(out) = 0
- out.insert(0, 14+3) = out.insert(0, 17) → out = [17]
- seen[3] = 0

**i=1, x=17:**
- k = (17*2 + 1) % 5 = 35 % 5 = 0
- 0 not in seen → else branch
- x % 2 = 1 (odd), so insert at 0
- out.insert(0, 17+0) = out.insert(0, 17) → out = [17, 17]
- seen[0] = 1

**i=2, x=17:**
- k = (17*2 + 2) % 5 = 36 % 5 = 1
- 1 not in seen → else branch
- x % 2 = 1 (odd), so insert at 0
- out.insert(0, 17+1) = out.insert(0, 18) → out = [18, 17, 17]
- seen[1] = 2

**i=3, x=1:**
- k = (1*2 + 3) % 5 = 5 % 5 = 0
- 0 in seen, seen[0] = 1
- (3 - 1) % 2 = 2 % 2 = 0 → True
- out.append(1 - 1) = out.append(0) → out = [18, 17, 17, 0]
- seen[0] = 3

**i=4, x=13:**
- k = (13*2 + 4) % 5 = 30 % 5 = 0
- 0 in seen, seen[0] = 3
- (4 - 3) % 2 = 1 % 2 = 1 → False
- else branch: x % 2 = 1 (odd), insert at 0
- out.insert(0, 13+0) = out.insert(0, 13) → out = [13, 18, 17, 17, 0]
- seen[0] = 4

**i=5, x=2:**
- k = (2*2 + 5) % 5 = 9 % 5 = 4
- 4 not in seen → else branch
- x % 2 = 0 (even), insert at len(out) = 5
- out.insert(5, 2+4) = out.insert(5, 6) → out = [13, 18, 17, 17, 0, 6]
- seen[4] = 5

Final out = [13, 18, 17, 17, 0, 6]
- out[::2] = [13, 17, 0]
- sum(out[::2]) = 13 + 17 + 0 = 30
- max(out) = 18
- Result = 30 - 18 = **12**

## Call 2: `run([-5, 13, 8, 0, 12, 15, 1, 18])`

Initialize: `out = []`, `seen = {}`

**i=0, x=-5:**
- k = (-5*2 + 0) % 5 = -10 % 5 = 0
- 0 not in seen → else
- x % 2 = 1 (odd), insert at 0
- out.insert(0, -5+0) = [-5]
- seen[0] = 0

**i=1, x=13:**
- k = (13*2 + 1) % 5 = 27 % 5 = 2
- 2 not in seen → else
- x % 2 = 1 (odd), insert at 0
- out.insert(0, 13+2) = [15, -5]
- seen[2] = 1

**i=2, x=8:**
- k = (8*2 + 2) % 5 = 18 % 5 = 3
- 3 not in seen → else
- x % 2 = 0 (even), insert at len(out) = 2
- out.insert(2, 8+3) = [15, -5, 11]
- seen[3] = 2

**i=3, x=0:**
- k = (0*2 + 3) % 5 = 3 % 5 = 3
- 3 in seen, seen[3] = 2
- (3-2) % 2 = 1 → False
- else: x % 2 = 0 (even), insert at len(out) = 3
- out.insert(3, 0+3) = [15, -5, 11, 3]
- seen[3] = 3

**i=4, x=12:**
- k = (12*2 + 4) % 5 = 28 % 5 = 3
- 3 in seen, seen[3] = 3
- (4-3) % 2 = 1 → False
- else: x % 2 = 0 (even), insert at len(out) = 4
- out.insert(4, 12+3) = [15, -5, 11, 3, 15]
- seen[3] = 4

**i=5, x=15:**
- k = (15*2 + 5) % 5 = 35 % 5 = 0
- 0 in seen, seen[0] = 0
- (5-0) % 2 = 1 → False
- else: x % 2 = 1 (odd), insert at 0
- out.insert(0, 15+0) = [15, 15, -5, 11, 3, 15]
- seen[0] = 5

**i=6, x=1:**
- k = (1*2 + 6) % 5 = 8 % 5 = 3
- 3 in seen, seen[3] = 4
- (6-4) % 2 = 0 → True
- out.append(1 - 4) = out.append(-3) → [15, 15, -5, 11, 3, 15, -3]
- seen[3] = 6

**i=7, x=18:**
- k = (18*2 + 7) % 5 = 43 % 5 = 3
- 3 in seen, seen[3] = 6
- (7-6) % 2 = 1 → False
- else: x % 2 = 0 (even), insert at len(out) = 7
- out.insert(7, 18+3) = [15, 15, -5, 11, 3, 15, -3, 21]
- seen[3] = 7

Final out = [15, 15, -5, 11, 3, 15, -3, 21]
- out[::2] = [15, -5, 3, -3]
- sum = 15 + (-5) + 3 + (-3) = 10
- max(out) = 21
- Result = 10 - 21 = **-11**

## Call 3: `run([6, 9, 18, 8, 19, -3, 0, 8])`

Initialize: `out = []`, `seen = {}`

**i=0, x=6:**
- k = (6*2 + 0) % 5 = 12 % 5 = 2
- 2 not in seen → else
- x % 2 = 0 (even), insert at 0
- out.insert(0, 6+2) = [8]
- seen[2] = 0

**i=1, x=9:**
- k = (9*2 + 1) % 5 = 19 % 5 = 4
- 4 not in seen → else
- x % 2 = 1 (odd), insert at 0
- out.insert(0, 9+4) = [13, 8]
- seen[4] = 1

**i=2, x=18:**
- k = (18*2 + 2) % 5 = 38 % 5 = 3
- 3 not in seen → else
- x % 2 = 0 (even), insert at len(out) = 2
- out.insert(2, 18+3) = [13, 8, 21]
- seen[3] = 2

**i=3, x=8:**
- k = (8*2 + 3) % 5 = 19 % 5 = 4
- 4 in seen, seen[4] = 1
- (3-1) % 2 = 0 → True
- out.append(8 - 1) = out.append(7) → [13, 8, 21, 7]
- seen[4] = 3

**i=4, x=19:**
- k = (19*2 + 4) % 5 = 42 % 5 = 2
- 2 in seen, seen[2] = 0
- (4-0) % 2 = 0 → True
- out.append(19 - 0) = out.append(19) → [13, 8, 21, 7, 19]
- seen[2] = 4

**i=5, x=-3:**
- k = (-3*2 + 5) % 5 = -1 % 5 = 4
- 4 in seen, seen[4] = 3
- (5-3) % 2 = 0 → True
- out.append(-3 - 3) = out.append(-6) → [13, 8, 21, 7, 19, -6]
- seen[4] = 5

**i=6, x=0:**
- k = (0*2 + 6) % 5 = 6 % 5 = 1
- 1 not in seen → else
- x % 2 = 0 (even), insert at len(out) = 6
- out.insert(6, 0+1) = [13, 8, 21, 7, 19, -6, 1]
- seen[1] = 6

**i=7, x=8:**
- k = (8*2 + 7) % 5 = 23 % 5 = 3
- 3 in seen, seen[3] = 2
- (7-2) % 2 = 1 → False
- else: x % 2 = 0 (even), insert at len(out) = 7
- out.insert(7, 8+3) = [13, 8, 21, 7, 19, -6, 1, 11]
- seen[3] = 7

Final out = [13, 8, 21, 7, 19, -6, 1, 11]
- out[::2] = [13, 21, 19, 1]
- sum = 13 + 21 + 19 + 1 = 54
- max(out) = 21
- Result = 54 - 21 = **33**

ANSWER: [12, -11, 33]