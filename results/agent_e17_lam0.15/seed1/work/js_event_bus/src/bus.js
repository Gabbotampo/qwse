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
    let i = 0;
    while (i < list.length) {
      const h = list[i];
      if (h.once) {
        this.off(evt, h.fn);
      }
      h.fn(...args);
      if (!h.once) {
        i++;
      }
    }
    return list.length;
  }

  count(evt) {
    return (this.handlers.get(evt) || []).length;
  }
}

module.exports = { Bus };
