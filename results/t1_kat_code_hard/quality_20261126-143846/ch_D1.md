Let me trace through each call carefully.

## Call 1: `run([14, 17, 17, 1, 13, 2])`

**i=0, x=14:** k = (28+0)%5 = 3. Not in seen. x%2=0 → insert at end. out=[17]. seen={3:0}
**i=1, x=17:** k = (34+1)%5 = 0. Not in seen. x%2=1 → insert at 0. out=[20,17]. seen={3:0,0:1}
**i=2, x=17:** k = (34+2)%5 = 1. Not in seen. x%2=1 → insert at 0. out=[21,20,17]. seen={3:0,0:1,1:2}
**i=3, x=1:** k = (2+3)%5 = 0. 0 in seen, i-seen[0]=3-1=2, 2%2==0 → out.append(1-1=0). out=[21,20,17,0]. seen={3:0,0:3,1:2}
**i=4, x=13:** k = (26+4)%5 = 0. 0 in seen, i-seen[0]=4-3=1, 1%2!=0 → else. x%2=1 → insert at 0. out=[18,21,20,17,0]. seen={3:0,0:4,1:2}
**i=5, x=2:** k = (4+5)%5 = 4. Not in seen. x%2=0 → insert at end. out=[18,21,20,17,0,6]. seen={3:0,0:4,1:2,4:5}

sum(out[::2]) = 18+20+0 = 38, max(out) = 21. Result: 38-21 = **17**

## Call 2: `run([-5, 13, 8, 0, 12, 15, 1, 18])`

**i=0, x=-5:** k = (-10+0)%5 = 0. Not in seen. x%2=1 → insert at 0. out=[-5]. seen={0:0}
**i=1, x=13:** k = (26+1)%5 = 2. Not in seen. x%2=1 → insert at 0. out=[18,-5]. seen={0:0,2:1}
**i=2, x=8:** k = (16+2)%5 = 3. Not in seen. x%2=0 → insert at end. out=[18,-5,14]. seen={0:0,2:1,3:2}
**i=3, x=0:** k = (0+3)%5 = 3. 3 in seen, i-seen[3]=3-2=1, odd → else. x%2=0 → insert at end. out=[18,-5,14,3]. seen={0:0,2:1,3:3}
**i=4, x=12:** k = (24+4)%5 = 3. 3 in seen, i-seen[3]=4-3=1, odd → else. x%2=0 → insert at end. out=[18,-5,14,3,18]. seen={0:0,2:1,3:4}
**i=5, x=15:** k = (30+5)%5 = 0. 0 in seen, i-seen[0]=5-0=5, odd → else. x%2=1 → insert at 0. out=[20,18,-5,14,3,18]. seen={0:5,2:1,3:4}
**i=6, x=1:** k = (2+6)%5 = 3. 3 in seen, i-seen[3]=6-4=2, even → out.append(1-4=-3). out=[20,18,-5,14,3,18,-3]. seen={0:5,2:1,3:6}
**i=7, x=18:** k = (36+7)%5 = 3. 3 in seen, i-seen[3]=7-6=1, odd → else. x%2=0 → insert at end. out=[20,18,-5,14,3,18,-3,21]. seen={0:5,2:1,3:7}

sum(out[::2]) = 20+(-5)+3+(-3) = 15, max(out) = 21. Result: 15-21 = **-6**

## Call 3: `run([6, 9, 18, 8, 19, -3, 0, 8])`

**i=0, x=6:** k = (12+0)%5 = 2. Not in seen. x%2=0 → insert at end. out=[8]. seen={2:0}
**i=1, x=9:** k = (18+1)%5 = 4. Not in seen. x%2=1 → insert at 0. out=[18,8]. seen={2:0,4:1}
**i=2, x=18:** k = (36+2)%5 = 3. Not in seen. x%2=0 → insert at end. out=[18,8,24]. seen={2:0,4:1,3:2}
**i=3, x=8:** k = (16+3)%5 = 4. 4 in seen, i-seen[4]=3-1=2, even → out.append(8-1=7). out=[18,8,24,7]. seen={2:0,4:3,3:2}
**i=4, x=19:** k = (38+4)%5 = 2. 2 in seen, i-seen[2]=4-0=4, even → out.append(19-0=19). out=[18,8,24,7,19]. seen={2:4,4:3,3:2}
**i=5, x=-3:** k = (-6+5)%5 = 4. 4 in seen, i-seen[4]=5-3=2, even → out.append(-3-3=-6). out=[18,8,24,7,19,-6]. seen={2:4,4:5,3:2}
**i=6, x=0:** k = (0+6)%5 = 1. Not in seen. x%2=0 → insert at end. out=[18,8,24,7,19,-6,1]. seen={2:4,4:5,3:2,1:6}
**i=7, x=8:** k = (16+7)%5 = 3. 3 in seen, i-seen[3]=7-2=5, odd → else. x%2=0 → insert at end. out=[18,8,24,7,19,-6,1,11]. seen={2:4,4:5,3:7,1:6}

sum(out[::2]) = 18+24+19+1 = 62, max(out) = 24. Result: 62-24 = **38**

ANSWER: [17, -6, 38]