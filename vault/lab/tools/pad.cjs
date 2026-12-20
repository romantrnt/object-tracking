// Measure the drawing commands issued by the original example in an isolated offline Chromium page.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
const name=process.env.OT_RUN;
if(!/^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/.test(name||''))throw Error('Invalid run ID');
const base=path.join('runs',name),file=path.join(base,'browser/session.json');
if(fs.existsSync(path.join(base,'manifest.json')))throw Error('Sealed run');
const location=JSON.parse(fs.readFileSync(file)).find(x=>x.edition==='installed').location;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--disable-background-networking']});
 try{
  const p=await browser.newPage({offline:true,viewport:{width:1400,height:970}});
  await p.goto(pathToFileURL(location).href+'?lang=en#draw');
  await p.evaluate(()=>document.fonts.ready);
  const d=await p.evaluate(()=>{
   const pad=document.getElementById('pad'),c=pad.getContext('2d'),orig=c.bezierCurveTo;
   const settings=document.getElementById('smooth');
   const result={width:pad.clientWidth,height:pad.clientHeight,default:Number(settings.value),controls:{}};
   const paths=[];
   try{
    c.bezierCurveTo=function(...args){paths.push(args);return orig.apply(this,args)};
    for(let value of [0,25,58,85,100]){
     settings.value=String(value);
     paths.length=0;
     document.getElementById('example').click();
     result.controls[value]=paths.slice();
    }
   }finally{c.bezierCurveTo=orig;settings.value=String(result.default);settings.dispatchEvent(new Event('input'))}
   return result
  });
  if(!d.width||!d.height||Object.values(d.controls).some(x=>x.length!==147))throw Error('Drawing was unavailable');
  console.log('Pad',d.width,d.height,'default',d.default,'strokes',Object.keys(d.controls));
  const output=path.join(base,'output');
  fs.mkdirSync(output,{recursive:true});
  fs.writeFileSync(path.join(output,'pad.json'),JSON.stringify(d));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
