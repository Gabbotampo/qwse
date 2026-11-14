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
