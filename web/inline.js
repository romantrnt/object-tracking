// The study and the two standalone views use one player. The iframe contains
// only the figure, its controls and the corresponding measurements.
function researchLinks(){
 const code=['en','ru','zh'][lang];
 const base=location.protocol==='file:'?'https://romantrnt.github.io/object-tracking/':'';
 for(const a of all('a[data-research]'))a.href=base+'research/?lang='+code+(a.dataset.research?'#'+a.dataset.research:'');
 for(const block of all('details.runHere'))block.sync?.();
}
function startExperiments(){
 const panes=all('details.runHere'),origin=location.origin,local=location.protocol==='file:';
 const pairs=new Map();
 const send=(pane,action)=>pane.querySelector('iframe')?.contentWindow?.postMessage(
  {ot:'study',action,lang,night,params:pane.dataset.params},local?'*':origin);
 window.addEventListener('message',e=>{
  if(e.origin!==(local?'null':origin)||!e.data||e.data.ot!=='experiment')return;
  const pane=pairs.get(e.source);
  if(!pane)return;
  const frame=pane.querySelector('iframe');
  if(e.data.ready){send(pane,'prefs');send(pane,'follow')}
  if(Number.isFinite(e.data.height)&&e.data.height>=80&&e.data.height<=9000){
   frame.style.height=Math.ceil(e.data.height)+'px';
   pane.classList.add('measured');
  }
  if(e.data.query){
   const u=new URL('lab.html',location.href),params=new URLSearchParams(e.data.query);
   for(const k of ['trial','k','truth','plan','points','cone','margin'])
    if(params.has(k))u.searchParams.set(k,params.get(k));
   if(pane.dataset.view==='fixture')u.hash='fixture';
   u.searchParams.set('lang',['en','ru','zh'][lang]);
   pane.querySelector('.larger').href=u.href
  }
 });
 const watch=new IntersectionObserver(entries=>{
  for(const entry of entries){
   const pane=entry.target;
   if(!entry.isIntersecting){send(pane,'pause');continue}
   if(pane.open)pane.start()
  }
 },{rootMargin:'220px'});
 for(const pane of panes){
  const holder=pane.querySelector('.runSlot'),more=pane.querySelector('.larger');
  const chapter=$(pane.dataset.from);
  let frame=null,lastPrefs='',lastValues='';
  pane.sync=()=>{
   const code=['en','ru','zh'][lang],prefs=code+night;
   const params=pane.dataset.params;
   if(!frame||params!==lastValues){
    more.href='lab.html?lang='+code+'&'+params+(pane.dataset.view==='fixture'?'#fixture':'');
    lastValues=params;
    if(frame)send(pane,'follow')
   }
   if(frame&&prefs!==lastPrefs){
    const u=new URL(more.href);u.searchParams.set('lang',code);more.href=u.href;
    frame.title=pane.querySelector('summary').textContent;send(pane,'prefs')
   }
   lastPrefs=prefs
  };
  pane.start=()=>{
   pane.sync();
   if(frame)return;
   frame=document.createElement('iframe');
   frame.title=pane.querySelector('summary').textContent;
   frame.src='lab.html?embed='+pane.dataset.view+'&lang='+['en','ru','zh'][lang]+'&'+pane.dataset.params;
   holder.append(frame);pairs.set(frame.contentWindow,pane);
  };
  pane.sync();
  watch.observe(pane);
  pane.ontoggle=()=>{
   if(!pane.open)send(pane,'pause');
   else if(pane.getBoundingClientRect().top<innerHeight+230&&pane.getBoundingClientRect().bottom>=-230)pane.start()
  };
  chapter.addEventListener('input',pane.sync);
  chapter.addEventListener('change',pane.sync);
  chapter.addEventListener('click',pane.sync);
 }
 function openSection(){
  const pane=panes.find(p=>'#'+p.id===location.hash);
  if(pane){pane.open=true;pane.start();pane.scrollIntoView({behavior:'instant',block:'start'})}
 }
 window.addEventListener('hashchange',openSection);
 for(const a of all('a[href^="#"]'))if(panes.some(p=>'#'+p.id===a.hash))
  a.addEventListener('click',()=>{if(location.hash===a.hash)openSection()});
 openSection()
}
