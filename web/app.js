'use strict';
const $=x=>document.getElementById(x),all=x=>[...document.querySelectorAll(x)];
let M,G,B,D,R,W,grid,night=false;
function palette(dark){
 night=dark;
 document.documentElement.classList.toggle('night',dark);
 [M,G,B,D,R,W,grid]=dark?['#78bce4','#f4db5a','#9bc879','#bbbbbb','#fa866c','#fafafa','#393939']:['#19598b','#a36009','#346e39','#575757','#bd3824','#151515','#dddddd'];
 $('theme').textContent=dark?'☀':'☾';
}
try{palette(localStorage.getItem('objectTheme')==='dark')}catch{palette(false)}
$('theme').onclick=()=>{palette(!night);try{localStorage.setItem('objectTheme',night?'dark':'light')}catch{}translate(lang)};
const notes=[
['Nine mounts|Девять узлов|九个安装点','Four upper mounts carry IR cameras, Lighthouse 2.0 and UWB. Four low mounts and the ceiling centre carry IR, UWB and an optional RGB-D camera. In metres, the corners use x,y = 0.6 or 9.4 at z = 2.75 and 0.65. The ceiling unit is at (5,5,2.9). The geometric model omits lens limits.|Вверху по углам стоят ИК-камеры, Lighthouse 2.0 и UWB. На нижних узлах и в центре потолка расположены ИК и UWB. RGB-D даёт дополнительный ракурс. Координаты углов по X и Y равны 0,6 или 9,4 м, высоты 2,75 и 0,65 м. Центр потолка — (5, 5, 2,9). Модель не учитывает ограничения объективов.|四个上方节点安装红外相机、Lighthouse 2.0 和 UWB。四个低位节点及天花板中心配置红外相机、UWB 和选配的 RGB-D 相机。角点 x、y 取 0.6 或 9.4 米，高度为 2.75 和 0.65 米。顶点为 (5, 5, 2.9)。几何模型未考虑镜头视场限制。'],
['Two optical paths|Два оптических пути|两条光路','Valve stations sweep the room. Tundra detects the sweeps on the object. In reverse, synchronized cameras triangulate an asymmetric set of IR emitters on the handle. Both paths can lose sight together. Test optical interference with each emitter group switched on separately.|Станции Valve сканируют комнату, а Tundra на контроллере принимает сигналы. В обратную сторону синхронные камеры видят асимметричную группу ИК-диодов на ручке и находят их координаты по пересечению лучей. Оба пути можно закрыть одновременно. Засветку проверяем поочерёдным включением излучателей.|Valve 基站扫描房间，物体上的 Tundra 接收信号。反向路径由同步相机对外壳上不对称分布的红外灯进行三角测量。遮挡可能同时破坏两条光路。依次开启各组发射器以检查干扰。'],
['Behind a curtain|За ширмой|遮挡之后','An inertial sensor carries motion between observations. UWB measures radio travel time and helps bound drift, but reflections and bodies can bias ranges. An electromagnetic coil tracker merits a separate trial near a wall. None of these assumptions proves a 20 mm maximum through arbitrary obstacles.|Инерциальный датчик помогает восстановить движение между замерами. UWB измеряет время полёта радиосигнала и сдерживает дрейф, но отражения и тело человека искажают дальности. Магнитный трекер с катушками стоит испытать локально у стены. Предел 20 мм при любых перекрытиях пока не доказан.|惯性传感器在观测之间推算运动。UWB 根据无线电传播时间测距，帮助限制漂移，但反射和人体会引入偏差。可在墙边单独测试线圈式电磁跟踪。无法据此保证任意遮挡下的最大误差不超过 20 毫米。'],
['From pose to pixels|От позы к пикселям|从位姿到像素','Transform every tracker to the calibrated tip frame. An error-state Kalman filter could combine timed observations with uncertainty checks. Send time, XYZ, quaternion, confidence and stroke ID over OSC. Intersect the object axis with the surveyed wall mesh in TouchDesigner. Break the stroke on loss.|Приведи каждый трекер к откалиброванному кончику. Возможный вариант — фильтр Калмана, объединяющий замеры с учётом времени и неопределённости. По OSC передай время, XYZ, кватернион, качество и номер штриха. В TouchDesigner пересекай ось объекта с измеренной сеткой стены. При потере позы разрывай штрих.|将各跟踪器转换到标定后的尖端坐标系。实际系统可使用误差状态卡尔曼滤波，按时间和不确定度融合观测。通过 OSC 发送时间、XYZ、四元数、质量和笔画编号。在 TouchDesigner 中求控制器轴线与实测墙面网格的交点，丢失时断笔。'],
['Independent validation|Независимая проверка|独立验证','Use an independent reference at corners, edges and centre. Compare simultaneous 3D tip positions, then measure the visible wall spot separately. Report the largest error, loss duration, availability and recovery jumps, including abrupt reversals. A missing sample is a failure for continuous tracking.|Проверь центр, углы и края независимым эталоном. Сравни одновременные XYZ кончика, отдельно измерь видимое пятно на стене. Зафиксируй максимум, длительность потерь, доступность и скачок возврата, в том числе на резких разворотах. Для непрерывного трека пропуск считается отказом.|在中心、边缘和角落用独立基准进行测试。对比同时刻的尖端三维坐标，单独测量墙上可见落点。报告最大误差、丢失时间、可用率和恢复跳变，并包含急转测试。连续跟踪中缺失样本即失败。']];
$('notes').innerHTML=notes.map(([h,p])=>'<details><summary>'+h+'</summary><p>'+p+'</p></details>').join('');
$('refs').innerHTML=(@@LINKS@@).map((l,i)=>'<a target="_blank" rel="noopener" href="'+l+'">'+['Valve','Tundra','PrimeX 22','Active Tag','NatNet','Femto Mega','Orbbec Sync','DW3110','UTrack3D','Polhemus','PX4 EKF','1€ Filter','OSC In CHOP','Meta'][i]+'</a>').join('');
const icons=["<svg viewBox=\"0 0 60 36\"><path fill=\"#14336b\" d=\"M0 0H60V36H0Z\"/><path stroke=\"white\" stroke-width=\"8\" d=\"M0 0L60 36M60 0L0 36\"/><path stroke=\"#cc1734\" stroke-width=\"3.5\" d=\"M0 0L60 36M60 0L0 36\"/><path stroke=\"white\" stroke-width=\"12\" d=\"M30 0V36M0 18H60\"/><path stroke=\"#cc1734\" stroke-width=\"7\" d=\"M30 0V36M0 18H60\"/></svg>", "<svg viewBox=\"0 0 60 36\"><path fill=\"white\" d=\"M0 0H60V12H0Z\"/><path fill=\"#1550ac\" d=\"M0 12H60V24H0Z\"/><path fill=\"#e43839\" d=\"M0 24H60V36H0Z\"/></svg>", "<svg viewBox=\"0 0 60 36\"><path fill=\"#e02b23\" d=\"M0 0H60V36H0Z\"/><path id=\"star\" fill=\"#ffdc27\" d=\"M10 3L11.7 8H17L12.7 11L14.3 16L10 13L5.7 16L7.3 11L3 8H8.3Z\"/><use href=\"#star\" transform=\"translate(17 1) scale(.32)\"/><use href=\"#star\" transform=\"translate(21 6) scale(.32)\"/><use href=\"#star\" transform=\"translate(21 12) scale(.32)\"/><use href=\"#star\" transform=\"translate(17 17) scale(.32)\"/></svg>"];
const rust=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob('@@WASM@@'),x=>x.charCodeAt(0)))).exports;
@@LAB@@
$('lag').oninput=model;$('play').onclick=()=>{playing=!playing;update()};
$('step').onclick=()=>{playing=false;frame=Math.min(6000,Math.round(frame)+10);update()};
$('seek').oninput=()=>{playing=false;frame=+$('seek').value;update()};
$('speed').onclick=()=>{rate=rate==1?.25:rate==.25?.5:rate==.5?2:1;update()};
window.onkeydown=e=>{if(e.code==='Space'&&!e.defaultPrevented&&!e.target.isContentEditable&&!['INPUT','BUTTON','SUMMARY','SELECT','TEXTAREA','A'].includes(e.target.tagName)){e.preventDefault();$('play').click()}};
$('csv').onclick=()=>{let rows=['time_ms,true_x,true_y,true_z,true_yaw,true_pitch,true_roll,x,y,z,yaw,pitch,roll,real_u,real_v,u,v,tip_mm,wall_mm,optical_age_ms,loss_mask,covered_mask,powered_mask,geometric_view_mask,lighthouse_views,camera_views,age_ok,wall_output,arrivals_mask,uwb_axes_mask,uwb_capture_optical_age_ms,uwb_dx_mm,uwb_dy_mm,uwb_dz_mm,uwb_hz,uwb_lag_ms'];for(let i=0;i<=6000;i++){
 const d=data.subarray(i*20,i*20+20),seen=visibility(d),ok=d[18]<=80;
 rows.push([i*2,...d,covered,511&~off,seen,d[19]&2?0:pop(seen&15),d[19]&1?0:pop(seen),+ok,+(ok&&d[14]>=0&&d[14]<=10&&d[15]>=0&&d[15]<=3),...packets.subarray(6*i,6*i+6),radioHz,val("lag")].join(','))
}let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\n')],{type:'text/csv'}));a.download='tracking-'+covered+'-'+frozen+'-'+off+'-'+$('lag').value+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
function canvas(id){let c=$(id),w=c.clientWidth,h=c.clientHeight,r=Math.min(2,devicePixelRatio),g=c.getContext('2d');if(c.width!==Math.round(w*r)||c.height!==Math.round(h*r)){c.width=Math.round(w*r);c.height=Math.round(h*r)}g.setTransform(r,0,0,r,0,0);g.clearRect(0,0,w,h);g.lineCap='round';g.lineJoin='round';
function line(a,color,width=1,dash=[],fill=false){g.beginPath();a.forEach(([x,y])=>g.lineTo(x,y));g.strokeStyle=color;g.lineWidth=width;g.setLineDash(dash);g.stroke();if(fill){g.fillStyle=fill;g.fill()}}
function dot([x,y],s,col){g.fillStyle=col;g.beginPath();g.arc(x,y,s,0,7);g.fill()}
function txt(s,x,y,col=W,size=14,align='center'){g.font=size+'px CM, Georgia, serif';g.fillStyle=col;g.textAlign=align;g.fillText(s,x,y)}
return {w,h,g,line,dot,txt}}
function geometry(){
 const a=['arm','yaw','pitch','roll'].map(k=>{let v=+$(k).value;$(k+'V').textContent=v+(k==='arm'?' cm':'°');return v});
 const r=Array.from({length:14},(_,k)=>rust.pose(k,5,5,1.5,a[1],a[2],a[3],a[0]/100));
 let {w,h,line,txt,dot}=canvas('vector'),s=Math.min(w/11,h/6.8),u=w/2,v=h*.63;
 const P=(x,y,z)=>[u+s*(x-5),v-s*((y-5)*.42+(z-1.5)*.91)];
 line([P(0,10,0),P(0,10,3),P(10,10,3),P(10,10,0),P(0,10,0)],D,1);
 for(let i=1;i<10;i++)line([P(i,10,0),P(i,10,3)],grid);
 for(let i=1;i<3;i++)line([P(0,10,i),P(10,10,i)],grid);
 let valid=Number.isFinite(r[6]),c=P(5,5,1.5),t=P(...r),end=valid?P(...r.slice(6)):P(5+r[3]*3.5,5+r[4]*3.5,1.5+r[5]*3.5);
 let b=a[1]*Math.PI/180,j=a[2]*Math.PI/180,k=a[3]*Math.PI/180;
 let side=[cos(b)*cos(k)+sin(b)*sin(j)*sin(k),-sin(b)*cos(k)+cos(b)*sin(j)*sin(k),-cos(j)*sin(k)];
 line([t,end],valid?G:R,1.8,[5,3]);if(valid){dot(end,4,G);txt('H',end[0]+10,end[1]-6,G,17)}
 let handle=[5,5,1.5].map((m,i)=>m-r[3+i]*a[0]/100);
 line([P(...handle),t],W,6);line([c,P(...side.map((z,i)=>[5,5,1.5][i]+z*.44))],B,3);
 dot(c,3,W);dot(t,4,M);txt('C',u-13,v+19,W,16);txt('P',t[0]+13,t[1]+16,M,16);
 function values(start,count){return r.slice(start,start+count).map(x=>Math.abs(x)<.0005?'0.000':x.toFixed(3)).join(', ')}
 $('vectors').innerHTML=[['P (m)',values(0,3)],['d',values(3,3)],['q (xyzw)',values(9,4)],['H (m)',valid?values(6,3):tr('Outside the wall|Нет пересечения со стеной|未击中墙面')]].map(([l,q])=>'<i>'+l+'</i><output>'+q+'</output>').join('')
}
all('#geometry input').forEach(e=>e.oninput=geometry);$('zero').onclick=()=>{for(let k of ['yaw','pitch','roll'])$(k).value=0;geometry()};

function diagrams(){geometry();drawLayouts();research.draw();insideLab.draw();evidenceLab.draw();
let {w,h,line,dot,txt}=canvas('history'),m=+$('meas').value,k=$('gain').value/100,v=rust.replay(40,20,m,k),X=t=>28+(w-90)*t/40,Y=p=>h-30-(h-54)*p/48;
$('measVal').textContent=mm(m);$('gainVal').textContent=Math.round(k*100)+'%';
for(let t of [0,20,40]){line([[X(t),10],[X(t),h-25]],grid);txt(t+' ms',X(t),h-4,D,13)}
line([[X(0),Y(0)],[X(40),Y(40)]],D,1.5,[5,5]);line([[X(0),Y(0)],[X(20),Y(20)],[X(20),Y(v-20)],[X(40),Y(v)]],M,2.5);
dot([X(20),Y(m)],4,G);txt(m+' mm',X(20)-13,Y(m)-15,G);dot([X(40),Y(v)],5,M);txt(v.toFixed(1),X(40)+30,Y(v)+5,M,16);txt('40',X(40)-6,Y(40)+27,D);
$('result').textContent='40 + '+k.toFixed(2)+' × ('+m+' − 20) = '+mm(v);
({w,h,line,dot,txt}=canvas('angularRays'));let dist=+$('dist').value,a=+$('angle').value,b=+$('incl').value;
$('distVal').textContent=dist+' m';$('angleVal').textContent=a.toFixed(2)+'°';$('inclVal').textContent=b+'°';
let end=w-80,sy=h-52,py=sy-b*1.6,ey=py-a*29;line([[end,10],[end,h-14]],D,2);line([[28,sy],[end,sy]],grid,1,[4,5]);line([[28,sy],[end,py]],M,2);line([[28,sy],[end,ey]],G,2);dot([28,sy],6,W);dot([end,py],4,M);dot([end,ey],4,G);txt(dist+' m',w*.44,h-22,D);txt('Δ',end+18,(py+ey)/2+4,G,19);$('hit').textContent='Δ = '+mm(rust.wall(dist,a,b));$('hit').style.color=rust.wall(dist,a,b)>20?G:M}
all('.split input').forEach(el=>el.oninput=diagrams);
let strokes=[],sample=true,pad=$('pad');
function example(){sample=true;strokes=[Array.from({length:148},(_,i)=>[.045+.91*i/147,.5+.29*sin(i*.088)+.057*sin(i*3.74)+.027*cos(i*1.55),i*.013])];paint()}
function paint(){let {w,h,g,line,dot}=canvas('pad');for(let x=0;x<w;x+=32)line([[x,0],[x,h]],grid);for(let y=0;y<h;y+=32)line([[0,y],[w,y]],grid);
let sm=$('smooth').value/100;
for(let arr of strokes){let points=[],prev,vx=0,vy=0;
arr.forEach(([x,y,t],i)=>{let raw=[x*w,y*h];dot(raw,2.2,night?'#999':'#999');if(!i){prev=raw;points.push(raw);return}
let dt=Math.max(.002,t-arr[i-1][2]),dv=rust.alpha(dt,0,1,0);
vx+=dv*((x-arr[i-1][0])/dt-vx);vy+=dv*((y-arr[i-1][1])/dt-vy);
let a=sm===0?1:rust.alpha(dt,Math.hypot(vx,vy),.6+17*(1-sm)**3,3*(1-sm));
prev=prev.map((p,j)=>p+a*(raw[j]-p));points.push(prev)});
if(!points.length)continue;dot(points[0],1.6,G);g.beginPath();g.moveTo(...points[0]);
for(let i=1;i<points.length;i++){let a=points[i-2]||points[0],b=points[i-1],c=points[i],d=points[i+1]||c;
g.bezierCurveTo(...b.map((v,k)=>v+(c[k]-a[k])/6),...c.map((v,k)=>v-(d[k]-b[k])/6),...c)}
g.lineWidth=2.8;g.strokeStyle=G;g.stroke()}}
function add(e){let b=pad.getBoundingClientRect();strokes.at(-1).push([(e.clientX-b.x)/b.width,(e.clientY-b.y)/b.height,e.timeStamp/1000]);paint()}
pad.onpointerdown=e=>{if(!e.isPrimary)return;pad.setPointerCapture(e.pointerId);if(sample)strokes=[];sample=false;strokes.push([]);add(e)};
pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))add(e)};
$('smooth').oninput=paint;$('example').onclick=example;$('erase').onclick=()=>{sample=false;strokes=[];paint()};
let pt=0,runP=playing;
$('freezeP').onclick=()=>{runP=!runP};
function predict(){
let {w,h,line,txt,dot}=canvas('prediction'),dt=$('ahead').value/1000;
$('freezeP').textContent=runP?tr('Pause result|Остановить опыт|暂停实验'):tr('Continue|Продолжить|继续实验');
$('aheadV').textContent=$('ahead').value+' ms';
let vals=[0,1,2].map(i=>rust.advance(pt,i?.06:0,i===2?dt:0));
for(let i=0;i<3;i++){let y=35+65*i;line([[20,y],[w-20,y]],grid,1);dot([w/2+vals[i]*w*.39,y],7,[W,B,G][i])}
let x=w/2+vals[0]*w*.39;line([[x,35],[x,177]],D,1,[3,4]);$('pe').textContent='Δ = '+mm(Math.abs(vals[0]-vals[2])*500)}
let last=performance.now();function tick(t){if(playing){frame=(frame+Math.min(100,t-last)*.5*rate)%6001;render()}if(runP)pt+=Math.min(100,t-last)*.0005;predict();last=t;requestAnimationFrame(tick)}
window.onresize=()=>{render();diagrams();paint()};group('sections',0);model();example();let initial=0;try{initial=Number(localStorage.getItem('otLanguage'))||0}catch{}const query=new URLSearchParams(location.search);
const language=['en','ru','zh'].indexOf(query.get('lang'));
translate(language>=0?language:initial);restoreScene();
if(!query.has('scene')&&query.has('moment')&&['before','skip','radio','late','back'].includes(query.get('moment'))){
 goMoment(['before','skip','radio','late','back'].indexOf(query.get('moment')));
 requestAnimationFrame(()=>$('fusion').scrollIntoView({behavior:'instant'}))
}else if(!query.has('scene')&&query.has('case')){
 const i=names.indexOf(query.get('case'));
 if(i>=0)replayCase(scenarios[i],2000,query.get('focus')==='return');
}
else if(!query.has('scene')&&['','#room','#fusion'].includes(location.hash)){
 frozen=3;frame=playing?1850:2049;model();
 if(location.hash==='#fusion')goMoment(2,true)
}
requestAnimationFrame(tick);
