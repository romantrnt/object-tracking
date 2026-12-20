let lang=0,frozen=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,frame=1750,rate=1,data,yaw=.49,tilt=.46,zoom=1;
const tr=s=>s.split('|')[lang], mm=n=>n.toFixed(1)+tr(' mm| мм| 毫米'),sin=Math.sin,cos=Math.cos;
let badges=[],mode=0,ob=0,off=0,view=0,chosen=0,total,drag=null,proj,cache='',pending=false;
const corner=[[.6,.6],[9.4,.6],[9.4,9.4],[.6,9.4]],nodes=[...corner.map(a=>[...a,2.75]),...corner.map(a=>[...a,.65]),[5,5,2.9]];
const settings={manual:[['px','X',.2,9.8,.05,5],['py','Y',.2,9.8,.05,4],['pz','Z',.1,2.95,.05,1.5],['az','ψ',-65,65,1,16],['el','θ',-35,35,1,3],['bank','φ',-180,180,1,0]],obparams:[['bx','X',.2,9.8,.05,5],['by','Y',.2,9.8,.05,3.4],['bw','Width|Ширина|宽度',.3,10,.1,6],['bh','Height|Высота|高度',.2,3,.05,2.4]],signals:[['start','Start|Начало|开始',0,10.9,.1,4],['length','Duration|Длина|时长',.05,8,.05,2],['lag','UWB (ms)',0,200,2,48],['drift','IMU ×',0,4,.1,1],['noise','Noise ×|Шум ×|噪声 ×',0,6,.1,1]]};
for(let [key,opts] of Object.entries(settings))$(key).innerHTML=opts.map(([id,l,min,max,step,v])=>'<label><span>'+l+'</span><input type=range id="'+id+'" min="'+min+'" max="'+max+'" value="'+v+'" step="'+step+'"><output id="'+id+'O"></output></label>').join('');
$('mounts').innerHTML=nodes.map((_,i)=>'<button>N'+(i+1)+'</button>').join('');
const items=all('h1,h2,h3,p,a,summary,button,span,i,strong,option').filter(el=>!el.children.length&&el.textContent.includes('|')).map(el=>[el,el.textContent.split('|')]);
const val=k=>+$(k).value,barrierParams=()=>['bx','by','bw','bh'].map(val),unit=Math.PI/180;
function translate(i){lang=[0,1,2].includes(i)?i:0;i=lang;try{localStorage.setItem('otLanguage',i)}catch{}document.documentElement.lang=['en','ru','zh'][i];document.title='Object Tracking · '+tr('Tracking through occlusion|Трекинг за преградой|遮挡下的空间跟踪');items.forEach(([e,t])=>e.textContent=t[i]);$('flag').innerHTML=icons[i];$('flag').title=['Русский','中文','English'][i];$('flag').setAttribute('aria-label',$('flag').title);$('pdf').href='Object-Tracking-'+['EN','RU','ZH'][i]+'.pdf';all('[data-page]').forEach(a=>a.href=$('pdf').getAttribute('href')+'#page='+a.dataset.page);$('theme').title=night?tr('Light|Светлая|浅色'):tr('Dark|Тёмная|深色');$('theme').setAttribute('aria-label',$('theme').title);cache='';update();diagrams();paint()}
$('flag').onclick=()=>{
 const next=(lang+1)%3, u=new URL(location.href);
 translate(next);
 u.searchParams.set('lang',['en','ru','zh'][next]);
 if(u.searchParams.has('scene'))u.searchParams.set('scene',u.searchParams.get('scene').replace(/^[012]_/ ,next+'_'));
 try{history.replaceState(null,'',u.href)}catch{}
};
function contents(open){
 $('toc').setAttribute('aria-expanded',String(open));
 $('chapters').classList.toggle('open',open)
}
$('toc').onclick=()=>contents($('toc').getAttribute('aria-expanded')!=='true');
$('chapters').onclick=()=>contents(false);
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&$('toc').getAttribute('aria-expanded')==='true'){
  contents(false);$('toc').focus()
 }
});
function group(key,i){all('#'+key+' button').forEach((b,k)=>b.setAttribute('aria-pressed',i===k))}
function tab(i){group('sections',i);all('.pane').forEach((e,k)=>e.hidden=k!==i);render()}
function wire(key,fn){all('#'+key+' button').forEach((b,i)=>b.onclick=()=>fn(i))}
let plateID='';
function mountDetails(seen,mask){
 const j=chosen,disabled=!!(off&1<<j),clear=!!(seen&1<<j),stamp=[j,lang,disabled,clear,mask].join(':');
 if(stamp===plateID)return;plateID=stamp;
 const [x,y,z]=nodes[j],high=j<4,ceiling=j===8;
 const where=ceiling?tr('Ceiling centre|Центр потолка|天花板中央'):high?tr('Upper corner|Верхний угол|上层墙角'):tr('Low corner|Нижний угол|下层墙角');
 const aim=ceiling?tr('Straight down|Вертикально вниз|垂直向下'):high?tr('Down towards centre|Вниз к центру|斜向下对准中心'):tr('Up towards centre|Вверх к центру|斜向上对准中心');
 let slot=0, p=$('mountCard'), html='<h3>N'+(j+1)+' · '+where+'</h3><div class="xyz">X '+x.toFixed(2)+'　Y '+y.toFixed(2)+'　Z '+z.toFixed(2)+' m</div><p>'+aim+'</p>';
 let interrupted=tr('Input off|Нет данных|无信号'),block=tr('Occluded|Перекрыто|遮挡'),power=tr('Off|Выключено|已关闭'),ready=tr('Available|Доступно|可用');
 function row(label,role,state){
   html+='<div class="device"><b class="k'+parts(j)[slot++]+'">'+label+'</b><small class="'+(state===ready?'ok':state===power||state===block||state===interrupted?'red':'')+'">'+state+'</small><span>'+role+'</span></div>'
 }
 function path(bit){return disabled?power:!clear&&bit!==4?block:mask&bit?interrupted:ready}
 row(tr('IR camera|ИК-камера|红外相机'),tr('One synchronized view of the LED pattern.|Один синхронный ракурс группы диодов.|发光点阵列的一个同步视角。'),path(1));
 row(tr('UWB anchor|Якорь UWB|UWB 锚点'),tr('Fixed reference for radio ranging.|Опорная точка радиодальномера.|无线测距的固定参考点。'),path(4));
 if(high)row('Valve 2.0',j%2===0?tr('Diagonal pair N1 and N3. Used in both layouts.|Диагональная пара N1 и N3. Входит в обе конфигурации.|对角基站 N1 和 N3，两种配置均有。'):tr('Second diagonal of the four-station layout.|Вторая диагональ схемы из четырёх баз.|四基站配置的另一条对角线。'),path(2));
 else row('Orbbec Femto Mega',ceiling?tr('Example of a top-down depth view.|Пример измерения глубины сверху.|俯视深度观测示例。'):tr('Low depth view for comparison with N9.|Нижний ракурс глубины для сравнения с N9.|可与 N9 对比的低位深度视角。'),tr('Optional|Опция|可选'));
 if(ceiling)row('Sync',tr('Timing for coded IR emitters.|Синхронизация кодированных ИК-меток.|同步编码红外标记。'),tr('Reference|Опорный|参考'));
 p.innerHTML=html;
 $('power').textContent=(disabled?tr('Enable|Включить|启用'):tr('Disable|Выключить|关闭'))+' N'+(j+1);
 group('picker',j)
}
$('picker').innerHTML=nodes.map((_,i)=>'<button>N'+(i+1)+'</button>').join('');
wire('picker',i=>{chosen=i;cache='';render()});
$('power').onclick=()=>{off^=1<<chosen;model()};


