import fs from 'node:fs';
import assert from 'node:assert/strict';
import {compareTrial,scoreTrial,restartTrial} from '../web/trials.mjs';
const r=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('target/wasm32-unknown-unknown/release/object_tracking.wasm'))).exports;
const masks=Array.from({length:16},(_,mask)=>{
  const trial=compareTrial(r,mask);
  const reduced=compareTrial(r,mask,4000,2000,496);
  assert.ok(trial.d.every((x,j)=>x===reduced.d[j]),'open view threshold changed');
  return {mask,...scoreTrial(r,trial)}
});
const reference=JSON.parse(fs.readFileSync('docs/events.json')).reference;
for(const {mask,max,peak,drop} of reference){
  assert.equal(masks[mask].tip,max);
  assert.equal(masks[mask].wall,peak);
  assert.equal(masks[mask].held,2*drop)
}
const phases=[100,250,500,1000,2000].map(duration=>{
 const runs=Array.from({length:33},(_,i)=>{
  const start=1000+i*246,withU=compareTrial(r,3,start,duration),solo=compareTrial(r,7,start,duration);
  const a=scoreTrial(r,withU),b=scoreTrial(r,solo);
  assert.equal(a.held,b.held);
  return {start,withU:a.tip,solo:b.tip,first:a.breach<0?null:a.breach-start,held:a.held,recovery:restartTrial(withU,start+duration)}
 });
 const better=runs.filter(t=>t.withU<t.solo).length;
 return {duration,better,ties:runs.filter(t=>t.withU===t.solo).length,runs}
});
const recovery=restartTrial(compareTrial(r,3),6000);
assert.deepEqual(phases.map(p=>p.runs.length),[33,33,33,33,33]);
assert.equal(recovery[0].ms,8);
assert.equal(phases[1].better,2);assert.equal(phases[4].better,33);
const sensitivity=[0,1,2,5,10,20].map(ms=>[ms,...[0,1,2,3].map(k=>r.sensitivity(k,.18,5,2,180,.1,ms/1000))]);
const matrix={masks,phases,recovery,sensitivity};
const round=(_,x)=>typeof x==='number'?+x.toFixed(6):x;
fs.writeFileSync('docs/trials.json',JSON.stringify(matrix,round)+'\n');
for(const [file,rows] of [['subsets',masks],['paired',phases.flatMap(p=>p.runs.map(({recovery,...row})=>({duration:p.duration,...row})))],['restart',phases.flatMap(p=>p.runs.flatMap(row=>row.recovery.map((q,i)=>({duration:p.duration,start:row.start,epoch:i+1,...q}))))]]){
 const csv=[Object.keys(rows[0]),...rows.map(row=>Object.values(row).map(x=>round('',x)))];
 fs.writeFileSync('docs/'+file+'.csv',csv.map(r=>r.join(',')).join('\n')+'\n')
}
