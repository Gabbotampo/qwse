The issue is in the `Emitter.off()` method. Currently, it deletes the entire event handler list (`delete this.handlers[evt];`), but it should only remove a specific function from the list. When `stopLog()` is called, it unsubscribes the logging function, but this causes the entire 'click' event handler list to be deleted, which also removes the click counter function.

Let's fix the `Emitter` class:

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    const handlers = this.handlers[evt];
    if (handlers) {
      const index = handlers.indexOf(fn);
      if (index !== -1) handlers.splice(index, 1);
      if (handlers.length === 0) delete this.handlers[evt];
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```