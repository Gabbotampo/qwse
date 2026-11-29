I'll trace each call by hand.

**Common setup:** `state` starts as `'busy'` and `acc` as 1. The update is `acc = acc*3 + delta` while `acc < 49`, otherwise `acc = acc//3`.

### Call 1: `'acaccbaaa'`
| Step | ev | state | delta | acc |
|---|---|---|---|---|
| start | – | busy | – | 1 |
| 1 | a | done | 4 | 7 |
| 2 | c | idle | 3 | 24 |
| 3 | a | busy | -1 | 71 |
| 4 | c | busy | -3 | 204 |
| 5 | c | busy | -3 | 609 |
| 6 | b | idle | 4 | 1831 |
| 7 | a | busy | -1 | 5491 |
| 8 | a | busy | -1 | 16471 |
| 9 | a | busy | -1 | 49411 |

Final state is `'busy'`, so the result is `49411*10 + 0 = 494110`.

### Call 2: `'cbaaabbaa'`
| Step | ev | state | delta | acc |
|---|---|---|---|---|
| start | – | busy | – | 1 |
| 1 | c | done | -3 | 0 |
| 2 | b | idle | 4 | 13 |
| 3 | a | busy | -1 | 38 |
| 4 | a | busy | -1 | 113 |
| 5 | b | idle | 4 | 343 |
| 6 | b | idle | 4 | 1030 |
| 7 | a | busy | -1 | 3088 |
| 8 | a | busy | -1 | 9262 |
| 9 | a | busy | -1 | 27784 |

Final state is `'busy'`, so the result is `27784*10 + 0 = 277840`.

### Call 3: `'bbcbaaa'`
| Step | ev | state | delta | acc |
|---|---|---|---|---|
| start | – | busy | – | 1 |
| 1 | b | busy | -3 | 0 |
| 2 | b | busy | -3 | 0 |
| 3 | c | done | -3 | 0 |
| 4 | b | idle | 4 | 13 |
| 5 | a | busy | -1 | 38 |
| 6 | a | busy | -1 | 113 |
| 7 | a | busy | -1 | 338 |

Final state is `'busy'`, so the result is `338*10 + 0 = 3380`.

ANSWER: [494110, 277840, 3380]