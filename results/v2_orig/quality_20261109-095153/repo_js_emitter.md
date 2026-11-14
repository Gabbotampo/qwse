FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    if (this.handlers[evt]) {
      const index = this.handlers[evt].indexOf(fn);
      if (index > -1) {
        this.handlers[evt].splice(index, 1);
        if (this.handlers[evt].length === 0) {
          delete this.handlers[evt];
        }
      }
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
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