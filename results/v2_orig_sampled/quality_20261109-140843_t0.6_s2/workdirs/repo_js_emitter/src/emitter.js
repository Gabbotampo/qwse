class Emitter {
  constructor() { this.handlers = {}; }
  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }
  off(evt, fn) { delete this.handlers[evt]; }
  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }
}
module.exports = { Emitter };
