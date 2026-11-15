FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    if (this.handlers[evt]) {
      this.handlers[evt] = this.handlers[evt].filter(h => h !== fn);
      if (this.handlers[evt].length === 0) {
        delete this.handlers[evt];
      }
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```