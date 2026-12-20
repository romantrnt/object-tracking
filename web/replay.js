'use strict';
@@READER@@
const corpus=@@PACKETS@@;
const el=id=>document.getElementById(id),query=new URL(location.href).searchParams;
const embedded=window.parent!==window&&['pair','fixture'].includes(query.get('embed'))?query.get('embed'):'';
if(embedded)document.documentElement.dataset.plate=embedded;
let sayWhere=u=>{try{history.replaceState(null,'',u)}catch{}};
const languages=['en','ru','zh'];
let language=languages.indexOf(query.get('lang'));
if(language<0){try{language=Number(localStorage.getItem('otLanguage'))}catch{language=0}}
if(![0,1,2].includes(language))language=0;
const tr=t=>t.split('|')[language]??t;
let locale=languages[language],metre=tr('m|м|米'),night=false;
const number=(x,n=2)=>(Math.abs(x)<.5*10**-n?0:x).toFixed(n).replace('.',locale==='ru'?',':'.');
const ms=x=>number(x,0)+tr(' ms| мс| 毫秒'),sec=x=>number(x)+tr(' s| с| 秒'),mm=x=>number(x,1)+tr(' mm| мм| 毫米');
const copy=[],path=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
while(path.nextNode()){
 const n=path.currentNode;
 if(n.parentNode.tagName!=='SCRIPT'&&n.textContent.includes('|'))copy.push([n,n.textContent])
}
const root='https://github.com/romantrnt/object-tracking/',web='https://romantrnt.github.io/object-tracking/';
const relative=location.protocol==='file:'&&location.pathname.endsWith('/replay/index.html');
const url=relative?'../../':root+'blob/research/vault/';
const sub=relative?'../':url+'lab/';
const home=relative?web:'./';
const absolute=(id,value)=>el(id).href=value;
const ref=(id,section)=>absolute(id,home+'?lang='+locale+'#'+section);

