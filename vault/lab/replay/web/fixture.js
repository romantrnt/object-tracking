function fixturePage(D,saved=null){
 const unit=tr('mm|мм|毫米'),num=i=>i.toLocaleString(locale);
 const fallback=[...D.ranks[1]],ids=query.get('points')?.split('-').map(Number)||[];
 let c=ids.length===4&&new Set(ids).size===4&&ids.every(i=>D.choices.includes(i))?ids:fallback;
 if(saved)c=saved.c;
 let focusSlot=saved?.focusSlot??2,possible=[],active=0;
 const control=el('seatbox'),tilt=el('tilt'),margin=el('allowance'),pool=el('seatplot');
 const mark=()=>c.slice().sort((x,y)=>x-y).join('-');
 for(const item of [control,tilt,margin,pool])item.replaceChildren();
 for(let i=0;i<=50;i+=5)tilt.append(new Option(i+'°',i));
 for(const k of Object.keys(D.bounds))margin.append(new Option(number(+k,2)+' '+unit,k));
 tilt.value=[...tilt.options].some(o=>o.value===query.get('cone'))?query.get('cone'):'10';
 margin.value=Object.keys(D.bounds).find(v=>Number(v)===Number(query.get('margin')))??'0.0';
 if(saved){tilt.value=saved.cone;margin.value=saved.margin}
 pool.setAttribute('aria-label',tr('Choose a point on the fixture|Выберите гнездо на стенде|在夹具上选择一个点'));
 const axis=(x,y)=>[50+2.46*x,468-2.46*y];
 const C=tr('Control|Опора|控制点'),V=tr('Check|Проверка|检验点');
 for(let i=0;i<=150;i+=50){
  line(pool,[axis(i,0),axis(i,186)],i?'l':'d');
  line(pool,[axis(0,i),axis(188,i)],i?'l':'d');
  text(pool,[axis(i,0)[0],495],number(i,0),'d',15);
  text(pool,[36,axis(0,i)[1]+5],number(i,0),'d',15,'end')
 }
 text(pool,[521,473],'X','d',16);text(pool,[35,17],'Y','d',16);
 const names='ABCD';
 function activate(j,focus=false){
  focusSlot=j;
  [...control.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(j===i)));
  for(const [i,g] of possible)g.querySelector('.selector').style.display=i===c[j]?'':'none';
  if(focus)control.children[j].focus()
 }
 function update(id){
  const k=c.indexOf(id);
  if(k>=0){activate(k);return}
  c[focusSlot]=id;focusSlot=(focusSlot+1)%4;
  refresh(true)
 }
 const hull=svg(pool,'path',{stroke:hue('m'),'stroke-width':1.5,'stroke-dasharray':'5 6',fill:hue('m'),'fill-opacity':.042});
 D.target.forEach(([x,y,z],i)=>{
  const id=i+1,check=D.checks.includes(id),group=svg(pool,'g',{transform:'translate('+axis(x,y).join(' ')+')','data-seat':id});
  const title=svg(group,'title',{});
  title.textContent=(check?V:C)+' '+id+' · X '+number(x,1)+' / Y '+number(y,1)+' / Z '+number(z,1)+' '+unit;
  if(check){
   svg(group,'path',{d:'M0,-14L14,0L0,14L-14,0Z',fill:hue('bg'),stroke:hue('b'),'stroke-width':1.5});
   text(group,[0,4.7],String(id),'b',13.5)
  }else{
   possible.push([id,group]);
   group.setAttribute('role','button');group.setAttribute('tabindex',0);
   group.setAttribute('aria-label',title.textContent);
   svg(group,'circle',{r:17.5,fill:'transparent',class:'selector',stroke:hue('m'),'stroke-dasharray':'4 3','stroke-width':2});
   svg(group,'circle',{r:14.7,fill:hue('bg'),stroke:hue('d'),class:'ring','stroke-width':1.5});
   svg(group,'path',{d:'M 8,-10 L 17,-19',stroke:hue('red'),'stroke-width':3,class:'strike'});
   text(group,[0,5],String(id),'ink',15);
   group.addEventListener('click',()=>update(id));
   group.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();update(id)}}
  }
 });
 for(let i=0;i<4;i++){
  const b=make('button',control);b.type='button';make('span',b,names[i]);make('strong',b);
  b.onclick=()=>activate(i)
 }
 const highlights=['m','g'];
 function chart(out){
  const root=el('distribution');root.replaceChildren();
  const ceiling=Math.max(...out.map(r=>r.sorted.at(-1)));
  const base=Math.pow(10,Math.floor(Math.log10(ceiling/3))),step=Math.ceil(ceiling/3/base)*base,max=3*step;
  const tx=q=>43+490*q,ty=x=>134-118*x/max;
  root.setAttribute('aria-label',tr('Percentile of held-out error|Процентили независимой ошибки|留出误差百分位')+' · '+unit);
  for(let i=0;i<=3;i++){
   line(root,[[tx(0),ty(step*i)],[tx(1),ty(step*i)]],i===0?'d':'l');
   text(root,[35,ty(step*i)+5],number(step*i,Number(step%1!==0)),'d',15,'end')
  }
  for(const q of [0,.25,.5,.75,.95]){
   text(root,[tx(q),155],String(q*100)+'%',q===.95?'ink':'d',15);
   if(q===.95)line(root,[[tx(q),12],[tx(q),ty(0)]],'d',1.2,'3 4')
  }
  out.forEach(({sorted,p95},j)=>{
   const colour=highlights[j];
   line(root,sorted.map((x,i)=>[tx(i/(sorted.length-1)),ty(x)]),colour,2.2,j?'6 3':'');
   dot(root,[tx(.95),ty(p95)],colour,3.5,j===1)
  })
 }
 function choose(rank){
  if(rank<0)return;
  c=[...D.ranks[rank]];focusSlot=2;
  refresh(true)
 }
 function refresh(share=false){
  const lim=seatSets(D,margin.value,+tilt.value),key=mark(),idx=D.ranks.findIndex(a=>a.join('-')===key);
  const st=Math.min(...c.map(lim.state));
  el('usablefit').disabled=lim.first<0;active=lim.first;
  for(const [id,g] of possible){
   const used=c.includes(id),state=lim.state(id);
   g.setAttribute('aria-pressed',String(used));
   const ring=g.querySelector('.ring');
   ring.style.fill=hue(used?'m':'bg');ring.style.stroke=hue(!state?'red':state===1?'g':used?'m':'d');
   g.querySelector('text').style.fill=hue(used?'bg':'ink');
   g.querySelector('.strike').style.display=state?'none':''
  }
  const H=c.map(i=>axis(...D.target[i-1])),x=H.reduce((s,t)=>s+t[0]/4,0),y=H.reduce((s,t)=>s+t[1]/4,0);
  H.sort((a,b)=>Math.atan2(a[1]-y,a[0]-x)-Math.atan2(b[1]-y,b[0]-x));
  hull.setAttribute('d','M'+H.map(p=>p.join(' ')).join('L')+'Z');
  [...control.children].forEach((b,i)=>{
   b.querySelector('strong').textContent=c[i];
   b.setAttribute('aria-label',C+' '+names[i]+' · '+c[i])
  });
  activate(focusSlot);
  el('rank').textContent=tr('Rank |Место |排名 ')+num(idx+1)+' / '+num(D.ranks.length);
  el('factor').textContent=number(D.predicted[idx],5)+' ×';
  el('access').dataset.state=st;
  const bad=c.filter(i=>lim.state(i)<2);
  const status=[tr('Blocked at |Помеха у гнезда |发生干涉的位置 '),tr('Unresolved at |Требуется проверка гнезда |需要复核 '),tr('All four clear|Доступны все четыре опоры|四个位置均可达')][st];
  el('access').textContent=status+bad.join(', ')+'  ·  '+number(+tilt.value,0)+'°';
  el('advice').textContent=tr('Feasible sets |Допустимых наборов |可行组合 ')+num(lim.count)+(lim.first<0?'':' · '+tr('best rank |лучшее место |最佳排名 ')+num(lim.first+1))+(lim.maybe===lim.count?'':tr(' · uncertain | · спорных | · 待复核 ')+num(lim.maybe-lim.count));
  const rows=el('benchstats').tBodies[0];rows.replaceChildren();
  const out=Object.keys(D.systems).map((name,j)=>{
   const result=geometryScores(D,name,c),row=make('tr',rows);
   make('td',row,name).style.color=hue(highlights[j]);
   for(const metric of ['fit','test','p95'])make('td',row,number(result[metric])).dataset.value=result[metric];
   make('td',row,String(result.out));return result
  });
  chart(out);
  if(share){
   const u=new URL(location.href);
   for(const [k,v] of [['points',c.join('-')],['cone',tilt.value],['margin',margin.value],['lang',locale]])u.searchParams.set(k,v);
   u.hash='fixture';sayWhere(u)
  }
 }
 el('localfit').onclick=()=>choose(D.ranks.length-1);
 el('geobest').onclick=()=>choose(0);
 el('usablefit').onclick=()=>choose(active);
 tilt.onchange=margin.onchange=()=>refresh(true);
 if(!el('fixturefile').hasAttribute('href'))el('fixturefile').href=URL.createObjectURL(new Blob([JSON.stringify(D)+'\n'],{type:'application/json'}));
 absolute('allsets',sub+'results/TG-001/sets.csv');absolute('fitcode',sub+'experiments/metrology/register.py');
 absolute('conecheck',sub+'results/TR-001/bounds.csv');absolute('readbench',url+'Methods/Three%20touches.md');
 refresh();
 return ()=>({c:[...c],focusSlot,cone:tilt.value,margin:margin.value})
}
const benchData=@@FIXTURE@@;
let settingsAtBench=embedded==='pair'?null:fixturePage(benchData);
function translateFixture(){settingsAtBench=fixturePage(benchData,settingsAtBench())}


