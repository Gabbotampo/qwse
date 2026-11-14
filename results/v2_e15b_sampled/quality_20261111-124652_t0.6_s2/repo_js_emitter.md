FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { 
    (this.handlers[evt] ||= []).push(fn); 
    return () => this.off(evt, fn); 
  }
  off(evt, fn) { 
    const handlerList = this.handlers[evt];
    if (handlerList) {
      const index = handlerList.indexOf(fn);
      if (index > -1) {
        handlerList.splice(index, 1);
        if (handlerList.length === 0) {
          delete this.handlers[evt];
        }
      }
    }
  }
  emit(evt, ...args) { 
    for (const fn of this.handlers[evt] || []) fn(...args); 
  }
}
module.exports = { Emitter };
```

FILE: src/counter.js
```javascript
const { Emitter } = require('./emitter');

function makeCounter() {
  const bus = new Emitter();
  const state = { clicks: 0, logs: [] };
  bus.on('click', () => { state.clicks += 1; });
  const stopLog = bus.on('click', () => state.logs.push('click'));
  return { bus, state, stopLog };
}
module.exports = { makeCounter };
```