const test = require("node:test");
const assert = require("node:assert/strict");
const {trace, challenges} = require("./algoritmos.js");
test("busca linear presente, ausente e primeiro elemento", () => {
  assert.equal(trace([3,1,8,5],8,"linear").comparisons,3);
  assert.equal(trace([3,1,8,5],2,"linear").found,-1);
  assert.equal(trace([3,1],3,"linear").found,0);
});
test("busca binária ordena sem mutar entrada e localiza extremos", () => {
  const a=[14,2,10,4,6,8,12];
  assert.equal(trace(a,14,"binary").comparisons,3);
  assert.deepEqual(a,[14,2,10,4,6,8,12]);
  assert.equal(trace(a,2,"binary").found,0);
  assert.equal(trace(a,9,"binary").found,-1);
});
test("bubble sort ordena, conta trocas e termina cedo", () => {
  const r=trace([4,3,2,1],0,"bubble");
  assert.deepEqual(r.values,[1,2,3,4]); assert.equal(r.swaps,6); assert.equal(r.comparisons,6);
  assert.equal(trace([1,2,3],0,"bubble").comparisons,2);
  assert.deepEqual(trace([2,2,-1],0,"bubble").values,[-1,2,2]);
});
test("entradas inválidas, limites e desafios", () => {
  for(const a of [[],Array(41).fill(1),[1.1],[NaN]]) assert.throws(()=>trace(a,1,"linear"));
  assert.throws(()=>trace([1],NaN,"linear")); assert.throws(()=>trace([1],1,"other"));
  assert.deepEqual(challenges.map(c=>trace(c.values,c.target,c.mode).comparisons),[3,3,6]);
});
