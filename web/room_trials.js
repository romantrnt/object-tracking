// Room trials, plates 77–92. Every number comes from the checked tables or packet ledger.
// The plots contain no random generator, detector or device input.
const roomFigures=(()=>{
 const tables=Object.fromEntries(Object.entries(room_trials.tables).map(([k,t])=>[
  k,t.rows.map(row=>Object.fromEntries(t.fields.map((key,i)=>[key,row[i]])))]));
 const find=(key,attrs={})=>tables[key].filter(r=>Object.entries(attrs).every(([k,v])=>v===r[k]));
 const one=(key,attrs)=>{const list=find(key,attrs);if(list.length!==1)throw Error('Expected one '+key+' row '+JSON.stringify(attrs));return list[0]};
 const id=['OT-17','OT-42'], s=()=>tr(' s| с| 秒'), hit=()=>tr('Correct|Верно|合格'),bad=()=>tr('Wrong|Ошибки|超限'),gap=()=>tr('Withheld|Пропуски|未提供');
 const counts=(parts)=>parts.join('   ·   ');
 const amount=q=>q==null?'—':String(q);
 const word=(i,words)=>tr(words.split('/')[i]);
 const put=(n,...parts)=>read(n,counts(parts));
 function link(i,params,suffix=''){
  const page=$('plotQ'+i).closest('section'),a=page.querySelector('a[href^="lab.html"]');
  const args=new URLSearchParams(params).toString();
  if(a)a.href='lab.html?lang='+['en','ru','zh'][lang]+'&'+args+suffix;
  const panel=$(page.id+'-run')||document.querySelector('details[data-from="'+page.id+'"]');
  if(panel){panel.dataset.params=args;panel.sync?.()}
 }
 function chart(i,title){
  const p=plate(i),{w,h,label,line,dot,box}=p;
  label(title,w/2,20,W,16,'center',w-12);
  function axis(x0,y0,x1,y1){line([[x0,y0],[x1,y1]],grid,1)}
  function legend(y,terms){
   const step=w/terms.length;
   terms.forEach(([k,c],j)=>{label(k,(j+.5)*step,y,c,14,'center',step-7)})
  }
  function bar(y,value,max,col,left=7,right=w-7,thick=7){
   box(left,y,right-left,thick,grid);
   if(value>0)box(left,y,(right-left)*value/max,thick,col)
  }
  function row(y,term,value,col=W){
   label(term,7,y,col,14.4,'left',w*.58-10);
   label(String(value),w-7,y,W,14,'right',w*.42-8)
  }
  function series(items,max,top=48,bottom=h-17){
   const step=(bottom-top)/items.length;
   items.forEach(([k,v,c,caption],j)=>{
    let y=top+step*j;row(y,k,caption??v,c);
    bar(y+7,v,max,c)
   })
  }
  // All outcomes use the full set of eligible requests, including withheld ones.
  function partition(y,a,n,ok,err){
   row(y,a,ok+' / '+err+' / '+(n-ok-err));
   let x=7;
   for(let [z,col] of [[ok,B],[err,R],[n-ok-err,grid]]){
    box(x,y+8,(w-14)*z/n,13,col);x+=(w-14)*z/n
   }
  }
  function labels(y){legend(y,[[hit(),B],[bad(),R],[gap(),D]])}
  function note(t,y=h-6,col=D){label(t,w/2,y,col,13.8,'center',w-14)}
  return {...p,axis,legend,bar,row,series,partition,labels,note}
 }
 function visits(){
  const i=20,{w,h,line,label,box,note}=chart(i,tr('What can the application draw?|Что может нарисовать приложение?|应用能绘制什么？'));
  const plan='visits-'+['first','second','alternate','joint'][val('visitV')],n=val('tickV'),clock=num(n/100)+s();
  link(i,{trial:plan,k:n});set('tickV',clock);
  const x=j=>8+(w-16)*(j-375)/37;
  const events=[];
  for(let j=0;j<2;j++){
   let rows=find('step',{plan,device_id:id[j]}),r=rows[n-375],color=j===0?M:violet(),y=52+j*(h-82)/2;
   let state=!r.visit?tr('Absent|Нет в комнате|不在场'):r.action==='start'?tr('Start|Новый штрих|新笔画'):r.action==='append'?tr('Continue|Продолжение|继续'):tr('Unavailable|Недоступно|不可用');
   label(id[j]+'   /   '+r.packet_visit,7,y,color,16,'left',w*.37);
   label(state,w-7,y,W,15,'right',w*.57);
   rows.forEach((v,k)=>{
    let t=375+k;
    let on=v.event==='current';
    box(x(t)-(w-16)/82,y+13,(w-16)/41,on?20:8,on?color:v.visit?D:grid);
    if(v.action==='start')label('↑',x(t),y+50,color,15)
   });
   line([[x(n),y+7],[x(n),y+38]],W,1.6);
   label(r.event==='current'?tr('Stroke|Штрих|笔画')+' '+r.segment:'—',7,y+66,D,14,'left');
   let value=r.tip_mm==null?'—':mm(r.tip_mm);
   label(value,w-7,y+66,r.tip_mm>20?R:D,14,'right');
   events.push(id[j]+' '+state)
  }
  note(tr('Tip error uses hidden truth. A dash means no stroke.|Ошибка кончика по эталону. Тире слева — пауза.|尖端误差来自真值。左侧横线表示暂停。'));
  put(i,clock,...events,tr('The visit follows the ID.|После ID указан номер входа.|编号后为进入次数。'))
 }
 function slots(){
  const i=21,p=chart(i,tr('800 requests per instrument|800 запросов на прибор|每台设备 800 次请求'));
  let plan='clear-'+['reserved','phase','common'][val('slotsV')],rows=find('channels',{plan}),sample=find('air',{case:['one','two','cir'][val('airV')]});
  link(i,{trial:plan,k:130});
  p.legend(46,[[tr('Current|Текущая|当前'),B],[tr('Preview|Прогноз|预测'),G],[gap(),D]]);
  rows.forEach((r,j)=>{
   const y=76+j*58; p.row(y,r.device_id,[r.current,r.predicted,r.unavailable].join(' / '),j?violet():M);
   let x=7;
   for(let [z,c] of [[r.current,B],[r.predicted,G],[r.unavailable,grid]]){
    p.box(x,y+8,(p.w-14)*z/800,13,c);x+=(p.w-14)*z/800
   }
  });
  p.axis(7,171,p.w-7,171);
  p.note('MILUV   ·   '+tr('anchor ranges per second|дальностей до опор в секунду|每秒锚点测距次数'),196,W);
  p.legend(222,sample.map(r=>['R'+r.robot+'   '+num(r.rate_hz),M]));
  p.note(tr('P95 gap|Пауза P95|间隔 P95')+'   '+sample.map(r=>num(r.p95_gap_ms,1)).join(' / ')+tr(' ms| мс| 毫秒'));
  put(i,tr('Synthetic counts per ID|Модель на один адрес|每台仿真设备'),rows[0].camera+' '+tr('camera|камер|相机'),rows[0].sweep+' '+tr('sweeps|развёрток|扫描'),rows[0].radio+' UWB')
 }
 function crossing(){
  const i=22,p=chart(i,tr('An input can spoil later outputs|Влияние ошибочного входа|错误输入会影响后续输出'));
  let plan='identity-'+['coded','order','erased','swap'][val('crossV')],device_id=id[tags.instrumentV],r=one('channels',{plan,device_id});
  link(i,{trial:plan,k:427});
  p.row(56,tr('Misrouted images|Чужие кадры|错配图像'),r.wrong_input+' / '+r.camera,R);p.bar(64,r.wrong_input,400,R);
  p.row(100,tr('Unassigned|Без адреса|未分配'),r.ambiguous+' / '+r.camera,G);p.bar(108,r.ambiguous,400,G);
  p.labels(153);p.partition(184,device_id,800,r.current-r.wrong,r.wrong);
  p.note(tr('Wrong / current|Ошибки среди текущих|当前输出中的错误')+'   '+r.wrong+' / '+r.current,p.h-19,r.wrong?R:B);
  let counts=find('verify',{device_id}).map(a=>a.wrong_input);
  put(i,tr('Separate swap trial. Wrong inputs|Другой опыт с подменой. Чужих входов|另一组对调试验的错配输入'),tr('Code|Код|编码')+' '+counts[0],tr('Cross-check|Сверка|交叉检查')+' '+counts[1],tr('Shared fault|Общая ошибка|共同故障')+' '+counts[2])
 }
 function display(){
  const i=23,display_ms=tags.delayV?20:10,plan=(tags.maskV?'clear':'mixed')+'-'+['tandem','fast','select'][val('queueV')];
  const p=chart(i,tr('Errors at presentation|Ошибки при показе|显示时的错误')+'   ·   +'+ms(display_ms)),rows=find('display',{plan,display_ms}),job=one('finish',{plan}),joint=one('cpu',{plan});
  p.series(rows.map(r=>[tr('Advance|Прогноз|前推')+'   '+ms(r.forecast_ms),r.wrong,r.forecast_ms===display_ms?B:G,r.wrong+' / '+r.used]),Math.max(...rows.map(v=>v.wrong),1),58,194);
  p.row(207,tr('Withheld|Пропуски|未提供'),(rows[0].present-rows[0].used)+' / '+rows[0].present);
  p.note(tr('Both by 10 ms|Оба за 10 мс|两台均在 10 毫秒内')+'   '+joint.delivered+' / '+joint.present);
  put(i,tr('Separate timing run|Отдельный замер времени|独立计时试验'),'P50 / P95 / P99   '+[job.p50_finish_ms,job.p95_finish_ms,job.p99_finish_ms].map(t=>num(t)).join(' / ')+tr(' ms| мс| 毫秒'))
 }
 function veto(){
  const i=24,p=chart(i,tr('A pause has a cost|Цена паузы|暂停的代价')),rule=['fresh','device-0','room-0','acquire-20','sd-7'][val('alarmV')];
  let rows=['fresh',rule].map(key=>tags.repeatV?one('hold',{profile:'both',layout:'ideal',rule:key}):one('alarm',{policy:key}));
  p.labels(49);
  rows.forEach((r,j)=>p.partition(86+j*68,j?$('alarmV').selectedOptions[0].text:tr('Immediate|Сразу|立即'),r.present,(r.used??r.issued)-r.wrong,r.wrong));
  p.note(tr('Good outputs removed|Потеряно верных|损失的正确输出')+'   '+rows[1].lost_good,p.h-24,G);
  let r=rows[1];put(i,tr('Exact room frame|Точная привязка|准确坐标系'),tr('Eligible|Запросов|请求数')+' '+r.present,bad()+' '+r.wrong+' / '+(r.used??r.issued),tr('Correct answers lost|Потеряно верных|损失的正确输出')+' '+r.lost_good)
 }
 function survey(){
  const i=25,p=chart(i,tr('Target error   ·   RMS, mm|СКО на проверке, мм|检验点均方根误差，毫米'));
  let layout=['ideal','cluster','spread','survey','drift'][val('originV')],q=one('registration',{layout}),r=one('hold',{profile:'both',layout,rule:tags.waitV?'acquire-20':'fresh'});
  let a=tr('Compact|В углу|集中'),b=tr('Spread|По комнате|分散');
  p.legend(48,[[tr('4 controls|4 опоры|4 个控制点'),G],[tr('27 targets|27 точек|27 个检验点'),M]]);
  find('target').forEach((v,j)=>{
   let y=77+j*54;p.row(y,j?b:a,num(v.fit)+' / '+num(v.check));
   p.bar(y+6,v.fit,45,G);p.bar(y+16,v.check,45,M)
  });
  p.axis(7,177,p.w-7,177);
  p.row(204,tr('Selected · 64 trials|Выбор · 64 опыта|所选情况 · 64 次'),mm(q.check));
  p.note(tr('Both correct|Успешно вдвоём|同时正确')+'   '+r.jointly_correct+' / '+r.jointly_present,p.h-15);
  put(i,tr('First comparison, 4,096 fits. Selected run|Сверху 4 096 привязок. Выбранный опыт|上图为 4,096 次拟合。所选试验'),bad()+' '+r.wrong+' / '+r.issued,gap()+' '+(r.present-r.issued))
 }
 function bench(){
  const i=26,system=tags.rigV?'RealSense':'HoloLens',policy=['geometry','median_geometry','smallest_fit_now','largest_predicted','trained_targets','transfer_targets','trained_residuals'][val('scoreV')];
  let p=chart(i,system+'   ·   '+tr('RMS error, mm|СКО, мм|均方根误差，毫米'));
  const a=one('bench',{system,policy:'geometry'}),b=one('bench',{system,policy}),rank=find('rank',{system}),scale=Math.max(5,a.test,b.test)*1.08;
  const rule=$('fixture').querySelector('.rule');
  rule.hidden=!['smallest_fit_now','trained_targets','transfer_targets','trained_residuals'].includes(policy);
  // A different fit may be selected for each measurement. In that case the
  // interactive comparison starts at the fixed geometry reference above.
  link(i,{points:({median_geometry:'@@MEDIAN@@',largest_predicted:'@@WORST@@'})[policy]||'@@BEST@@'},'#fixture');
  p.legend(48,[[tr('4 controls|4 опоры|4 个控制点'),G],[tr('16 test seats|16 проверочных|16 个检验点'),M]]);
  [a,b].forEach((v,j)=>{
   let y=82+j*74;p.row(y,j?$('scoreV').selectedOptions[0].text:tr('Geometry|Геометрия|几何'),num(v.fit)+' / '+num(v.test));
   p.bar(y+7,v.fit,scale,G,7,p.w-7,11);p.bar(y+23,v.test,scale,M,7,p.w-7,11)
  });
  p.note('ρ   ·   '+tr('Geometry|Геометрия|几何')+' '+num(rank[0].rho,3)+'   ·   '+tr('Residual|Невязка|残差')+' '+num(rank[1].rho,3));
  put(i,tr('RMS on unseen seats|СКО на проверке|检验点均方根误差')+' '+mm(b.test),tr('Sets used|Наборов|使用点集数')+' '+b.sets,'> '+mm(20,0)+'   '+b.above20+' / 960')
 }
 function clearance(){
  const i=27,p=chart(i,tr('Four-seat sets with clearance|Наборы с зазором|满足间隙的四点组合'));
  let max_tilt=val('coneV'),extra_mm=[0,.1,.25,.5][tags.marginV],r=one('access',{extra_mm,max_tilt}),group=find('access',{max_tilt});
  link(i,{points:r.controls.split(' ').join('-'),margin:extra_mm,cone:max_tilt},'#fixture');
  set('coneV',max_tilt+'°');
  p.series(group.map(a=>['+ '+mm(a.extra_mm),a.certified,a.extra_mm===extra_mm?M:D,a.certified+' / 4845']),4845,51,219);
  p.note(tr('Seats|Гнёзда|座孔')+'   '+r.controls.split(' ').join('  ·  '),p.h-25,M);
  put(i,tr('Measured RMS at these seats|СКО при таком выборе|所选组合的实测均方根误差'),'HoloLens '+mm(r.HoloLens),'RealSense '+mm(r.RealSense))
 }
 function symbols(){
  let i=28,p=chart(i,tr('Correct reads in 200 exposures|Прочитано за 200 экспозиций|200 帧中正确解码数'));
  let choice=val('codesV'),rows=find('codes',{family:choice?'APRILTAG_36h11':'4X4_50',method:choice===1?'april-contrast':'cv-subpix'});
  p.series(rows.map(r=>[tr('Path|Путь|路径')+' '+r.device_id.slice(-2)+'   /   '+tr('code|код|编码')+' '+r.code,tags.bothV?r.solo:r.joint,r.code===17?M:violet()]),200,56,p.h-26);
  p.note(tr('One physical path, two print assignments|Меняем код на том же пути|保持轨迹不变，交换编码'));
  put(i,tr('Solo minus paired, in row order|Потеря чтений в паре по строкам|单台减双台，按行')+'   '+rows.map(r=>r.solo-r.joint).join(' / '))
 }
 function shutter(){
  const i=29,p=chart(i,tr('Out of 400 device requests|Из 400 запросов|共 400 次设备请求')),k=['joint','xyz20','tip20','wall50'][val('testV')],rows=find('shutter',{run:'MF-00'+(val('lensV')+1)});
  p.legend(48,[[tr('Pose|Поза|位姿'),D],[tr('Pass|В допуске|合格'),B]]);
  rows.forEach((r,j)=>{
   let y=77+j*55,name=j===0?(r.method==='cv-subpix'?'OpenCV':'AprilTag'):j===1?tr('Edges|Края|边缘'):tr('Full pattern|Вся метка|完整图案');
   p.row(y,name,r.pose+' / '+r[k]);
   p.bar(y+6,r.pose,400,D);p.bar(y+17,r[k],400,B)
  });
  p.note(tr('Position and tip ≤ 20 mm. Wall ≤ 50 mm.|Центр и кончик ≤ 20 мм. Стена ≤ 50 мм.|中心和尖端 ≤ 20 毫米，墙面 ≤ 50 毫米。'));
  put(i,tr('Full pattern|Вся метка|完整图案'),hit()+' '+rows[2][k],bad()+' '+(rows[2].pose-rows[2][k]),gap()+' '+(400-rows[2].pose))
 }
 function focus(){
  const i=30,p=chart(i,tr('Two devices at presentation|Два прибора при показе|显示时的两台设备'));
  const k=val('opticsV'),test={run:k===6?'XE-004':'XE-003',case:['soft','drag','jpeg','late','plain','room','room'][k]};
  const solvers=['photo','locked','iso','axes'];
  const q=solvers.map(method=>one('lens',{...test,method,cost:tags.costV?'parallel':'fixed',mask:tags.darkV?'mixed':'clear',rule:tags.guardV?'guard':'current'}));
  const jobs=solvers.map(method=>one('job',{...test,method}));
  p.labels(44);
  q.forEach((r,j)=>p.partition(68+(p.h-97)*j/4,word(j,'Original|Исходный|原始/Fixed width|Фиксированная|固定宽度/One width|Одна ширина|单宽度/Two axes|Две оси|双轴'),r.present,r.good,r.wrong));
  p.note(tr('Measured ≤ 8 ms   /   200|Измерено ≤ 8 мс   /   200|实测 ≤ 8 毫秒   /   200')+'   ·   '+jobs.map(r=>r.by8).join(' / '));
  put(i,tr('One width|Одна ширина|单宽度'),bad()+' '+q[2].wrong+' / '+q[2].issued,tr('Motion-to-display transport is modelled.|Передача до экрана смоделирована.|显示传输为模型设定。'))
 }
 function square(){
  let i=31,p=chart(i,tr('P95 side error, mm|P95 ошибки стороны, мм|边长误差 P95，毫米')),sequence=tags.seqV?'cam3':'imu4';
  let method=['locked','iso','axes'][val('widthV')]+(tags.checkV?'_check':'');
  let r=one('grid',{sequence,method}),ref=one('grid_all',{sequence,method:'photo'});
  p.series([[tr('Original|Исходная|原始'),r.side_mae_mm_old95,D,num(r.side_mae_mm_old95,3)],[$('widthV').selectedOptions[0].text,r.side_mae_mm_new95,M,num(r.side_mae_mm_new95,3)]],1.6,62,166);
  p.row(182,tr('Better frames|Улучшено кадров|改善帧数'),r.side_mae_mm_better+' / '+r.frames);
  p.bar(192,r.side_mae_mm_better,r.frames,B);
  p.note(tr('Same tags|Общие метки|共同标签')+'   '+r.same+' / '+ref.available);
  put(i,'TUM VI   ·   '+sequence,'Δ '+tr('frame median|медиана по кадрам|帧中位差')+' '+mm(r.side_mae_mm_d,3),tr('Pairs only|Парные наблюдения|仅配对观测'))
 }
 function rest(){
  const i=32,p=chart(i,tr('Peak drift at rest   ·   P95, mm|Дрейф в покое   ·   P95, мм|静止峰值漂移   ·   P95，毫米'));
  let end_s=[.25,.5,1,2][tags.endV],methods=['frozen','mean','thermal','local','nominal'];
  let allR=methods.map(method=>one('drift',{method,end_s})),r=allR[val('restV')];
  const top=Math.max(20,...allR.map(t=>t.peak_mm_p95))*1.1;
  p.series(allR.map((a,j)=>[$('restV').options[j].text,a.peak_mm_p95,a===r?M:D,num(a.peak_mm_p95)]),top,49,p.h-26);
  const x=7+(p.w-14)*20/top;p.line([[x,48],[x,p.h-35]],R,1.1,[3,4]);
  p.note('> '+mm(20,0)+'    '+r.failures+' / '+r.n,p.h-5,R);
  put(i,'P50 '+mm(r.peak_mm_p50),'P99 '+mm(r.peak_mm_p99),tr('Maximum|Максимум|最大值')+' '+mm(r.peak_mm_p100))
 }
 function bearings(){
  const i=33,p=chart(i,tr('Passes by angular separation|Доля успеха и угол|合格比例与夹角'));
  let a=find('angles',{trial:'two',fault:'clean',sd_deg:tags.jitterV?1:.2}),r=a[val('angleV')];
  const x=d=>48+(p.w-71)*d/180,y=v=>p.h-61-(p.h-107)*v;
  [0,.25,.5,.75,1].forEach(v=>{p.axis(x(0),y(v),x(180),y(v));p.label(pct(v,0),39,y(v)+4,D,12.5,'right')});
  [0,30,60,90,120,150,180].forEach(d=>p.label(d+'°',x(d),y(0)+19,D,12));
  p.line(a.map(t=>[x(t.angle_deg),y(t.good/t.n)]),M,1.8);
  for(let t of a)p.dot([x(t.angle_deg),y(t.good/t.n)],2.7,M);
  p.ring(x(r.angle_deg),y(r.good/r.n),6,G);p.note('P95   ·   '+tip()+' '+(r.issued?mm(r.tip_p95_mm):'—')+'   ·   '+wall()+' '+(r.issued?r.wall_p95_mm==null?'∞':mm(r.wall_p95_mm):'—'));
  put(i,r.angle_deg+'°',hit()+' '+r.good+' / '+r.n,!r.issued?tr('Unobservable twist|Поворот не наблюдается|存在不可观测转角'):tr('Invalid rays count as failures|Промахи за краем учтены|墙外射线计为失败')+' '+r.invalid)
 }
 function echoes(){
  const i=34,p=chart(i,tr('One link, two unnamed paths|Одна линия, два пути|一条链路，两条无名路径'));
  const layout=tags.rxV?'mirror':'spread',rows=find('echo',{layout}),k=tags.echoV?['f1_Hz','f2_Hz']:['d1_m','d2_m'];
  let min=Math.min(...rows.flatMap(r=>k.map(j=>r[j]))),max=Math.max(...rows.flatMap(r=>k.map(j=>r[j])));
  let x=t=>52+(p.w-75)*t/2.4,y=z=>p.h-63-(p.h-124)*(z-min)/(max-min);
  for(let f of [0,.25,.5,.75,1]){
   let z=min+(max-min)*f;
   p.axis(x(0),y(z),x(2.4),y(z));p.label(num(z,2),45,y(z)+4,D,12.5,'right');
   p.label(num(2.4*f,1)+s(),x(2.4*f),y(min)+18,D,12)
  }
  let u=tags.echoV?tr('Hz|Гц|赫兹'):tr('m|м|米');
  k.forEach((a,j)=>{
   let ch=tags.nameV^j,col=ch?violet():M;
   p.line(rows.map(r=>[x(r.time_s),y(r[a])]),col,j?2.2:2,j?[5,5]:[]);
   p.label(id[ch]+'   ·   '+u,p.w*(.25+.5*j),43,col,14)
  });
  p.note(tr('Hypothesis only. Change the assignment.|Гипотеза. Поменяйте адреса местами.|编号只是假设。试着交换编号。'));
  put(i,tr('Change in unnamed data|Разница в отражениях|无编号观测变化')+' 0',tr('Change at the wall|Разница на стене|墙面变化')+' '+mm(one('motion',{layout,rx:0}).wall_separation_mm,0))
 }
 function actions(){
  const i=35,p=chart(i,tr('Activity recognition   ·   2,236 clips|Распознавание   ·   2 236 записей|活动识别   ·   2,236 段记录'));
  let q={split:val('splitV')?'repetition':'joint',packets:tags.prefixV?100:741};
  let data=find('recognition',q),compare=one('paired',{...q,left:'rocket',right:'tree'});
  let names={rocket:'MiniRocket',tree:tr('Trees|Деревья|树模型'),scrambled:tr('Shuffled time|Перестановка|乱序')};
  p.series(data.map(r=>[names[r.model],r.micro,r.model==='rocket'?M:r.model==='tree'?B:G,pct(r.micro)]).concat([[tr('Chance|Случайно|随机'),1/7,D,pct(1/7)]]),1,51,p.h-20);
  p.note(tr('Packets|Пакетов|数据包')+'   '+q.packets+'   ·   '+tr('7 activities|7 действий|7 类活动'));
  put(i,tr('MiniRocket minus trees|MiniRocket минус деревья|MiniRocket 减树模型'),'Δ '+num(100*compare.equal_cell)+' '+tr('pp|п. п.|百分点'),'95%   ['+num(100*compare.low)+', '+num(100*compare.high)+']')
 }
 return [visits,slots,crossing,display,veto,survey,bench,clearance,symbols,shutter,focus,square,rest,bearings,echoes,actions]
})();
