The root cause is that the `off` method in the `Emitter` class is incorrectly deleting the entire event handler list when a handler is removed. This causes the `click` event to have no handlers left when `stopLog()` is called, which unsubscribes the log handler but also removes all other handlers for the `click` event.

To fix this, we need to modify the `off` method to remove a specific handler from the list, not delete the entire list.

Here's the corrected file:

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