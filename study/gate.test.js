const assert = require('node:assert/strict');
const vm = require('node:vm');
const js = require('node:fs').readFileSync(`${__dirname}/gate.js`, 'utf8');
const listeners = {};
const context = vm.createContext({URL, window:{}, location:new URL('https://m.youtube.com/results?search_query=music'), document:{
  addEventListener(type, handler) { listeners[type]=handler; },
  querySelector() { return null; }
}});
const poll = () => vm.runInContext(js.replace('APPROVED_ID', '""'), context);
assert.equal(poll()[0], null);
for (const path of ['/watch?v=abcdefghijk','/shorts/abcdefghijk','/live/abcdefghijk']) {
  let prevented=false;
  const anchor={href:'https://m.youtube.com'+path, closest:()=>null, getAttribute:()=>null,textContent:'Entertainment'};
  listeners.click({target:{closest:()=>anchor},preventDefault(){prevented=true},stopImmediatePropagation(){}});
  assert.ok(prevented);
  assert.deepEqual(Array.from(poll()[0]), ['abcdefghijk','Entertainment']);
  assert.equal(poll()[0],null);
}