sharing();opticsControl();wire('sections',tab);wire('motion',i=>{mode=i;playing=i!==3;model()});wire('cam',i=>{view=i;zoom=1;yaw=.49;tilt=.46;update()});
wire('obstacles',i=>{ob=i;$('bw').value=i===2?.9:6;$('bh').value=i===2?1.85:2.4;if(view===2)view=0;model()});
wire('mounts',i=>{off^=1<<i;chosen=i;model()});
wire('freezes',i=>{frozen^=1<<i;frame=Math.max(0,val('start')*500-100);playing=true;model()});
$('studyGap').onclick=()=>{$('clear').click();$('hide').click();$('room').scrollIntoView()};
$('studyRadio').onclick=()=>{$('clear').click();off=504;chosen=8;tab(3);model();$('room').scrollIntoView()};
function queue(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;model()})}}
for(let [key,opts] of Object.entries(settings))for(let [id] of opts)$(id).oninput=()=>{if(id==='start'||id==='length')frame=Math.min(6000,500*(val('start')+.05));queue()};
$('clear').onclick=()=>{radioHz=20;$('length').max=12;for(let opts of Object.values(settings))for(let [id] of opts)$(id).value=$(id).defaultValue;covered=layer=chosen=ob=off=frozen=mode=view=0;zoom=1;yaw=.49;tilt=.46;frame=1750;rate=1;playing=true;model()};
$('hide').onclick=()=>{frozen=3;$('length').max=12;$('start').value=4;$('length').value=2;frame=1900;playing=true;tab(1);model()};
function model(){
 $("start").max=11.9;$("length").max=(12-val("start")).toFixed(1);
 const args=[frozen,val('lag'),mode,off,ob,...barrierParams(),Math.round(val('start')*1000),Math.round((val('start')+val('length'))*1000),val('drift'),val('noise'),val('px'),val('py'),val('pz'),val('az')*unit,val('el')*unit,val('bank')*unit,0];
 const ptr=rust.lab_with_rate(...args,covered,radioHz);
 data=new Float64Array(rust.memory.buffer,ptr,120020).slice();rust.release(ptr);
 collectFusion(args);total=measure(data);focusMode=0;cache='';update()
}
function update(){
 for(let [id] of Object.values(settings).flat())$(id+'O').textContent=val(id)+(['start','length'].includes(id)?' s':['az','el','bank'].includes(id)?'°':'');

 $('manual').hidden=mode!==3;$('obparams').hidden=!ob;$('instructions').hidden=!!ob||mode===3;
 group('cam',view);group('motion',mode);group('obstacles',ob);
 all('#mounts button').forEach((b,i)=>b.setAttribute('aria-pressed',!(off&1<<i)));
 all('#freezes button').forEach((b,i)=>b.setAttribute('aria-pressed',!!(frozen&1<<i)));
 $('play').textContent=playing?tr('Pause|Пауза|暂停'):tr('Play|Пуск|播放');
 $('speed').textContent=rate+'×';$('view').textContent=zoom.toFixed(1)+'×';
 if(!total)return;
 $('trialPeak').textContent=mm(total.max);
 $('trialDrop').textContent=(100*total.drop/6001).toFixed(1)+'%';
 reportEvents();render()
}
const scene=$('scene'),clamp=(a,l,h)=>Math.max(l,Math.min(h,a));
function scale(q){zoom=clamp(q,.65,2.8);update()}
$('more').onclick=()=>scale(zoom+.2);$('less').onclick=()=>scale(zoom-.2);
$('view').onclick=()=>{yaw=.49;tilt=.46;scale(1)};
scene.onwheel=e=>{e.preventDefault();scale(zoom*Math.exp(-e.deltaY*.0008))};
scene.onpointerdown=e=>{
 let r=scene.getBoundingClientRect(),x=e.clientX-r.x,y=e.clientY-r.y;
 let pick=badges.find(b=>Math.abs(b.x-x)<b.w/2+3&&Math.abs(b.y-y)<b.h/2+5)||badges.find(b=>Math.hypot(b.source[0]-x,b.source[1]-y)<11);
 if(pick){chosen=pick.j;cache='';tab(3);return}
 scene.setPointerCapture(e.pointerId);let center=proj.pt([val('bx'),val('by'),val('bh')/2]);
 let tool=view===2?'none':ob&&Math.abs(y-center[1])<Math.max(30,proj.s*val('bh')*.6)&&Math.abs(x-center[0])<Math.max(30,proj.s*val('bw')*.45)?'b':mode===3||view===3?'p':'orbit';
 drag={tool,x:e.clientX,y:e.clientY,yaw,tilt,b:barrierParams(),p:[val('px'),val('py')],proj};
 if(view===3&&tool==='p'){mode=3;playing=false;tab(0);$('px').value=(x-r.width/2)/proj.s+5;$('py').value=5-(y-r.height/2)/proj.s;drag.p=[val('px'),val('py')];queue()}
};
scene.onpointermove=e=>{if(!drag)return;let dx=e.clientX-drag.x,dy=e.clientY-drag.y;
 if(drag.tool==='orbit'){view=0;group('cam',0);yaw=drag.yaw+dx*.009;tilt=clamp(drag.tilt+dy*.008,.1,1.56);render()}
 else if(drag.tool!=='none'){let k=drag.tool,{s,t,a}=drag.proj;$(k+'x').value=drag[k][0]+(dx*cos(a)+dy*sin(a)/sin(t))/s;$(k+'y').value=drag[k][1]+(dx*sin(a)-dy*cos(a)/sin(t))/s;queue()}};
