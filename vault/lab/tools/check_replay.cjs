/* Run against a generated file or the same public URL. Requires playwright-core and Chromium. */
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
const base=process.argv[2]||'dist/lab.html',target=/^https?:/.test(base)?base:pathToFileURL(path.resolve(base)).href;
const root=process.env.OT_REVIEW;
const shot=async(p,key)=>{if(root){fs.mkdirSync(root,{recursive:true});await p.screenshot({path:path.join(root,'replay-'+key+'.png'),fullPage:true})}};
async function checkBench(p,lang,width,all){
 const metric=async()=>p.locator('#benchstats td[data-value]').evaluateAll(nodes=>nodes.map(n=>Number(n.dataset.value)));
 const points=async()=>p.locator('#seatbox strong').allTextContents();
 await p.locator('#fixture').scrollIntoViewIfNeeded();
 assert.deepEqual(await points(),['9','10','21','32']);
 assert.equal(await p.locator('#seatplot [role=button]').count(),20);
 const a=await metric();assert.equal(a.length,6);
 assert(Math.abs(a[1]-2.4679658256459147)<1e-7&&Math.abs(a[4]-2.984096807450298)<1e-7);
 assert.equal(await p.locator('#access').getAttribute('data-state'),'2');
 if(root)await p.locator('#fixture').screenshot({path:path.join(root,'fixture-'+lang+'-'+width+'.png')});
 await p.locator('#geobest').click();assert.equal(await p.locator('#access').getAttribute('data-state'),'0');
 assert.deepEqual(await points(),['9','10','27','32']);
 await p.locator('#seatplot [data-seat="21"]').press('Enter');
 assert.deepEqual(await points(),['9','10','21','32']);
 await p.locator('#seatbox button').first().click();await p.locator('#seatplot [data-seat="7"]').click();
 assert.deepEqual(await points(),['7','10','21','32']);
 await p.locator('#localfit').click();assert.deepEqual(await points(),['1','5','9','18']);
 assert((await metric())[1]>a[1]*1.7);
 await p.locator('#allowance').selectOption('0.25');await p.locator('#usablefit').click();
 assert.deepEqual(await points(),['9','21','28','32']);assert.equal(await p.locator('#access').getAttribute('data-state'),'2');
 assert.equal(new URL(p.url()).searchParams.get('points'),'9-21-28-32');
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
 await p.locator('#tilt').selectOption('45');await p.locator('#usablefit').click();assert.deepEqual(await points(),['3','5','9','19']);
 await p.locator('#tilt').selectOption('50');assert(await p.locator('#usablefit').isDisabled());
 await p.locator('#tilt').selectOption('10');await p.locator('#usablefit').click();
 if(all){
  const [file]=await Promise.all([p.waitForEvent('download'),p.locator('#fixturefile').click()]);
  const data=JSON.parse(fs.readFileSync(await file.path(),'utf8'));
  assert.equal(data.ranks.length,4845);assert.equal(data.checks.length,16);
  for(const s of Object.values(data.systems))assert.equal(s.length,60);
  await p.reload({waitUntil:'load'});
  await p.waitForFunction(()=>document.getElementById('hash').textContent.length>40);
  assert.deepEqual(await points(),['9','21','28','32']);
  assert.equal(await p.locator('#allowance').inputValue(),'0.25')
 }
}
async function seek(p,k){
 await p.locator('#cursor').evaluate((item,k)=>{item.value=String(k);item.dispatchEvent(new Event('input'));item.dispatchEvent(new Event('change'))},k)
}
async function load(p,key){
 const answer=await p.locator('#scenario').selectOption(key);
 assert.deepEqual(answer,[key]);
 await p.waitForFunction(k=>document.getElementById('idlabel').textContent.includes(k)&&!document.getElementById('play').disabled,key,{timeout:8000})
}
async function inspect(p,k){
 await seek(p,k);
 const state=await p.evaluate(()=>({
  ids:[...document.querySelectorAll('#space [data-device]')].map(n=>n.dataset.device),
  data:['one','two'].map(id=>JSON.parse(document.getElementById(id).textContent)),
  hints:[...document.querySelectorAll('.device')].map(n=>[n.dataset.device,n.dataset.state]),
  width:document.documentElement.scrollWidth-innerWidth,
  invalid:[...document.querySelectorAll('svg path,svg polyline')].filter(t=>/NaN|Infinity|undefined/.test(t.outerHTML)).length
 }));
 assert.equal(state.width,0);assert.equal(state.invalid,0);
 assert.deepEqual(state.hints,state.data.map(d=>[d.device_id,d.status]));
 assert.deepEqual(state.ids,state.data.filter(x=>x.valid.tip).map(d=>d.device_id));
 for(let m of state.data){
  assert.equal(m.pose_us,k*10000);
  if(m.status==='unavailable'){
   for(let col of ['axis','tip_m','wall_xz_m','xyzw','centre_m'])assert.equal(m[col],null);
   continue
  }
  if(m.valid.wall)for(const [j,i] of [[0,0],[1,2]]){
   let plane=m.tip_m[i]+(10-m.tip_m[1])*m.axis[i]/m.axis[1];
   assert.ok(Math.abs(plane-m.wall_xz_m[j])<1e-8)
  }
 }
 return state.data
}
async function test(browser,lang,width,night,all){
 let p=await browser.newPage({viewport:{width,height:1000},colorScheme:night?'dark':'light',acceptDownloads:true});
 if(target.startsWith("http"))p.setDefaultNavigationTimeout(90000);
 await p.addInitScript(dark=>{try{localStorage.setItem('objectTheme',dark?'dark':'light')}catch{}},night);
 let errors=[],req=[];
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 p.on('request',r=>{if(/^https?:/.test(r.url()))req.push(r.url())});
 await p.goto(target+'?lang='+lang+'&trial=visits-first&k=427',{waitUntil:'load'});
 await p.waitForFunction(()=>document.querySelector('#hash').textContent.length>40);
 assert.equal(await p.locator('html').getAttribute('lang'),lang==='zh'?'zh-CN':lang);
 const langIssue=await p.evaluate(()=>[...document.querySelectorAll('main,header')].map(n=>n.innerText.includes('|')));
 assert.deepEqual(langIssue,[false,false]);await shot(p,lang+'-'+width+'-'+Number(night));
 assert.equal(await p.locator('#flag svg').count(),1);
 assert.equal(await p.locator('#lang,.chapter,.number').count(),0);
 assert.equal(await p.locator('html').evaluate(n=>n.classList.contains('night')),night);
 if(width<=1050){
  await p.locator('#toc').click();
  assert.equal(await p.locator('#chapters').isVisible(),true);
  await p.keyboard.press('Escape');
  assert.equal(await p.locator('#chapters').isVisible(),false)
 }
 await checkBench(p,lang,width,all);
 await p.locator('#packets > summary').click();
 const ss=await inspect(p,427);
 assert.deepEqual(ss.map(d=>[d.device_id,d.status,d.visit]),[['OT-17','current',1],['OT-42','current',2]]);
 let leave=await inspect(p,387);
 assert.equal(leave[0].status,'current');assert.equal(leave[1].reason,'absent');
 const back=await inspect(p,389);
 assert.equal(back[0].visit,1);assert.equal(back[1].visit,2);assert.equal(back[1].status,'unavailable');
 assert.equal((await inspect(p,400))[1].status,'current');
 const early=await inspect(p,80);assert.equal(early[1].reason,'absent');
 await p.locator('#turn').click();await p.locator('#compare').check();
 await p.locator('#theme').click();await seek(p,387);assert.equal(new URL(p.url()).searchParams.get('k'),'387');
 await p.locator('#ahead').click();assert.equal(await p.locator('#cursor').inputValue(),'388');
 await p.locator('#back').click();assert.equal(await p.locator('#cursor').inputValue(),'387');
 await p.locator('#play').click();await p.waitForFunction(()=>+document.querySelector('#cursor').value>390);
 await p.locator('#play').click();
 const file=await Promise.all([p.waitForEvent('download'),p.locator('#save').click()]);
 const crypto=require('node:crypto'),buf=fs.readFileSync(await file[0].path());
 const digest=crypto.createHash('sha256').update(buf).digest('hex');
 assert.equal(digest,'ee24b5da2b661c4dd90753fd7fde53b899924777f2dd84ff8382b23d9e5e5313');
 const raw=require('node:zlib').gunzipSync(buf).toString().trimEnd().split('\n').map(x=>JSON.parse(x));
 assert.equal(raw.length,1600);
 for(let d of ss)assert.deepEqual(d,raw.find(m=>m.device_id===d.device_id&&m.pose_us===4270000));
 await load(p,'visits-second');let swapped=await inspect(p,387);
 assert.equal(swapped[0].reason,'absent');assert.equal(swapped[1].status,'current');
 await load(p,'identity-swap');await inspect(p,260);
 if(all){
  const choices=await p.locator('#scenario option').evaluateAll(options=>options.map(o=>o.value));
  assert.equal(choices.length,14);
  for(const key of choices){
   await load(p,key);
   for(const k of [0,127,230,260,389,532,700,799])await inspect(p,k);
  }
  await load(p,'identity-order');await inspect(p,262);await shot(p,lang+'-ordering');
  await p.locator('#speed').selectOption('.5');
  await p.locator('#benchmark').evaluate(d=>d.open=true);
  const hold=()=>p.evaluate(()=>({
   time:performance.timeOrigin, pose:document.querySelector('#cursor').value,
   scenario:document.querySelector('#scenario').value, speed:document.querySelector('#speed').value,
   raw:document.querySelector('#one').textContent,expanded:[...document.querySelectorAll('details[open]')].map(e=>e.id),
   query:[...new URL(location.href).searchParams].filter(([k])=>k!=='lang'),fragment:location.hash,
   grid:[...document.querySelectorAll('#seatbox strong')].map(n=>n.textContent),
   fits:[...document.querySelectorAll('#benchstats [data-value]')].map(n=>n.dataset.value),
   theme:document.documentElement.classList.contains('night'),truth:document.querySelector('#compare').checked
  }));
  const old=await hold();assert.equal(old.scenario,'identity-order');assert.equal(old.pose,'262');
  for(const next of ['ru','zh','en']){
   await p.locator('#flag').click();
   assert.equal(new URL(p.url()).searchParams.get('lang'),next);
   assert.equal(await p.locator('html').getAttribute('lang'),next==='zh'?'zh-CN':next);
   assert((await p.locator('#pdf').getAttribute('href')).endsWith('Object-Tracking-'+next.toUpperCase()+'.pdf'));
   assert((await p.locator('#main').getAttribute('href')).endsWith('?lang='+next+'#visits'));
   assert.deepEqual(await hold(),old);
  }
 }
 assert.deepEqual(errors,[]);
 if(!target.startsWith('http'))assert.deepEqual(req,[]);
 await p.close();console.log(lang,width,night?'dark':'light',all?'14 trials':'visits and swap','download, status and calibration verified')
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-background-networking','--disable-dev-shm-usage']});
 try{
 for(const lang of ['en','ru','zh'])for(const width of [1380,390]){
  await test(browser,lang,width,width===390||lang==='ru',lang==='en'&&width===1380)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
