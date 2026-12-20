// Run with NODE_PATH pointing at playwright-core, and CHROMIUM if needed.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const base=process.argv[2]||'dist/index.html',host=/^https?:/.test(base),root=host?base:pathToFileURL(path.resolve(base)).href;
const out=process.env.OT_REVIEW;
const types=['pair','exposures','crossing','fixture','access-test'];
const wait=async (fn,timeout=8000)=>{
 const until=Date.now()+timeout;
 do{if(await fn())return;await new Promise(r=>setTimeout(r,70))}while(Date.now()<until);
 throw Error('Condition not met: '+fn.toString())
};
async function check(browser,lang,width,dark){
 const errors=[],ctx=await browser.newContext({viewport:{width,height:950},reducedMotion:'reduce',offline:!host});
 await ctx.addInitScript(n=>{try{localStorage.setItem('objectTheme',n?'dark':'light')}catch{}},dark);
 const p=await ctx.newPage();
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
 p.setDefaultTimeout(host?120000:11000);
 const u=new URL(root);u.searchParams.set('lang',lang);
 await p.goto(u.href,{waitUntil:'load'});
 await p.evaluate(()=>document.fonts.ready);
 assert.equal(await p.locator('details.runHere').count(),5);
 assert.equal(await p.locator('details.runHere iframe').count(),0);
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
 if(width>1130)assert.ok(await p.locator('header').evaluate(h=>Array.from(h.children).every((n,i,a)=>!i||n.getBoundingClientRect().left>a[i-1].getBoundingClientRect().right)));
 const hit=async id=>{
  await p.evaluate(id=>{location.hash=id;document.getElementById(id).scrollIntoView({behavior:'instant'})},id);
  const h=p.locator('#'+id);
  await h.locator('iframe').waitFor({state:'attached'});
  const f=p.frameLocator('#'+id+' iframe');
  await f.locator(id==='fixture'||id==='access-test'?'#benchstats td[data-value]':'#status .device').first().waitFor();
  await p.waitForFunction(id=>document.getElementById(id).classList.contains('measured'),id);
  await wait(async()=>await f.locator('main').evaluate(m=>Math.abs(innerHeight-m.getBoundingClientRect().height)<10&&m.scrollWidth<=innerWidth+1));
  assert(!await f.locator('header').isVisible());
  return f
 };
 const shot=async k=>{if(!out)return;fs.mkdirSync(out,{recursive:true});const x=p.locator('#'+k);await x.evaluate(m=>m.scrollIntoView({behavior:'instant',block:'start'}));await p.screenshot({path:path.join(out,k+'-'+lang+width+'.png')})};
 await p.locator('#jumpT').click();
 let f=await hit('pair');
 assert.equal(await f.locator('#cursor').inputValue(),'399');
 await shot('pair');
 await f.locator('#packets summary').click();
 const packet=async id=>{const target=f.locator('#'+id);await wait(async()=>(await target.innerText()).startsWith('{'));return JSON.parse(await target.innerText())};
 const first=await packet('one'),second=await packet('two');
 assert.equal(first.device_id,'OT-17');assert.equal(first.status,'current');
 assert.equal(second.device_id,'OT-42');assert.equal(second.status,'unavailable');assert.equal(second.tip_m,null);
 await f.locator('#ahead').click();assert.equal((await packet('two')).status,'current');
 await f.locator('#compare').check();await f.locator('#turn').click();
 const before=await packet('two');
 for(let j=1;j<=3;j++){
  await p.evaluate(()=>document.querySelector('#flag').click());
  await wait(async()=>(await f.locator('html').getAttribute('lang')).slice(0,2)===(await p.locator('html').getAttribute('lang')).slice(0,2));
  assert.deepEqual(await packet('two'),before);assert(await f.locator('#compare').isChecked())
 }
 await p.evaluate(()=>document.querySelector('#theme').click());
 await wait(async()=>await f.locator('html').evaluate(e=>e.classList.contains('night'))!==dark);
 await p.evaluate(()=>document.querySelector('#theme').click());
 await p.locator('#visitV').selectOption({index:1});
 await p.locator('#tickV').evaluate(n=>{n.value=388;n.dispatchEvent(new Event('input',{bubbles:true}))});
 await wait(async()=>await f.locator('#cursor').inputValue()==='388'&&await f.locator('#scenario').inputValue()==='visits-second');
 assert.equal((await packet('one')).device_id,'OT-17');
 assert.equal((await packet('one')).status,'unavailable');
 await p.locator('#pair summary').first().click();
 f=await hit('exposures');assert.equal(await f.locator('#scenario').inputValue(),'clear-reserved');
 await p.locator('#slotsV').selectOption({index:2});
 await wait(async()=>await f.locator('#scenario').inputValue()==='clear-common');
 f=await hit('crossing');assert.equal(await f.locator('#scenario').inputValue(),'identity-swap');
 await shot('crossing');
 f=await hit('fixture');
 const value=()=>f.locator('#benchstats td[data-value]').nth(1).getAttribute('data-value').then(Number);
 assert(Math.abs((await value())-2.659917083)<1e-6);
 await shot('fixture');
 await p.locator('#scoreV').selectOption({index:1});await wait(async()=>Math.abs((await value())-2.870307872)<1e-6);
 await p.locator('#scoreV').selectOption({index:2});
 assert(await p.locator('#fixture .rule').isVisible());
 await wait(async()=>Math.abs((await value())-2.659917083)<1e-6);
 await f.locator('#localfit').click();
 await wait(async()=>Math.abs((await value())-14.24379908)<1e-6);
 await p.evaluate(()=>document.querySelector('#flag').click());
 await wait(async()=>(await f.locator('html').getAttribute('lang')).slice(0,2)!==lang);
 assert(Math.abs((await value())-14.24379908)<1e-6);
 f=await hit('access-test');
 const anchors=async()=>await f.locator('#seatbox strong').allTextContents();
 await p.locator('#marginV button').nth(2).click();
 await p.locator('#coneV').evaluate(n=>{n.value='10';n.dispatchEvent(new Event('input',{bubbles:true}))});
 await wait(async()=>(await anchors()).join('-')==='9-21-28-32');
 await f.locator('#geobest').click();assert.deepEqual(await anchors(),['9','10','27','32']);
 await wait(async()=>new URL(await p.locator('#access-test .larger').getAttribute('href')).searchParams.get('points')==='9-10-27-32');
 await shot('access-test');
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);assert.deepEqual(errors,[]);
 console.log('Inline',lang,width,'two addressed packets, schedules, swap, four seats, margin, language, theme passed');
 await ctx.close()
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 const cases=[['ru',1380,true],['en',1280,false],['zh',1380,true],['ru',390,true],['en',320,false],['zh',390,false]];
 for(const args of cases.slice(0,Number(process.argv[3]||cases.length)))await check(browser,...args)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
