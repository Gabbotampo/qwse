The root cause is in `src/emitter.js`. The `off` method uses `delete`, which removes the entire array for an event if *any* handler is removed. When `stopLog` (the second handler) is called, it deletes the `'click'` array entirely, leaving only the first handler. However, the first handler increments `state.clicks`, while the second pushes to `state.logs`. Once the array is deleted, the increment happens, but the push logic remains attached to the same event, or rather, the issue is simpler: the first handler is still there, but the logic implies a specific behavior.

Actually, looking closer:
1. `bus.on('click', ...)` adds a function to `handlers['click']`.
2. `stopLog = bus.on('click', ...)` adds a second function to the *same* array.
3. Calling `stopLog` invokes the second function, which executes `delete this.handlers['click']`.
4. This deletes the array, removing the *first* handler as well.
5. Consequently, `state.clicks` stops incrementing because the first handler is gone.

The fix is to change `off` to remove only the specific function without deleting the whole array, or to use `splice`. Using `splice` is safer for arrays.

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { const list = this.handlers[evt]; if (!list) return; const idx = list.indexOf(fn); if (idx > -1) list.splice(idx, 1); }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
```