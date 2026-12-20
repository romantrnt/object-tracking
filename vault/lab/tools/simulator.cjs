// The historical 'installed' column now addresses the fresh local build, compared with the pinned Git release.
const fs=require('node:fs'), path=require('node:path'), strict=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
const out=path.resolve('runs',process.env.OT_RUN,'browser');
fs.mkdirSync(out,{recursive:true});
const installed=path.resolve('runs',process.env.OT_RUN,'reference/rebuilt.html');
const test=async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--disable-background-networking']});
 try {
  const results=[];
  for(const [edition,location] of [['installed',installed],['commit',path.resolve('.runtime/original/dist/index.html')]]){
   const page=await browser.newPage({viewport:{width:1330,height:880},acceptDownloads:true,offline:true});
   const errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.setDefaultTimeout(15000);
   await page.goto(pathToFileURL(location).href+'?lang=en&moment=radio#fusion');
   await page.waitForFunction(()=>document.getElementById('time').textContent.includes('4.098'));
   await page.evaluate(()=>document.fonts.ready);
   const before=await page.locator('#time').textContent();
   const downloaded=page.waitForEvent('download');
   await page.locator('#csv').click();
   await (await downloaded).saveAs(path.join(out,edition+'-blackout.csv'));
   await page.locator('#step').click();
   const after=await page.locator('#time').textContent();
   strict.match(after,/4\.118/);
   await page.locator('#moments button').nth(2).click();
   await page.locator('#lagF').focus();
   await page.keyboard.press('ArrowRight');
   const delayed=await page.locator('#time').textContent();
   strict.match(delayed,/4\.100/);
   await page.keyboard.press('ArrowLeft');
   strict.match(await page.locator('#time').textContent(),/4\.098/);
   const width=await page.locator('#scene').evaluate(el=>el.width);
   strict.ok(width>300);
   if(edition==='installed'){
     for(const mode of ['light','dark']){
       if(mode==='dark')await page.locator('#theme').click();
       await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
       await page.screenshot({path:path.join(out,'simulator-'+mode+'.png')});
     }
   }
   strict.deepEqual(errors,[]);
   results.push({edition,location:path.relative(process.cwd(),location),before,after,delayed,width,errors,chromium:browser.version()});
   await page.close();
  }
  console.log(results);
  fs.writeFileSync(path.join(out,'session.json'),JSON.stringify(results,null,2)+'\n');
 }finally{await browser.close()}
};
test().catch(e=>{console.error(e);process.exitCode=1});
