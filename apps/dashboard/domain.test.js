import test from 'node:test';
import assert from 'node:assert/strict';
import {connectionState,isSimulated,memoryNarrative,metricState} from './domain.js';

test('unsupported and absent values are never rendered as zero',()=>{
  assert.deepEqual(metricState('unsupported',0),{state:'unsupported',value:'Not exposed by this adapter'});
  assert.deepEqual(metricState('supported',null),{state:'no-sample',value:'No sample'});
});
test('a real supported zero remains zero',()=>assert.deepEqual(metricState('supported',0),{state:'supported',value:0}));
test('connection state shows stale and disconnected separately',()=>{
  assert.equal(connectionState(null),'disconnected');
  assert.equal(connectionState({last_received_at:90},100,8),'stale');
  assert.equal(connectionState({last_received_at:99},100,8),'connected');
});
test('simulated frames are persistently detectable',()=>{
  assert.equal(isSimulated({simulated:true}),true);
  assert.equal(isSimulated({source:'simulated'}),true);
  assert.equal(isSimulated({simulated:false}),false);
});
test('memory trend text remains cautious',()=>{
  assert.match(memoryNarrative([{id:'memory.possible_leak_pattern'}]),/Possible leak pattern/);
  assert.doesNotMatch(memoryNarrative([{id:'memory.possible_leak_pattern'}]),/leak detected/i);
});
