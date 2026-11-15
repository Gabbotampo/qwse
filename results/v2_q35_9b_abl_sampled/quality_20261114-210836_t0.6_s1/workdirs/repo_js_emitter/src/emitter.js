class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { if (this.handlers[evt]) { const idx = this.handlers[evt].indexOf(fn); if (idx > -1) this.handlers[evt].splice(idx, 1); } }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
