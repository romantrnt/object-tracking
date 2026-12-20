// Exercise the distributable offline simulator, with network access disabled.
const fs=require('node:fs'), path=require('node:path'), strict=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
process.chdir(path.resolve(__dirname,'..'));
const installed=path.resolve('reference/simulator.html');
const test=async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--disable-background-networking']});
 try {
  const results=[];
  for(const [edition,location] of [['offline',installed]]){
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
   const bytes=fs.readFileSync(await (await downloaded).path());
   strict.ok(bytes.equals(fs.readFileSync('results/browser/installed-blackout.csv')));
   console.log('Recorded export matches',bytes.length,'bytes.');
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
   await page.locator('#theme').click();
   await page.evaluate(()=>document.fonts.ready);
   strict.deepEqual(errors,[]);
   results.push({edition,location:path.relative(process.cwd(),location),before,after,delayed,width,errors,chromium:browser.version()});
   await page.close();
  }
  console.log(results);
 }finally{await browser.close()}
};
test().catch(e=>{console.error(e);process.exitCode=1});