// One document can also act as either interactive plate in the study.
// Only the embedding study, from the same origin, can send control changes.
function installPlate(){
 if(!embedded)return;
 const origin=location.origin,local=location.protocol==='file:';
 const report=values=>parent.postMessage({ot:'experiment',...values},local?'*':origin);
 const content=document.querySelector('main');
 for(const a of content.querySelectorAll('a:not([download])'))a.target='_top';
 let seen=queryForPlate(),size=0;
 function queryForPlate(){
  const q=new URLSearchParams(query);q.delete('lang');q.delete('embed');return q.toString()
 }
 function resize(){
  const height=Math.ceil(content.getBoundingClientRect().height)+3;
  if(height!==size&&height>80){size=height;report({height})}
 }
 sayWhere=u=>report({query:u.search});
 addEventListener('message',e=>{
  if(e.source!==parent||e.origin!==(local?'null':origin)||e.data?.ot!=='study')return;
  const {action,lang,night:dark,params}=e.data;
  if(action==='pause'){if(run)pause();return}
  if(action==='prefs'){
   if([0,1,2].includes(lang)&&lang!==language)switchLanguage(lang);
   if(typeof dark==='boolean'&&dark!==night)palette(dark);
   return
  }
  if(action!=='follow'||typeof params!=='string'||params.length>220||params===seen)return;
  seen=params;
  const values=new URLSearchParams(params);
  if(embedded==='pair'){
   const key=values.get('trial'),k=Number(values.get('k'));
   if(!Object.hasOwn(trials,key)||!Number.isInteger(k)||k<0||k>=corpus.n)return;
   if(key===chosen&&el('scenario').value===key&&timeline.length)jump(k);
   else loadTrial(key,k)
  }else{
   for(const name of ['points','cone','margin']){
    if(values.has(name))query.set(name,values.get(name));else query.delete(name)
   }
   settingsAtBench=fixturePage(benchData);
   report({query:values.toString()})
  }
 });
 new ResizeObserver(resize).observe(content);
 report({ready:true});resize()
}
installPlate();
