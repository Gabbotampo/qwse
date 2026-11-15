The root cause is in `src/emitter.js`. The `off()` method deletes the entire array for an event (`delete this.handlers[evt]`) instead of removing just the specific function reference. When `stopLog()` is called, it removes the 'click' handler entirely, leaving the first click handler (added via `bus.on`) to run, but subsequent clicks fail because the array is gone or the logic is slightly misaligned depending on implementation details. Actually, looking closer: `bus.on('click', ...)` adds to the array. `stopLog` is the *second* item in that array. When `stopLog` runs, it executes `delete this.handlers['click']`, which removes the whole array. The next time `emit('click')` is called, the array is gone, so the first handler (`state.clicks += 1`) never runs again.

The fix is to change `off()` to remove only the specific function from the array, rather than deleting the whole array.

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { const handlers = this.handlers[evt]; if (handlers) { const idx = handlers.indexOf(fn); if (idx > -1) handlers.splice(idx, 1); } }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```