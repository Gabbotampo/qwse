Let me trace through each call carefully.

**Setup:**
- `state='wait'`, `acc=1`
- `order=['wait','fail','busy']` (index: wait=0, fail=1, busy=2)
- Table lookups:
  - `('wait','a')→('busy',4)`, `('wait','b')→('busy',3)`, `('wait','c')→('wait',5)`
  - `('fail','a')→('fail',4)`, `('fail','b')→('wait',3)`, `('fail','c')→('wait',1)`
  - `('busy','a')→('busy',1)`, `('busy','c')→('busy',1)` (no `('busy','b')`)
- Rule: if `acc<52`: `acc = acc*3+delta`; else `acc = acc//2`

**Call 1: `run('cabacba')`**
- a: wait→busy, Δ4. acc=1·3+4=7
- b: busy→busy, Δ1. acc=7·3+1=22
- a: busy→busy, Δ1. acc=22·3+1=67
- c: busy→busy, Δ1. acc=67≥52 → 67//2=33
- a: busy→busy, Δ1. acc=33·3+1=100
- b: no lookup → Δ-1. acc=100≥52 → 100//2=50
- a: busy→busy, Δ1. acc=50·3+1=151
- Final: 151·10 + index(busy)=2 → **1512**

**Call 2: `run('ccbbbbbaaa')`**
- c: wait→wait, Δ5. acc=1·3+5=8
- b: wait→busy, Δ3. acc=8·3+3=27
- b: busy→(none) Δ-1. acc=27·3-1=80
- b: busy→(none) Δ-1. acc=80≥52 → 80//2=40
- b: busy→(none) Δ-1. acc=40·3-1=119
- b: busy→(none) Δ-1. acc=119≥52 → 119//2=59
- a: busy→busy, Δ1. acc=59·3+1=178
- a: busy→busy, Δ1. acc=178≥52 → 178//2=89
- a: busy→busy, Δ1. acc=89≥52 → 89//2=44
- Final: 44·10 + index(busy)=2 → **442**

**Call 3: `run('cabaaaa')`**
- a: wait→busy, Δ4. acc=1·3+4=7
- b: busy→(none) Δ-1. acc=7·3-1=20
- a: busy→busy, Δ1. acc=20·3+1=61
- a: busy→busy, Δ1. acc=61≥52 → 61//2=30
- a: busy→busy, Δ1. acc=30·3+1=91
- a: busy→busy, Δ1. acc=91≥52 → 91//2=45
- a: busy→busy, Δ1. acc=45·3+1=136
- Final: 136·10 + index(busy)=2 → **1362**

ANSWER: [1512, 442, 1362]