scene.onlostpointercapture=()=>drag=null;
function seek(e){let r=$('chart').getBoundingClientRect();frame=clamp(Math.round(limits[0]+(e.clientX-r.x-42)/(r.width-64)*(limits[1]-limits[0])),...limits);playing=false;update()}
$('chart').onpointerdown=e=>{$('chart').setPointerCapture(e.pointerId);seek(e)};$('chart').onpointermove=e=>{if($('chart').hasPointerCapture(e.pointerId))seek(e)};
function screenP(w,h,a,t,s){
 return ([x,y,z])=>[w/2+s*((x-5)*cos(a)+(y-5)*sin(a)),h/2-s*(((y-5)*cos(a)-(x-5)*sin(a))*sin(t)+(z-1.5)*cos(t))]
}
function visibility(p){return rust.visible(...p.slice(0,3),ob,...barrierParams(),off)}
const pop=i=>i.toString(2).split('1').length-1;
function map(g,P,z){
 let b=barrierParams(),rgb=night?[97,179,243]:[39,110,177];
 for(let j=0;j<40;j++)for(let i=0;i<40;i++){
  let n=pop(rust.visible((i+.5)*.25,(j+.5)*.25,z,ob,...b,off)),[x,y]=P([i*.25,(j+1)*.25,0]),[x1,y1]=P([(i+1)*.25,j*.25,0]);
  g.fillStyle=n<2?'#da584d88':'rgba('+rgb+','+(.03+n*.065)+')';g.fillRect(x,y,x1-x+.3,y1-y+.3)
 }
}
function render(){
 if(!data)return;
 let n=Math.min(6000,Math.round(frame)),d=data.subarray(n*20,n*20+20),lost=d[18]>80,mask=d[19],seen=visibility(d),count=pop(seen);
 opticalState(seen,mask);$('seek').value=n;$('time').textContent=(n/500).toFixed(3)+' s';
 $('status').textContent=lost?tr('Output held|Вывод прерван|暂停输出'):mask?tr('Partial data|Часть данных|部分数据'):tr('Tracking|Отслеживание|跟踪中');$('status').style.color=lost?R:M;
 $('counts').textContent=count+'/9 '+tr('geometric views|по геометрии|几何可见')+'   ·   '+d[18]+' ms';
 $('err').textContent=mm(d[16]);$('miss').textContent=mm(d[17]);$('err').style.color=d[16]>20?R:M;
 $('hint').textContent=view===2?tr('Front elevation  ·  10 × 3 m|Вид на стену  ·  10 × 3 м|正视图  ·  10 × 3 米'):view===3?tr('Blue = more views. Tap to place the tip.|Синий — больше ракурсов. Нажми для установки точки.|蓝色代表更多视角，点击放置尖端。'):mode===3?tr('Drag the tip in XY|Перемещай точку по XY|拖动尖端调整 XY'):ob?tr('Drag the obstacle or orbit around it|Тяни преграду или вращай сцену|拖动遮挡物或旋转场景'):tr('Select a mount or drag to orbit  ·  10 × 10 × 3 m|Нажми на узел или тяни для поворота  ·  10 × 10 × 3 м|选择节点或拖动旋转  ·  10 × 10 × 3 米');
 const {w,h,g,line,dot,txt}=canvas('scene'),a=view===0?yaw:0,t=view===0?tilt:Math.PI/2,l=10*(Math.abs(cos(a))+Math.abs(sin(a))),s=zoom*Math.min((w-62)/l,(h-86)/(l*sin(t)+3*cos(t)));
 const P=view===2?([x,y,z])=>[w/2+(x-5)*zoom*(w-63)/10,h/2-(z-1.5)*zoom*(w-63)/10]:screenP(w,h,a,t,s);
 proj={pt:P,s,t,a};
 let tip=Array.from(d.slice(6,9)),q=P(tip),paper=night?'#090909':'#ffffff';
 const L=(ps,...args)=>line(ps.map(P),...args);
 const quad=(ps,col,fill)=>L([...ps,ps[0]],col,.9,[],fill);
 if(view!==2){
 quad([[0,0,0],[10,0,0],[10,10,0],[0,10,0]],D,night?'#14181a':'#f6f7f8');
 if(view===3)map(g,P,d[2]);
 for(let i=0;i<=10;i++){L([[i,0,0],[i,10,0]],grid,.9);L([[0,i,0],[10,i,0]],grid,.9)}
 if(!view){
 for(let x of [0,10])for(let y of [0,10])L([[x,y,0],[x,y,3]],D,.7,[2,5]);
 L([[0,10,3],[0,0,3],[10,0,3],[10,10,3]],D,.7,[2,5])
 }
 }
 if(view===0||view===2){
 quad([[0,10,0],[10,10,0],[10,10,3],[0,10,3]],D,night?'#142330':'#e8f1f8');
 for(let i=1;i<10;i++)L([[i,10,0],[i,10,3]],M+'39',.7);
 for(let i=1;i<3;i++)L([[0,10,i],[10,10,i]],M+'39',.7)
 }
 if(view!==2)for(let i=0;i<=10;i+=2){let [x,y]=P([i,0,0]);txt(i+'',x,y+16,D,12);if(i){let [u,v]=P([0,i,0]);txt(i+'',u-15,v+4,D,12)}}
 if(ob&&view!==2){
 let [x,y,b,h1]=barrierParams(),u=x-b/2,v=x+b/2,o=ob===2?.23:.035;
 quad([[u,y+o,0],[v,y+o,0],[v,y-o,0],[u,y-o,0]],R,R+'30');
 quad([[u,y-o,0],[v,y-o,0],[v,y-o,h1],[u,y-o,h1]],R,R+'24');
 quad([[u,y-o,h1],[v,y-o,h1],[v,y+o,h1],[u,y+o,h1]],R,R+'60');
 for(let i=0;i<b;i+=.19)L([[u+i,y-o,0],[u+i,y-o,h1]],R+'60',.7);
 dot(P([x,y,h1/2]),5,R)
 }
 const [blue,violet,green]=colors();
 const rf=layer===3||(layer===0&&(mask&3)===3);
 const radioLabel=(!rf||view===2)?'':mask&4?tr('UWB offline|UWB отключён|UWB 已停用'):
   tr('UWB · schematic links to powered anchors · |UWB · условные связи с включёнными якорями · |UWB · 通电锚点示意连线 · ')+pop(511&~off)+'/9';
 if($('rfView').textContent!==radioLabel)$('rfView').textContent=radioLabel;
 badges=[];if(view!==2)nodes.forEach((u,j)=>{
 let [x,y]=P(u),on=!(off&1<<j),active=!!(seen&1<<j),col=active?j<4?B:M:R;
 if(on){
   const pair=j<4&&layer===0, gap=pair?(j===chosen?4:2.7):0;
   const args=[j,d[0],d[1],d[2],ob,...barrierParams()],flow=(n%500)/500;
   if(rf&&!(mask&4)){
     // Links only. We do not model per-anchor RF propagation.
     const [a,b]=P(d),u=(n%250)/250,k=u<.5?2*u:2-2*u;
     line([[x,y],[a,b]],violet+(j===chosen?'db':'75'),j===chosen?1.8:1,[2,4]);
     dot([x+k*(a-x),y+k*(b-y)],j===chosen?3.2:2,violet);
   }
   if(j<4&&layer<2&&!(mask&2))ray(g,line,dot,[x,y],P(d),green,gap,true,rust.cut(...args),flow,j===chosen);
   if(layer!==3&&layer!==1&&!(mask&1))ray(g,line,dot,P(d),[x,y],blue,gap,false,rust.from_led(...args),flow,j===chosen);
   if(layer!==3&&!active&&mask%4===3&&!(covered===3)&&!(layer===1&&j>=4)){
    let f=rust.cut(...args),[X,Y]=P(u.map((v,i)=>v+f*(d[i]-v)));
    line([[X-4,Y-4],[X+4,Y+4]],R,2);line([[X-4,Y+4],[X+4,Y-4]],R,2)
   }
 }
 g.save();g.translate(x,y);g.rotate(Math.atan2(h/2-y,w/2-x));g.fillStyle=on?W:D;g.fillRect(-9,-5,12,10);g.fillStyle=on?col:D;g.fillRect(4,-4,4,8);g.restore();
 let label='N'+(j+1),tiny=w<530;

 let wid=tiny?62:w>=690?(j===8?157:143):j===8?108:96,ht=tiny?34:24;
 let xLabel=clamp(x+(j===8?wid*.65:x<w/2?-wid*.27:wid*.27),wid/2+2,w-wid/2-2);
 let v=clamp(y+(j<4?-23:j===8?32:24),ht/2+2,h-ht/2-3);
 for(let trial=0;trial<9;trial++){
   let collision=badges.find(b=>Math.abs(b.x-xLabel)<(wid+b.w)/2+3&&Math.abs(b.y-v)<ht+1);
   if(!collision)break;
   v=collision.y+(v<collision.y?-1:1)*(ht+2);
   if(v<ht/2||v>h-ht/2){v=clamp(y+(j<4?-23:24),ht/2+3,h-ht/2-3);xLabel=clamp(xLabel+(xLabel<w/2?1:-1)*(wid+2),wid/2+2,w-wid/2-2)}
 }
 badges.push({j,x:xLabel,y:v,w:wid,h:ht,label,on,col,source:[x,y]})
 });
 let ink=[],path=[];
 for(let i=Math.max(0,n-2250);i<=n;i+=4){
 let j=i*20;path.push(P(data.slice(j,j+3)));
 if(data[j+18]<=80&&data[j+14]>=0&&data[j+14]<=10&&data[j+15]>=0&&data[j+15]<=3)ink.push(P([data[j+14],10,data[j+15]]));else if(ink.length){line(ink,G,2.6);ink=[]}}
 if(view!==2)line(path,M+'8c',1.7);
 line(ink,G,2.6);
 let real=P([d[12],10,d[13]]),hit=P([d[14],10,d[15]]),inside=d[14]>=0&&d[14]<=10&&d[15]>=0&&d[15]<=3;
 if(!lost&&inside){if(view!==2)line([q,hit],G,1.8);dot(hit,6,G);dot(hit,2,paper)}
 if(view===2){let [x,y]=real;line([[x-9,y],[x+9,y]],M);line([[x,y-9],[x,y+9]],M);txt('H',x+15,y-10,W,16)}
 else{
 let dir=[sin(d[9])*cos(d[10]),cos(d[9])*cos(d[10]),sin(d[10])],back=P(tip.map((x,i)=>x-1.5*dir[i]));
 let [u,v]=P([d[0],d[1],0]);if(!view){line([[u,v],P(d)],M,1,[2,3]);dot([u,v],4,M)}
 g.save();g.translate(...q);g.rotate(Math.atan2(back[1]-q[1],back[0]-q[0]));let length=Math.max(14,Math.hypot(back[1]-q[1],back[0]-q[0]));
 line([[0,0],[9,-6],[length,-6],[length+4,0],[length,6],[9,6],[0,0]],W,1,[],W);
 line([[10,-3],[length-2,-3]],paper,1.6);line([[length*.65,-5],[length*.65,5]],M,3);
 dot([length*.32,4*cos(d[11])],2.6,G);g.restore();dot(q,5,M);
 let [x,y]=P(d);line([[x-8,y],[x,y-8],[x+8,y],[x,y+8],[x-8,y]],W,1.2);
 }
 for(let b of badges){
   let {x,y,w:width,h:height,j,label,on,col,source}=b;
   line([source,[x,y]],on?col:D,.75);
   labelParts(g,b,w,mask)
 }
 fusion(n);chart(n);mountDetails(seen,mask);details(d,seen,n)
}
function details(d,seen,n){
 let coords=(a)=>Array.from(a,k=>k.toFixed(3)).join('   '),dir=[sin(d[9])*cos(d[10]),cos(d[9])*cos(d[10]),sin(d[10])];
 if(!all('.pane')[2].hidden){
 const xyz=d.slice(6,9),center=xyz.map((x,i)=>x-.18*dir[i]);
 let quat=[9,10,11,12].map(i=>rust.pose(i,...center,...Array.from(d.slice(9,12),x=>x/unit),.18));
 $('telemetry').innerHTML=[['C',center],['P',xyz],['d',dir],['H',[d[14],10,d[15]]],['q',quat],['ψ θ φ',Array.from(d.slice(9,12),x=>x/unit)]].map(([l,v])=>'<div><i>'+l+'</i><output>'+coords(v)+'</output></div>').join('');
 let {w,h,line,dot,txt}=canvas('dial');
 [d[9],d[10],d[11]].forEach((k,i)=>{let cx=w/6+i*w/3,cy=h/2-9;line(Array.from({length:65},(_,j)=>[cx+28*cos(j*Math.PI/32),cy+28*sin(j*Math.PI/32)]),D,.8);line([[cx,cy],[cx+25*sin(k),cy-25*cos(k)]],[B,M,G][i],2);dot([cx,cy],2,W);txt((k/unit).toFixed(1)+'°',cx,h-3,W,13)})}
 if(cache===n)return;cache=n;
 let hardware=parts(chosen).map(k=>chip(k)).join('');
 let desc=off&1<<chosen?tr('Power off|Узел выключен|已关闭'):!(seen&1<<chosen)?tr('Blocked|Преграда|光路遮挡'):tr('Clear|Виден|可见');
 $('inspector').innerHTML='<b>N'+(chosen+1)+'</b> '+hardware+' <span>('+nodes[chosen].join(', ')+') m</span> <span>'+desc+' · '+Math.hypot(...nodes[chosen].map((v,i)=>v-d[i])).toFixed(2)+' m</span>';

 let {w,h,g,line,dot,txt}=canvas('plan'),P=screenP(w,h,0,Math.PI/2,(Math.min(w,h)-28)/10);
 map(g,P,d[2]);if(ob){let [x,y,b]=barrierParams();line([P([x-b/2,y,0]),P([x+b/2,y,0])],R,4)}
 let p=P(d);nodes.forEach((a,i)=>{let q=P(a);if(i===chosen)line([q,p],W,1.6,[3,3]);dot(q,i===chosen?7:4,(seen&1<<i)?B:D)});dot(p,6,W);dot(p,3,G);
 let rows=all('#sensorTable button');
 if(!rows.length){$('sensorTable').innerHTML=nodes.map((_,j)=>'<button><b>N'+(j+1)+'</b><i></i><output></output></button>').join('');wire('sensorTable',i=>{chosen=i;cache='';render()});rows=all('#sensorTable button')}
 let dist=0;
 nodes.forEach((u,j)=>{let r=rows[j],v=!!(seen&1<<j);if(!r.firstChild.dataset.built){r.firstChild.innerHTML='N'+(j+1)+'  '+parts(j).map(k=>chip(k,true)).join(' ');r.firstChild.dataset.built='1'}r.setAttribute('aria-pressed',chosen===j);r.children[1].textContent=(off&1<<j)?tr('Off|Отключён|关闭'):!v?tr('Blocked|Перекрыт|遮挡'):tr('Clear|Виден|可见');r.children[1].style.color=v?B:R;let l=Math.hypot(...u.map((x,i)=>x-d[i]));r.lastChild.textContent=l.toFixed(2)+' m';if(j===chosen)dist=l});
 let f=rust.cut(chosen,...d.slice(0,3),ob,...barrierParams());
 $('explain').textContent='N'+(chosen+1)+'  ·  '+(off&1<<chosen?tr('Disabled in Signals|Отключён в разделе «Сигналы»|节点已关闭'):f<1?tr('First obstacle at |До преграды |距遮挡物 ')+(f*dist).toFixed(2)+' m':tr('One-way radio time |Время полёта в одну сторону |单程传播时间 ')+(dist/299792458*1e9).toFixed(2)+' ns')
}
