class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { 
    const handlers = this.handlers[evt];
    if (handlers) {
      const index = handlers.indexOf(fn);
      if (index !== -1) {
        handlers.splice(index, 1);
      }
      // If no handlers left, we can delete the event key to save memory
      if (handlers.length === 0) {
        delete this.handlers[evt];
      }
    }
  }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
