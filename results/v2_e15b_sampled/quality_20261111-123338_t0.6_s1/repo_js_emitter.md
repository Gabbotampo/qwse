The root cause is that the `off()` method in the `Emitter` class is deleting the entire `handlers[evt]` array, rather than removing a specific handler function from it. This means when `stopLog()` is called, it unsubscribes the log handler, but also deletes the `click` event handler list, which causes the click counter to stop counting.

To fix this, the `off()` method should remove a specific handler from the list, not delete the entire list.

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    if (this.handlers[evt]) {
      this.handlers[evt] = this.handlers[evt].filter(f => f !== fn);
      if (this.handlers[evt].length === 0) {
        delete this.handlers[evt];
      }
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```