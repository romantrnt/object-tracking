import fs from "node:fs";
const {exports:r}=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync("target/wasm32-unknown-unknown/release/object_tracking.wasm")));
let raw=[],csv=["mask,tip_max_mm,plane_max_mm,max_optical_age_ms"];
for(const mask of [0,1,2,3,7,15]){
  const ptr=r.simulate(mask,0,48);
  const data=new Float64Array(r.memory.buffer,ptr,120020);
  const samples=Array.from({length:6001},(_,i)=>Array.from(data.slice(i*20+16,i*20+19)));
  const peaks=[0,1,2].map(j=>Math.max(...samples.map(s=>s[j])));
  if(!peaks.every(Number.isFinite)) throw Error("non-finite sample");
  csv.push([mask,...peaks].join(","));
  raw.push(samples);
  r.release(ptr);
}
fs.writeFileSync("target/results.json", JSON.stringify(raw));
fs.writeFileSync("docs/peaks.csv",csv.join("\n")+"\n");
// Same Rust visibility test as the interactive map. Sample at cell centres.
let grids=[0.65,1.5,2.5].map(z=>Array.from({length:40},(_,row)=>Array.from({length:40},(_,col)=>{
  let mask=r.visible((col+.5)/4,10-(row+.5)/4,z,1,5,3.4,6,2.4,0)
  return mask.toString(2).replaceAll('0','').length
})));
fs.writeFileSync('target/grids.json',JSON.stringify(grids));
// Full-run sensor shielding is independent of the timed freeze and view filter.
const coverTrials = [];
for(const covered of [0,2,1,3]){
 const ptr=r.lab(0,48,0,0,0,5,3.4,6,2.4,4000,6000,1,1,5,4,1.5,0,0,0,0,covered);
 const d=new Float64Array(r.memory.buffer,ptr,120020);
 let peak=0,valid=0,firstGap=null;
 for(let i=0;i<=6000;i++){
  if(d[i*20+19]!==covered || !Number.isFinite(d[i*20+16]))throw Error("Unexpected mask or tip error");
  peak=Math.max(peak,d[i*20+16]);
  if(d[i*20+18]<=80)valid++;else if(firstGap===null)firstGap=i*2;
 }
 if(covered===3 && firstGap!==82)throw Error('Lost optical age gate');
 coverTrials.push({covered,peak,valid,firstGap});
 r.release(ptr);
}
fs.writeFileSync('docs/optical-trials.json',JSON.stringify(coverTrials,null,2)+'\n');
import {standard,measure,scenarios} from '../web/measure.mjs';
import assert from 'node:assert/strict';
const reference=scenarios.map((mask,i)=>{
 const d=standard(r,mask),m=measure(d);
 for(let j=0;j<=6000;j++)assert.deepEqual(Array.from(d.slice(j*20+16,j*20+19)),raw[i][j]);
 return {mask,...m}
});
const sweep=[0,50,100,250,500,1000,1500,2000,3000].map(duration=>{
 const trial=measure(standard(r,3,duration));
 const control=measure(standard(r,7,duration));
 return {duration,...trial,imuMax:control.max};
});
assert.equal(reference[0].gap,-1);
assert.deepEqual(sweep[7].spans,reference[3].spans);
assert.equal(reference[3].release,3004);
assert.ok(reference[3].stable>=reference[3].release);
assert.equal(reference[3].drop,reference[3].release-reference[3].gap);
fs.writeFileSync('docs/events.json',JSON.stringify({tick_ms:2,reference,sweep},null,2)+'\n');

// Separate the effects of scheduling rate and delivery latency. Independent
// variables are deliberately changed one at a time around the 20 Hz / 48 ms run.
const tests=[],journal=['capture_ms,receipt_ms,age_at_capture_ms,accepted_axes_mask,local_dx_mm,local_dy_mm,local_dz_mm'];
for(const [hz,lag] of [...[5,10,20,25,50,100].map(h=>[h,48]),...[0,8,24,96,160,200].map(ms=>[20,ms])]){
 const p=r.lab_with_rate(3,lag,0,0,0,5,3.4,6,2.4,4000,6000,1,1,5,4,1.5,0,0,0,0,0,hz);
 const d=new Float64Array(r.memory.buffer,p,120020),log=new Float64Array(r.memory.buffer,r.arrivals(),36006);
 const rows=[];
 for(let i=0;i<6001;i++)if(log[i*6]&4){
   const t=i*2;
   assert.equal((t-lag)%(1000/hz),0);
   const [,axes,age,...delta]=log.slice(i*6,i*6+6);
   if(age<24)assert.equal(axes,0);
   for(let j=0;j<3;j++)if(!(axes&1<<j))assert.equal(delta[j],0);
   rows.push([t-lag,t,age,axes,...delta]);
 }
 assert.equal(rows.length,Math.floor((12000-lag)*hz/1000));
 const accepted=rows.filter(v=>v[3]),m=measure(d);
 tests.push({hz,lag,received:rows.length,accepted:accepted.length,first_ms:accepted[0][1],max_mm:m.max,wall_mm:m.maxWall});
 if(hz===20&&lag===48){
  assert.deepEqual(m.max,reference[3].max);
  assert.deepEqual(accepted[0].slice(0,4),[4050,4098,58,7]);
  assert.equal(accepted.length,39);
  journal.push(...rows.map(v=>v.join(',')));
  fs.writeFileSync('target/arrivals.json',JSON.stringify(Array.from({length:6001},(_,i)=>[log[i*6],log[i*6+1]])));
 }
 r.release(p);
}
fs.writeFileSync('docs/radio.csv',journal.join('\n')+'\n');
fs.writeFileSync('docs/rates.json',JSON.stringify(tests,null,2)+'\n');

import {stationSlice,gripTest,pattern} from '../web/layout.mjs';
const slices=[0.65,1.5,2.5].map(z=>stationSlice(r,z));
const grips=[4,8].flatMap(count=>[20,50,80].map(center=>({count,center,span:36,...gripTest(center,36,count)})));
for(const z of slices){
 assert.equal(z.cells.length,1600);
 assert.ok(z.cells.every(pair=>pair===null||pair[1]>=pair[0]));
 assert.equal(z.exterior,z.counts[1].reduce((a,b)=>a+b,0))
}
assert.deepEqual(slices[1].counts,[[0,1031,545],[0,0,558,946,72]]);
assert.equal(slices[2].exterior,1600);
assert.deepEqual(grips.map(g=>g.remaining),[2,3,3,4,5,5]);
fs.writeFileSync('target/visibility.json',JSON.stringify(slices));
fs.writeFileSync('docs/layouts.json',JSON.stringify({pattern,grips,slices:slices.map(({cells,...s})=>s)},null,2)+'\n');