const drawControls=readerControls(el,()=>switchLanguage((language+1)%3));
function switchLanguage(to){
 language=to;
 localize();
 if(timeline.length){
  updateCards=makeCards();setEvents(chosen);summary(corpus.trials[chosen]);
  el('note').textContent=tr(trials[chosen][1]);
  views=buildViews();focus(idx,true)
 }
 // Keep the playhead, packet view, camera and four calibration points intact.
 el('play').textContent=tr(run?'Pause|Пауза|暂停':'Play|Пуск|播放');
 if(embedded!=='pair')translateFixture();
}
function palette(dark){
 night=dark;
 document.documentElement.classList.toggle('night',dark);
 drawControls(language,night,home)
}
try{night=localStorage.getItem('objectTheme')==='dark'}catch{}
el('theme').onclick=()=>{palette(!night);try{localStorage.setItem('objectTheme',night?'dark':'light')}catch{}};
function localize(){
 locale=languages[language];metre=tr('m|м|米');
 document.documentElement.lang=locale==='zh'?'zh-CN':locale;
 document.title='Object Tracking · '+tr('Tracking two instruments|Трекинг двух приборов|双设备跟踪');
 for(const [n,t] of copy)n.textContent=tr(t);
 palette(night);
 document.querySelector('.brand').href=home+'?lang='+locale+'#room';
 ref('main','visits');
 absolute('report',home+'Object-Tracking-'+locale.toUpperCase()+'.pdf#page=77');
 absolute('start',url+'Start%20Here.md');absolute('journal',url+'Lab%20Notebook.md');absolute('sources',url+'Evidence/Sources.md');
 absolute('wire',sub+'experiments/paired/wire.py');
 absolute('rerun',sub+'results/PL-002/rerun/pair.rrd');
 const prefs={speed:'Playback speed|Скорость воспроизведения|播放速度',cursor:'Pose time|Время позы|位姿时间',timeplot:'Status by device|Состояние каждого прибора|各设备状态'};
 for(const [id,t] of Object.entries(prefs))el(id).setAttribute('aria-label',tr(t));
 el('ahead').textContent='+'+ms(10);el('back').textContent='−'+ms(10);el('wallplane').textContent='Y = 10 '+metre;
 for(const o of el('speed').options)o.textContent=String(o.value).replace(/^\./,'0.').replace('.',language===1?',':'.')+' ×';
 for(const o of el('scenario').options)o.textContent=tr(trials[o.value][0]);
 const browser=(relative||location.protocol==='file:'?web:'')+'research/?lang='+locale;
 absolute('browse',browser);
 if(!relative){
  absolute('start',browser+'#note/Start%20Here');absolute('journal',browser+'#journal');
  absolute('sources',browser+'#note/Sources')
 }
 if(!embedded)directory();
}
const trials={
 'visits-first':['OT-42 leaves and returns|OT-42 уходит и возвращается|OT-42 离场与返回','OT-42 leaves at 3.87 s and returns 20 ms later. Its next stroke starts at 4.00 s. OT-17 keeps drawing.|В 3,87 с OT-42 уходит и через 20 мс возвращается. Новый штрих начинается в 4,00 с. OT-17 продолжает рисовать без перерыва.|OT-42 在 3.87 秒离场，20 毫秒后返回，4.00 秒开始新笔画。OT-17 持续绘制。'],
 'visits-second':['OT-17 leaves and returns|OT-17 уходит и возвращается|OT-17 离场与返回','The arrival order changes. The extra optical loss at 4.50 s stays with OT-17.|Порядок появления изменился. Дополнительное перекрытие в 4,50 с по-прежнему касается OT-17.|入场顺序改变，4.50 秒开始的单独遮挡仍只影响 OT-17。'],
 'visits-alternate':['Alternating visits|По очереди|交替入场','At 7.55 s both instruments return together. Follow the visit counter on each instrument.|На 7,55 с оба прибора возвращаются вместе. Сравните номера визитов.|第 7.55 秒两台设备同时返回。请分别核对入场序号。'],
 'visits-joint':['Simultaneous returns|Возврат вместе|同时返回','Both leave together. A delayed range from an old visit cannot start a new stroke.|Оба уходят одновременно. Запоздавшая дальность от прошлого визита не может начать новый штрих.|两台设备同时离开。前次入场的迟到测距不能开始新的笔画。'],
 'clear-reserved':['Alternating camera slots|Камера по очереди|轮流分配相机','The room splits a fixed camera budget equally. On one instrument the capture phases leave repeated preview-only intervals.|Камера обслуживает приборы поровну. Совпадение фаз у одного прибора регулярно оставляет только прогноз.|两台设备平均分配相机资源。采集相位重合使其中一台反复只能输出预测。'],
 'clear-phase':['Staggered camera slots|Сдвиг фаз камеры|错开采集','Same number of observations. Shifting the capture phase changes freshness.|Число наблюдений прежнее. Сдвиг времени съёмки меняет возраст данных.|观测数不变，改变采集相位会改变时龄。'],
 'clear-common':['Shared camera exposure|Один кадр на двоих|共用一次曝光','One exposure can carry two coded results. Each device still needs a decoding slot.|Один кадр даёт две позы с кодами. На расшифровку каждого кода по-прежнему нужен ресурс.|一次曝光可以得到两组带编码的位姿。每台设备仍需独立的解码资源。'],
 'mixed-common':['Common and local loss|Общее и отдельное перекрытие|共同和单独遮挡','Both optical paths fail for both tools. At 4.50 s only OT-17 loses its optical references.|Оптика пропадает у обоих. На 4,50 с отдельное перекрытие касается только OT-17.|两台设备都失去两条光学路径。第 4.50 秒只有 OT-17 再次失去光学参考。'],
 'mixed-bias_open':['Biased ranges, gate open|Смещённые дальности без отсечки|偏置测距，关闭门控','Two anchors add 450 mm to OT-17 during the first outage. Withheld packets still carry no geometry.|Два узла завышают дальности OT-17 на 450 мм при первом перекрытии. При запрете геометрия не выдаётся.|第一次中断期间，两个基站将 OT-17 的距离增加 450 毫米。暂停输出时仍不发送几何数据。'],
 'identity-coded':['Camera only · coded|Только камера · коды|仅相机 · 编码','A code identifies each image measurement. Compare with sorting by X under the same camera-only schedule.|Каждое наблюдение имеет код. Сравните с сортировкой по X при том же расписании камеры.|每个观测带有独立编码。在同一相机时序下与按 X 排序比较。'],
 'identity-order':['Camera only · sort by X|Только камера · сортировка по X|仅相机 · 按 X 排序','Negative control. Sorting by measured room X assigns observations to the wrong instruments, even though every output carries a valid ID.|Отрицательный контроль. Сортировка по измеренной X в комнате путает приборы, хотя все ID на выходе допустимы.|负对照。按测得的房间 X 坐标排序会把观测分给错误的设备，尽管每条输出都有合法 ID。'],
 'identity-erased':['Camera only · erased codes|Только камера · коды стёрты|仅相机 · 编码丢失','From 2.08 to 3.41 s both labels are unreadable. The decoder rejects ambiguity.|С 2,08 до 3,41 с обе метки нечитаемы. При неоднозначности декодер отбрасывает наблюдения.|2.08 至 3.41 秒两个标签都不可读。解码器拒绝模糊观测。'],
 'identity-swap':['Camera only · swapped codes|Только камера · подмена кодов|仅相机 · 编码互换','Negative control. Both labels remain valid but are exchanged for 1.33 s. Compare against the reference to see how long the damage persists.|Отрицательный контроль. Коды остаются допустимыми, но меняются местами на 1,33 с. Включите эталон и проверьте длительность ошибки.|负对照。两个合法编码互换 1.33 秒。开启参考即可观察错误持续多久。'],
 'identity-overlap':['Overlapping images|Наложение изображений|图像重叠','The room rejects overlapping circular image patches. A separately addressed receiver still contributes.|Камера отвергает перекрывшиеся круглые метки. Помогает независимый канал приёмника с собственным адресом.|相机拒绝重叠的圆形标记。具有独立地址的接收器仍能提供观测。']
};
for(const [k,v] of Object.entries(trials)){
 if(!corpus.trials[k])throw Error(k);
 el('scenario').append(new Option(tr(v[0]),k))
}
const states={current:'Current|Текущая|当前',predicted:'Predicted|Прогноз|预测',unavailable:'Withheld|Нет позы|暂停输出',absent:'Absent|Вне комнаты|离场'};
const short={current:'b',predicted:'v',unavailable:'l',absent:'ink'};
const ids=corpus.ids,paints=['m','g'];
function showState(m){return m.reason==='absent'?'absent':m.status}
const draw=m=>m.status==='current'&&m.trigger&&m.valid.wall;
function join(a,b){return a&&b&&a.device_id===b.device_id&&draw(a)&&draw(b)&&a.seq+1===b.seq&&a.visit===b.visit&&a.stroke===b.stroke}
let timeline=[],marks=[],mode=false,idx=427,run=false,chosen='',ticket=0,frame=0,base,began,resource;
function dist(a,b){return Math.hypot(...a.map((t,i)=>t-b[i]))}
function errors(m){
 if(m.status==='unavailable')return null;
 const q=corpus.reference[m.device_id][m.pose_us/10000];
 const norm=m.xyzw.reduce((s,v,i)=>s+v*q[3+i],0);
 return [1000*dist(m.centre_m,q),1000*dist(m.tip_m,q.slice(7)),m.valid.wall?1000*dist(m.wall_xz_m,q.slice(10)):Infinity,2*Math.acos(Math.min(1,Math.abs(norm)))*180/Math.PI]
}
function bad(e){return e[0]>20||e[1]>20||e[2]>50}
function make(tag,parent,text,cls){
 const n=document.createElement(tag);
 if(text!=null)n.textContent=text;
 if(cls)n.className=cls;
 parent.append(n);return n
}
function svg(parent,name,attrs){
 const n=document.createElementNS('http://www.w3.org/2000/svg',name);
 for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
 parent.append(n);return n
}
const hue=c=>'var(--'+c+')';
const line=(root,p,c='l',w=1,d='')=>svg(root,'polyline',{points:p.map(q=>q.join(',')).join(' '),stroke:hue(c),'stroke-width':w,fill:'none','stroke-dasharray':d,'stroke-linejoin':'round','stroke-linecap':'round'});
const dot=(root,[cx,cy],c,n=4,open=false)=>svg(root,'circle',{cx,cy,r:n,fill:hue(open?'bg':c),stroke:hue(c),'stroke-width':2});
function text(root,[x,y],s,c='d',size=17,align='middle'){
 svg(root,'text',{x,y,fill:hue(c),'text-anchor':align,'font-size':size}).textContent=s
}
function tickMarks(rows){
 el('timeplot').replaceChildren();el('names').replaceChildren();
 rows.forEach((lane,i)=>{
  const n=make('div',el('names'),ids[i]);n.style.color=hue(paints[i]);
  let j=0;
  while(j<lane.length){
   const state=showState(lane[j]);let stop=j+1;
   while(stop<lane.length&&showState(lane[stop])===state)stop++;
   svg(el('timeplot'),'rect',{x:j,y:i*25,width:stop-j,height:17,fill:hue(short[state])});j=stop
  }
 })
}
function buildViews(){
 const space=el('space'),wall=el('wall');space.replaceChildren();wall.replaceChildren();
 const P=mode?((x,y,z)=>[320+(x-5)*100,34+(10-y)*44]):((x,y,z)=>[409+(x-5)*94+(y-10)*35,114+(x-5)*15-(y-10)*25-(z-1.5)*79]);
 const h=1.5;
 const coords=timeline.flatMap(lane=>lane.filter(m=>m.valid.wall).map(m=>m.wall_xz_m));
 const extremes=Math.max(.6,...coords.map(([x,z])=>Math.max(Math.abs(x-5),Math.abs(z-h))));
 const unit=Math.ceil((extremes-1e-9)/.2)*.1;
 const scale=60/unit;
 const Q=(x,z)=>[245+(x-5)*scale,158-(z-h)*scale];
 const labelSize=19;
 if(!mode){
  for(let j=0;j<=8;j++)line(space,[P(3+j/2,10,.7),P(3+j/2,10,2.3)]);
  for(let j=0;j<=4;j++)line(space,[P(3,10,.7+.4*j),P(7,10,.7+.4*j)]);
  line(space,[P(3,10,.7),P(3,10,2.3),P(7,10,2.3),P(7,10,.7),P(3,10,.7)],'d',1.1);
  text(space,[44,53],'Y = 10 '+metre,'d',20,'start');
  line(space,[[145,50],P(3,10,1.5)],'d')
 }else{
  for(let j=2;j<=8;j++){line(space,[P(j,4,0),P(j,10,0)]);text(space,[P(j,4,0)[0],318],String(j))}
  for(let j=4;j<=10;j++){line(space,[P(2,j,0),P(8,j,0)]);text(space,[12,P(2,j,0)[1]+5],String(j),'d',16,'end')}
  line(space,[P(2,10,0),P(8,10,0)],'ink',2);
  text(space,[320,20],'Y = 10 '+metre);text(space,[554,318],'X, '+metre)
 }
 for(let j=-2;j<=2;j++){
  const x=5+unit*j,z=h+unit*j;
  line(wall,[Q(x,h-2*unit),Q(x,h+2*unit)]);
  line(wall,[Q(5-2*unit,z),Q(5+2*unit,z)]);
  text(wall,[Q(x,h)[0],310],number(x,1),'d',labelSize);
  text(wall,[108,Q(5,z)[1]+6],number(z,1),'d',labelSize,'end')
 }
 text(wall,[420,310],'X, '+metre,'d',labelSize);
 text(wall,[37,160],'Z, '+metre,'d',labelSize);
 // Each path element represents one contiguous triggered segment.
 const paths=[];
 timeline.forEach((lane,i)=>{
  const runs=[];
  for(let k=0;k<lane.length;k++){
   const m=lane[k];if(!draw(m))continue;
   if(!join(lane[k-1],m)){
    const node=svg(wall,'path',{fill:'none',stroke:hue(paints[i]),'stroke-linejoin':'round','stroke-linecap':'round','stroke-width':2.25});
    runs.push({node,start:k,vertices:[]})
   }
   const run=runs[runs.length-1];
   run.vertices.push((run.vertices.length?'L':'M')+Q(...m.wall_xz_m).map(v=>v.toFixed(3)).join(' '))
  }
  if(runs.length!==corpus.trials[chosen].summary[ids[i]].strokes)throw Error('segment count');
  paths.push(runs)
 });
 const dynamic=svg(space,'g',{'data-pose':''}),hits=svg(wall,'g',{'data-pose':''});
 el('turn').textContent=tr(mode?'Oblique view|Объёмный вид|斜视图':'Plan view|Вид сверху|俯视');
 return function paint(k){
  dynamic.replaceChildren();hits.replaceChildren();
  paths.forEach(runs=>runs.forEach(run=>{
   const n=Math.min(run.vertices.length,Math.max(0,k-run.start+1));
   if(n===run.n)return;
   run.n=n;run.node.setAttribute('d',run.vertices.slice(0,n).join(' '))
  }));
  const endpoints=[];
  timeline.forEach((lane,i)=>{
   const m=lane[k],c=paints[i],d=m.device_id;
   if(el('compare').checked&&m.reason!=='absent'){
    const g=corpus.reference[d][k];
    dot(dynamic,P(...g.slice(0,3)),c,10,true);
    dot(hits,Q(g[10],g[11]),c,10,true);
    if(m.valid.wall)line(hits,[Q(g[10],g[11]),Q(...m.wall_xz_m)],'red',1.6,'4,3')
   }
   if(!m.valid.tip)return;
   const pointer=svg(dynamic,'g',{'data-device':d,'data-visit':m.visit,'data-state':m.status});
   const b=P(...m.centre_m),p=P(...m.tip_m),preview=m.status==='predicted';
   if(m.valid.wall){
    const [x,z]=m.wall_xz_m,q=P(x,10,z),a=Q(x,z);
    line(pointer,[p,q],'bg',4.9);line(pointer,[p,q],c,2.4,preview?'6 5':'');
    dot(pointer,q,c,6,true);dot(pointer,q,c,1.9);
    endpoints.push([a,i,d,preview])
   }
   line(pointer,[b,p],'ink',9);dot(pointer,b,c,5);dot(pointer,p,c,3);
   const anchor=i===0?[562,302]:[72,302];
   const txt=d;
   line(pointer,[[anchor[0],anchor[1]-19],b],c,1.1,'3,4');
   const tag=textAnchor(pointer,anchor,txt,c);
   tag.setAttribute('data-tag',d)
  });
  for(const [a,i,d,pred] of endpoints){
   const lab=[385,Math.max(31,Math.min(280,a[1]))];
   if(i===1&&endpoints.length>1&&Math.abs(lab[1]-endpoints[0][0][1])<20)lab[1]=endpoints[0][0][1]+(lab[1]>240?-25:25);
   line(hits,[a,[lab[0]-8,lab[1]]],paints[i],1.2,'3,4');
   dot(hits,a,paints[i],6.4,true);
   if(!pred)dot(hits,a,paints[i],2);
   text(hits,[lab[0],lab[1]+6],d,paints[i],18,'start')
  }
 }
}
function textAnchor(parent,anchor,label,c){
 const t=svg(parent,'text',{x:anchor[0],y:anchor[1],fill:hue(c),'text-anchor':'middle','font-size':19,stroke:hue('bg'),'stroke-width':5,'paint-order':'stroke'});
 t.textContent=label;return t
}
function makeCards(){
 el('status').replaceChildren();
 return ids.map((d,i)=>{
  const card=make('div',el('status'),null,'device');card.style.setProperty('--id',hue(paints[i]));card.dataset.device=d;
  const title=make('div',card);make('strong',title,d);const state=make('span',title);const visit=make('small',title);
  const fields=['Optical age|Возраст оптики|光学时龄','Tip XYZ|Кончик XYZ|尖端 XYZ','Wall XZ|Стена XZ|墙面 XZ','q (xyzw)'].map((label,k)=>{
   const row=make('div',card,null,'measure');
   make('span',row,tr(label));const value=make('span',row);const error=make('b',row);return {value,error}
  });
  return function update(m){
   card.dataset.state=m.status;
   const active=m.reason!=='absent';
   state.textContent=tr(states[showState(m)]);
   visit.textContent=active?tr('Visit |Визит |入场 ')+m.visit+'   ·   № '+m.seq:'';
   const e=errors(m);
   const age=m.optical_us===null||!active?'—':ms((m.pose_us-m.optical_us)/1000);
   const pts=x=>x?x.map(v=>number(v,3)).join('  ·  ')+' '+metre:'—';
   const datum=[age,pts(m.tip_m),pts(m.wall_xz_m),m.xyzw?m.xyzw.map(v=>number(v,2)).join('  '):'—'];
   const deviations=[tr('Centre|Центр|中心')+' '+(e?mm(e[0]):'—'),e?mm(e[1]):'—',e&&m.valid.wall?mm(e[2]):'—',e?number(e[3],3)+'°':'—'];
   for(let j=0;j<4;j++){
    const {value,error}=fields[j];value.textContent=datum[j];
    error.textContent=deviations[j];error.classList.toggle('fail',!!e&&e[j]>[20,20,50,Infinity][j])
   }
   return d+' '+state.textContent+' '+visit.textContent+' '+datum[1]+' '+datum[2]
  }
 })
}
let updateCards=makeCards(),views;
function summary(t){
 const f=el('facts');f.replaceChildren();
 const table=make('table',f);let r=make('tr',make('thead',table));
 for(const t of ['ID','Present|В комнате|在场','Current|Текущие|当前','Predicted|Прогноз|预测','Withheld|Нет позы|暂停','Wrong current|Ошибки выдачи|当前错误','Strokes|Штрихи|笔画'])make('th',r,tr(t));
 const tbody=make('tbody',table);
 for(const d of ids){
  const s=t.summary[d];r=make('tr',tbody);
  for(const a of [d,s.present,s.current,s.predicted,s.unavailable-s.absent,s.wrong,s.strokes])make('td',r,String(a))
 }
}
function focus(k,write=false){
 if(!timeline.length)return;
 idx=Math.max(0,Math.min(799,Math.round(k)));
 el('cursor').value=idx;const tm=sec(idx/100);
 el('cursor').setAttribute('aria-valuetext',tm);
 el('needle').style.left=(100*idx/799)+'%';el('stamp').textContent=tm;
 el('back').disabled=idx===0;el('ahead').disabled=idx===799;
 const descriptions=timeline.map((lane,i)=>updateCards[i](lane[idx]));
 if(el('packets').open)messages();
 views(idx);
 for(const ev of marks)ev.button.setAttribute('aria-current',String(ev.k===idx));
 for(const view of ['space','wall'])el(view).setAttribute('aria-label',tm+'   '+descriptions.join('   '));
 if(write)address()
}
function messages(){
 if(!timeline.length)return;
 ['one','two'].forEach((id,i)=>el(id).textContent=JSON.stringify(timeline[i][idx],null,2))
}
el('packets').ontoggle=messages;
function address(){
 const u=new URL(location.href);u.searchParams.set('lang',locale);u.searchParams.set('trial',chosen);u.searchParams.set('k',String(idx));
 for(const [k,v] of [['truth',el('compare').checked],['plan',mode]]){if(!v)u.searchParams.delete(k);else u.searchParams.set(k,'1')}
 sayWhere(u)
}
function pause(){
 run=false;cancelAnimationFrame(frame);
 el('play').textContent=tr('Play|Пуск|播放');el('play').setAttribute('aria-pressed','false');
 if(chosen&&timeline.length)address()
}
function jump(k){pause();focus(k,true)}
function play(now){
 if(!run)return;
 if(!began)began=now;
 const k=base+Math.floor((now-began)*Number(el('speed').value)/10);
 if(k!==idx)focus(k);
 if(k>=799){pause();return}
 frame=requestAnimationFrame(play)
}
function setEvents(name){
 const events=name.startsWith('visits')?
  (name.endsWith('alternate')?[[112,'Solo|Один|单台'],[235,'Leave|Выход|离场'],[680,'Empty|Пусто|空场'],[755,'Return|Возврат|返回']]:
   name.endsWith('joint')?[[102,'Exit|Выход|离场'],[105,'Return|Возврат|返回'],[460,'Empty|Пусто|空场'],[462,'New visit|Визит|再入场']]:
   [[132,'Both|Вместе|同时'],[171,'Loss|Потеря|丢失'],[387,'Exit|Выход|离场'],[389,'Return|Возврат|返回'],[400,'Stroke|Штрих|笔画'],[520,'One ray|Один луч|单射线']]):
 name.startsWith('identity')?[[155,'Approach|До|交叉前'],[209,'Codes|Коды|编码'],[260,'Crossing|Пересечение|交叉'],[342,'After|После|交叉后'],[549,'Later|Далее|稍后']]:
 [[130,'1.30 s|1,30 с|1.30 秒'],[171,'1.71 s|1,71 с|1.71 秒'],[232,'2.32 s|2,32 с|2.32 秒'],[371,'3.71 s|3,71 с|3.71 秒'],[520,'5.20 s|5,20 с|5.20 秒']];
 el('events').replaceChildren();
 marks=events.map(([k,t])=>{const b=make('button',el('events'),tr(t));b.title=sec(k/100);b.onclick=()=>jump(k);return {button:b,k}})
}
async function loadTrial(name,k){
 pause();const token=++ticket;const record=corpus.trials[name];
 el('scenario').value=name;
 el('play').disabled=true;el('note').textContent=tr('Reading packets…|Чтение пакетов…|正在读取消息…');
 try{
  const blob=new Blob([Uint8Array.from(atob(record.packets),c=>c.charCodeAt(0))],{type:'application/gzip'});
  if(globalThis.crypto?.subtle){
   const digest=await crypto.subtle.digest('SHA-256',await blob.arrayBuffer());
   const code=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
   if(code!==record.sha256)throw Error('Digest mismatch')
  }
  const str=await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).text();
  if(token!==ticket)return;
  const live=ids.map(()=>new Array(corpus.n));
  for(const raw of str.trimEnd().split('\n')){
   const m=JSON.parse(raw),i=ids.indexOf(m.device_id),n=m.pose_us/corpus.sample_us;
   if(!Number.isInteger(n)||n>=corpus.n||n<0||i<0||live[i][n]||m.schema!=='object-tracking/2')throw Error('Routing');
   if(m.status==='unavailable'&&[m.centre_m,m.xyzw,m.tip_m,m.axis,m.wall_xz_m].some(v=>v!==null))throw Error('Stale fields');
   live[i][n]=m
  }
  for(const [i,lane] of live.entries()){
   if(lane.filter(Boolean).length!==corpus.n)throw Error('Missing message');
   const current=lane.filter(m=>m.status==='current'),s=record.summary[ids[i]];
   if(current.length!==s.current||current.filter(m=>bad(errors(m))).length!==s.wrong)throw Error('Score mismatch')
  }
  chosen=name;timeline=live;
  if(resource)URL.revokeObjectURL(resource);
  resource=URL.createObjectURL(blob);
  el('save').href=resource;el('save').download=chosen+'-poses.jsonl.gz';
  el('hash').textContent='SHA-256   '+record.sha256;
  el('timeline').href=sub+'results/DP-001/'+name+'/timeline.csv';
  el('note').textContent=tr(trials[name][1]);
  el('idlabel').textContent='DP-001 · '+name;
  el('rerun').hidden=chosen!=='visits-first';
  el('play').disabled=false;
  tickMarks(live);setEvents(name);summary(record);views=buildViews();focus(k,true)
 }catch(e){
  if(token!==ticket)return;
  timeline=[];el('play').disabled=true;
  for(const id of ['space','wall','status','facts','timeplot','one','two','events','names','hash'])el(id).replaceChildren();
  el('note').textContent=tr('The stream could not be decoded. Use a browser with gzip support or the Python reader.|Запись не прочитана. Откройте её в браузере с поддержкой gzip или в Python.|无法解码记录。请使用支持 gzip 的浏览器或 Python 解码器。');
  el('save').removeAttribute('href');console.error(e)
 }
}
el('play').onclick=()=>{
 if(run){pause();return}
 if(idx===799)focus(0);base=idx;began=0;run=true;
 el('play').textContent=tr('Pause|Пауза|暂停');el('play').setAttribute('aria-pressed','true');
 frame=requestAnimationFrame(play)
};
el('turn').onclick=()=>{if(!timeline.length)return;mode=!mode;views=buildViews();focus(idx,true)};
el('compare').onchange=()=>focus(idx,true);
el('back').onclick=()=>jump(idx-1);el('ahead').onclick=()=>jump(idx+1);
el('cursor').oninput=()=>{pause();focus(Number(el('cursor').value))};
el('cursor').onchange=address;
el('scenario').onchange=()=>loadTrial(el('scenario').value,idx);
el('speed').onchange=()=>{base=idx;began=0};
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
function directory(){
 el('shelf').replaceChildren();
 const shelf=[
 ['IMU integration|Интегрирование IMU|IMU 积分','From specific force and angular rate to world velocity and tip position.|Переход от удельной силы и угловой скорости к скорости в комнате и координатам кончика.|从比力和角速度推算房间坐标系内的速度和尖端位置。',
  ['JupyterLab',sub+'notebooks/00-Index.ipynb'],['IMU',home+'?lang='+locale+'#imu']],
 ['Optical blackout|Потеря оптики|光学中断','The simulator uses fixed gains. The CSV contains independent error-state filter runs during a two-second blackout.|В симуляторе коэффициенты постоянны. В CSV записаны независимые прогоны фильтра ошибок при двухсекундном перекрытии.|模拟器采用固定增益。CSV 给出遮挡两秒时独立运行的误差状态滤波器结果。',
  ['Rust / WASM',home+'?lang='+locale+'#fusion'],['CSV',sub+'results/chain/draws.csv']],
 ['Simulated sensors|Модели датчиков|传感器仿真','MuJoCo scenes and the Rerun recording of OT-17 and OT-42 from 1.20 to 7.99 s.|Сцены MuJoCo и запись OT-17 и OT-42 в Rerun с 1,20 до 7,99 с.|MuJoCo 场景及 OT-17 和 OT-42 从 1.20 至 7.99 秒的 Rerun 记录。',
  ['MuJoCo',url+'Instrument%20gallery.md'],['Rerun',sub+'results/PL-002/rerun/pair.rrd']],
 ['Marker identity|Метки в кадре|标记识别','AprilTag decoding and pose error at overlapping image projections.|Чтение кода AprilTag и ошибка позы при наложении проекций.|投影重叠时的 AprilTag 解码和位姿误差。',
  ['OpenCV',sub+'experiments/markers/measure.py'],['AprilTag',url+'Trials/Optical%20code%20budget.md']],
 ['Room coordinates|Координаты комнаты|房间坐标','Four survey points define the transform. Another 27 measure its error across the simulated room.|Четыре точки задают привязку. Ещё 27 показывают её ошибку по объёму модели комнаты.|四个测量点确定变换，另 27 个点检验仿真房间中各处的误差。',
  [tr('Derivation|Вывод|推导'),url+'Methods/Check%20points.md'],['CSV',sub+'results/GR-001/expected.csv']],
 ['When to resume drawing|Возобновление штриха|恢复绘制','Wrong outputs and withheld time for a room alarm, a per-device alarm and a delay after optical return.|Ошибки и время без выдачи при общем сигнале, отдельном сигнале для каждого прибора и задержке после возврата оптики.|比较全室告警、单设备告警或光学恢复后等待带来的输出错误和暂停时长。',
  [tr('Policies|Правила|策略'),url+'Trials/One%20signal%20for%20two%20tools.md'],['CSV',sub+'results/GR-001/summary.csv']],
 ['Wi-Fi sensing|Измерения Wi-Fi|Wi-Fi 感知','False motion detections in an empty room and transfer between rooms.|Ложные обнаружения движения в пустой комнате и перенос детектора между помещениями.|空房间误报及不同房间之间的迁移效果。',
  [tr('Empty room|Пустая комната|空房间'),home+'?lang='+locale+'#quiet'],[tr('Studies|Статьи|论文'),url+'Evidence/Radio%20images.md']],
 ['Experiment files|Файлы опытов|实验文件','The research branch includes code, notebooks and output tables. Large datasets have separate download instructions.|В ветке research лежат код, блокноты и таблицы. Для крупных наборов данных приведены ссылки на загрузку.|research 分支包含代码、笔记本与结果表。大型数据集另有下载说明。',
  ['Obsidian',url+'Start%20Here.md'],[tr('Run|Запуск|运行'),sub+'README.md'],[tr('Data|Данные|数据'),sub+'DATA.md']]
];
shelf.forEach(([heading,body,...links])=>{
 const a=make('article',el('shelf'));
 make('h3',a,tr(heading));make('p',a,tr(body));const t=make('div',a,null,'links');
 for(const [title,href] of links){const s=make('a',t,title+' ↗');s.href=href}
});
}
localize();
mode=query.get('plan')==='1';el('compare').checked=query.get('truth')==='1';
const initialKey=Object.hasOwn(trials,query.get('trial'))?query.get('trial'):'visits-first';
const start=Number(query.get('k')??427);
if(embedded!=='fixture')loadTrial(initialKey,Number.isInteger(start)?start:427);
