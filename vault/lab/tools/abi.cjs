// Exercise the compiled, unmodified engine. Input and output are structured numerical fixtures.
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const root=path.join('runs',process.env.OT_RUN), source=path.resolve('reference');
const engine=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(path.join(root,'reference/engine.wasm')))).exports;
const data=JSON.parse(fs.readFileSync(0,'utf8'));
(async()=>{
 const layout=await import(pathToFileURL(path.join(source,'web/layout.mjs')).href);
 const cols=(fn,n)=>rows=>rows.map(args=>Array.from({length:n},(_,i)=>fn(i,...args)));
 const out={
  rotation:data.rot.map(p=>engine.rotation_error(...p)),
  pose:cols(engine.pose,14)(data.pose),
  strapdown:cols(engine.strapdown,10)(data.imu),
  visibility:data.los.map(args=>engine.visible(...args)),
  layout:layout.pattern,grips:[],alpha:data.alpha.map(p=>engine.alpha(...p)),
  slices:[.65,1.5,2.5].map(z=>layout.stationSlice(engine,z).counts)
 };
 for (let n of [4,8])for(let center=18;center<=82;center++){
   const o=layout.gripTest(center,36,n);
   out.grips.push([n,center,o.remaining,o.free.reduce((s,b,k)=>s+(b<<k),0)]);
 }
 process.stdout.write(JSON.stringify(out));
})().catch(e=>{console.error(e);process.exitCode=1});
