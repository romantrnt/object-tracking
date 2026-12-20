const insideLab=(()=>{
 const dataS=@@CHAIN@@,by=id=>$(id),turns=Math.PI*2, ids=['mass','gyro','gravity','integrate','chain','replay','display'];
 let phase=.11,axisRun=false,turnRun=!matchMedia('(prefers-reduced-motion: reduce)').matches,run=false;
 let modeS=4,alt=5,wallMode=0,pulse=2,ax=100,seq=155,clock=performance.now(),shown=new Set();
 const fmt=(n,d=2)=>(Math.abs(n)<.5*10**(-d)?0:n).toFixed(d).replace('.',lang===1?',':'.');
 const mmS=n=>fmt(n)+tr(' mm| мм| 毫米'),sec=t=>fmt(t/100)+tr(' s| с| 秒');
 const violet=()=>night?'#c6b3ff':'#654895';
 const label=i=>dataS.names[i].split("|")[lang] || dataS.names[i];
 function status(i,s){by('readS'+i).textContent=s;by('sensor'+i).setAttribute('aria-label',s)}
 function baseS(id){
  const c=canvas(id),{g,w,h,line,txt}=c;
  const arrow=(a,b,col,sz=1.7)=>{
   if(Math.hypot(b[0]-a[0],b[1]-a[1])<.9)return;
   const u=Math.atan2(b[1]-a[1],b[0]-a[0]);
   line([a,b],col,sz);line([-.5,0,.5].map(k=>k?[b[0]-7*cos(u+k),b[1]-7*sin(u+k)]:b),col,sz)
  };
  function box(x,y,a,b,col,opacity=.1){
   g.save();g.globalAlpha=opacity;g.fillStyle=col;g.fillRect(x,y,a,b);g.restore()
  }
  const rect=(x,y,a,b,col)=>{box(x,y,a,b,col);line([[x,y],[x+a,y],[x+a,y+b],[x,y+b],[x,y]],col,1.4)};
  return {...c,box,arrow,rect}
 }
 function proof(){
  let a=val('pushS'),{w,h,g,line,txt,rect,arrow}=baseS('sensor0'),m=w/2,y=h*.53,b=w*.12,x=m-b-a*w*.018;
  by('pushSO').textContent=fmt(a,1)+' m/s²';
  group('pushKeys',a===0?1:a===-3?0:a===3?2:-1);
  arrow([m,y-101],[m+a*w*.062,y-101],M,2.4);txt('aₓ',m,y-112,M,16);
  rect(.05*w,y-82,.9*w,164,D);line([[m,y-75],[m,y+74]],D,.75,[3,4]);
  for(let side of [-1,1]){
   let end=m+side*w*.315;rect(end-3,y-42,6,84,G);
   let start=x+b+side*b;
   for(let dy of [-55,55]){
    let P=Array.from({length:17},(_,j)=>[start+(m+side*w*.425-start)*j/16,y+dy+(j===0||j===16?0:(j%2?5:-5))]);line(P,D,1.2)
   }
   line([[end,y+27],[start,y+27]],G,1,[3,2]);
   txt('C'+(side<0?'₁':'₂'),end,y+110,G,17)
  }
  rect(x,y-63,b*2,126,M);txt('m',x+b,y+6,M,21);
  status(0,(a===0?'C₁ = C₂':a>0?'C₁ > C₂':'C₁ < C₂')+'  ·  '+(a===0?tr('Equal gaps at constant speed.|При постоянной скорости зазоры равны.|匀速时两侧间隙相等。'):tr('Motion relative to the case is enlarged.|Смещение относительно корпуса увеличено.|相对于外壳的位移已放大。')))
 }
 function gyro(){
  let r=val('turnS'),{w,h,line,txt,rect,arrow,dot}=baseS('sensor1'),m=w*.5,y=h*.5;
  by('turnSO').textContent=fmt(r,0)+'°/s';
  by('goGy').textContent=turnRun?tr('Pause|Пауза|暂停'):tr('Oscillate|Колебания|振动');
  rect(.05*w,y-82,.9*w,164,D);line([[.08*w,y],[.92*w,y]],D,1,[4,4]);
  for(let sign of [-1,1]){
   let x=m+sign*w*(.21+.055*sin(phase)),v=sign*cos(phase);
   rect(x-w*.074,y-24,w*.148,48,M);
   arrow([x,y],[x+v*w*.113,y],M,2.6);
   arrow([x,y],[x,y+v*r/180*66],G,2.6)
  }
  dot([m,y],3,D);txt('Ωz  '+fmt(r,0)+'°/s',m,y-103,W,16);
  txt(tr('Drive|Колебания|驱动'),w*.25,y+110,M,15);txt(tr('Coriolis force|Сила Кориолиса|科里奥利力'),w*.72,y+110,G,15);
  status(1,tr('Turn in 10 ms|Поворот за 10 мс|10 毫秒转角')+'  '+fmt(r*.01)+'°')
 }
 function gravity(){
  let p=val('pitchS'),e=val('errS'),s=k=>rust.strapdown(k,.5,p,e,0,0,0),{w,h,line,arrow,txt,dot}=baseS('sensor2');
  by('pitchSO').textContent=p+'°';by('errSO').textContent=fmt(e,1)+'°';group('zeroS',e===0?0:e===1?1:-1);
  let u=w/2,v=h*.53,d=Math.min(h*.35,w*.32),a=p*Math.PI/180,proj=(x,y)=>[u+d*(x*cos(a)-y*sin(a)),v-d*(x*sin(a)+y*cos(a))];
  line([[u-d*1.36,v],[u+d*1.36,v]],grid,1.6);line([[u,v-d*1.25],[u,v+d*1.2]],grid,1.6);
  line([[-.86,-.12],[.86,-.12],[.86,.12],[-.86,.12],[-.86,-.12]].map(z=>proj(...z)),M,1.5,[],night?'#172d3e':'#edf5fc');
  arrow([u,v],proj(1.08,0),M);arrow([u,v],proj(0,1.08),M);
  for(const [lab,x,y] of [['X',1.22,0],['Z',0,1.22]]){const xy=proj(x,y);txt(lab,xy[0],xy[1]+4,M,14)}
  const a1=proj(s(0)/9.80665,0);line([[u,v],a1,[u,v-d]],G,2,[4,3]);arrow([u,v],[u,v-d],B,2.6);arrow([u,v],[u,v+d],R,2.6);dot([u,v],4,W);
  txt('f',u-13,v-d+8,B,18);txt('g',u+12,v+d,R,18);
  status(2,'fₓ '+fmt(s(0))+'  ·  fz '+fmt(s(1))+'  ·  aₓ '+fmt(s(2),3)+' m/s². '+tr('Drift in 0.5 s|Уход за 0,5 с|0.5 秒漂移')+'  '+mmS(Math.abs(s(5))*1000))
 }
 function integrate(){
  const t=val('atS'),b=val('biasS'),z=val('misS'),v=val('speedS'),s=(k,j)=>rust.strapdown(k,j/100,0,z,b,pulse,v);
  for(const [id,t] of [['atS',sec(val('atS'))],['speedS',fmt(v,1)+' m/s'],['biasS',fmt(b)+' m/s²'],['misS',fmt(z,1)+'°']])by(id+'O').textContent=t;
  group('motionS',pulse?0:v===0?1:2);
  by('goAx').textContent=axisRun?tr('Pause|Пауза|暂停'):tr('Play|Пуск|开始');
  const {w,h,line,dot,txt}=baseS('sensor3'),X=j=>47+j*(w-61)/200;
  for(let j=0;j<3;j++){
   const top=7+j*(h-29)/3,bt=top+(h-29)/3-14,key=[2,4,5][j];
   const values=k=>Array.from({length:201},(_,i)=>s(k,i)),a=values(key),ref=values(6+j);
   const lo=Math.min(-.08,...a,...ref),hi=Math.max(.1,...a,...ref),Y=n=>bt-(bt-top)*(n-lo)/(hi-lo);
   txt(['a','v','x'][j],10,top+16,W,17);txt(fmt(hi,1),40,top+9,D,11,'right');txt(fmt(lo,1),40,bt,D,11,'right');
   line([[X(0),Y(0)],[X(200),Y(0)]],D,.8);
   for(let k of [50,150,t])line([[X(k),top],[X(k),bt]],k===t?W:grid,1);
   line(ref.map((n,i)=>[X(i),Y(n)]),G,3,[4,4]);line(a.map((n,i)=>[X(i),Y(n)]),M,1.7);dot([X(t),Y(a[t])],3.8,M)
  }
  for(let k of [0,50,100,150,200])txt(fmt(k/100,1),X(k),h-11,D,12);
  status(3,'a = '+fmt(s(2,t))+' m/s²   ·   v = '+fmt(s(4,t))+' m/s   ·   x = '+fmt(s(5,t))+' m.  '+tr('Position error|Ошибка положения|位置误差')+' '+mmS(1000*Math.abs(s(5,t)-s(8,t))))
 }
 const A=dataS.series,T=dataS.truth,now=()=>val('timeS')-1;
 function pick(i){
  modeS=i;alt=[4,4,4,4,5,4,7,6][i];run=false;group('modesS',i);sequence();tableS()
 }
 function cursorS(k){
  seq=Math.max(1,Math.min(420,k));by('timeS').value=Math.round(seq);sequence()
 }
 function packets(){
  const {w,h,line,box,dot,txt}=baseS('sensor4'),i=now(),row=A[modeS][i];
  const first=Math.min(390,Math.max(0,i-20)),x=j=>78+(j-first)*(w-92)/29;
  const t=i+1;
  const colors=[D,M,B,violet()],steps=[0,1,2,5],gaps=[1,2,4,10],rows=['IMU','IR','Lighthouse','UWB'];
  const X=x(i);
  box(X,22,w-11-X,h-52,D,.045);
  for(let n=0;n<4;n++){
   const y=43+n*(h-96)/3,c=colors[n];
   txt(rows[n],2,y-5,c,13,'left');txt((100/gaps[n])+' Hz',2,y+12,D,11,'left');
   line([[x(first),y],[x(first+29),y]],grid,1);
   for(let j=first;j<=first+29;j++){
    if(j+1<=steps[n]||(j+1-steps[n])%gaps[n])continue;
    const active=!n||(A[modeS][j][1]&(1<<(n-1)));
    if(!active){line([[x(j)-2,y-2],[x(j)+2,y+2]],D,.7);line([[x(j)-2,y+2],[x(j)+2,y-2]],D,.7);continue}
    if(j===i&&n){line([[x(j-steps[n]),y-12],[x(j),y-12],[x(j),y]],c,1.2);dot([x(j-steps[n]),y-12],2.4,c)}
    dot([x(j),y],i===j?4.5:n?2.8:1.65,j>i?grid:c)
   }
  }
  line([[X,20],[X,h-29]],W,1,[2,3]);
  txt(sec(t),Math.min(w-30,Math.max(90,X)),14,W,14);
  txt(sec(first+1),x(first),h-7,D,12);txt(sec(first+30),w-3,h-7,D,12,'right');
  by('rawS').textContent='f = ('+T[i].slice(7,10).map(x=>fmt(x)).join(' · ')+') m/s²     ω = ('+T[i].slice(10,13).map(x=>fmt(x)).join(' · ')+') rad/s';
  const arrivals=steps.map((k,n)=>!n||row[1]&(1<<(n-1))?rows[n]+(n?' '+sec(t-k):''):'').filter(Boolean).join(' · ');
  status(4,tr('Received now|Пришло сейчас|当前收到')+'  '+arrivals+(row[1]&4?' · '+tr('Discarded|Отклонено|拒绝')+' '+row[2]+'/9':''))
 }
 function room(){
  const {w,h,line,txt,dot,arrow,box}=baseS('roomS'),i=now(),s=A[modeS][i],r=T[i];
  const m=w/2,top=38,b=h-30,K=Math.min((w-24)/8,(b-top)/6.5),P=(x,y)=>[m+K*(x-5),top+K*(10-y)];
  let o=P(s[8],s[9]),a=P(s[11],10),truth=P(r[3],10),c=P(s[8]-.18*s[15],s[9]-.18*s[16]);
  line([P(1,10),P(9,10)],W,1.5);txt(tr('Wall · top view|Стена · вид сверху|墙面 · 俯视'),m,17,D,15);
  for(let x=2;x<=8;x++)line([P(x,9.9),P(x,10.1)],D,1);
  for(let y=5;y<10;y++)line([P(1,y),P(9,y)],grid,.7);
  const gap=i>=149&&i<349,black=gap&&modeS>2;
  if(black)box(m-1.35*K,c[1]-.8*K,K*2.7,K*1.6,D,.11);
  for(let side of [-1,1]){
   let node=P(5+side*3.8,5),cc=side<0?M:B,active=!gap||modeS===0||(side<0?modeS===1:modeS===2);
   if(active)arrow(...(side<0?[o,node]:[node,o]),cc,1.1);
   else line([o,node],grid,1,[4,4]);
   dot(node,4,active?cc:D);txt(side<0?'IR':'LH',node[0],node[1]+19,active?cc:D,13)
  }
  if(gap&&modeS>=4){
   const ant=P(s[8]-.26*s[15],s[9]-.26*s[16]);
   for(let x of [1.8,8.2]){let u=P(x,8);line([u,ant],violet(),1,[3,4]);dot(u,3.4,violet())}
   txt('UWB',m,top+K*2,violet(),14)
  }
  line(T.slice(Math.max(i-80,0),i+1).map(t=>P(t[0],t[1])),D,1,[3,2]);
  line([o,a],G,1.8);line([P(r[0],r[1]),truth],D,1,[3,3]);dot(truth,5,D);dot(a,3,G);
  line([P(s[8]-.37*s[15],s[9]-.37*s[16]),o],M,6);dot(c,3,W);dot(o,3.4,G);
  txt('IMU',m,h-9,M,14);
  by('poseS').textContent='P = ('+s.slice(8,11).map(n=>fmt(n,3)).join(' · ')+') m.  '+tr('Tip error|Ошибка кончика|尖端误差')+' '+mmS(s[3]);
  by('roomS').setAttribute('aria-label',by('poseS').textContent)
 }
 function chart(id,u,v,cu,cv,threshold){
  const {w,h,line,txt,dot,box}=baseS(id),hi=Math.ceil(Math.max(threshold?22:1,...u,...v)/10)*10;
  const X=i=>39+i*(w-51)/419,Y=y=>h-31-(h-57)*y/hi,i=now();
  box(X(149),26,X(349)-X(149),h-57,D,.085);txt('mm',16,13,D,12);
  for(let k=0;k<=4;k++){let val=hi*k/4,y=Y(val);line([[39,y],[w-12,y]],grid,.9);txt(fmt(val,val%1?1:0),34,y+4,D,11,'right')}
  if(threshold)line([[39,Y(20)],[w-12,Y(20)]],R,1.2,[4,3]);
  for(let t of [1,100,200,300,400])txt(fmt(t/100,t===1?2:0),X(t-1),h-10,D,12);
  for(const [vals,col] of [[v,cv],[u,cu]]){line(vals.map((y,j)=>[X(j),Y(y)]),col,1.6);dot([X(i),Y(vals[i])],4,col)}
  line([[X(i),26],[X(i),h-31]],W,1);txt(sec(i+1),Math.min(w-31,Math.max(52,X(i))),15,W,13)
 }
 function compare(){
  chart('sensor5',A[modeS].map(r=>r[3]),A[alt].map(r=>r[3]),M,G,true);
  by('traceS').textContent=tr('Blue · |Синим · |蓝色 · ')+label(modeS)+tr('   /   Ochre · |   /   Охрой · |   /   赭色 · ')+label(alt);
  status(5,'● '+label(modeS)+' '+mmS(A[modeS][now()][3])+'   ·   ○ '+label(alt)+' '+mmS(A[alt][now()][3]));
  group('otherS',[3,4,5,7].indexOf(alt))
 }
 function wall(){
  const i=now(),s=A[modeS][i],r=T[i];
  if(wallMode)chart('sensor6',A[modeS].map(t=>t[6]),A[modeS].map(t=>t[5]),M,G,false);
  else{
   const {w,h,line,txt,dot,box}=baseS('sensor6'),m=w/2,n=h/2,K=Math.min((w-26)/4.7,(h-36)/2.5);
   const P=(x,y)=>[m+K*(x-5),n-K*(y-1.5)];
   for(let x=3;x<=7;x++)line([P(x,.4),P(x,2.6)],grid,1);
   for(let y=.5;y<=2.5;y+=.5)line([P(3,y),P(7,y)],grid,1);
   line(T.slice(0,420).map(r=>P(r[5],r[6])),grid,1.6);
   line(T.slice(Math.max(0,i-40),i+1).map(r=>P(r[5],r[6])),D,1.2);
   const center=P(r[5],r[6]),pred=P(s[13],s[14]),hold=P(s[11],s[12]);
   dot(center,5.5,W);dot(hold,3.6,G);dot(pred,2.5,M);
   const a=Math.max(s[5],s[6],30)*1.25,b=center[0]>m?64:w-64;
   box(b-56,n-54,112,108,night?'#171717':'#fff',.97);
   line([[b-52,n],[b+52,n]],D,.7);line([[b,n-50],[b,n+50]],D,.7);
   for(const [v,c] of [[hold,G],[pred,M]]){
    const q=[b+(v[0]-center[0])*50000/K/a,n+(v[1]-center[1])*50000/K/a];
    line([[b,n],q],c,1.7);dot(q,3.5,c)
   }
   dot([b,n],2.6,W);txt('±'+Math.round(a)+' mm',b,n+69,D,12);
   txt(tr('Target at|Цель на|目标时刻')+' '+sec(i+4),m,16,W,14);
   txt(tr('Local error around the target|Врезка — ошибка вокруг цели|插图为目标附近误差'),m,h-7,D,12)
  }
  by('targetS').textContent=label(modeS)+' · '+sec(i+1)+' → '+sec(i+4);
  status(6,tr('Ochre · |Охрой · |赭色 · ')+tr('Hold|Без прогноза|保持')+' '+mmS(s[5])+'  ·  '+tr('Blue · Prediction|Синим · Прогноз|蓝色 · 预测')+' '+mmS(s[6]));
  group('wallS',wallMode)
 }
 function sequence(){
  by('timeSO').textContent=sec(now()+1);
  for(let id of ['resetGy','resetAx','resetSeq','resetWall'])by(id).setAttribute('aria-label',tr('Reset|Сначала|重置'));
  for(let id of ['goSeq','goWall'])by(id).textContent=run?tr('Pause|Пауза|暂停'):tr('Play|Пуск|播放');
  by('modelS').textContent=label(modeS)+' · '+tr([
   'Both optical paths remain open.|Оба оптических пути открыты.|两条光路保持可见。',
   'Only cameras see the LEDs.|Виден только свет диодов.|仅相机看得到标记。',
   'Only the tracker sees the sweep.|Трекер видит развёртку, диоды закрыты.|跟踪器仍能接收扫描。',
   'No external fix in the gap.|В паузе нет внешних поправок.|遮挡期间无外部校正。',
   'Ranging during loss. Replay at capture time.|В паузе работают дальности. Пересчёт от замера.|遮挡时测距，按采样时刻重放。',
   'Same packets. All external corrections applied late.|Те же пакеты. Все внешние поправки внесены с опозданием.|相同数据包，所有外部校正均按到达时刻处理。',
   'N1 and N5 read 450 mm too far.|N1 и N5 завышают расстояния на 450 мм.|N1 和 N5 多报 450 毫米。',
   'Same bias. Test each range against the prediction.|То же смещение. Каждую дальность сверяем с прогнозом.|同样的偏差，逐一对比预测距离。'][modeS]);
  if(!run||shown.has('chain')){packets();room()}
  if(!run||shown.has('replay'))compare();
  if(!run||shown.has('display'))wall()
 }
 function tableS(){
  let panel=by('outTable');panel.replaceChildren();
  for(let j=-1;j<8;j++){
   let el=document.createElement(j<0?'div':'button'),row=dataS.summary[dataS.modes[j]];
   let cells=j<0?tr('Input,Tip,Pass,Hold,Predict|Вход,Кончик,Зачёт,Без прогн.,Прогноз|输入,尖端,通过,保持,预测').split(','):[label(j),fmt(row.median[0]),row.passes+'/32',fmt(row.median[2]),fmt(row.median[3])];
   cells.forEach(t=>{const s=document.createElement('span');s.textContent=t;el.append(s)});
   if(j>=0){el.setAttribute('aria-pressed',modeS===j);el.onclick=()=>{pick(j);cursorS(155);location.hash='chain'}}
   panel.append(el)
  }
 }
 function bind(id,fn){all('#'+id+' button').forEach((b,k)=>b.onclick=()=>fn(k))}
 bind('modesS',pick);
 bind('otherS',k=>{alt=[3,4,5,7][k];compare()});
 bind('wallS',k=>{wallMode=k;wall()});
 bind('pushKeys',k=>{by('pushS').value=3*k-3;proof()});
 bind('zeroS',k=>{by('errS').value=k;gravity()});
 bind('motionS',k=>{pulse=k?0:2;by('speedS').value=k===2?1:0;by('misS').value=by('biasS').value=0;integrate()});
 bind('stepS',k=>{run=false;cursorS(val('timeS')+(k?1:-1))});
 bind('stopsS',k=>{run=false;const ys=A[modeS].slice(149,349).map(t=>t[3]);cursorS([140,155,150+ys.indexOf(Math.max(...ys)),351,354][k])});
 by('pushS').oninput=proof;by('turnS').oninput=gyro;
 by('pitchS').oninput=by('errS').oninput=gravity;
 for(const k of ['biasS','misS','speedS','atS'])by(k).oninput=()=>{axisRun=false;ax=val('atS');integrate()};
 by('timeS').oninput=()=>{run=false;cursorS(val('timeS'))};
 by('goGy').onclick=()=>{turnRun=!turnRun;gyro()};
 by('resetGy').onclick=()=>{turnRun=false;phase=0;by('turnS').value=90;gyro()};
 by('goAx').onclick=()=>{if(ax>=200)ax=0;axisRun=!axisRun;integrate()};
 by('resetAx').onclick=()=>{axisRun=false;ax=0;by('atS').value=0;integrate()};
 by('goSeq').onclick=by('goWall').onclick=()=>{if(seq>=420)seq=1;run=!run;sequence()};
 by('resetSeq').onclick=by('resetWall').onclick=()=>{run=false;cursorS(1)};
 for(let id of ['sensor5','sensor6'])by(id).onclick=e=>{
  if(id==='sensor6'&&!wallMode)return;
  let rect=by(id).getBoundingClientRect();run=false;cursorS(1+419*(e.clientX-rect.left-39)/(rect.width-51))
 };
 by('saveS').onclick=()=>{
  let rows=[[...dataS.fields,...dataS.ref],...A[modeS].map((s,i)=>[...s,...T[i]])];
  let u=URL.createObjectURL(new Blob([rows.map(x=>x.join(',')).join('\n')+'\n'],{type:'text/csv'})),l=document.createElement('a');
  l.href=u;l.download='chain-'+dataS.modes[modeS]+'.csv';l.click();setTimeout(()=>URL.revokeObjectURL(u),3000)
 };
 const observe=new IntersectionObserver(entries=>{for(let e of entries){const id=e.target.id;if(e.isIntersecting)shown.add(id);else shown.delete(id)}if(shown.size)sequence()});
 ids.forEach(k=>observe.observe(by(k)));
 function tick(t){
  let dt=Math.min(.06,(t-clock)*.001);clock=t;
  if(shown.has('gyro')&&turnRun){phase+=4.4*dt;gyro()}
  if(shown.has('integrate')&&axisRun){ax=Math.min(200,ax+42*dt);axisRun=ax<200;by('atS').value=Math.round(ax);integrate()}
  if(run&&['chain','replay','display'].some(k=>shown.has(k))){if(seq+55*dt>=420)run=false;cursorS(seq+55*dt)}
  requestAnimationFrame(tick)
 }
 requestAnimationFrame(tick);
 return {draw(){proof();gyro();gravity();integrate();group('modesS',modeS);tableS();let flag=run;sequence();if(flag){packets();room();compare();wall()}}}
})();
