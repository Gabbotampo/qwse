'use strict';

function attachLogger(store, sink) {
  store.subscribeOnce(({ key }) => sink.push(`first change: ${key}`));
  return store.subscribe(({ key, value }) => sink.push(`${key}=${value}`));
}

module.exports = { attachLogger };
