// Compact datasets are generated from the same runs as the three printed editions.
const research=(()=>{
 const [t,s,r,f]=@@STUDIES@@;
 let mask=3,cell=[19,18],ceil=[2,3],at=[4,3];
 const groups={metricR:0,phaseR:1,setR:3,kindR:0,levelR:1,placeR:0,pickR:0,moveR:1,heightR:1,gapR:1,inputR:3,testR:1,peaksR:0,diagR:0,dgapR:1};
 const ranges=['pairR','waitR','seedR','instantR','timeR','turnR','alignR'];
 const num=(x,n=1)=>x.toFixed(n).replace('.',lang===1?',':'.'),ms=x=>num(x,Number.isInteger(x)?0:2)+tr(' ms| мс| 毫秒'),fmt=x=>num(x,2)+tr(' mm| мм| 毫米');
 const read=(i,txt)=>{const a=$('reading'+i);if(a.textContent!==txt)a.textContent=txt;$('figure'+i).setAttribute('aria-label',txt)};
 const output=(id,v)=>$(id+'V').textContent=v;
 const plots=Array.from({length:11},(_,i)=>'figure'+i);
 const cursors={};
 const RMM=()=>tr('mm|мм|毫米');
 function panel(i,title){
  const c=canvas(plots[i]);c.txt(title,c.w/2,18,W,c.w<390?13:15);return c
 }
 function axis(c,lo,hi,top,unit,n=4){
  const {w,h,line,txt}=c,X=x=>46+(w-68)*(x-lo)/(hi-lo),Y=y=>h-34-(h-78)*y/top;
  for(let i=0;i<=4;i++){const y=top*i/4;line([[46,Y(y)],[w-22,Y(y)]],grid);txt(num(y,top<5?2:top%4===0?0:1),40,Y(y)+4,D,12,'right')}
  for(let j=0;j<=n;j++){let v=lo+j*(hi-lo)/n;txt(num(v,(hi-lo)<20?2:0),X(v),h-12,D,12)}
  txt(unit,6,32,D,12,'left');return {X,Y}
 }
 function bars(i,title,rows,log=false){
  const c=panel(i,title),{w,h,txt,line,dot}=c,max=Math.max(...rows.map(q=>q[1])),scale=x=>log?Math.log1p(x):x;
  rows.forEach(([label,v,hue,disp],j)=>{
   const y=40+(h-53)*(j+.5)/rows.length,x=w<400?82:107,end=x+(w-x-78)*scale(v)/scale(max);
   txt(label,x-9,y+4,D,w<400?12:14,'right');line([[x,y],[w-68,y]],grid,1);
   line([[x,y],[end,y]],hue,3);dot([end,y],4,hue);txt(disp??num(v,2),w-4,y+4,hue,14,'right')
  })
 }
 function streams(){
  const met=groups.metricR,k=['tip','wall','angle'][met],title=[tr('Tip peak|Пик XYZ|尖端峰值'),tr('Plane peak|Пик на плоскости|平面峰值'),tr('Rotation peak|Пик угла|旋转峰值')][met];
  const unit=met===2?'°':' '+RMM(),chosen=t.masks[mask];
  all('#switchR button').forEach((a,i)=>a.setAttribute('aria-pressed',!!(mask&(1<<i))));
  const c=panel(0,title+' · '+unit.trim()),{w,h,g,txt,dot,line}=c;
  const x=i=>36+(w-48)*(i+.5)/16,y=i=>h-89-i*(h-136);
  const a=Math.max(...t.masks.map(q=>Math.log1p(q[k])));
  g.fillStyle=night?'#24394a':'#e5f1fb';g.fillRect(x(mask)-(w-48)/32,32,(w-48)/16,h-39);
  for(const q of t.masks){
   let u=x(q.mask),v=y(Math.log1p(q[k])/a);
   line([[u,y(0)],[u,v]],q.mask===mask?M:D,q.mask===mask?3:1.1);dot([u,v],q.mask===mask?5:3,q.mask===mask?M:D);
   for(let j=0;j<4;j++)dot([u,y(0)+18+j*17],3.4,(q.mask&(1<<j))?R:grid)
  }
  ;['IR','LH','UWB','IMU'].forEach((k,i)=>txt(k,29,y(0)+22+17*i,D,11,'right'));
  txt(num(chosen[k],met===2?3:1)+unit,Math.max(52,Math.min(w-50,x(mask))),y(Math.log1p(chosen[k])/a)-11,M,15);
  cursors[0]=(u,v)=>{mask=Math.max(0,Math.min(15,Math.floor((u-36)*16/(w-48))))};
  read(0,tr('Red means off. Height uses log(1 + error).|Красным отмечены отключения. Высота равна ln(1 + ошибка).|红点为已关闭，柱高按 ln(1 + 误差) 显示。')+' '+tr('Gap |Пауза |暂停 ')+ms(chosen.held)+' · '+tr('Peak during output |Пик XYZ при выводе |输出时尖端峰值 ')+fmt(chosen.shown))
 }
 function phases(){
  const {runs,duration,better,ties}=t.phases[groups.phaseR],j=val('pairR'),a=runs[j];
  output('pairR',ms(a.start));
  const c=panel(1,tr('Peak change with UWB|Изменение пика с UWB|加入无线后的峰值变化')+' · '+RMM()),{w,h,line,dot,txt}=c;
  const vals=runs.map(q=>q.withU-q.solo),top=Math.ceil(Math.max(...vals.map(Math.abs)));
  const x=i=>42+(w-60)*(i+.5)/33,y=z=>h/2-(h-95)*z/(2*top);
  for(const v of [-top,0,top]){txt(String(v),36,y(v)+4,D,12,'right');line([[42,y(v)],[w-12,y(v)]],v===0?D:grid)}
  vals.forEach((v,i)=>{const hue=v>0?R:v<0?M:D;line([[x(i),y(0)],[x(i),y(v)]],hue,i===j?4:1.3);dot([x(i),y(v)],i===j?5:2.4,hue)});
  txt('1 s',42,h-12,D,12,'left');txt(tr('Gap onset|Начало перекрытия|遮挡起点'),w/2,h-12,D,13);txt('8.872 s',w-10,h-12,D,12,'right');
  cursors[1]=u=>$('pairR').value=Math.floor((u-42)*33/(w-60));
  read(1,tr('Lower|Ниже|降低')+' '+better+' / 33 · '+tr('higher|выше|升高')+' '+(33-better-ties)+' · '+tr('ties|без изменений|不变')+' '+ties+'. IMU '+fmt(a.solo)+' → IMU + UWB '+fmt(a.withU))
 }
 function restart(){
  const j=val('waitR')-1,q=t.recovery[j],runs=t.phases[4].runs;
  output('waitR',String(j+1));
  const c=panel(2,tr('Time after return|Время после возврата|恢复后时间')+' · '+tr('ms|мс|毫秒')),{line,dot,txt}=c,{X,Y}=axis(c,0,32,200,RMM());
  line([[X(0),Y(20)],[X(32),Y(20)]],R,1,[4,4]);
  line([[X(q.ms),Y(0)],[X(q.ms),Y(200)]],D,1);
  for(const [key,hue] of [['wall',G],['tip',M]]){
   const pts=t.recovery.map(v=>[X(v.ms),Y(v[key])]);line(pts,hue,1.8);pts.forEach((p,k)=>dot(p,j===k?5:3,hue))
  }
  txt('XYZ',X(19),Y(173),M,14);txt(tr('Plane|Плоскость|平面'),X(26),Y(173),G,14);
  read(2,'+'+ms(q.ms)+' · XYZ '+fmt(q.tip)+' · '+tr('Plane|Плоскость|平面')+' '+fmt(q.wall)+'. '+tr('Tip over 20 mm at this update|Выход за 20 мм на этом обновлении|此次更新尖端超过 20 毫米')+' · '+runs.filter(v=>v.recovery[j].tip>20).length+' / 33')
 }
 function gridMap(i,n,title,values,cap,selected,set,marker,precision=1){
  const c=panel(i,title),{w,h,g,txt,line}=c,L=Math.floor(Math.min(h-70,w-52)),left=Math.floor((w-L)/2),top=32,step=L/n;
  const palette=['#eef6fc','#d2e7f6','#b0d1ea','#80b3d5','#4a89b9','#296494','#1a4977','#102e51'];
  const low=i===4?6:0;const col=v=>v<0?'#aaa':palette[Math.min(7,Math.floor(8*(v-low)/(cap-low)))];
  for(let j=0;j<n*n;j++){
   const x=left+j%n*step,y=top+Math.floor(j/n)*step,v=values[j];
   g.fillStyle=col(v);g.fillRect(x,y,step+.35,step+.35);
   if(n<10){
    g.strokeStyle=night?'#222':'#fff';g.setLineDash([]);g.lineWidth=.8;g.strokeRect(x,y,step,step);
    txt(num(v,precision),x+step/2,y+step/2+4,v>=(cap+low)/2?'white':'#152b40',n===5?13:step<29?9:10)
   }
  }
  if(marker)marker(c,left,top,L);
  g.lineWidth=2;g.strokeStyle='#d87514';g.setLineDash([]);g.strokeRect(left+selected[0]*step,top+selected[1]*step,step,step);
  for(let j=0;j<8;j++){g.fillStyle=palette[j];g.fillRect(left+j*L/8,top+L+9,L/8+1,6)}
  txt(String(low),left,top+L+30,D,12);txt(String((cap+low)/2),w/2,top+L+30,D,12);txt('≥ '+cap,left+L,top+L+30,D,12);
  cursors[i]=(u,v)=>{const x=Math.floor((u-left)/step),y=Math.floor((v-top)/step);if(x>=0&&x<n&&y>=0&&y<n)set([x,y])}
 }
 function map(){
  const a=s.layouts[groups.setR],k=['screen','open','range'][groups.kindR],slice=groups.levelR,radio=k==='range',z=s.z[slice],data=a.maps[k][slice],scale=radio?100:10;
  gridMap(3,40,radio?'UWB · PDOP':tr('Local RMS lower bound|Нижняя граница RMS|局部 RMS 下界')+' · '+RMM(),data.map(v=>v<0?v:v/scale),radio?12:12,cell,p=>cell=p,
    ({line,dot},x,y,l)=>{
     if(k==='screen')line([[x+l*.2,y+l*.66],[x+l*.8,y+l*.66]],'#ed982f',2,z>2.4?[3,3]:[]);
     for(let [u,v,height] of a.nodes){const p=[x+u*l/10,y+l*(1-v/10)];dot(p,5,'#fff');dot(p,3,height<1?'#884995':'#287349')}
    });
  const val=data[cell[0]+40*cell[1]],unit=radio?'':' '+RMM(),n=a.summary[k];
  read(3,'X '+num((cell[0]+.5)/4,3)+' · Y '+num(10-(cell[1]+.5)/4,3)+' → '+(val===-1?tr('screen|ширма|屏风'):val===-2?tr('singular|вырождение|奇异'):num(val/scale,radio?2:1)+unit)+' · '+tr('Volume P95|P95 по объёму|全空间 P95')+' '+num(n.p95,2)+unit+'. '+tr('Green marks upper nodes, purple marks low ones.|Зелёные точки сверху, фиолетовые снизу.|绿色为高位节点，紫色为低位。'))
 }
 function search(){
  const mirrored=groups.placeR===1,lookup=(x,y)=>s.search.find(a=>a[0]===x&&a[1]===(mirrored?10-y:y))[2];
  const v=Array.from({length:25},(_,j)=>lookup(1+2*(j%5),9-2*Math.floor(j/5)));
  gridMap(4,5,tr('Ceiling plan, Y increases up|Вид сверху, Y растёт вверх|俯视，Y 轴向上')+' · P95 '+RMM(),v,8,ceil,p=>ceil=p,null,2);
  read(4,'N9 ('+(1+ceil[0]*2)+', '+(9-ceil[1]*2)+') → '+fmt(v[ceil[1]*5+ceil[0]])+' · '+tr('Centre|Центр|中心')+' '+fmt(v[12])+' · '+tr('Best of 25|Лучший из 25|25 选 1')+' '+fmt(Math.min(...v)))
 }
 function rays(){
  const q=groups.pickR?'all':'pick',a=r.rows.top.trial_p95,b=r.rows[q].trial_p95,sel=val('seedR')-1;
  output('seedR',String(sel+1));
  const c=panel(5,tr('Paired P95 by run|P95 по парам прогонов|配对试验 P95')+' · '+RMM()),{X,Y}=axis(c,1,32,16,RMM(),1),{dot,line,txt}=c;
  for(let i=0;i<32;i++){
   let x=X(1+i);line([[x,Y(a[i])],[x,Y(b[i])]],i===sel?W:grid,i===sel?2:1.2);
   dot([x,Y(a[i])],i===sel?5:3,G);dot([x,Y(b[i])],i===sel?5:3,M)
  }
  txt('N1–4',X(11),Y(2),G,14);txt(groups.pickR?'N1–9':'4 / 9',X(23),Y(2),M,14);
  cursors[5]=u=>$('seedR').value=Math.round(1+(u-46)*31/(c.w-68));
  read(5,'P95 '+fmt(a[sel])+' → '+fmt(b[sel])+' · '+tr('Pooled|По всем точкам|合并')+' '+fmt(r.rows.top.p95)+' → '+fmt(r.rows[q].p95))
 }
 function calibration(){
  const q=r.rows[['all','n9','common'][groups.moveR]],z=groups.heightR;
  const values=Array.from({length:64},(_,i)=>q.spatial[i%8][7-Math.floor(i/8)][z]);
  gridMap(6,8,tr('Median error by point|Медиана по точкам|各点误差中位数')+' · '+RMM(),values,32,at,p=>at=p,null,0);
  read(6,'X '+num((at[0]+.5)*1.25,3)+' · Y '+num((7.5-at[1])*1.25,3)+' → '+fmt(values[at[1]*8+at[0]])+' · '+tr('All levels|Все высоты|全部高度')+' > 20 '+RMM()+' · '+q.over+' / 6144')
 }
 const labels=()=>['IMU',tr('Clean|Чистые|无偏'),tr('Bias|Смещение|偏差'),'3σ','σ ÷ 3',tr('Cauchy|Коши|柯西')];
 const cases=key=>f.cases.filter(a=>a.duration_ms===(groups[key]?2000:250));
 function filterTrace(){
  const a=cases('gapR')[groups.inputR],trace=a.trace,end=a.duration_ms;
  $('instantR').max=trace.at(-1)[0];
  const sample=trace.reduce((p,q)=>Math.abs(q[0]-val('instantR'))<Math.abs(p[0]-val('instantR'))?q:p);
  output('instantR',ms(sample[0]));
  const c=panel(7,tr('First run, time in ms|Первый прогон, время в мс|首组试验，时间（毫秒）')),{g,line,txt,dot,h}=c;
  const peak=Math.max(20,...trace.flatMap(q=>[q[1],q[3]])),top=Math.ceil(peak/8)*8;
  const last=trace.at(-1)[0],{X,Y}=axis(c,-200,last,top,RMM(),(last+200)%5===0?5:2);
  g.fillStyle=night?'#a56b202b':'#cf9e4225';g.fillRect(X(0),Y(top),X(end)-X(0),Y(0)-Y(top));
  line([[X(-200),Y(20)],[X(last),Y(20)]],R,1,[3,4]);
  line([[X(sample[0]),Y(0)],[X(sample[0]),Y(top)]],D,1);
  for(const [j,hue] of [[3,G],[1,M]]){
   line(trace.map(q=>[X(q[0]),Y(q[j])]),hue,1.8,j===3?[5,4]:[]);dot([X(sample[0]),Y(sample[j])],4,hue)
  }
  cursors[7]=u=>$('instantR').value=-200+(u-46)*(last+200)/(c.w-68);
  read(7,tr('Tip|Кончик|尖端')+' '+fmt(sample[1])+' · '+tr('Dashed RMS estimate|Пунктир, оценка RMS|虚线 RMS 估计')+' '+fmt(sample[3])+' · SO(3) '+num(sample[2],3)+'°. '+tr('Shading marks the optical gap. σ ÷ 3 assumes 20 mm instead of 60.|Заливка показывает потерю оптики. В режиме σ ÷ 3 задан шум 20 мм вместо 60.|阴影为光学中断。σ ÷ 3 将 60 毫米噪声误设为 20 毫米。'))
 }
 function peaks(){
  const a=cases('testR'),k=['median_peak_mm','p95_peak_mm','worst_mm'][groups.peaksR];
  bars(8,tr('Within-gap tip peaks|Пики XYZ за время перекрытия|遮挡期间尖端峰值')+' · '+RMM(),a.map((q,i)=>[labels()[i],q[k],[D,M,R,B,G,M][i]]));
  read(8,tr('Runs within 20 mm|Прогоны в пределах 20 мм|满足 20 毫米的试验次数')+' · '+a.map((q,i)=>labels()[i]+' '+q.pass_count+'/32').join(' · '))
 }
 function diag(){
  const a=cases('dgapR'),nis=groups.diagR,k=nis?'mean_nis':'mean_nees',target=nis?1:15;
  bars(9,(nis?'NIS':'NEES')+' · '+tr('mean · log(1 + x)|среднее · ln(1 + x)|均值 · ln(1 + x)'),a.map((q,i)=>[labels()[i],q[k]??0,q[k]>target*1.3?R:M,q[k]===null?'—':num(q[k],2)]),true);
  read(9,nis?tr('Target 1 per range. NIS includes rejected samples. IMU alone has no ranges.|Ориентир 1 на дальность. Учтены и отклонённые замеры. Для одной IMU дальностей нет.|每次测距参考均值为 1，含被拒绝的数据。单独 IMU 无测距。'):tr('Reference mean 15. Ideal 95% interval for 32 runs, 13.16–16.96.|Ориентир 15. В идеальной модели 95% интервал для 32 прогонов равен 13,16–16,96.|参考均值为 15，理想模型下 32 组的 95% 区间为 13.16–16.96。'))
 }
 function skew(){
  const t=val('timeR'),omega=val('turnR'),a=val('alignR'),get=(k,dt)=>rust.sensitivity(k,.18,5,2,omega,a,dt/1000);
  output('timeR',ms(t));output('turnR',omega+'°/s');output('alignR',num(a,2)+'°');
  const c=panel(10,tr('Clock offset, ms|Рассинхрон, мс|时钟偏差，毫秒')),{line,dot}=c;
  const top=Math.max(...[0,1].flatMap(k=>[get(k,0),get(k,20)]));
  const {X,Y}=axis(c,0,20,Math.ceil(Math.max(24,top)/20)*20,RMM());
  line([[X(0),Y(20)],[X(20),Y(20)]],R,1,[3,4]);line([[X(t),Y(0)],[X(t),Y(top)]],D,1);
  for(const [k,hue] of [[1,G],[0,M]]){
   line(Array.from({length:161},(_,i)=>[X(i/8),Y(get(k,i/8))]),hue,2);dot([X(t),Y(get(k,t))],4,hue)
  }
  cursors[10]=u=>$('timeR').value=(u-46)*20/(c.w-68);
  read(10,'XYZ '+fmt(get(0,t))+' · '+tr('Plane|Плоскость|平面')+' '+fmt(get(1,t))+' · Δθ '+num(get(3,t),3)+'°')
 }
 const renderers=[streams,phases,restart,map,search,rays,calibration,filterTrace,peaks,diag,skew];
 const targets=[0,1,3,3,3,4,5,6,6,7,7,8,8,9,9];
 Object.keys(groups).forEach((key,j)=>wire(key,i=>{groups[key]=i;group(key,i);renderers[targets[j]]()}));
 wire('switchR',i=>{mask^=1<<i;streams()});
 ranges.forEach((id,j)=>$(id).oninput=renderers[[1,2,5,7,10,10,10][j]]);
 plots.forEach((id,i)=>{$(id).onclick=e=>{if(cursors[i]){const a=$(id).getBoundingClientRect();cursors[i](e.clientX-a.left,e.clientY-a.top);renderers[i]()}}});
 function draw(){
  Object.entries(groups).forEach(([key,i])=>group(key,i));
  renderers.forEach(fn=>fn())
 }
 return {draw}
})();
