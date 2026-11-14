'use strict';

class Bus {
  constructor() {
    this.handlers = new Map();
  }

  _list(evt) {
    if (!this.handlers.has(evt)) this.handlers.set(evt, []);
    return this.handlers.get(evt);
  }

  on(evt, fn) {
    this._list(evt).push({ fn, once: false });
    return () => this.off(evt, fn);
  }

  once(evt, fn) {
    this._list(evt).push({ fn, once: true });
    return () => this.off(evt, fn);
  }

  off(evt, fn) {
    const list = this.handlers.get(evt);
    if (!list) return;
    const i = list.findIndex((h) => h.fn === fn);
    if (i >= 0) list.splice(i, 1);
  }

  emit(evt, ...args) {
    const list = this.handlers.get(evt) || [];
    for (let i = 0; i < list.length; i++) {
      const h = list[i];
      if (h.once) {
      const idx = list.findIndex(h2 => h2.fn === h.fn);
      if (idx >= 0) list.splice(idx, 1);
    }
      h.fn(...args);
    }
    return list.length;
  }

  count(evt) {
    return (this.handlers.get(evt) || []).length;
  }
}

module.exports = { Bus };
