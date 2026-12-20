// The same observations and conditioning choices feed the print figures.
const evidenceLab=(()=>{
 const {boundaries:source,sight,returns:records,budgets,bridge,order,reentry,radio_checks,room_trials}=@@WITNESSES@@;
 const tags={tagQ:1,beamQ:0,depthQ:0,surveyQ:1,metricQ:0,recordQ:0,reportsQ:6,sigmaQ:1,pathQ:1,traceQ:0,ageQ:1,frameQ:1,orderC:0,clockC:1,guardC:1,metricC:0,foldC:0,targetC:0,waitC:0,instrumentV:0,maskV:0,delayV:0,repeatV:1,waitV:1,rigV:0,marginV:0,bothV:0,costV:0,darkV:0,guardV:0,seqV:0,checkV:0,endV:3,jitterV:0,rxV:0,echoV:0,nameV:0,prefixV:0};
 const num=(x,d=2)=>(Math.abs(x)<.5*10**(-d)?0:+x).toFixed(d).replace('.',lang===1?',':'.');
 const mm=(x,d=2)=>num(x,d)+tr(' mm| мм| 毫米');
 const ms=x=>num(x,0)+tr(' ms| мс| 毫秒');
 const pct=(x,n=2)=>num(100*x,n)+'%';
 const violet=()=>night?'#c3acf1':'#553786';
 const tip=()=>tr('Tip|Кончик|尖端'), wall=()=>tr('Wall|Стена|墙面');
 const set=(key,s)=>{$(key+'O').textContent=s;$(key).setAttribute('aria-valuetext',s)};
 const unitQ=()=>tr('mm|мм|毫米');
 function read(i,s){
  const p=$('readQ'+i);
  if(p.textContent!==s)p.textContent=s;
  $('plotQ'+i).setAttribute('aria-label',s);
 }
 function plate(i){
  const c=canvas('plotQ'+i),{w,h,g,line,dot}=c;
  function label(str,x,y,color=W,size=15,align='center',limit=w-6){
   g.save();g.font=size+'px CM, Georgia, serif';g.textAlign=align;g.fillStyle=color;
   g.fillText(str,x,y,Math.max(1,limit));g.restore()
  }
  function box(x,y,dx,dy,col,opacity=1){
   g.save();g.globalAlpha=opacity;g.fillStyle=col;g.fillRect(x,y,dx,dy);g.restore()
  }
  function ring(x,y,r,c){
   g.save();g.setLineDash([]);g.strokeStyle=c;g.lineWidth=1.6;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.stroke();g.restore()
  }
  return {w,h,g,line,dot,label,box,ring}
 }
 function twins(){
  const {w,h,line,dot,label,ring}=plate(0),t=val('timeQ'),rate=val('turnQ'),r=.08*tags.tagQ;
  const a=t*rate*unit,d=2*5000*Math.tan(a),dist=2000*(r+.18)*Math.sin(a);
  set('timeQ',num(t)+tr(' s| с| 秒'));set('turnQ',num(rate)+tr('°/s|°/с|°/秒'));
  const x=w*.5,b=h-56,top=53;
  // Local horizontal scale in millimetres, vertical in metres. Use the same transformation on all points.
  const u=diff=>x+(w-42)*diff/600, v=dy=>b-(b-top)*dy/5;
  label(tr('Wall · X relative to the tag|Стена · X относительно метки|墙面 · 相对标签的 X')+' ('+unitQ()+')',x,16);
  line([[u(-300),top],[u(300),top]],D,1.5);
  for(let j=-3;j<=3;j++){
   const px=u(100*j);
   line([[px,top-5],[px,top+5]],D,1);
   label(j*100,px,top-10,D,12)
  }
  for(let j=1;j<=4;j++)line([[u(-300),v(j)],[u(300),v(j)]],grid,.7,[2,5]);
  line([[x,b],[x,top]],D,.8,[4,4]);
  for(const s of [-1,1]){
   const col=s<0?M:G;
   const end=[u(s*d/2),top],point=[u(s*dist/2),v((.18+r)*Math.cos(a))];
   line([[x,b],end],col,1.65);
   dot(end,4,col);dot(point,3,col)
  }
  ring(x,b,6,violet());dot([x,b],2.5,violet());
  label('UWB',x,b+20,violet(),14);label('5 '+tr('m|м|米'),8,(b+top)/2-5,D,13,'left');
  label(tr('Different X and Y scales|Масштабы X и Y различаются|横纵轴比例不同'),x,h-5,D,13);
  read(0,tip()+'  '+mm(dist)+'   ·   '+wall()+'  '+mm(d)+'   ·   Δψ '+num(2*rate*t)+'°. '+
   tr('At least one wall miss ≥ |Хотя бы один промах на стене ≥ |至少一次墙面误差 ≥ ')+mm(Math.floor(d*50)/100))
 }
 function axial(){
  const {w,h,g,label,line,dot,ring}=plate(1),d=tags.depthQ?500:5000;
  const roll=val('rollAxisQ'),offset=val('eccQ'),tilt=val('cantQ');
  set('rollAxisQ',num(roll,0)+'°');set('eccQ',mm(offset,0));set('cantQ',num(tilt,2)+'°');
  const a=roll*unit,r=offset+(d-180)*Math.tan(tilt*unit),f=Math.min((w-63)/160,(h-103)/160);
  const cx=w/2,cy=(h-4)/2;
  const spot=(radius,t)=>[cx+f*radius*Math.cos(t),cy+f*radius*Math.sin(t)];
  label(tr('Wall at normal incidence|Вид на стену по нормали|正入射时的墙面')+' · X, Z ('+unitQ()+')',cx,16);
  for(const j of [-75,-50,-25,0,25,50,75]){
   const x=cx+j*f,z=cy-j*f,v=j===0?D:grid;
   line([[x,cy-75*f],[x,cy+75*f]],v,.7);line([[cx-75*f,z],[cx+75*f,z]],v,.7);
   if(Math.abs(j)!==25){
    label(j,x,cy+75*f+16,D,12);
    label(j,cx-75*f-7,z+4,D,12,'right')
   }
  }
  const circle=(radius,color)=>{
   const hit=spot(radius,a),base=spot(radius,0);
   if(Math.abs(radius)>.2)line(Array.from({length:121},(_,k)=>spot(radius,Math.PI*k/60)),color,1.2,[3,3]);
   line([base,hit],color,1.4);
   dot(hit,3.6,color);ring(...base,5.4,color)
  };
  circle(r,M);circle(offset,G);
  label(tip()+' · '+mm(2*offset*Math.abs(Math.sin(a/2))),5,h-7,G,14,'left',w*.44);
  label(wall()+' · '+mm(2*Math.abs(r*Math.sin(a/2))),w-5,h-7,M,14,'right',w*.49);
  const beam=2*Math.asin(Math.abs(Math.sin(tilt*unit)*Math.sin(a/2)))/unit;
  read(1,tr('Open circles mark zero roll. Direction change|Пустые точки при нулевом крене. Изменение направления|空心圆为零滚转角。方向变化')+
    ' '+num(beam,3)+'°  ·  '+tip()+' '+mm(2*offset*Math.abs(Math.sin(a/2)))+
    '  ·  '+wall()+' '+mm(2*Math.abs(r*Math.sin(a/2))))
 }
 function incidence(){
  $('planeChecksQ').hidden=!!tags.beamQ;
  $('rollChecksQ').hidden=!tags.beamQ;
  if(tags.beamQ){axial();return}
  const {w,h,g,line,dot,label,ring}=plate(1);
  const theta=val('angleQ'),err=val('biasQ'),shift=val('planeQ'),phi=val('tiltQ'),depth=tags.depthQ ? .5 : 5;
  set('angleQ',num(theta,1)+'°');set('biasQ',num(err)+'°');set('planeQ',mm(shift,0));set('tiltQ',num(phi,1)+'°');
  const f=Math.min((w-30)/10,(h-73)/6),x=w/2,y=53,pt=(u,v)=>[x+u*f,y-v*f];
  const at=pt(0,-depth);
  function trace(a,b,c,col){
   const u=Math.sin(a*unit),v=Math.cos(a*unit),s=Math.sin(b*unit),n=Math.cos(b*unit),den=u*s+v*n;
   const side=t=>pt(t*n,c-t*s);
   line([side(-5),side(5)],col,1.7,c||b?[5,4]:[]);
   const step=n*(depth+c)/den,dx=u*step,dy=v*step-depth;
   const reason=Math.abs(den)<1e-8?'parallel':step<.18?'behind':Math.abs(dx*n-(dy-c)*s)>5+1e-9?'outside':'inside';
   const length=reason==='inside'?step:Math.min(5,Math.max(1,depth));
   line([at,pt(length*u,-depth+length*v)],col,1.7,reason==='inside'?[]:[4,4]);
   if(reason==='inside')dot(pt(dx,dy),4,col);
   return {reason,dx,dy}
  }
  label(tr('Survey|Обмер|标定墙面'),9,16,G,14,'left',w*.36);
  label(tr('True wall|Истинная стена|真实墙面'),w-9,16,M,14,'right',w*.39);
  const est=trace(theta+err,phi,shift/1000,G),actual=trace(theta,0,0,M);
  ring(...at,5,D);
  const valid=actual.reason==='inside'&&est.reason==='inside';
  const keys={inside:'On wall|На стене|墙内',outside:'Off wall|Вне стены|墙外',parallel:'Parallel|Параллельно|平行',behind:'Behind tip|Позади|尖端后方'};
  const gap=valid?mm(1000*Math.hypot(actual.dx-est.dx,actual.dy-est.dy)):tr('Withhold|Прервать штрих|停止绘制');
  label(tr(keys[est.reason]),8,h-10,G,14,'left',w*.48);label(tr(keys[actual.reason]),w-8,h-10,M,14,'right',w*.48);
  read(1,tip()+'  '+mm(360*Math.abs(Math.sin(err*unit/2)))+'   ·   '+wall()+'  '+gap+
    (valid?'':'   ·   '+tr('No comparable hit|Нет пары точек|没有可比较的落点')))
 }
 function series(c,s,origin,span,base,top,col,threshold){
  const {w,h,label,line,dot}=c,x0=53,x1=w-19;
  const high=Math.max(...s,threshold||0,.001)*1.09;
  const x=i=>x0+i*(x1-x0)/(s.length-1),y=v=>base-v*(base-top)/high;
  for(let j=0;j<=4;j++){
   const v=j*high/4;
   line([[x0,y(v)],[x1,y(v)]],grid,.8);
   label(num(v,high>100?0:high>8?1:2),x0-7,y(v)+4,D,12,'right',x0-9)
  }
  if(threshold)line([[x0,y(threshold)],[x1,y(threshold)]],R,1.1,[4,4]);
  line(s.map((v,i)=>[x(i),y(v)]),col,1.65);
  const k=s.indexOf(Math.max(...s));
  dot([x(k),y(s[k])],3.2,col);
  for(let j=0;j<=4;j++)label(num(origin+span*j/4,span===6?1:2),x(j*(s.length-1)/4),base+17,D,12);
  return x
 }
 function pixels(){
  const c=plate(2),{w,h,label}=c,i=val('viewsQ'),j=tags.surveyQ,k=tags.metricQ;
  const stats=sight.rows[i*3+j],rows=sight.traces[i][j],a=[tip(),wall(),'RMS'][k];
  label(a+'  ·  '+(k===2?'px':unitQ())+'   /   '+tr('10 Hz trace|График 10 Гц|曲线 10 赫兹'),w/2,18);
  const bound=[20,50,null][k];
  series(c,rows.map(row=>row[k]),0,6,h-52,38,j===2?G:M,bound);
  label(tr('Time (s)|Время (с)|时间（秒）'),w/2,h-9,D,14);
  read(2,stats.n+' '+tr('points|точек|个点')+'   ·   P95 RMS '+num(stats.rms95,3)+' px   ·   '+
   tip()+' P95 '+mm(+stats.tip95)+'   ·   '+wall()+' P95 '+mm(+stats.wall95)+'. '+
   tr('Tip > 20 mm|Кончик > 20 мм|尖端 > 20 毫米')+'   '+stats.bad+' / '+stats.frames)
 }


 function returnsChart(){
  const {w,h,label,line,dot,box,ring}=plate(3),d=records[tags.recordQ],r=val('radiusQ');
  set('radiusQ',mm(r,1));
  const L=42,H=h-48,Rx=w-19,px=i=>L+(Rx-L)*i/(d.bounds.length-1),py=a=>H-(H-34)*a/115;
  label(tr('Smallest enclosing radius|Наименьший радиус|最小包围半径')+' · '+unitQ(),w/2,16);
  box(L,py(r),Rx-L,H-py(r),M,.07);
  for(const k of [0,20,40,60,80,100]){
   line([[L,py(k)],[Rx,py(k)]],grid,.8);label(k,L-9,py(k)+4,D,12,'right')
  }
  line([[L,py(r)],[Rx,py(r)]],M,1.2,[5,4]);
  const data=d.bounds.map((a,i)=>[px(i),py(a.radius)]);
  const count=d.bounds.filter(a=>a.radius<=r+1e-8).length;
  line(data,D,1.2);
  data.forEach(([x,y],i)=>{
   dot([x,y],3.1,i<count?M:R);
   if(d.bounds.length===10||i===0||i%2)label(i+1,x,H+17,D,12)
  });
  if(count)ring(...data[count-1],6,M);
  label(tr('Number of returns|Число возвратов|恢复次数'),w/2,h-6,D,14);
  const allR=d.bounds.at(-1).radius;
  read(3,tr('At most|Не более|至多')+' '+count+' / '+d.xyz.length+'   ·   '+
    tr('All readings need|Для всех нужен радиус|覆盖全部所需半径')+' '+mm(allR)+'. '+
    tr('Farthest pair|Дальняя пара|最远一对')+' '+d.pair.join('–')+'   ·   '+mm(2*allR))
 }
 function poseQuery(){
  const {w,h,label,line,dot,box,ring}=plate(4),id=val('stateQ'),now=val('deadlineQ');
  const packet=source.policy[id*51+now-95];
  const stamp=packet.capture_ms,real=stamp!==null,ready=!!packet.delivered,trusted=!!packet.independent_update;
  set('deadlineQ',ms(now));
  const x=a=>19+(w-38)*(a-70)/80;
  label(tr('One clock|Единая шкала времени|统一时间轴')+' · '+tr('ms|мс|毫秒'),w/2,17);
  const top=68;
  line([[x(70),top],[x(150),top]],D,1.1);
  for(let t=70;t<=150;t+=10){
   line([[x(t),top-4],[x(t),top+4]],D,1);
   label(t,x(t),top+20,D,12)
  }
  const event=(t,col,name,baseline,align)=>{
   const px=x(t),py=baseline>top?baseline-15:baseline+6;
   line([[px,py],[px,top]],col,1.2,[3,4]);dot([px,top],3.8,col);
   label(name,px,baseline,col,13,align,Math.min(110,w*.32))
  };
  event(packet.receipt_ms,D,tr('Receipt|Приём|接收'),top-25,'center');
  if(real)event(stamp,M,tr('Capture|Съёмка|采集'),top+44,'left');
  else event(packet.requested_ms,G,tr('Requested|Запрос|请求时刻'),top+44,'center');
  ring(x(now),top,6.5,B);
  label(tr('Decision|Решение|决策')+'  '+ms(now),w-8,top-25,B,13,'right',w*.35);
  const dash='—',active=tr('Tracked|Отслеживается|跟踪中'),unknown=tr('Unknown|Неизвестно|未知');
  const status={tracked:active,unknown,invalid:tr('Invalid|Нет данных|无效'),held:tr('Valid, held|Последняя|保留值')};
  const position=status[packet.position],rotation=status[packet.orientation];
  const age=packet.optical_age_ms===null?unknown:ms(packet.optical_age_ms);
  const rows=[
   [tr('Position|Положение|位置'),position,position===active],
   [tr('Orientation|Ориентация|姿态'),rotation,rotation===active],
   [tr('Optical age|Возраст оптики|光学时龄'),age,trusted],
   [tr('Independent update|Независимая поправка|独立更新'),trusted?tr('Eligible|Допустима|可用'):tr('Hold|Пропустить|暂缓'),trusted]];
  rows.forEach(([key,v,ok],i)=>{
   const y=127+(h-137)*(i+.65)/4;
   line([[4,y+7],[w-4,y+7]],grid,.8);
   label(key,7,y,D,14,'left',w*.55);label(ready?v:dash,w-6,y,ready?(ok?B:G):D,14,'right',w*.41)
  });
  const state=!ready?tr('No packet at this deadline.|К этому сроку пакет не пришёл.|截止时仍未收到数据。'):
   trusted?tr('Unique synchronized capture. Check error before drawing.|Уникальный синхронный кадр. Перед штрихом проверьте ошибку.|唯一且同步的采样。落笔前还需检查误差。'):
   real?tr('Capture age exceeds 30 ms.|Возраст кадра превышает 30 мс.|采集时龄超过 30 毫秒。'):
   tr('Runtime example. No verified capture clock or covariance.|Пример ответа среды. Время съёмки и ковариация не подтверждены.|运行时示例。没有核验的采集时刻或协方差。');
  read(4,state+' '+tr('Illustrative input rule, 30 ms limit.|Пример правила приёма с порогом 30 мс.|示例输入规则，时龄上限为 30 毫秒。'))
 }
 function dependence(){
  const {w,h,line,label,box,dot}=plate(5),caseId=['iid','serial','shared','copies','offset'][val('correlationQ')];
  const n=[1,2,4,8,16,32,60][tags.reportsQ];
  const rows=source.dependence.filter(q=>q.case===caseId&&q.n===n);
  const L=w<390?82:106,x=v=>L+(w-L-58)*v;
  label(tr('Coverage of a nominal 95% region|Охват расчётной 95%-й области|标称 95% 区域的实际覆盖率'),w/2,16);
  for(const p of [0,.25,.5,.75,.95]){
   line([[x(p),40],[x(p),h-50]],p===.95?D:grid,1,p===.95?[4,4]:[]);
   label(pct(p,0),x(p),h-33,D,12)
  }
  rows.forEach((q,i)=>{
   const a=[tr('Independent|Независимо|假设独立'),'CI',tr('Joint|Совместно|联合')][i],y=40+(h-90)*(i+.5)/3;
   const col=[M,G,B][i];
   label(a,L-8,y+4,W,14,'right',L-11);
   box(L,y-7,x(q.empirical)-L,14,col,.75);dot([x(q.analytic),y],3.1,W);
   label(pct(q.empirical,1),w-2,y+4,col,13,'right',51)
  });
  label(tr('Bars · simulation     Dots · exact probability|Полосы · опыт     Точки · расчёт|条形 · 模拟     圆点 · 理论概率'),w/2,h-6,D,13);
  const q=rows[0];
  read(5,tr('Assuming independence|При допущении независимости|假设独立时')+'   '+mm(q.assumed_mm)+'   ·   '+
    tr('Actual axis SD|Фактическое СКО по оси|实际单轴标准差')+'  '+mm(q.actual_mm)+'   ·   '+
    tr('Mean X offset|Среднее смещение X|X 平均偏移')+'  '+mm(q.mean_mm))
 }


 function gate(){
  const {w,h,line,label,box,dot}=plate(6);
  const prior=val('priorQ'),k=tags.sigmaQ+2;
  const row=source.gates.find(a=>a.prior===prior&&a.gate===k);
  set('priorQ',mm(prior,0));
  const L=33,H=h-55,x=i=>L+(w-L-7)*(i+.5)/9;
  const extent=Math.ceil(Math.max(6,...row.nodes.map(a=>Math.abs(a[0]))));
  const y=a=>H-(H-40)*(a/extent+1)/2;
  label(tr('Innovation divided by its SD|Невязка в единицах СКО|新息除以标准差'),w/2,17);
  box(L,y(k),w-L-7,y(-k)-y(k),B,.08);
  for(const z of [-k,0,k]){
   line([[L,y(z)],[w-7,y(z)]],z?B:D,1,z?[5,4]:[]);
   label((z>0?'+':'')+z,L-7,y(z)+4,D,12,'right')
  }
  row.nodes.forEach(([v,keep,biased],i)=>{
   const col=biased?R:violet();
   const a=x(i),b=y(v);
   line([[a,y(0)],[a,b]],col,1.5);
   if(keep)dot([a,b],4,col);
   else for(let s of [-1,1])line([[a-4,b+s*4],[a+4,b-s*4]],col,1.9);
   label('N'+(i+1),a,H+17,col,13)
  });
  label(tr('Biased|Сдвиг|有偏'),7,h-7,R,13,'left',w*.24);
  label(tr('Clean|Чистые|无偏'),w*.31,h-7,violet(),13,'left',w*.24);
  label(tr('× rejected|× отклонено|× 已拒绝'),w-7,h-7,D,13,'right',w*.38);
  read(6,tr('Biased accepted|Принято со сдвигом|接受有偏值')+'  '+row.biased_kept+'/4   ·   '+
    tr('Clean rejected|Отклонено верных|拒绝无偏值')+'  '+row.clean_lost+'/5   ·   '+
    tr('Final X error|Ошибка X в итоге|最终 X 误差')+'  '+mm(row.after_mm))
 }
 function cycle(){
  const {w,h,line,label,box,dot}=plate(7),shift=val('fakeQ'),diff=tags.pathQ;
  set('fakeQ',mm(shift,0));
  const m=source.cycles.find(q=>q.shift_mm===shift),rows=diff?m.errors_mm:m.delays_mm;
  const L=46,H=h-56,t=39;
  const limit=800;
  const y=v=>H-(v/limit+diff)/(1+diff)*(H-t);
  label((diff?tr('Error in the directed difference|Ошибка направленной разности|有向差值误差'):
     tr('Extra path length|Удлинение пути|路径增加量'))+' · '+unitQ(),w/2,16);
  for(const k of (diff?[-800,-400,0,400,800]:[0,200,400,600,800])){
   line([[L,y(k)],[w-6,y(k)]],k?grid:D,.9);
   label(k,L-7,y(k)+4,D,12,'right')
  }
  const dx=(w-5-L)/8;
  rows.forEach((v,i)=>{
   const a=L+dx*(i+.5),b=y(v);
   const color=diff&&v<0?R:violet();
   line([[a,y(0)],[a,b]],color,1.8);dot([a,b],3.2,color);
   label(diff?(i+1)+'→'+((i+1)%8+1):'N'+(i+1),a,H+19,D,13,'center',dx-2)
  });
  label(tr('Eight corner stations|Восемь угловых узлов|八个角点基站'),w/2,h-8,D,13);
  read(7,tr('Loop residual|Невязка контура|环路残差')+'  '+mm(m.closure_mm)+'   ·   '+
    tr('Position error|Ошибка положения|位置误差')+'  '+mm(Math.abs(shift),0)+'   ·   '+
    tr('Longest extra path|Наибольшая добавка|最大附加路径')+'  '+mm(Math.max(...m.delays_mm),1))
 }
 const schedules=['same_loss','reassign','one25','one50','pair25','rho_naive','rho_joint','common_bias','copies'];
 function budget(){
  const c=plate(8),{w,h,label,line,box}=c;
  const q=budgets.series[schedules[val('scheduleQ')]],k=tags.traceQ;
  const j=q.stats[0],lab=[tip(),tr('Centre|Центр|中心'),tr('Angle|Угол|角度'),wall()][k];
  label(tr('Median at each time|Медиана в каждый момент|各时刻的中位数')+'   ·   '+lab+' ('+(k===2?'°':unitQ())+')',w/2,17);
  const x=series(c,q.median.map(r=>r[k]),1.50,1.99,h-99,34,M,null);
  for(let h0=0;h0<2;h0++){
   const y=h-51+18*h0;
   label(h0?'B':'A',44,y+4,h0?B:M,13,'right');line([[53,y],[w-19,y]],grid,.8);
   q.schedule.forEach((row,i)=>{if(row[1+h0])box(x(i)-.8,y-4,1.6,8,h0?B:M)})
  }
  label(tr('Capture time (s)|Время съёмки (с)|采集时刻（秒）'),w/2,h-6,D,13);
  const m=j[['median_peak_tip_mm','median_peak_centre_mm','median_peak_angle_deg','median_peak_wall_mm'][k]];
  read(8,j.packets+' '+tr('poses|поз|个位姿')+'   ·   '+tr('Median of peaks|Медиана пиков|峰值中位数')+
    '  '+(k===2?num(m,3)+'°':mm(m))+'   ·   '+tr('Tip passes|Прогоны в допуске по кончику|尖端全程达标')+
    '  '+j.complete_pass+'/64   ·   NEES '+num(j.nees))
 }
 function coverage(){
  const {w,h,label,line,box}=plate(9),key=['same_loss','reassign','blind','common_bias'][val('lossQ')];
  const s=budgets.series[key].stats[tags.ageQ],left=w*.24,width=w-left-62,plotY=45;
  label(tr('All requested samples|Все запрошенные точки|全部请求时刻')+'  ·  '+s.requested,w/2,17);
  for(const k of [0,.25,.5,.75,1]){
   const x=left+width*k;
   line([[x,plotY],[x,h-59]],grid,.8);label(pct(k,0),x,h-40,D,12)
  }
  const ok=[s.centre20,s.tip20,s.wall50];
  const keys=[tr('Centre|Центр|中心'),tip(),wall()];
  keys.forEach((k,i)=>{
   const y=plotY+(h-59-plotY)*(i+.5)/3;
   label(k,left-6,y,W,14,'right',left-9);
   label((i===2?50:20)+' '+unitQ(),left-6,y+15,D,12,'right',left-9);
   box(left,y-9,width,20,grid);
   box(left,y-9,width*s.issued/s.requested,20,R);
   box(left,y-9,width*ok[i]/s.requested,20,M);
   label(pct(ok[i]/s.requested,1),w-2,y+5,W,13,'right',55)
  });
  label(tr('Within|В допуске|达标'),6,h-10,M,13,'left',w*.32);
  label(tr('Over|За пределом|超差'),w/2,h-10,R,13,'center',w*.3);
  label(tr('Withheld|Пропуск|未输出'),w-6,h-10,D,13,'right',w*.32);
  read(9,tr('Withheld per run|Пропуск за прогон|每组未输出时长')+'  '+ms(s.withheld_ms)+'   ·   '+
    tr('Tip peak|Пик кончика|尖端峰值')+' '+(s.max_tip_mm===null?'—':mm(s.max_tip_mm))+
    '   ·   > '+mm(100,0)+'  '+s.tip_over100+'   ·   '+tr('Full passes|Без нарушений|全程达标')+'  '+s.complete_pass+'/64')
 }
 function referenceFrame(){
  const {w,h,label,line,dot,ring}=plate(10),mode=tags.frameQ,q=val('shiftQ');
  set('shiftQ',mm(q,0));
  const x=w*.55,scale=.29*w/200,dx=scale*q,top=54,bottom=h-54;
  const move=(v,ghost)=>{
   const c=ghost?D:W,stroke=ghost?[3,4]:[],a=x+v,b=[a-.09*w,bottom],hand=[a,top+(bottom-top)*.68];
   if(mode!==0){
    line([b,hand],ghost?D:B,1.85,stroke);dot(b,4,ghost?D:G);
    if(!ghost)label('B',b[0]-6,b[1]+17,G,15)
   }
   dot(hand,4.6,c);
   if(!ghost)label('H',a+9,hand[1]+8,c,15,'left');
   if(mode!==1){
    line([hand,[a,top]],c,1.35,stroke);ring(a,top,4,c);
    if(!ghost)line([[13,h*.46],mode===2?b:hand],M,1.6,[5,3])
   }
  };
  if(mode!==1){
   label(tr('Wall|Стена|墙面')+'   ·   ΔX '+mm(Math.abs(q),0),w*.5,18);
   line([[10,top],[w-10,top]],D,1.3);
   dot([13,h*.46],4,M);label('W',14,h*.46-10,M,14)
  }else label(tr('No room origin|Начало отсчёта неизвестно|房间原点未知'),w*.5,18);
  if(mode===1){
   const u=Math.min(x,x+dx),v=Math.max(x,x+dx);
   label(tr('Two possible origins|Два возможных начала|两个可能的原点'),w/2,48,D,14);
   line([[x,90],[x+dx,90]],D,1.3);
   for(const p of [u,v]){
    line([[p,85],[p,95]],D,1.1);
    line([[p,95],[p,top+(bottom-top)*.68-6]],grid,1,[3,4])
   }
   label('ΔX '+mm(Math.abs(q),0),(u+v)/2,79,W,14)
  }
  if(q!==0)move(0,true);
  move(dx,false);
  label(tr('Schematic, top view|Схема, вид сверху|俯视示意图'),w/2,h-7,D,13);
  const note=[tr('Direct room pose|Прямая поза в комнате|房间直接定位'),
    tr('Relative pose unchanged. Withhold room output.|Относительная поза прежняя. Без выдачи в комнатных координатах.|相对位姿不变。暂停输出房间坐标。'),
    tr('Compose the block and local poses|Объединяем позу блока и локальную позу|组合模块位姿与局部位姿')][mode];
  read(10,note+'   ·   '+tr('True wall shift|Истинный сдвиг на стене|实际墙面偏移')+'  '+mm(Math.abs(q),0))
 }
 const variants=['registered_axis','registered_pose','position_only','direct_axis','direct_pose','axis_010',
   'axis_025','axis_100','axis_200','axis_slip','pose_slip','pose_shift','pose_skew','pose_half','pose_common','pose_60ms'];
 function bodyLink(coast){
  const id=coast?12:11;
  const {w,h,label,line}=plate(id);
  const key=coast?['coast','loose','optimistic'][val('priorB')]:variants[val('aidQ')];
  const field=coast?'showB':'showQ',k=[4,1,3,2,5,6,0][val(field)];
  const prop=['centre_mm','tip_mm','angle_deg','direction_deg','wall_mm','bias_dps','rate_dps'][k];
  const a=bridge.room,b=bridge[key],s=b.summary;
  const units=k<2||k===4?unitQ():k>=5?tr('°/s|°/с|°/秒'):'°';
  const fmt=v=>num(v,[2,2,3,3,2,4,4][k])+' '+units;
  const left=49,right=w-17,base=h-79,top=42;
  const lim=Math.max(...a.series.map(m=>m[k]),...b.series.map(m=>m[k]))*1.1;
  const x=j=>left+(right-left)*j/199,y=v=>base-(base-top)*v/lim;
  const colour=key==='optimistic'||key.includes('slip')||key==='pose_shift'||key==='pose_skew'?R:B;
  label(tr('Pointwise median|Медиана в момент t|各时刻中位数')+'   ·   '+$(field).selectedOptions[0].textContent+' ('+units+')',w/2,17);
  for(let j=0;j<=4;j++){
   const v=j*lim/4;
   line([[left,y(v)],[right,y(v)]],grid,.8);
   label(num(v,lim>.95?1:3),left-8,y(v)+4,D,12,'right',left-10);
   const t=[0,50,100,150,199][j];
   label(num(t/100,2),x(t),base+17,D,12)
  }
  line(a.series.map((row,j)=>[x(j),y(row[k])]),violet(),1.6,[4,3]);
  line(b.series.map((row,j)=>[x(j),y(row[k])]),colour,1.8);
  label(tr('Time since loss (s)|С начала перерыва (с)|中断后时间（秒）'),w*.5,base+39,D,14);
  label(tr('Room + UWB|Комната + UWB|房间 + UWB'),3,h-10,violet(),14,'left',w*.4);
  label($(coast?'priorB':'aidQ').selectedOptions[0].textContent,w-3,h-10,colour,14,'right',w*.56);
  const title=k===5?tr('Final bias error|Ошибка смещения в конце|末次偏置误差'):
    k===6?tr('Rate RMS error|СКО угловой скорости|角速度均方根误差'):tr('Median of peaks|Медиана пиков|峰值中位数');
  const difference=tr('Paired wall change|Парное изменение на стене|墙面配对变化')+' '+mm(s.wall_delta)+
    '   [ '+num(s.wall_lo)+' … '+num(s.wall_hi)+' ]';
  const extra=coast?'NEES '+num(s.nees):tr('Tip passes|Кончик в допуске|尖端达标')+' '+s.tip20+'/64';
  read(id,title+'   '+fmt(a.summary[prop])+' → '+fmt(s[prop])+'   ·   '+extra+'. '+difference)
 }
 const secondC=x=>num(x,3)+tr(' s| с| 秒');
 const metresC=x=>num(x,3)+tr(' m| м| 米');
 const posC=(r,k)=>r.slice(k,k+3);
 const distanceC=(p,q)=>Math.hypot(...p.map((v,i)=>v-q[i]));
 function orderPlot(){
  const {w,h,line,dot,label,ring}=plate(13);
  const {rows,scores}=order.path,k=val('sampleC'),a=tags.orderC,b=tags.clockC;
  const ii=j=>a?rows.length-1-j:j,i=ii(k),src=rows[i],ref=rows[k];
  const measured=posC(src,1),target=b?posC(ref,5+3*b):posC(src,5);
  const tq=b?ref[0]+(b===2 ? .1:0):src[4],score=scores[3*a+b],miss=distanceC(measured,target);
  set('sampleC',k+'   ·   '+secondC(ref[0]));
  const s=Math.min((h-70)/350,(w-45)/380);
  const point=p=>[w*.5+s*(p[0]-20),h*.5-s*(p[2]-20)];
  for(let x of [-100,0,100]){
   line([point([x,0,-155]),point([x,0,198])],grid,.8);
   line([point([-168,0,x]),point([206,0,x])],grid,.8)
  }
  label('X × Z   ·   '+tr('100 mm grid|Сетка 100 мм|网格 100 毫米'),w/2,16,D,14);
  line(rows.map(r=>point(posC(r,8))),M,1.35);
  line(rows.map(r=>point(posC(r,1))),violet(),.95,[2,3]);
  const p=point(measured),q=point(target);
  line([p,q],R,1.7);
  dot(p,4.5,violet());ring(...q,6,M);
  label('UWB  '+secondC(ref[0]),4,h-7,violet(),14,'left',w*.44);
  label(tr('Reference|Эталон|参考')+'  '+secondC(tq),w-4,h-7,M,14,'right',w*.51);
  read(13,tr('3D error|Ошибка 3D|三维误差')+' '+mm(miss)+'   ·   P90 '+mm(score[1])+
   '   ·   P95 '+mm(score[2])+'   ·   > 20 '+unitQ()+'   '+score[4]+'/1664')
 }
 function windingPlot(){
  const {w,h,line,box,label}=plate(14),g=tags.guardC,k=val('hiddenC');
  const rows=order.phase.gaps.filter(x=>x[1]===[.10,.35,.65,1.45][val('speedC')]&&x[2]===4*g);
  const r=rows[k],left=34,right=w-45,dy=(h-83)/7;
  set('hiddenC',r[0]+'   ·   Δt P50 '+num(r[11],1)+tr(' ms| мс| 毫秒'));
  const col=[B,G,R];
  [tr('Agrees|Совпало|一致'),tr('Several|Несколько|多解'),tr('Wrong or none|Сбой или нет|错误或无解')].forEach((txt,i)=>{
   label(txt,w*(i+.5)/3,16,col[i],14,'center',w*.30)
  });
  rows.forEach((a,i)=>{
   const y=33+dy*(i+.5);
   if(i===k)box(0,y-dy*.47,w,dy*.94,M,.12);
   let x=left;
   [a[6]-a[7],a[5],a[4]+a[7]].forEach((n,j)=>{
    const width=(right-left)*n/a[3];
    box(x,y-5,width,10,col[j],i===k?1:.68);x+=width
   });
   label(a[0],left-10,y+4,i===k?W:D,13,'right');
   label(pct(a[6]/a[3],0),w-2,y+4,i===k?W:D,13,'right')
  });
  label(tr('Hidden slots   ·   share with one answer|Пропуски   ·   доля однозначных|缺失时隙   ·   唯一解比例'),w/2,h-17,D,14);
  read(14,tr('Unique|Однозначно|唯一')+' '+r[6]+'/'+r[3]+'   ·   '+tr('Ambiguous|Неоднозначно|多解')+' '+r[5]+
   '   ·   '+tr('Impossible|Невозможно|无解')+' '+r[4]+'. '+
   tr('Disagreements with a full record among accepted windows|Расхождения с полной записью среди принятых|已接受窗口中与完整记录不符')+' '+r[7])
 }
 function returnPlot(){
  const {w,h,line,box,label}=plate(15);
  const src=reentry.cases[['original','short','late','fast','slow'][val('caseC')]];
  const mode=src.modes[['biased','gate','ranges','inertial'][val('rangeC')]];
  const rule=['confidence','confidence_hint','fresh80','exact','equal','hold20','hold70','hold90','hold150'][val('ruleC')];
  const data=mode.profiles[rule],stats=mode.rules[rule],left=32,right=w-16,dy=(h-93)/32;
  const dx=(right-left)/data.length,x=j=>left+dx*(j+.5),y=n=>h-65-n*dy;
  label(tr('Right|Верно|合格'),w*.17,15,B,14);
  label(tr('Wrong|Ошибка|超限'),w*.5,15,R,14);
  label(tr('Silent|Пропуск|未输出'),w*.83,15,D,14);
  for(let i=0;i<=32;i+=8){
   line([[left,y(i)],[right,y(i)]],grid,.8);label(i,left-6,y(i)+4,D,12,'right')
  }
  data.forEach(([dt,age,c,t,f,bad,sent],j)=>{
   const u=x(j)-.42*dx;
   box(u,y(32),.84*dx,dy*(32-sent),D,.23);
   box(u,y(sent),.84*dx,dy*bad,R);
   box(u,y(sent-bad),.84*dx,dy*(sent-bad),B);
   if(dt%100===0)label(dt,x(j),y(0)+17,D,12)
  });
  line([[x(5)-dx*.5,y(32)-3],[x(5)-dx*.5,y(0)]],M,1.2,[3,3]);
  label(tr('Time from reopening (ms)|От открытия (мс)|解除遮挡后时间（毫秒）'),w/2,h-20,D,14);
  const confirm=stats[11]?ms(stats[13]):'—';
  read(15,tr('Sent|Выдано|已输出')+' '+stats[0]+'/'+reentry.requested+' ('+pct(stats[0]/reentry.requested,1)+')   ·   '+
   tr('Wrong|С ошибкой|超限')+' '+stats[4]+'   ·   '+tr('After reopening|После открытия|解除遮挡后')+' '+stats[7]+'. '+
   tr('First after reopening|Первая после открытия|恢复后首次输出')+' '+(stats[8]===stats[9]?ms(stats[8]):stats[8]+'–'+ms(stats[9]))+'   ·   '+
   tr('Fifth consecutive pass, P95|Пять верных подряд, P95|连续第 5 次合格，P95')+' '+confirm+' ('+stats[11]+'/32). '+tr('Later errors|Затем ошибок|随后超限次数')+' '+stats[15])
 }
 function linkPlot(){
  const {w,h,line,dot,ring,label,box}=plate(16);
  const {pairs,sets}=radio_checks.links,k=val('linkC'),rows=sets[tags.metricC],r=rows[k];
  const start=62,dx=(w-start-20)/2,step=(h-58)/12;
  const x=(n,f)=>start+n*dx+dx*.84*f;
  for(let q=0;q<2;q++){
   label(q?tr('Recall|Полнота|召回率'):tr('False alarms|Ложные|误报率'),x(q,.5),15,W,14,'center',dx*.94);
   for(const f of [0,.5,1]){
    line([[x(q,f),35],[x(q,f),h-23]],grid,1);
    label(100*f+'%',x(q,f),30,D,11)
   }
  }
  pairs.forEach(([s,t],i)=>{
   const y=35+step*(i+.5),row=rows[i];
   if(i===k)box(0,y-step*.49,w,step*.98,M,.14);
   label(s+'→'+t,1,y+4,i===k?W:D,12,'left',start-8);
   for(let q=0;q<2;q++){
    const [a,b]=row.map(z=>x(q,z[5+q]/z[3+q]));
    line([[a,y],[b,y]],D,1);
    ring(a,y,3.7,violet());dot([b,y],2.45,B)
   }
  });
  label(tr('○ Source|○ Исходный|○ 源阈值'),w*.25,h-4,violet(),13);
  label(tr('● Local P99|● Местный P99|● 本地 P99'),w*.75,h-4,B,13);
  read(16,pairs[k].join(' → ')+'   ·   '+tr('Threshold|Порог|阈值')+' '+num(r[0][8],3)+' → '+num(r[1][8],3)+
   '   ·   '+tr('Empty|Пусто|空房')+' '+r[0][5]+' → '+r[1][5]+' / '+r[1][3]+
   '   ·   '+tr('Motion|Движение|运动')+' '+r[0][6]+' → '+r[1][6]+' / '+r[1][4]+
   '. '+tr('Usable seconds|Пригодных секунд|有效秒数')+' '+(r[0][3]+r[0][4])+'/'+(r[0][1]+r[0][2]))
 }
 function schedulePlot(){
  const {w,h,line,label,box}=plate(17),k=val('secondC'),session=radio_checks.sessions[tags.foldC];
  const {bins,negative}=session,valid=bins.filter(a=>a[0]>=0);
  set('secondC',k+tr(' s| с| 秒'));
  const names=[tr('Reference|Метка|标签'),tr('Time only|Часы|仅时间'),tr('Signal|Сигнал|信号')];
  const classes=[tr('Empty|Пусто|空房'),tr('Present|Стоит|有人'),tr('Moving|Движение|运动')];
  const colors=[M,G,B],step=(h-78)/3,dx=(w-17)/bins.length,x=i=>8+i*dx;
  let counts=[];
  for(let j=0;j<3;j++){
   const y=46+step*j,correct=valid.filter(b=>b[0]===b[j]).length,row=bins[k][j];
   counts.push(correct);
   label(names[j]+(j?'   '+correct+'/'+valid.length:''),8,y-8,W,14,'left',w*.62);
   label(row<0?'—':classes[row],w-8,y-8,row<0?D:colors[row],14,'right',.3*w);
   let off=0;
   for(let i=1;i<=bins.length;i++){
    if(i===bins.length||bins[i][j]!==bins[off][j]){
     const v=bins[off][j];
     if(v>=0)box(x(off),y,x(i)-x(off),step*.37,colors[v],.95);
     off=i
    }
   }
   line([[x(k+.5),y-3],[x(k+.5),y+step*.37+3]],W,1.4)
  }
  for(const i of [0,100,200,300,400,490])label(i,x(i),h-36,D,12,i===0?'left':i===490?'right':'center');
  classes.forEach((c,j)=>label(c,w*(j+.5)/3,h-6,colors[j],14));
  read(17,tr('Clock|Часы|时间')+' '+counts[1]+'/'+valid.length+'   ·   '+tr('Signal|Сигнал|信号')+' '+counts[2]+'/'+valid.length+
   '   ·   '+tr('Unscored|Вне зачёта|未计分')+' '+(bins.length-valid.length)+'. '+
   tr('False presence in session 3|Ложное присутствие в сеансе 3|第 3 段误报有人')+'   '+negative[0]+'/12   ·   '+negative[1]+'/12')
 }
 function floorC(c,left,right,top,bottom){
  const {line,label,ring}=c,s=Math.min((right-left)/9.4,(bottom-top)/8.8);
  const point=([x,y])=>[(left+right)/2+(x-.95)*s,(top+bottom)/2-(y-3.65)*s];
  for(let x=-3;x<=5;x++)line([point([x,-.6]),point([x,7.9])],grid,.75);
  for(let y=0;y<=7;y++)line([point([-3.55,y]),point([5.5,y])],grid,.75);
  radio_checks.prism.receivers.forEach(q=>ring(...point(q),4,D));
  return point
 }
 function prismPlot(){
  const c=plate(18),{w,h,line,dot,ring,label}=c,k=val('groupC'),z=val('heightC'),n=tags.targetC;
  const {rows,height,scores}=radio_checks.prism,row=rows[k],stats=scores[z][n];
  const hm=[height,-.5,-.75,-.25][z],which=2+2*n,fit=6+2*z;
  const ref=row.slice(which,which+2),obs=row.slice(fit,fit+2),miss=distanceC(ref,obs);
  set('groupC',k+'   ·   '+secondC(row[n]));
  const point=floorC(c,4,w-4,24,h-35);
  label('X × Y   ·   '+tr('1 m grid|Сетка 1 м|网格 1 米')+'   ·   Z '+metresC(hm),w/2,15,D,14);
  line(rows.map(r=>point(r.slice(which,which+2))),M,.75);
  line([point(ref),point(obs)],R,1.65,[4,3]);
  dot(point(obs),4.7,violet());ring(...point(ref),5.8,M);
  label(tr('Prism|Призма|棱镜'),4,h-9,M,14,'left');
  label(tr('Arrays|Решётки|阵列'),w*.5,h-9,D,14);
  label(tr('Fit|Оценка|估计'),w-4,h-9,violet(),14,'right');
  read(18,tr('Distance|Ошибка|误差')+' '+metresC(miss)+'   ·   P50 '+metresC(stats[0])+'   ·   P95 '+metresC(stats[1])+
   '   ·   ≤ 20 '+unitQ()+'   '+stats[3]+'/556. '+tr('Last minus mean time|Конец минус среднее время|末次与平均时刻之差')+' '+ms((row[1]-row[0])*1000))
 }
 function quietPlot(){
  const c=plate(19),{w,h,label,box}=c,{falseXY,scores}=radio_checks.quiet;
  const rule=scores[val('detectorC')],rows=rule.counts[tags.waitC];
  const left=w*.43,point=floorC(c,3,left-3,39,h-46);
  const bins=new Map();
  falseXY.forEach(q=>{const key=q.join(',');bins.set(key,(bins.get(key)||0)+1)});
  const max=Math.max(...bins.values());
  for(const [key,n] of bins){
   const [x,y]=point(key.split(',').map(Number));
   box(x-1.55,y-1.55,3.1,3.1,violet(),.18+.82*Math.log1p(n)/Math.log1p(max))
  }
  label(tr('Forced XY|Все точки XY|强制定位'),left*.5,19,violet(),14,'center',left-5);
  label(tr('1 m grid|Сетка 1 м|网格 1 米'),left*.5,h-21,D,13,'center',left-4);
  const x=left+16,dx=w-x-8;
  label(tr('Flagged / all seconds|Срабатывания / все секунды|触发秒数 / 总秒数'),x+dx*.5,19,W,14,'center',dx+8);
  rows.forEach(([n,valid,count,starts],i)=>{
   const y=48+(h-61)*i/4,col=[R,G,B,M][i];
   const name=[tr('Empty|Пусто|空房'),tr('Still|Стоит|站立'),tr('Walk|Идёт|步行'),tr('Robot|Робот|机器人')][i];
   label(name,x,y,col,14,'left',dx*.4);
   label(count+'/'+n,w-8,y,W,13,'right',dx*.58);
   box(x,y+8,dx,6,grid);box(x,y+8,dx*count/n,6,col)
  });
  read(19,tr('Cut|Порог|阈值')+' '+num(rule.cut,5)+'   ·   '+tr('Empty alarm starts|Серий ложных тревог|空房误报段数')+' '+rows[0][3]+
   '   ·   '+tr('Eligible seconds|Пригодных секунд|有效秒数')+' '+rows.map(r=>r[1]).join(' / ')+'. '+
   tr('Stronger colour means more repeats.|Насыщенность растёт с частотой.|颜色越浓，重复越多。'))
 }
 @@ROOM@@
 const renderers=[twins,incidence,pixels,returnsChart,poseQuery,dependence,gate,cycle,budget,coverage,referenceFrame,()=>bodyLink(false),()=>bodyLink(true),orderPlot,windingPlot,returnPlot,linkPlot,schedulePlot,prismPlot,quietPlot,...roomFigures];
 function draw(){
  all('a[href^="lab.html"]').forEach(a=>{
   const href=a.getAttribute('href');
   if(href.includes('lang='))a.href=href.replace(/lang=[a-z]+/,'lang='+['en','ru','zh'][lang])
  });
  all('.methodQ').forEach(a=>{a.href='https://github.com/romantrnt/object-tracking/blob/main/docs/bounds'+['','.ru','.zh-CN'][lang]+'.md#'+a.dataset.part});
  for(const key of Object.keys(tags))group(key,tags[key]);
  renderers.forEach(fn=>fn())
 }
 all('.proofQ').forEach((el,i)=>{
  el.querySelectorAll('input,select').forEach(item=>{item.oninput=renderers[i];item.onchange=renderers[i]});
  el.querySelectorAll('.choicesR').forEach(row=>{
   [...row.children].forEach((b,j)=>b.onclick=()=>{tags[row.id]=j;group(row.id,j);renderers[i]()})
  })
 });
 return {draw}
})();
