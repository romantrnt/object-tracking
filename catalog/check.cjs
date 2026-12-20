// Test through the served reader. Set CHROMIUM or use /usr/bin/chromium.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {readFileSync}=require('node:fs'),path=require('node:path');
const pin=readFileSync(path.join(__dirname,'research.rev'),'utf8').trim();
const site=process.argv[2]||'http://127.0.0.1:8080/research/';
const opts=new Set(process.argv.slice(3));
const cases=[['ru',1440,true],['en',320,false],['zh',390,true],['ru',390,false],['en',1280,true],['zh',1280,false]];
const url=(lang,route)=>new URL('?lang='+lang+'#'+route,site).href;
const routeKey=s=>s.split('/')[0];
const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,timeout=25000){
 const start=Date.now();
 while(Date.now()-start<timeout){if(await fn())return;await delay(65)}
 throw Error('Timed out: '+fn.toString())
}
async function test(browser,lang,width,night){
 const context=await browser.newContext({viewport:{width,height:928},hasTouch:width<800,reducedMotion:'reduce'});
 await context.addInitScript(t=>localStorage.setItem('objectTheme',t?'dark':'light'),night);
 const p=await context.newPage(),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,200))});
 p.setDefaultTimeout(30000);
 const L=s=>p.locator(s),click=s=>L(s).first().click();
 const ready=async(route)=>{
  await p.waitForFunction(r=>document.getElementById('work').dataset.route===r,routeKey(route));
  assert(!await p.title().then(s=>s.startsWith('404')),p.url())
 };
 const visit=async(route,direct=false)=>{
  if(direct)await p.goto(url(lang,route),{waitUntil:'load',timeout:120000});
  else await p.evaluate(r=>location.hash=r,route);
  await ready(route)
 };
 const fit=async()=>{
  await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
  const over=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
  assert.equal(over,0,p.url()+' overflows at '+width+' by '+over);
  assert.deepEqual(errors,[],p.url()+' '+errors.join(' | '))
 };
 try{
 await visit('home',true);await p.evaluate(()=>document.fonts.ready);
 const stats=await p.evaluate(()=>{
  const d=researchVault;
  return [d.rev,Object.keys(d.notes).length,Object.keys(d.files).length,d.books.length,d.edges,
    Object.keys(d.notes).filter(k=>d.notes[k].point).length,d.study.length,Object.keys(d.trials).length]
 });
 assert.equal(stats[0],pin);assert.deepEqual(stats.slice(1),[260,4161,38,992,193,65,14]);
 assert.equal(await L('#network .node').count(),stats[5]);
 assert.equal(await L('#flag svg').count(),1);assert.equal(await L('#pdf').getAttribute('href'),'../Object-Tracking-'+lang.toUpperCase()+'.pdf');
 await fit();
 const pathBefore=await L('#network .net').getAttribute('d');
 await click('.lens button');assert.notEqual(await L('#network .net').getAttribute('d'),pathBefore);
 await click('.lens button:last-child');
 assert.equal(await L('#network .net').getAttribute('d'),pathBefore);
 assert.equal(await L('#neighbours a').count(),11);
 await click('[data-refs="1"]');assert.equal(await L('#neighbours a').count(),22);
 const inRef=await L('#neighbours a').first().getAttribute('href');
 await click('#neighbours a');await ready('note');
 assert.equal(new URL(p.url()).hash,inRef);
 assert(await L('.manuscript a[href="#note/Device%20identity"]').count()>0);
 await click('.manuscript a[href="#note/Device%20identity"]');await L('.docBar [href="#map/Device%20identity/1"]').waitFor();
 await click('.docBar a[href^="#map/"]');await ready('map');
 await p.waitForFunction(()=>document.querySelectorAll('#network .node').length===27);
 const dot=L('#network .node[data-node="Trials/Identity loss.md"] .dot');
 const tap=async(n)=>{if(width<800)await n.tap();else await n.click()};
 await tap(dot);await p.waitForFunction(()=>location.hash.includes('Identity%20loss/1')&&document.querySelector('#target').value==='Trials/Identity loss.md');
 await tap(dot);await ready('note');assert(new URL(p.url()).hash.startsWith('#note/Identity%20loss'));
 await visit('map/IMU/1',true);
 await click('[data-depth="2"]');await p.waitForFunction(()=>document.querySelector('[data-depth="2"]').getAttribute('aria-pressed')==='true');
 assert(await L('#network .node').count()>18);
 await L('#target').selectOption('Methods/Device identity.md');
 await p.waitForFunction(()=>location.hash.includes('Device%20identity/2'));
 await fit();
 if(width<800){
  await click('#drawer');assert(await L('#rail').isVisible());
  await click('#fileTab');assert(await L('#tree summary').count()>4);
  await click('.pin a[href="#runs"]');await ready('runs');assert(!await L('#rail').isVisible());
  await click('#toc');await click('#chapters a[href="#journal"]')
 }else await click('#chapters a[href="#journal"]');
 await ready('journal');assert.equal(await L('#sequence a').count(),103);
 assert.equal(await L('#sequence a:first-child span').first().innerText(),'00');
 await click('#reverse');assert.equal(await L('#sequence a:first-child span').first().innerText(),'102');
 await click('#sequence a[href="#note/86%20Read%20the%20wire"]');await ready('note');
 await click('.docBar [href^="#note/87"]');await p.waitForFunction(()=>location.hash.startsWith('#note/87'));
 await visit('note/Device%20identity',true);
 await click('#headLinks a');await p.waitForFunction(()=>location.hash.includes('@'));
 await p.reload();await p.waitForFunction(()=>!!document.getElementById('section-'+decodeURIComponent(location.hash.split('@')[1])));
 await visit('note/WASM%20bench');
 await click('.manuscript a[href="#file/lab/reference/simulator.html@fusion"]');
 await ready('file');
 assert.equal(await L('#work a[href*="moment=radio"]').getAttribute('href'),'../?lang='+lang+'&moment=radio#fusion');
 await visit('note/Sources');await L('.manuscript a[href^="http"]').first().waitFor();await fit();
 await p.keyboard.press('/');assert(await L('#search').evaluate(n=>document.activeElement===n));
 await L('#search').fill('wire.py');await click('#matches a[href="#file/lab/experiments/paired/wire.py"]');
 await L('#preview .rawText').waitFor();
 assert((await L('#preview pre').textContent()).includes('device_id'));
 await click('#preview .sorter button');assert(await L('#preview pre.wrapped').isVisible());
 await fit();
 await visit('search/OT-42',true);assert(await L('#matches mark').count()>0);
 await visit('files');await click('.files a[href="#files/lab"]');
 await click('.files a[href="#files/lab/results"]');await click('.files a[href="#files/lab/results/chain"]');
 await click('.files a[href="#file/lab/results/chain/draws.csv"]');
 await L('#preview table').waitFor();assert(await L('#preview tbody tr').count()>0);
 await click('#preview .sorter button');assert(await L('#preview pre').isVisible());
 await visit('runs');assert(await L('.runRow').count()>20);await fit();
 await visit('instruments');assert.equal(await L('.files .leaf').count(),20);
 await click('.files a[href$="/pivot.xml"]');await L('#preview pre').waitFor();
 assert((await L('#preview pre').textContent()).includes('<mujoco'));
 await L('.photo img').evaluate(n=>n.decode());await fit();
 await visit('file/lab/results/PL-002/rerun/pair.rrd');await L('.photo img[src="Figures/rerun-pair.png"]').evaluate(n=>n.decode());
 await visit('file/lab/history/runs/dev/rerun/pivot.rrd');await L('.save[data-download^="lab/history"]').waitFor();
 assert.equal(await L('.photo img').count(),0);
 await visit('gallery');assert.equal(await L('.proofs img').count(),31);
 await click('.proofs a[href="#file/Figures/studio-pivot.png"]');await L('.photo img').evaluate(n=>n.decode());
 await visit('gallery/plots');await L('.proofs img[src$=".svg"]').first().evaluate(n=>n.decode());
 await visit('books');assert.equal(await L('.chapters a').count(),38);
 await click('.chapters a[href="#book/01-Blackout"]');
 await L('#nb .result img').first().evaluate(n=>n.decode());
 assert.equal(await L('#nb .result').count(),4);assert(await L('#nb table').count()>0);await fit();
 await click('#nb #section-cell-2 .exec a');
 await L('#section-cell-2[aria-current]').waitFor();
 assert(new URL(p.url()).hash.endsWith('@cell-2'));
 await visit('experiments');assert.equal(await L('.studyRows>div').count(),65);
 await click('.launch a[href^="#play/"]');await ready('play');
 const frame=p.frameLocator('#work iframe'),q=s=>frame.locator(s);
 await q('#status .device').first().waitFor();
 assert.equal(await q('#cursor').inputValue(),'399');assert.equal(await q('#scenario option').count(),14);
 await q('#packets summary').click();
 const packet=async id=>{await until(async()=> (await q('#'+id).innerText()).startsWith('{'));return JSON.parse(await q('#'+id).innerText())};
 assert.equal((await packet('one')).device_id,'OT-17');assert.equal((await packet('two')).device_id,'OT-42');
 assert.equal((await packet('two')).status,'unavailable');
 await q('#ahead').click();await p.waitForFunction(()=>location.hash.endsWith('/400'));
 assert.equal((await packet('two')).status,'current');
 await q('#scenario').selectOption('identity-swap');await p.waitForFunction(()=>location.hash.includes('identity-swap'));
 assert((await L('#activeMode a').first().getAttribute('href')).endsWith('identity-swap'));
 await visit('play/visits-first/399',true);
 await q('#status .device').first().waitFor();
 await q('#ahead').click();await p.waitForFunction(()=>location.hash.endsWith('/400'));
 await click('#theme');await until(async()=>await q('html').evaluate(h=>h.classList.contains('night'))!==night);
 for(let i=0;i<3;i++){
  const next=await L('#flag').getAttribute('title');
  await click('#flag');
  assert.notEqual(await L('#flag').getAttribute('title'),next);
  await until(async()=>await q('#cursor').inputValue()==='400'&&(await q('html').getAttribute('lang')).slice(0,2)===(await L('html').getAttribute('lang')).slice(0,2));
 }
 await fit();
 await visit('fixture',true);await q('#benchstats td[data-value]').first().waitFor();
 const value=async()=>Number(await q('#benchstats td[data-value]').nth(1).getAttribute('data-value'));
 assert(Math.abs(await value()-2.659917083)<1e-6);
 await q('#localfit').click();await until(async()=>Math.abs((await value())-14.24379908)<1e-6);
 await p.waitForFunction(()=>location.hash.includes('#fixture/'));
 await p.reload();await q('#benchstats td[data-value]').first().waitFor();
 assert(Math.abs(await value()-14.24379908)<1e-6);
 await click('#activeMode a[href^="#fixture/"]');
 await L('#work iframe[src*="points=9-21-28-32"]').waitFor();
 await q('#seatbox strong').first().waitFor();
 assert.equal((await q('#seatbox strong').allTextContents()).join('-'),'9-21-28-32');
 assert.equal(await q('#allowance').inputValue(),'0.25');
 await q('#geobest').click();assert.deepEqual(await q('#seatbox strong').allTextContents(),['9','10','27','32']);
 await until(async()=>(await L('.soloView').getAttribute('href')).includes('9-10-27-32'));
 await fit();
 if(opts.has('--download')&&lang==='ru'&&width===1440){
  for(const key of ['lab/experiments/paired/wire.py','lab/results/mujoco/pivot.xml','lab/notebooks/01-Blackout.ipynb']){
   await visit(key.endsWith('ipynb')?'book/01-Blackout':'file/'+key);
   const done=p.waitForEvent('download',{timeout:65000});
   await click('#work a[data-download="'+key+'"]');
   const d=await done;assert.equal(d.suggestedFilename(),path.basename(key));
   assert.equal(readFileSync(await d.path()).length,await p.evaluate(k=>researchVault.files[k][0],key))
  }
  await fit()
 }
 console.log(lang,width,night?'night':'day',pin.slice(0,8),'graph, links, journal, search, files, saved outputs, devices, registration OK')
 }catch(err){console.error(lang,width,p.url(),errors);throw err}finally{await context.close()}
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
 try{for(const config of cases.slice(0,opts.has('--smoke')?1:cases.length))await test(browser,...config)}finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
