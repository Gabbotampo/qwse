The root cause of the issue is that the `off()` method in the `Emitter` class is not properly removing all event handlers. Specifically, `delete this.handlers[evt];` removes the entire array of handlers for an event, which means any remaining handlers for that event will be removed when `stopLog()` is called.

To fix this, we need to modify the `off()` method to remove a specific handler from the list of handlers for an event, rather than deleting the entire array.

Here is the corrected file:

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    if (!this.handlers[evt]) return;
    const index = this.handlers[evt].indexOf(fn);
    if (index > -1) {
      this.handlers[evt].splice(index, 1);
      if (this.handlers[evt].length === 0) {
        delete this.handlers[evt];
      }
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```