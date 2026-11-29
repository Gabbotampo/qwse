Let me trace through each call carefully.

**Setup:** state='busy', acc=1, order=['busy','idle','done'] (busy=0, idle=1, done=2)

**Call 1: run('acaccbaaa')**

- a: (busy,a)→(done,4). acc=1<49 → 1*3+4=7. state=done
- c: (done,c)→(idle,2). acc=7<49 → 7*3+2=23. state=idle
- a: (idle,a)→(busy,-1). acc=23<49 → 23*3-1=68. state=busy
- c: (busy,c)→(done,-3). acc=68≥49 → 68//3=22. state=done
- c: (done,c)→(idle,2). acc=22<49 → 22*3+2=68. state=idle
- b: (idle,b)→(busy,1). acc=68≥49 → 68//3=22. state=busy
- a: (busy,a)→(done,4). acc=22<49 → 22*3+4=70. state=done
- a: (done,a)=missing→(done,0). acc=70≥49 → 70//3=23. state=done
- a: (done,a)=missing→(done,0). acc=23≥49 → 23//3=7. state=done

Return: 7*10 + index('done')=70+2 = **72**

**Call 2: run('cbaaabbaa')**

- c: (busy,c)→(done,-3). acc=1<49 → 1*3-3=0. state=done
- b: (done,b)→(idle,4). acc=0<49 → 0*3+4=4. state=idle
- a: (idle,a)→(busy,-1). acc=4<49 → 4*3-1=11. state=busy
- a: (busy,a)→(done,4). acc=11<49 → 11*3+4=37. state=done
- b: (done,b)→(idle,4). acc=37<49 → 37*3+4=115. state=idle
- b: (idle,b)→(busy,1). acc=115≥49 → 115//3=38. state=busy
- a: (busy,a)→(done,4). acc=38<49 → 38*3+4=118. state=done
- a: (done,a)=missing→(done,0). acc=118≥49 → 118//3=39. state=done
- a: (done,a)=missing→(done,0). acc=39≥49 → 39//3=13. state=done

Return: 13*10 + 2 = 130+2 = **132**

**Call 3: run('bbcbaaa')**

- b: (busy,b)→(busy,-3). acc=1<49 → 1*3-3=0. state=busy
- b: (busy,b)→(busy,-3). acc=0<49 → 0*3-3=-3. state=busy
- c: (busy,c)→(done,-3). acc=-3<49 → -3*3-3=-12. state=done
- b: (done,b)→(idle,4). acc=-12<49 → -12*3+4=-32. state=idle
- a: (idle,a)→(busy,-1). acc=-32<49 → -32*3-1=-97. state=busy
- a: (busy,a)→(done,4). acc=-97<49 → -97*3+4=-287. state=done
- a: (done,a)=missing→(done,0). acc=-287<49 → -287*3+0=-861. state=done

Return: -861*10 + 2 = -8610+2 = **-8608**

ANSWER: [72, 132, -8608]