The root cause of the issue is that when `stopLog()` unsubscribes from the `click` event, it removes the handler that was added to the `bus` in `makeCounter()`. However, the `bus.on('click', ...)` in `makeCounter()` is not unsubscribed, so the click counter continues to increment. This is because the `bus.on('click', ...)` is not being unsubscribed, and the click counter is still being incremented.

To fix this, we need to make sure that the click counter stops when `stopLog()` is called. This can be achieved by unsubscribing from the `click` event in `makeCounter()` when `stopLog()` is called.

Here is the fix:

FILE: src/emitter.js
```javascript
class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { delete this.handlers[evt]; }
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
  const clickHandler = () => { state.clicks += 1; };
  const logHandler = () => state.logs.push('click');
  
  const clickSubscription = bus.on('click', clickHandler);
  const logSubscription = bus.on('click', logHandler);
  
  const stopLog = () => {
    logSubscription();
    bus.off('click', logHandler);
  };
  
  const stopCounter = () => {
    clickSubscription();
    bus.off('click', clickHandler);
  };
  
  return { bus, state, stopLog, stopCounter };
}
module.exports = { makeCounter };
```