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
