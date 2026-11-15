class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { const handlers = this.handlers[evt]; if (handlers) { const idx = handlers.indexOf(fn); if (idx > -1) handlers.splice(idx, 1); } }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
