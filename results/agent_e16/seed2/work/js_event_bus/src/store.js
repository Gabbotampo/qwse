'use strict';
const { Bus } = require('./bus');

class Store {
  constructor() {
    this.data = {};
    this.bus = new Bus();
  }

  subscribe(fn) {
    return this.bus.on('change', fn);
  }

  subscribeOnce(fn) {
    return this.bus.once('change', fn);
  }

  set(key, value) {
    const old = this.data[key];
    this.data[key] = value;
    this.bus.emit('change', { key, old, value });
  }
}

module.exports = { Store };
