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
