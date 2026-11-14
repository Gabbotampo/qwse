const { Emitter } = require('./emitter');

function makeCounter() {
  const bus = new Emitter();
  const state = { clicks: 0, logs: [] };
  bus.on('click', () => { state.clicks += 1; });
  const stopLog = () => bus.off('click', () => state.logs.push('click'));
  return { bus, state, stopLog };
}
module.exports = { makeCounter };
