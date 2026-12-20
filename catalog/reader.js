'use strict';
(async()=>{
const $=id=>document.getElementById(id),work=$('work'),search=$('search'),rail=$('rail');
const locales=['en','ru','zh'],locale=()=>locales[language],query=new URL(location.href).searchParams;
let language=locales.indexOf(query.get('lang')),night=document.documentElement.classList.contains('night');
if(language<0){try{language=Number(localStorage.getItem('otLanguage'))}catch{}}
if(![0,1,2].includes(language))language=0;
const tr=t=>t.split('|')[language]??t.split('|')[0];
const study=(key='',params='')=>'../?lang='+locale()+params+(key?'#'+key:'');
let ready=false;
const localUI=[];
const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
while(walk.nextNode()){
 const n=walk.currentNode;if(n.parentElement?.tagName!=='SCRIPT'&&n.data.includes('|'))localUI.push([n,n.data])
}
let treeMode='notes',treeTarget='',onDispose=()=>{},epoch=0,graphViewState={scale:1,x:0,y:0},mapDepth=0;
const small=matchMedia('(max-width:840px)');
let drawerOpen=!small.matches,backrefs=false;
function drawer(show){
 drawerOpen=show;$('drawer').setAttribute('aria-expanded',String(show));$('layout').classList.toggle('shut',!show);
 if(small.matches){document.body.classList.toggle('readerOpen',show)}
 else document.body.classList.remove('readerOpen')
}
$('drawer').onclick=()=>drawer(!drawerOpen);
document.addEventListener('click',ev=>{
 if(small.matches&&drawerOpen&&!ev.target.closest('#rail,#drawer'))drawer(false)
});
small.addEventListener('change',()=>drawer(!small.matches));
drawer(drawerOpen);
const drawHeader=readerControls($,()=>{
 language=(language+1)%3;
 const u=new URL(location.href);u.searchParams.set('lang',locale());history.replaceState(history.state,'',u);
 localize();if(ready)render({preserve:true})
});
function localize(){
 document.documentElement.lang=language===2?'zh-CN':locale();
 for(const [n,s] of localUI)n.data=tr(s);
 drawHeader(language,night,'../');
 $('paper').href=$('article').href=study();
 $('version').textContent='GitHub · '+$('vaultBundle').dataset.rev.slice(0,7);
 search.placeholder=tr('Find notes, code or files|Искать заметки, код или файлы|搜索笔记、代码和文件');search.setAttribute('aria-label',search.placeholder);
 const field=$('find').querySelector('kbd');field.title=tr('Press / to search|Для поиска нажмите /|按 / 搜索');
 $('tree').replaceChildren();
}
$('theme').onclick=()=>{
 night=!night;document.documentElement.classList.toggle('night',night);
 try{localStorage.setItem('objectTheme',night?'dark':'light')}catch{}
 drawHeader(language,night,'../');if(ready)syncPlayer()
};
const starting=$('starting');
starting.hidden=false;
function lockIndex(value){
 for(const key of ['search','fileTab','noteTab'])$(key).disabled=value
}
lockIndex(true);localize();
// Paint the paper header and direct links while the public index loads.
await new Promise(ok=>document.addEventListener('DOMContentLoaded',ok,{once:true}));
if(typeof researchVault==='undefined'||researchVault.rev!==$('vaultBundle').dataset.rev){
 const tell=()=>{$('loadingNotes').textContent=tr('The note index could not be loaded. Open the archive on GitHub or reload this page.|Не удалось загрузить указатель заметок. Откройте архив на GitHub или обновите страницу.|笔记索引未能加载。请在 GitHub 打开档案或刷新页面。')};
 tell();$('flag').addEventListener('click',tell);
 return
}
lockIndex(false);
const D=researchVault,N=D.notes,F=D.files,B=D.books;
const repo='https://github.com/romantrnt/object-tracking/',dir=repo+'tree/'+D.rev+'/vault/';
const gh=repo+'blob/'+D.rev+'/vault/',raw='https://raw.githubusercontent.com/romantrnt/object-tracking/'+D.rev+'/vault/';
const enc=x=>encodeURIComponent(x),path=x=>x.split('/').map(enc).join('/');
const decode=s=>{try{return decodeURIComponent(s)}catch{return ''}};
const own=(obj,k)=>Object.prototype.hasOwnProperty.call(obj,k);
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const txt=t=>esc(tr(t)),last=s=>s.split('/').pop(),stem=s=>last(s).replace(/\.[^.]+$/,'');
const parentOf=s=>s.split('/').slice(0,-1).join('/');
const el=(tag,attrs={},body='')=>{const n=document.createElement(tag);for(const [k,v]of Object.entries(attrs))n.setAttribute(k,v);n.textContent=body;return n};
const link=(href,text,cls='')=>'<a href="'+esc(href)+'"'+(cls?' class="'+cls+'"':'')+'>'+esc(text)+'</a>';
const size=n=>n<1024?n+' B':n<1048576?(n/1024).toFixed(1)+' KiB':(n/1048576).toFixed(1)+' MiB';
const player=p=>'../lab.html?lang='+locale()+p;
const pdf=page=>'../Object-Tracking-'+locale().toUpperCase()+'.pdf#page='+page;
const groups={overview:'Study design|Постановка задачи|研究设计',sensors:'Sensors|Датчики|传感器',methods:'Methods|Методы|方法',trials:'Trials|Опыты|试验',instruments:'Instruments|Инструменты|工具',evidence:'Evidence|Данные и источники|实证资料',journal:'Lab notebook|Ход работы|实验日志',reading:'Reading notes|Разборы работ|阅读笔记',documents:'Technical notes|Документация|技术文档'};
const core=Object.keys(N).filter(k=>N[k].point);
const byName=new Map(core.map(k=>[N[k].name,k]));
const note=k=>'#note/'+enc(N[k].name);
const locate=name=>note(byName.get(name));
const page=k=>N[k]?.point?note(k):k.endsWith('.ipynb')?'#book/'+enc(stem(k)):'#file/'+path(k);
const folder=k=>k?'#files/'+path(k):'#files';
const goNote=(key,caption)=>link(page(key),caption||N[key].name);
const begin='Methods/Device identity.md';
const centre=k=>D.study.filter(x=>x[2]===k);
const incoming={},near={},edges=[];
for(const key of core){incoming[key]=[];near[key]=new Set()}
for(const from of core)for(const to of N[from].refs){
 if(!near[from].has(to))edges.push([from,to]);
 incoming[to].push(from);near[from].add(to);near[to].add(from)
}
const colour=k=>N[k].group;
const list=(values,render,cls='')=>'<ul class="'+cls+'">'+values.map(x=>'<li>'+render(x)+'</li>').join('')+'</ul>';
const nav=links=>'<div class="actionLinks">'+links.filter(Boolean).join(' ')+'</div>';
const notesIn=group=>Object.keys(N).filter(k=>N[k].group===group);
const numbered=notesIn('journal').sort((a,b)=>parseInt(N[a].name)-parseInt(N[b].name));
const journal=['Source record.md',...numbered];
const order=new Intl.Collator('en',{numeric:true,sensitivity:'base'}).compare;
const sections=Object.keys(groups),preview=new Set(D.preview),dirs=new Map([['',[]]]),index=new Map();
for(const file of Object.keys(F)){
 const bits=file.split('/');let d='';
 for(let i=0;i<bits.length;i++){
  const k=d?d+'/'+bits[i]:bits[i];
  if(i===bits.length-1){dirs.get(d).push(k);break}
  if(!dirs.has(k)){dirs.get(d).push(k);dirs.set(k,[])}
  d=k
 }
}
for(const rows of dirs.values())rows.sort((a,b)=>Number(dirs.has(b))-Number(dirs.has(a))||order(a,b));
const textOnly=source=>{const node=document.createElement('template');node.innerHTML=source;return node.content.textContent.replace(/\s+/g,' ').trim()};
const norm=s=>s.toLowerCase().replace(/[‑‐–—]/g,'-').replace(/\s+/g,' ').trim();
for(const [k,v]of Object.entries(N)){
 v.excerpt=textOnly(v.html).slice(v.title.length).trim();
 index.set(k,{title:v.title,body:v.excerpt,summary:[v.name,tr(groups[v.group]),k].join(' ')})
}
for(const b of B)index.set(b.file,{title:b.title,body:b.text,summary:b.file+' JupyterLab'});
function pointTo(where){
 if(location.hash===where)render();else location.hash=where
}
function crumbs(links){
 $('location').innerHTML=links.map(([ref,label])=>ref?link(ref,label):'<span>'+esc(label)+'</span>').join('<span class="sep">/</span>')
}
function trail(p,isDir=false){
 const n=p.split('/'),links=[['#files','vault']];
 let sofar='';
 if(p)for(const part of n){
  sofar+=sofar?'/'+part:part;
  links.push([sofar===p&&!isDir?'':folder(sofar),part])
 }
 crumbs(links)
}
const foldState=new Map();
function fold(parent,key,label,unfold,render){
 const d=el('details',{'data-fold':key}),s=el('summary',{},label),branch=el('div');d.append(s,branch);
 let done=false;
 function reveal(){if(d.open&&!done){done=true;render(branch)}}
 d.open=unfold||(foldState.get(key)??false);
 d.ontoggle=()=>{foldState.set(key,d.open);reveal()};
 reveal();parent.append(d)
}
function entry(parent,key,title){
 const a=el('a',{href:page(key),title},title);
 if(treeTarget===key)a.setAttribute('aria-current','page');
 parent.append(a)
}
function filesAt(parent,folderName){
 for(const k of dirs.get(folderName)){
  if(dirs.has(k))fold(parent,k,last(k),treeTarget===k||treeTarget.startsWith(k+'/'),box=>{
   box.append(el('a',{href:folder(k),class:'browseDir'},tr('View folder|Открыть каталог|查看目录')));
   filesAt(box,k)
  });
  else entry(parent,k,last(k))
 }
}
function tree(mode,target='',force=false){
 const root=$('tree');
 if(!force&&treeMode===mode&&treeTarget===target&&root.childElementCount)return;
 treeMode=mode;treeTarget=target;
 $('noteTab').setAttribute('aria-pressed',String(mode==='notes'));$('fileTab').setAttribute('aria-pressed',String(mode==='files'));
 const before=rail.scrollTop;
 root.replaceChildren();
 if(mode==='files')filesAt(root,'');
 else for(const group of sections){
  const docs=group==='journal'?numbered:notesIn(group);
  fold(root,'topic-'+group,tr(groups[group])+' · '+docs.length,docs.includes(target)||(!target&&group==='sensors'&&!foldState.has('topic-'+group)),b=>{
   for(const key of docs)entry(b,key,N[key].point?N[key].name:group==='reading'?N[key].name:N[key].title)
  })
 }
 rail.scrollTop=before;
 const active=root.querySelector('[aria-current]');
 if(!target||!active)rail.scrollTop=0;
 if(active&&(active.getBoundingClientRect().bottom>rail.getBoundingClientRect().bottom||
    active.getBoundingClientRect().top<rail.getBoundingClientRect().top))
  rail.scrollTop+=active.getBoundingClientRect().top-rail.getBoundingClientRect().top-100
}
$('noteTab').onclick=()=>tree('notes',treeTarget);
$('fileTab').onclick=()=>tree('files',treeTarget);
rail.addEventListener('click',e=>{if(e.target.closest('a')&&small.matches)drawer(false)});
function title(text){document.title=text+' · Object Tracking'}
function outer(label,lead='',actions=''){
 return '<div class="heading"><h1>'+esc(label)+'</h1>'+actions+'</div>'+(lead?'<p class="lead">'+esc(lead)+'</p>':'')
}
function missing(p){
 title('404');work.innerHTML=outer(tr('No such document|Материал не найден|未找到文档'))+'<p>'+esc(p)+'</p>'+nav([link('#home',tr('Research map|Карта исследования|研究地图')),link('#files',tr('Files|Файлы|文件'))]);
}

function sectionLinks(k){
 const a=centre(k).map(([id,t])=>link(study(id),tr(t)+' ↗'));
 if(k===begin||k==='Trials/Two independent outputs.md'||k==='Journal/86 Read the wire.md')
  a.unshift(link('#play/visits-first/399',tr('Replay at 3.99 s|Запись с отметки 3,99 с|回放 3.99 秒')));
 if(k==='Methods/Three touches.md'||k==='Trials/Shaft clearance.md')
  a.unshift(link('#fixture',tr('Fit four points|Привязка по четырём точкам|四点配准')));
 return a
}
function map(where){
 const name=where.split('/')[0]||N[begin].name;
 const k=byName.get(name);
 if(!k){missing(name);return}
 const requested=Number(where.split('/')[1])||0;
 mapDepth=[0,1,2].includes(requested)?requested:0;
 const heading=tr('Research map|Карта исследования|研究地图');
 title(heading);
 crumbs([['#home',heading],['',name]]);
 tree('notes','');
 const names=core.slice().sort((a,b)=>order(N[a].name,N[b].name));
 const prominent=sectionLinks(k);
 const options=names.map(p=>'<option value="'+esc(p)+'"'+(k===p?' selected':'')+'>'+esc(N[p].name)+'</option>').join('');
 const legend=['sensors','methods','trials','journal','evidence','instruments','overview'];
 const hasTopic=k===begin;
 const intro=hasTopic?tr('At 3.99 s only OT-17 can draw. Why does a new stroke for OT-42 begin 10 ms later?|На отметке 3,99 с рисует только OT-17. Почему через 10 мс OT-42 начинает новый штрих?|3.99 秒时只有 OT-17 可以绘制。为什么 OT-42 在 10 毫秒后才开始新笔画？'):N[k].excerpt.replace(/^.*?December 2026 [· ]*/,'').slice(0,185).trim().replace(/\s+\S+$/,'')+'…';
 const refs=[N[k].refs,incoming[k]];
 const modes=['Outgoing|Из заметки|出链','Backlinks|Обратные|反向链接'];
 function refsTab(i){
  return '<button data-refs="'+i+'" aria-controls="neighbours">'+txt(modes[i])+' <small>'+refs[i].length+'</small></button>'
 }
 function showRefs(i){
  backrefs=!!i;
  for(const b of work.querySelectorAll('[data-refs]'))b.setAttribute('aria-pressed',String(+b.dataset.refs===i));
  $('neighbours').innerHTML=list(refs[i],p=>goNote(p),'compact');
  $('neighbours').scrollTop=0
 }
 const headline=hasTopic?tr('Two devices, one room|Два прибора в одной комнате|两台设备，同一房间'):N[k].title;
 work.innerHTML=outer(heading,'',nav([link('#note/Research%20map',tr('Reading paths|Маршруты по заметкам|阅读路线'))]))+
 '<div class="atlas"><div class="drawing"><div class="mapTools"><select id="target" aria-label="'+txt('Centre on note|Выбрать заметку|选取笔记')+'">'+options+'</select><div class="range">'+
 ['All|Все|全部','One step|1 шаг|一跳','Two steps|2 шага|两跳'].map((t,i)=>'<button data-depth="'+i+'" aria-pressed="'+(i===mapDepth)+'">'+txt(t)+'</button>').join('')+
 '</div></div><div id="network"></div><div class="key">'+legend.map(g=>'<span><i style="--tone:var(--'+g+')"></i>'+esc(tr(groups[g]))+'</span>').join('')+'</div>'+
 '<p class="hint">'+txt('Select a point to follow its links. Select it again to read the note.|Выберите узел, чтобы увидеть его связи. Повторное нажатие откроет заметку.|选取节点查看关联，再次选取即可阅读。')+'</p></div>'+
 '<div class="context"><h2>'+link(note(k),headline)+'</h2><p>'+esc(intro)+'</p>'+
 nav([link(note(k),tr('Read note|Открыть заметку|阅读笔记')),...prominent])+
 '<div class="range directions">'+refsTab(0)+refsTab(1)+'</div><div class="connections" id="neighbours"></div></div></div>'+
 '<div class="routeList">'+[
 ['#play/visits-first/399','Two pose streams|Два потока поз|双路位姿消息','Replay 14 simulations|14 записей моделирования|回放 14 次仿真'],
 ['#fixture','Four control points|Четыре опоры|四个控制点','Recompute 120 fits|Пересчёт по 120 измерениям|重新计算 120 组配准'],
 ['#books','JupyterLab','Read saved calculations|Сохранённые расчёты|阅读已保存的计算结果']
 ].map(([href,a,b])=>'<a href="'+href+'"><strong>'+txt(a)+'</strong><span>'+txt(b)+'</span></a>').join('')+'</div>';
 const switchTo=(key,depth=mapDepth,reset=false)=>{
  if(reset||mapDepth!==depth)graphViewState={scale:1,x:0,y:0};
  pointTo('#map/'+enc(N[key].name)+(depth?'/'+depth:''))
 };
 for(const b of work.querySelectorAll('[data-refs]'))b.onclick=()=>showRefs(+b.dataset.refs);
 showRefs(refs[+backrefs].length?+backrefs:+!backrefs);
 $('target').onchange=()=>switchTo($('target').value,mapDepth,true);
 for(const item of work.querySelectorAll('[data-depth]'))item.onclick=()=>switchTo(k,+item.dataset.depth,true);
 onDispose=graphView($('network'),{notes:N,edges,neighbours:near,colour},k,mapDepth,p=>p===k?pointTo(note(p)):switchTo(p),tr,graphViewState)
}
function resources(k,section=''){
 const refs=D.usedBy[k]||[];
 const items=[...new Set([...(incoming[k]||[]),...refs])].filter(p=>p!==k);
 const labels=section||tr('Backlinks|Обратные ссылки|反向链接');
 return items.length?'<h3>'+esc(labels)+' <small>'+items.length+'</small></h3>'+list(items,p=>link(page(p),N[p]?.name||stem(p)),'compact'):''
}
function download(k){
 return '<a class="save" data-download="'+esc(k)+'" href="'+raw+path(k)+'" download="'+esc(last(k))+'">'+txt('Download|Скачать|下载')+' ↓</a>'
}
function linkBar(k){
 return nav([download(k),link(gh+path(k),'GitHub ↗'),link(folder(parentOf(k)),tr('Folder|В папке|所在目录')), '<span class="bytes">'+size(F[k][0])+'</span>'])
}
function prepareArticle(article,section=''){
 for(const a of article.querySelectorAll('a[href]')){
  const h=a.getAttribute('href');
  if(h.startsWith('https://romantrnt.github.io/object-tracking/')){
   const u=new URL(h);
   if(!u.pathname.endsWith('.pdf')){
    u.searchParams.set('lang',locale());a.href='../'+u.pathname.slice('/object-tracking/'.length)+u.search+u.hash
   }
  }
 }
 for(const img of article.querySelectorAll('img')){
  const p=img.closest('p');
  if(p&&p.nextElementSibling?.firstElementChild?.tagName==='EM')p.nextElementSibling.classList.add('captionText')
 }
 for(const pre of article.querySelectorAll('pre'))pre.setAttribute('tabindex','0');
 if(section){
  const mark=$('section-'+section);
  if(mark)requestAnimationFrame(()=>mark.scrollIntoView({behavior:'instant',block:'start'}))
 }
}
function noteView(k,section=''){
 if(!own(N,k)){missing(k);return}
 const info=N[k],record=journal.indexOf(k),from=record>=0?journal[record-1]:null,to=record>=0?journal[record+1]:null;
 title(info.title);trail(k);tree(info.point?'notes':'files',k);
 const num=p=>p==='Source record.md'?'00':N[p].name.split(' ')[0];
 const dated=record>=0?nav([from?goNote(from,'← '+num(from)):'',link('#journal',tr('Journal|Журнал|日志')+' · '+num(k)),to?goNote(to,num(to)+' →'):'']):'';
 const walk=info.point?link('#map/'+enc(info.name)+'/1',tr('Show on graph|Связи на графе|在图中查看')):'';
 const related=sectionLinks(k);
 const links=[walk,link(gh+path(k),'GitHub ↗'),download(k)];
 work.innerHTML='<div class="docBar">'+dated+nav(links)+'</div>'+
 '<div class="paperView"><article class="manuscript" lang="en">'+info.html+'</article><div class="margins">'+
 (language?'<p class="hint">'+txt('Original notes in English|Оригинал заметок на английском|英文原始笔记')+'</p>':'')+
 (related.length?'<h3>'+txt('Experiments|Опыты|实验')+'</h3>'+nav(related):'')+
 '<div id="headLinks"></div>'+resources(k)+
 (info.refs.length?'<h3>'+txt('Outgoing links|Ссылки из заметки|出链')+' <small>'+info.refs.length+'</small></h3>'+list(info.refs,p=>goNote(p),'compact'):'')+
 '</div></div>'+dated;
 const article=work.querySelector('.manuscript');
 if(k==='Lab Notebook.md')article.classList.add('entries');
 const heads=[...article.querySelectorAll('h2[id]')];
 if(heads.length>1)$('headLinks').innerHTML='<h3>'+txt('In this note|В заметке|本页目录')+'</h3>'+list(heads,h=>link(page(k)+'@'+enc(h.id.slice(8)),h.textContent),'compact');
 prepareArticle(article,section)
}
function journalView(){
 const label=tr('Lab notebook|Журнал исследования|实验日志');
 title(label);tree('notes','Lab Notebook.md');crumbs([['#journal',label]]);
 const rows=el('template');rows.innerHTML=N['Lab Notebook.md'].html;
 const source=rows.content.querySelector('table'),date=rows.content.querySelector('h2').textContent;
 const lines=Array.from(source.tBodies[0].rows);
 const refs=journal.map(k=>N[k].name);
 const data=lines.map(row=>[row.cells[0].textContent,row.cells[1].textContent,row.cells[2].textContent]);
 work.innerHTML=outer(label,'',nav([goNote('Journal/Upstream chronology.md',tr('Repository history|История репозитория|版本历史')),goNote('Lab Notebook.md',tr('Original log|Оригинал|原始记录'))]))+
 '<div class="sorter"><span>'+esc(date)+'</span><button id="reverse"></button></div><div id="sequence"></div>';
 let reversed=false;
 function paint(){
  $('reverse').textContent=reversed?tr('Oldest first ↑|Сначала ранние ↑|最早在前 ↑'):tr('Most recent first ↓|Сначала последние ↓|最新在前 ↓');
  const next=data.map(([n,t,ob])=>{
   const k=journal[Number(n)];
   return '<a href="'+note(k)+'"><span>'+esc(n)+'</span><strong>'+esc(t===refs[Number(n)]?N[k].title:t)+'</strong><span>'+esc(ob)+'</span></a>'
  });
  $('sequence').innerHTML=(reversed?next.reverse():next).join('')
 }
 $('reverse').onclick=()=>{reversed=!reversed;paint()};paint()
}

function branch(k){
 const label=last(k)||'vault';
 if(!dirs.has(k)){missing(k);return}
 title(label);tree('files',k);trail(k,true);
 const rows=dirs.get(k);
 work.innerHTML=outer(label,'',nav([k?link(folder(parentOf(k)),'↑ '+(last(parentOf(k))||'vault')):'',link(dir+path(k),'GitHub ↗'),link($('zip').href,tr('Entire archive ↓|Архив целиком ↓|完整压缩包 ↓'))]))+
 '<div class="files">'+rows.map(key=>{
  const isDir=dirs.has(key);
  const sizeText=isDir?String(dirs.get(key).length):size(F[key][0]);
  return '<div class="'+(isDir?'folder':'leaf')+'">'+link(isDir?folder(key):page(key),last(key))+'<span>'+sizeText+'</span>'+(isDir?'<span></span>':download(key))+'</div>'
 }).join('')+'</div>'
}
const actionType=k=>k.endsWith('.rrd')?'Rerun':k.endsWith('.mcap')?'MCAP':k.endsWith('.xml')?'MuJoCo Studio':k.endsWith('.ipynb')?'JupyterLab':'';
const remark=k=>{
 const tool=actionType(k);
 if(!tool)return '';
 const m=tool==='MCAP'?tr('Open locally with a compatible MCAP viewer.|Откройте локально в просмотрщике с поддержкой MCAP.|用支持 MCAP 的本地查看器打开。'):
 tr('Open locally in |Открывается локально в |本地打开方式：')+tool+'.';
 return '<p class="hint">'+esc(m)+' '+link('#file/lab/README.md',tr('Commands|Команды запуска|运行命令'))+'</p>'
};
const saved=new Map();
async function json(url){
 const r=await fetch(url+'?v='+D.rev);
 if(!r.ok)throw Error('HTTP '+r.status);
 return r.json()
}
async function fetchBlob(k){
 const r=await fetch(raw+path(k),{credentials:'omit',referrerPolicy:'no-referrer'});
 if(!r.ok)throw Error('HTTP '+r.status);
 const b=await r.arrayBuffer();
 if(b.byteLength!==F[k][0])throw Error('Length');
 if(crypto.subtle){
  const prefix=new TextEncoder().encode('blob '+b.byteLength+'\0'),buf=new Uint8Array(prefix.length+b.byteLength);
  buf.set(prefix,0);buf.set(new Uint8Array(b),prefix.length);
  const digest=await crypto.subtle.digest('SHA-1',buf);
  const oid=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');
  if(oid!==F[k][1])throw Error('Wrong revision')
 }
 return b
}
async function downloadClick(ev,a){
 const k=a.dataset.download;
 if(!own(F,k))return;
 ev.preventDefault();
 if(a.dataset.busy)return;
 const previous=a.textContent;a.dataset.busy='1';a.textContent=tr('Fetching…|Загрузка…|下载中…');
 try{
  const bytes=await fetchBlob(k),blob=URL.createObjectURL(new Blob([bytes],{type:'application/octet-stream'}));
  const down=el('a',{href:blob,download:last(k)});
  document.body.append(down);down.click();down.remove();
  setTimeout(()=>URL.revokeObjectURL(blob),60000);
  a.textContent=previous
 }catch{
  a.textContent=tr('Get on GitHub ↗|Скачать с GitHub ↗|在 GitHub 下载 ↗');a.href=gh+path(k);a.removeAttribute('download');delete a.dataset.download
 }finally{delete a.dataset.busy}
}
document.addEventListener('click',e=>{const a=e.target.closest('a[data-download]');if(a)downloadClick(e,a)});
function parseSheet(text,delim){
 const rows=[];let word='',row=[],q=false;
 for(let i=0;i<text.length;i++){
  const c=text[i];
  if(c==='"'){
   if(q&&text[i+1]==='"'){word+='"';i++}
   else q=!q
  }else if(!q&&c===delim){row.push(word);word=''}
  else if(!q&&(c==='\n'||c==='\r')){
   row.push(word);word='';rows.push(row);row=[];
   if(c==='\r'&&text[i+1]==='\n')i++
  }else word+=c
 }
 if(row.length||word){row.push(word);rows.push(row)}
 return rows
}
function wrapButton(pre){
 const wrap=el('button',{'aria-pressed':'false'},tr('Wrap lines|Перенос строк|自动换行'));
 wrap.onclick=()=>wrap.setAttribute('aria-pressed',String(pre.classList.toggle('wrapped')));
 return wrap
}
function inspect(node,k,text,partial=false){
 const segments=Array.isArray(text)?text:null;
 if(segments)text=segments.map(s=>Array.isArray(s)?s[1]:s).join('');
 let table=null;
 if(/\.(csv|tsv)$/i.test(k))table=parseSheet(text,k.endsWith('.tsv')?'\t':',');
 let asTable=!!table,row=0;
 function draw(){
  const head=el('div',{class:'sorter'});node.replaceChildren(head);
  const caption=partial?tr('Beginning of file|Начало файла|文件开头'):(preview.has(k)?tr('Saved file|Сохранённый файл|已保存文件'):'GitHub');
  head.append(el('span',{},caption+' · '+k.split('.').pop().toUpperCase()));
  if(table){
   const toggle=el('button',{},asTable?tr('Plain text|Исходный текст|纯文本'):tr('Table|Таблица|表格'));
   toggle.onclick=()=>{asTable=!asTable;draw()};head.append(toggle)
  }
  if(asTable&&table.length){
   const box=el('div',{class:'scrollTable ledger',tabindex:'0'});
   const html=el('table'),top=html.createTHead().insertRow(),body=html.createTBody();
   for(const v of table[0])top.append(el('th',{},v));
   const count=Math.max(0,table.length-1),end=Math.min(count,row+120);
   for(const a of table.slice(row+1,end+1)){
    const r=body.insertRow();for(const b of a)r.insertCell().textContent=b
   }
   const prev=el('button',{},'←'),next=el('button',{},'→');
   prev.disabled=row===0;next.disabled=end>=count;
   prev.onclick=()=>{row=Math.max(row-120,0);draw()};next.onclick=()=>{row+=120;draw()};
   head.append(prev,el('span',{},(count?row+1:0)+'–'+end+' / '+count),next);box.append(html);node.append(box)
  }else{
   let source=text;
   if(k.endsWith('.json')&&!partial)try{source=JSON.stringify(JSON.parse(text),null,2)}catch{}
   const pre=el('pre',{class:'rawText',tabindex:'0'},source);
   if(segments)pre.replaceChildren(...segments.map(s=>typeof s==='string'?s:el('span',{class:'syntax-'+s[0]},s[1])));
   head.append(wrapButton(pre));node.append(pre)
  }
 }
 draw()
}
function pending(label){
 return el('p',{class:'pendingData',role:'status'},label)
}
function previewFailure(node,k){
 node.innerHTML='<p>'+txt('This preview did not load. The original is available at|Предпросмотр не загрузился. Исходный файл доступен на|预览未能加载，可从以下位置获取原文件：')+' '+link(gh+path(k),'GitHub ↗')+'</p>'
}
async function renderFile(k,token,section){
 if(!own(F,k)){missing(k);return}
 const label=last(k);
 title(label);trail(k);tree('files',k);
 const names=D.usedBy[k]||[];
 const thumb=k.startsWith('Figures/')?k:k.endsWith('.xml')?'Figures/studio-'+stem(k)+'.png':k.startsWith('lab/results/')&&k.endsWith('.rrd')?'Figures/rerun-'+stem(k)+'.png':'';
 const clickable=k.startsWith('Figures/');
 const picture=own(D.pictures,thumb);
 const native=k.endsWith('.rrd')||k.endsWith('.mcap')||k.endsWith('.xml');
 const isText=/\.(log|py|json|csv|tsv|txt|js|css|sh|patch|m|toml|html|cjs|c|rs|yaml|svg|xml)$/i.test(k);
 const guide=k.endsWith('.mcap')?locate('MCAP files'):locate('Instrument gallery');
 const jump=k==='lab/replay/index.html'?link('#play/visits-first/399',tr('Open recording|Открыть запись|打开回放')):'';
 const bookmark=k==='lab/reference/simulator.html'&&own(D.bookmarks,section);
 const params=new URLSearchParams(bookmark?D.bookmarks[section]:'');
 params.set('lang',locale());
 const alt=k==='lab/reference/simulator.html'?link('../?'+params+'#'+(bookmark?section:'room'),tr('Open in the current simulator ↗|Открыть в текущей модели ↗|在当前模拟器中打开 ↗')):'';
 const address=bookmark?'<p class="hint">'+txt('After downloading, open|Скачав исходный файл, откройте|下载原始文件后打开')+' <code>'+esc(last(k)+'?'+D.bookmarks[section]+'#'+section)+'</code></p>':'';
 const peers=names.filter(p=>p!=='Instrument gallery.md');
 const chapter=stem(k).replace(/^jupyter-/,'');
 const notebook=B.find(b=>stem(b.file)===chapter);
 const related=[jump,alt,notebook?link(page(notebook.file),notebook.title):'',native||clickable&&thumb.endsWith('.png')?link(guide,tr('Application and input|Программа и данные|应用与输入')):''];
 const more=related.filter(Boolean);
 work.innerHTML=outer(label)+linkBar(k)+remark(k)+(more.length?nav(more):'')+address+
 (picture?'<div class="photo"><a href="'+(clickable?path(k):page(thumb))+'"><img src="'+path(thumb)+'" alt="'+esc(last(thumb))+'"></a></div>':'')+
 '<div id="preview"></div><div id="cited">'+resources(k,tr('Referenced in|Где используется|引用此文件的笔记'))+'</div>';
 const dest=$('preview');
 if(picture&&clickable){
  for(const p of [...peers,'Instrument gallery.md']){
   if(!N[p])continue;
   const holder=el('template');holder.innerHTML=N[p].html;
   const figure=holder.content.querySelector('img[src="'+path(k)+'"]');
   const cap=figure?.closest('p')?.nextElementSibling;
   if(cap&&cap.tagName==='P'&&cap.querySelector('em')){
    dest.innerHTML='<div class="captionText">'+cap.innerHTML+'</div>';prepareArticle(dest);break
   }
  }
  return
 }
 if(preview.has(k)){
  dest.append(pending(tr('Loading|Загрузка файла|正在加载')+' '+last(k)+'…'));
  try{
   const oid=F[k][1],prefix=oid.slice(0,2);
   if(!saved.has(prefix))saved.set(prefix,await json('text/'+prefix+'.json'));
   const text=saved.get(prefix)[oid];
   if(!Array.isArray(text)&&typeof text!=='string')throw Error('No matching blob');
   if(token===epoch)inspect(dest,k,text)
  }catch{previewFailure(dest,k)}
 }else if(isText||k.endsWith('.png')){
  const btn=el('button',{},tr('Preview from GitHub|Посмотреть с GitHub|从 GitHub 预览')+' · '+size(F[k][0]));
  dest.append(btn);btn.onclick=async()=>{
   btn.disabled=true;
   try{
    const bytes=await fetchBlob(k);if(token!==epoch)return;
    if(isText){
     const n=Math.min(700000,bytes.byteLength);
     inspect(dest,k,new TextDecoder().decode(bytes.slice(0,n)),n<bytes.byteLength)
    }else{
     const url=URL.createObjectURL(new Blob([bytes],{type:'image/png'}));
     dest.replaceChildren(el('img',{src:url,alt:label}));onDispose=()=>URL.revokeObjectURL(url)
    }
   }catch{previewFailure(dest,k)}
  }
 }else if(!native)dest.innerHTML='<p>'+txt('Download the original to inspect it locally.|Для просмотра скачайте оригинал и откройте его локально.|请下载原件在本地查看。')+'</p>'
}

function gallery(type){
 const sn=tr('Application screenshots|Снимки из программ|应用截图'),fg=tr('Figures|Графики|图表');
 const figs=type==='plots',label=figs?fg:sn;
 title(label);crumbs([['#home','Object Tracking'],['',label]]);tree('files','Figures');
 const keys=Object.keys(D.pictures).filter(k=>k!=='Figures/mark.svg'&&k.endsWith(figs?'.svg':'.png'));
 const opts=[[sn,'#gallery'],[fg,'#gallery/plots'],[tr('Captures and commands|Подписи и команды|说明与命令'),locate('Instrument gallery')]];
 work.innerHTML=outer(label,'',nav(opts.filter(([x])=>x!==label).map(([x,u])=>link(u,x))))+
 '<div class="proofs">'+keys.map(k=>{
  const names=D.usedBy[k]||[],caption=names.find(n=>n!=='Instrument gallery.md'&&!n.startsWith('Journal/'))||names[0];
  return '<figure><a href="'+page(k)+'"><img loading="lazy" decoding="async" src="'+path(k)+'" alt="'+esc(stem(k))+'"></a>'+
   '<figcaption>'+link(page(k),last(k))+(caption?goNote(caption):'')+'</figcaption></figure>'
 }).join('')+'</div>'
}
function nativeTools(){
 const heading=tr('Scenes and recordings|Сцены и записи|场景与记录');
 title(heading);tree('files','lab/results');crumbs([['#home','Object Tracking'],['',heading]]);
 const lookup=[['MuJoCo Studio','.xml'],['Rerun','.rrd'],['MCAP','.mcap']];
 work.innerHTML=outer(heading,tr('Inspect the scene XML and application captures here. Download the files to run the scenes or scrub the recordings locally.|XML сцен и снимки из программ можно посмотреть здесь. Для запуска сцен и просмотра записей на временной шкале скачайте файлы.|可在此查看场景 XML 和应用截图。下载文件后可在本地运行场景和回放记录。'))+
 nav([goNote('Instrument gallery.md',tr('Sessions and commands|Сеансы и команды|操作记录与命令')),goNote('Instruments/MCAP files.md','MCAP'),link('#file/lab/README.md',tr('Installation|Установка|安装'))])+
 lookup.map(([title,ext])=>{
  const rows=Object.keys(F).filter(k=>k.endsWith(ext));
  return '<h2>'+title+'</h2><div class="files">'+rows.map(k=>'<div class="leaf">'+
   link(page(k),k.replace('lab/results/','').replace('lab/history/runs/dev/',tr('Earlier runs / |Ранние запуски / |早期记录 / ')))+
   '<span>'+size(F[k][0])+'</span>'+download(k)+'</div>').join('')+'</div>'
 }).join('')
}
function runs(){
 const titleText=tr('Recorded runs|Запуски опытов|运行记录');
 title(titleText);tree('files','lab/results');crumbs([['#files','vault'],['#files/lab','lab'],['#files/lab/results','results']]);
 const rows=dirs.get('lab/results').filter(k=>dirs.has(k));
 const named=rows.filter(k=>/^[A-Z]{2,4}-[0-9]{3}$/.test(last(k)));
 const inferred=new Map();
 for(const [k,v]of Object.entries(D.usedBy)){
  if(!k.startsWith('lab/results/'))continue;
  const dir=k.split('/').slice(0,3).join('/');
  if(!inferred.has(dir))inferred.set(dir,new Set());
  for(const n of v)if(N[n]?.point&&['trials','methods','journal','evidence','sensors','instruments'].includes(N[n].group))inferred.get(dir).add(n)
 }
 function show(key){
  const paths=dirs.get(key);
  const notes=Array.from(inferred.get(key)||[]);
  notes.sort((a,b)=>(N[a].group==='journal')-(N[b].group==='journal')||order(a,b));
  const data=paths.filter(k=>/\/(assumptions|summary|report|metrics|checks|draws|parity|manifest|config|results|scores)\.(json|csv)$/.test(k));
  return '<div class="runRow">'+link(folder(key),last(key))+'<div>'+notes.slice(0,2).map(n=>goNote(n)).join(' · ')+'</div><div>'+data.slice(0,3).map(n=>link(page(n),last(n))).join(' ')+'</div></div>'
 }
 work.innerHTML=outer(titleText,'',nav([link('#journal',tr('Journal|Журнал|日志')),link('#files/lab/results/logs',tr('Logs|Логи|运行日志')),link('#files/lab/results',tr('All files|Все файлы|全部文件'))]))+
 '<div class="runList">'+named.map(show).join('')+'</div><h2>'+txt('Other results|Другие результаты|其他结果')+'</h2><div class="runList">'+rows.filter(k=>!named.includes(k)).map(show).join('')+'</div>'
}
function notebooks(){
 const heading=tr('Jupyter notebooks|Блокноты Jupyter|Jupyter 笔记本');
 title(heading);crumbs([['#books',heading]]);tree('files','lab/notebooks');
 const text=tr('Inspect the saved code, tables and plots. To change parameters and rerun Python use the local lab.|Здесь открываются сохранённые ячейки, таблицы и графики. Для изменения параметров и запуска Python используйте локальную лабораторию.|这里展示保存的代码、表格和图。需要在本地环境修改参数并重新运行 Python。');
 work.innerHTML=outer(heading,text)+nav([link('#file/lab/README.md',tr('Run locally|Локальный запуск|本地运行')),link('#file/lab/DATA.md',tr('Required inputs|Нужные данные|所需数据')),link('#gallery','JupyterLab · '+tr('screenshots|снимки|截图'))])+
 '<div class="chapters">'+B.map(b=>'<a href="'+page(b.file)+'"><span>'+esc(stem(b.file).split('-')[0])+'</span><strong>'+esc(b.title)+'</strong><span>'+esc(last(b.file))+'</span></a>').join('')+'</div>'
}
async function notebook(k,token,section){
 const at=B.findIndex(b=>stem(b.file)===k);
 if(at<0){missing(k);return}
 const b=B[at],p=b.file;
 title(b.title);trail(p);tree('files',p);
 const navs=nav([at?link(page(B[at-1].file),'← '+stem(B[at-1].file)):'',link('#books',tr('All notebooks|Все блокноты|全部笔记本')),at<B.length-1?link(page(B[at+1].file),stem(B[at+1].file)+' →'):'']);
 work.innerHTML='<div class="docBar">'+navs+linkBar(p)+'</div><div class="hint">'+txt('Saved cells. Run locally in JupyterLab.|Сохранённые ячейки. Для пересчёта откройте в JupyterLab.|当前显示保存的单元格。在本地 JupyterLab 中可重新计算。')+' '+link('#file/lab/README.md',tr('Instructions|Инструкция|操作说明'))+'</div>'+
 '<article class="manuscript notebook" lang="en" id="nb"></article>'+resources(p)+navs;
 const target=$('nb');
 const status=pending(tr('Loading saved cells from |Загружаются ячейки |正在加载已保存的单元格 ')+last(p)+'…');
 target.append(status);
 try{
  const html=await json('notebooks/'+enc(k)+'.json');if(epoch!==token)return;
  target.innerHTML=html;
  const cells=target.querySelectorAll('.cell');
  if(cells.length){
   for(const cell of cells){
    const anchor=cell.querySelector('.exec');
    anchor.innerHTML=link(page(p)+'@'+cell.id.slice(8),anchor.textContent)
   }
   const selectedCell=section?$('section-'+section):null;
   if(selectedCell?.classList.contains('cell'))selectedCell.setAttribute('aria-current','true');
   const wrap=wrapButton(target);
   const tools=el('div',{class:'actionLinks notebookTools'});
   tools.append(wrap);target.before(tools)
  }
  prepareArticle(target,section)
 }catch{previewFailure(target,p)}
}
function experiments(){
 const text=tr('Experiments|Опыты|实验');
 title(text);tree('notes','');crumbs([['#home','Object Tracking'],['',text]]);
 const rows=D.study.slice().sort((a,b)=>(a[3]||0)-(b[3]||0));
 work.innerHTML=outer(text)+
 '<div class="launch"><div><h2>'+link('#play/visits-first/399',tr('Two instruments|Два прибора|双设备'))+'</h2><p>'+txt('Replay the recorded pose messages. Stop at a crossing, change the camera schedule or inspect the first accepted pose.|Просмотрите записанные сообщения. Выберите пересечение, смените расписание камеры или остановитесь на первой принятой позе.|回放保存的位姿消息，查看交叉、相机调度以及首次接受的位姿。')+'</p>'+nav([link('#play/visits-first/399',tr('Replay|Воспроизвести|回放')),link(study('visits'),tr('Read the result ↗|Результат в статье ↗|正文结果 ↗'))])+'</div>'+
 '<div><h2>'+link('#fixture',tr('Four-point registration|Привязка по четырём точкам|四点配准'))+'</h2><p>'+txt('Select four control points. The browser recomputes a rigid transform for each measurement file and tests 16 held-out points.|Выберите четыре опоры. Браузер заново вычислит поворот и сдвиг для каждого файла и проверит 16 независимых от подгонки точек.|选择四个控制点。浏览器对每份测量文件重新计算刚体变换并检验 16 个留出点。')+'</p>'+nav([link('#fixture',tr('Recompute|Пересчитать|重新计算')),link(study('bench'),tr('Read the result ↗|Результат в статье ↗|正文结果 ↗'))])+'</div></div>'+
 '<h2>'+txt('In the study|Опыты в статье|正文实验')+'</h2>'+
 nav([link(study('room'),'Rust / WASM ↗'),link(study('fusion','&moment=radio'),tr('First radio packet ↗|Первый радиопакет ↗|首个无线电数据包 ↗')),link(study('room','&case=blackout&focus=return'),tr('Optical return ↗|Возврат оптики ↗|光学恢复 ↗'))])+
 '<div class="studyRows">'+rows.map(([id,s,n,p])=>'<div>'+link(study(id),tr(s)+' ↗')+goNote(n)+(p?link(pdf(p),'PDF '+p):'<span></span>')+'</div>').join('')+'</div>'
}

let activePlayer=null;
function syncPlayer(){
 if(!activePlayer)return;
 activePlayer.contentWindow.postMessage({ot:'study',action:'prefs',lang:language,night},location.origin)
}
function play(type,route,old){
 const fixture=type==='fixture';
 const [id,frame,...flags]=route.split('/');
 const key=own(D.trials,id)?id:'visits-first';
 const tick=/^\d{1,3}$/.test(frame)?Math.min(799,Number(frame)):399;
 const pageTitle=fixture?tr('Four-point registration|Привязка по четырём точкам|四点配准'):tr('Two pose streams|Два потока поз|双路位姿');
 title(pageTitle);tree('files',fixture?'lab/results/TG-001':'lab/results/DP-001/'+key);
 crumbs([['#experiments',tr('Experiments|Опыты|实验')],['',pageTitle]]);
 const seats=/^\d{1,2}(-\d{1,2}){3}$/.test(id)?id:'@@RANK@@';
 const margin=['0.0','0.1','0.25','0.5'].includes(frame)?frame:'0.0';
 const tilt=/^(?:[0-9]|[1-4][05]|50)$/.test(flags[0])&&Number(flags[0])%5===0?flags[0]:'10';
 const start=fixture?'&points='+seats+'&margin='+margin+'&cone='+tilt:
  '&trial='+key+'&k='+tick+(flags.includes('truth')?'&truth=1':'')+(flags.includes('plan')?'&plan=1':'');
 const args=old||start;
 const frameNode=el('iframe',{title:pageTitle,class:'interactive',src:player('&embed='+(fixture?'fixture':'pair')+args)});
 const source='lab/results/TG-001/sets.csv';let currentSelection;
 work.innerHTML=outer(pageTitle,'',nav([link(study(fixture?'bench':'visits'),tr('Study ↗|В статье ↗|正文 ↗')),link(fixture?locate('Three touches'):locate('Device identity'),tr('Notes|Заметки|笔记')),link(player(args+(fixture?'#fixture':'')),tr('Open separately ↗|Открыть отдельно ↗|单独打开 ↗'),'soloView')]))+
 '<div id="playerAction" class="hint"></div><div id="activeMode" class="actionLinks"></div>';
 $('playerAction').textContent=fixture?tr('Rigid fit on 120 measurement files|Пересчёт по 120 файлам измерений|使用 120 份测量文件实时配准'):tr('Recorded simulation · 10 ms per step|Запись моделирования · шаг 10 мс|仿真回放 · 每步 10 毫秒');
 function sourceActions(chosen){
  if(currentSelection===chosen)return;
  currentSelection=chosen;
  $('activeMode').innerHTML=fixture?nav([link(page(source),tr('All layouts|Все наборы опор|所有点组')),link('#file/lab/experiments/metrology/register.py','register.py'),
    link('#fixture/9-21-28-32/0.25/10',tr('Test 10° clearance|Проверить доступ при 10°|检验 10° 间隙'))]):
   nav([link(folder('lab/results/DP-001/'+chosen),'DP-001 · '+chosen),link('#file/lab/experiments/paired/wire.py','wire.py')])
 }
 sourceActions(key);
 const status=pending(fixture?tr('Loading the control points and 120 measurement files…|Загружаются координаты опор и 120 файлов измерений…|正在加载控制点和 120 份测量文件…'):
   tr('Loading recording|Загружается запись|正在加载记录')+' DP-001 / '+key+'…');
 frameNode.setAttribute('aria-busy','true');
 const slow=setTimeout(()=>{
  status.textContent=tr('The experiment is taking longer to load. |Загрузка опыта занимает больше времени. |实验加载时间较长。');
  status.append(el('a',{href:work.querySelector('.soloView').href},tr('Open separately ↗|Открыть отдельно ↗|单独打开 ↗')))
 },25000);
 activePlayer=frameNode;
 function receive(e){
  if(e.origin!==location.origin||e.source!==frameNode.contentWindow||e.data?.ot!=='experiment')return;
  if(e.data.ready){
   clearTimeout(slow);status.remove();frameNode.removeAttribute('aria-busy');syncPlayer()
  }
  if(Number.isFinite(e.data.height)&&e.data.height>=80&&e.data.height<=9000)frameNode.style.height=e.data.height+'px';
  if(e.data.query){
   const q=new URLSearchParams(e.data.query),clean=new URLSearchParams();
   for(const name of ['trial','k','truth','plan','points','margin','cone'])if(q.has(name))clean.set(name,q.get(name));
   const suffix='&'+clean.toString();
   frameNode.dataset.args=suffix;work.querySelector('.soloView').href=player(suffix+(fixture?'#fixture':''));
   const k=q.get('trial'),n=q.get('k');
   const u=new URL(location.href);
   if(!fixture&&own(D.trials,k)&&/^\d{1,3}$/.test(n)){
    sourceActions(k);
    u.hash='play/'+k+'/'+n+(q.get('truth')==='1'?'/truth':'')+(q.get('plan')==='1'?'/plan':'')
   }else if(fixture&&q.has('points')){
    u.hash='fixture/'+['points','margin','cone'].map(s=>enc(q.get(s))).join('/')
   }
   if(u.hash!==location.hash)history.replaceState(history.state,'',u)
  }
 }
 window.addEventListener('message',receive);
 work.append(status,frameNode);
 onDispose=()=>{clearTimeout(slow);window.removeEventListener('message',receive);activePlayer=null}
}
function results(term){
 const q=norm(term),words=q.split(/\s+/).filter(Boolean),hits=[];
 function score(s){return s===q?12:s.startsWith(q)?8:s.includes(q)?5:0}
 for(const [k,item] of index){
  const title=norm(item.title),name=norm(stem(k)),body=norm(item.body);
  const full=title+' '+name+' '+norm(item.summary)+' '+body;
  if(words.every(w=>full.includes(w))){
   const at=Math.max(0,body.indexOf(words[0])-50);
   hits.push({url:page(k),title:item.title,context:(at?'…':'')+item.body.slice(at,at+178)+'…',location:k,score:12+score(title)+score(name)})
  }
 }
 for(const [key,name] of D.study)if(words.every(w=>norm(name).includes(w)))
   hits.push({url:study(key),title:tr(name)+' ↗',context:tr('Open in the study|Открыть в статье|在正文打开'),location:'#'+key,score:15+score(norm(tr(name)))});
 for(const [key] of dirs)if(key&&words.every(w=>norm(key).includes(w)))
   hits.push({url:folder(key),title:last(key)+'/',context:'',location:key,score:7+score(norm(last(key)))});
 for(const k of Object.keys(F))if(!index.has(k)&&words.every(w=>norm(k).includes(w)))
   hits.push({url:page(k),title:last(k),context:'',location:k,score:3+score(norm(stem(k)))});
 hits.sort((a,b)=>b.score-a.score||order(a.location,b.location));
 const label=tr('Search|Поиск|搜索');
 title(label+' · '+term);crumbs([['#home','Object Tracking'],['',label]]);
 tree(treeMode,treeTarget);
 work.innerHTML=outer(label+' · '+hits.length)+
 '<p class="hint">'+txt('Searches English notes, notebooks, section headings and file names.|Поиск по английским заметкам, блокнотам, заголовкам статьи и именам файлов.|搜索英文笔记、笔记本、正文章节和文件名。')+'</p><div id="matches"></div>';
 let at=0;
 function marked(parent,text){
  const i=norm(text).indexOf(q);
  if(i===-1){parent.textContent=text;return}
  parent.append(text.slice(0,i),el('mark',{},text.slice(i,i+q.length)),text.slice(i+q.length))
 }
 function show(){
  const zone=$('matches');$('moreResults')?.remove();
  for(const h of hits.slice(at,at+55)){
   const a=el('a',{href:h.url}),label=el('strong');marked(label,h.title);a.append(label,el('small',{},h.location));
   if(h.context){const p=el('p');marked(p,h.context);a.append(p)}
   zone.append(a)
  }
  at+=55;
  if(at<hits.length){
   const next=el('button',{id:'moreResults'},tr('More matches|Ещё результаты|更多结果'));
   next.onclick=show;zone.append(next)
  }
  if(!hits.length)zone.innerHTML='<p>'+txt('Try a device ID, a filename or an English term such as “blackout”.|Попробуйте ID прибора, имя файла или английский термин, например blackout.|请尝试设备 ID、文件名或英文关键词，例如 blackout。')+'</p>'
 }
 show()
}
let inputTimer,previousSearch='#home';
function find(){
 clearTimeout(inputTimer);
 const s=search.value.trim().slice(0,130);
 if(!s){if(location.hash.startsWith('#search/')){history.replaceState(null,'',previousSearch);render()}return}
 const u=new URL(location.href),typing=u.hash.startsWith('#search/');
 if(!typing)previousSearch=u.hash||'#home';
 u.hash='search/'+enc(s);
 if(typing)history.replaceState(null,'',u);else history.pushState(null,'',u);
 render({typing:true})
}
search.oninput=()=>{clearTimeout(inputTimer);inputTimer=setTimeout(find,135)};
search.onkeydown=e=>{
 if(e.key==='Escape'){e.preventDefault();search.value='';find();search.blur()}
 if(e.key==='Enter'){e.preventDefault();find();$('matches')?.querySelector('a')?.focus()}
};
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&small.matches&&drawerOpen){drawer(false);$('drawer').focus()}
 if((e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey||e.key.toLowerCase()==='k'&&(e.metaKey||e.ctrlKey))&&e.target!==search){
  e.preventDefault();if(small.matches)drawer(false);search.focus();search.select()
 }
});
let current='',savedRoute='',goBack=false;
const scrolls=new Map();
function render(options={}){
 clearTimeout(inputTimer);
 const hash=location.hash||'#home',parts=hash.slice(1).split('/'),key=parts.shift()||'home';
 const text=parts.join('/'),delimiter=text.lastIndexOf('@'),hasSection=delimiter>0&&['note','book','file'].includes(key)&&!own(F,decode(text));
 const k=decode(hasSection?text.slice(0,delimiter):text),section=hasSection?decode(text.slice(delimiter+1)):'';
 const staying=options.preserve||(['home','map'].includes(key)&&['home','map'].includes(current));
 if(!staying)graphViewState={scale:1,x:0,y:0};
 if(savedRoute)scrolls.set(savedRoute,window.scrollY);
 const top=staying?scrollY:(goBack&&scrolls.get(hash))||0;
 goBack=false;current=key;savedRoute=hash;
 const args=options.preserve&&activePlayer?.dataset.args;
 onDispose();onDispose=()=>{};const token=++epoch;
 work.replaceChildren();work.dataset.route=key;
 if(!options.typing)search.value=key==='search'?k:'';
 if(small.matches)drawer(false);
 for(const a of document.querySelectorAll('header nav a,.pin a')){
  const ref=a.getAttribute('href'),here=ref===hash||ref==='#'+key&&key!=='note';
  if(here)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')
 }
 switch(key){
  case 'home':case 'map':map(k);break;
  case 'journal':journalView();break;
  case 'note':{const file=byName.get(k);if(file)noteView(file,section);else missing(k);break}
  case 'files':branch(k);break;
  case 'file':if(own(N,k))noteView(k,section);else renderFile(k,token,section);break;
  case 'book':notebook(k,token,section);break;
  case 'books':notebooks();break;
  case 'gallery':gallery(k);break;
  case 'instruments':nativeTools();break;
  case 'runs':runs();break;
  case 'experiments':experiments();break;
  case 'play':case 'fixture':play(key,k,args);break;
  case 'search':results(k);break;
  default:missing(k)
 }
 if(!section)window.scrollTo({top,behavior:'instant'});
 if(!options.typing&&!options.preserve&&!staying)work.focus({preventScroll:true});
 if(!treeTarget&&key==='home')rail.scrollTop=0
}
window.addEventListener('popstate',()=>{goBack=true});
window.addEventListener('hashchange',()=>render());
ready=true;render()
})();
