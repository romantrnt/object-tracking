// Read the Rust delivery log before any subsequent simulation replaces it.
const radioRates=[5,10,20,25,50,100];
let radioHz=20;
wire('hzF',i=>{radioHz=radioRates[i];playing=false;model()});
let packets,withoutRadio,comparison,packetAt,countsF,flowKey='';
function collectFusion(args){
 packets=new Float64Array(rust.memory.buffer,rust.arrivals(),6001*6).slice();
 packetAt=new Int32Array(6001);
 let last=-1,used=0,allRadio=0;
 for(let i=0;i<6001;i++){
   if(packets[i*6]&4){last=i;allRadio++;if(packets[i*6+1])used++}
   packetAt[i]=last
 }
 countsF=[used,allRadio];
 const p=rust.lab_with_rate(...args,covered|4,radioHz);
 withoutRadio=new Float64Array(rust.memory.buffer,p,120020).slice();
 rust.release(p);
 comparison=measure(withoutRadio);
 flowKey=''
}
const stopsF=[1999,2024,2049,2874,3004];
function goMoment(i,keep=false){
 if(!keep){
  $('clear').click();frozen=3;tab(1);model()
 }
 inspect(stopsF[i],0)
}
wire('moments',i=>goMoment(i));
$('runF').onclick=()=>$('play').click();
$('seekF').oninput=()=>inspect(val('seekF'),0);
$('backF').onclick=()=>inspect(Math.max(0,Math.round(frame)-1),0);
$('nextF').onclick=()=>inspect(Math.min(6000,Math.round(frame)+1),0);
$('lagF').oninput=()=>{
 playing=false;
 const n=Math.round(frame),diff=val('lagF')-val('lag');
 // When inspecting a delivery, follow its capture time as the delay changes.
 if(packets[6*n]&4)frame=clamp(n+diff/2,0,6000);
 $('lag').value=val('lagF');model()
};
function pulsePlot(n){
 const {w,g,line,dot,txt}=canvas('pulses'),c=colors();
 const lag=val('lag'),span=Math.max(80,lag/2+34),hi=Math.max(span,n),lo=hi-span;
 const left=w<470?96:138,right=w-17,X=i=>left+(right-left)*(i-lo)/span;
 let start=-1;
 for(let i=lo;i<=hi+1;i++){
  if(i<=hi&&(data[20*i+19]&3)===3){if(start<0)start=i}
  else if(start>=0){g.fillStyle=G+'18';g.fillRect(X(start),5,X(i)-X(start),173);start=-1}
 }
 for(let j=0;j<=4;j++){
  const i=Math.round(lo+span*j/4);
  line([[X(i),5],[X(i),179]],grid,.7);
  txt(((i-n)*2>0?'+':'')+(i-n)*2+(i===n?' ms':''),X(i),200,D,12)
 }
 const rows=[['IMU',500,0,8,c[3]],['IR',125,8,1,c[0]],['Lighthouse',100,12,2,c[2]],['UWB',radioHz,lag,4,c[1]]];
 rows.forEach(([name,hz,delay,bit,col],j)=>{
   const y=23+j*41;
   txt(name,1,y-2,col,16,'left');txt(hz+' Hz · '+delay+' ms',1,y+13,D,w<470?11:13,'left');
   line([[left,y],[right,y]],grid,.9);
   for(let i=lo;i<=n;i++)if(packets[i*6]&bit){
    if(j===0)line([[X(i),y-4],[X(i),y+4]],col,1.3);
    else {dot([X(i),y],j===3?4.6:3,col);if(j===3&&!packets[i*6+1])dot([X(i),y],3,night?'#111':'white')}
   }
 });
 const a=packetAt[n],b=a-lag/2;
 if(a>=lo&&b>=lo&&lag>0){
   const x=X(b),end=X(a);
   line([[x,155],[x,170],[end,170],[end,155]],c[1],1.2);
   if(end-x>52)txt(lag+' ms',(x+end)/2,166,c[1],12)
 }
 line([[X(n),5],[X(n),180]],W,1.1)
}
function duel(n){
 const {w,h,line,dot,txt}=canvas('against'),top=Math.ceil(Math.max(21,total.max,comparison.max)*1.12);
 const X=i=>42+(w-61)*i/6000,Y=v=>h-28-v*(h-51)/top;
 for(let j=0;j<=4;j++){let i=j*1500;line([[X(i),15],[X(i),h-28]],grid,.7);txt(i/500+' s',X(i),h-7,D,12)}
 for(let v of [0,Math.round(top/2),top]){txt(v+'',36,Y(v)+4,D,12,'right');line([[42,Y(v)],[w-19,Y(v)]],grid,.7)}
 txt('mm',1,12,D,12,'left');
 line([[42,Y(20)],[w-19,Y(20)]],R,1,[3,3]);
 for(const [d,color] of [[withoutRadio,D],[data,colors()[1]]]){
   const pts=[];for(let i=0;i<=6000;i++)pts.push([X(i),Y(d[i*20+16])]);
   line(pts,color,1.45);dot(pts[n],3.7,color)
 }
 line([[X(n),9],[X(n),h-26]],W,1)
}
function fusion(n){
 if(!packets)return;
 const key=[n,playing,lang,night,$('pulses').clientWidth].join('/');
 if(key===flowKey)return;
 flowKey=key;
 const lag=val('lag'),a=packetAt[n],r=a*6,axes=packets[r+1],age=packets[r+2],tick=n*20,mask=data[tick+19],time=data[tick+18];
 const put=(id,t)=>{if($(id).textContent!==t)$(id).textContent=t};
 group('hzF',radioRates.indexOf(radioHz));
 group('moments',radioHz===20&&frozen===3&&lag===48&&!covered&&!ob&&!off&&!mode&&val('start')===4&&val('length')===2&&val('drift')===1&&val('noise')===1?stopsF.indexOf(n):-1);
 put('runF',playing?tr('Pause|Пауза|暂停'):tr('Play|Пуск|播放'));$('seekF').value=n;
 $('lagF').value=lag;put('lagFO',lag+' ms');put('clockF',timing(n));
 pulsePlot(n);duel(n);
 let active=['IR','Lighthouse','UWB','IMU'].filter((_,i)=>!(mask&1<<i));
 put('flowTitle',active.join(' + ')||tr('No inputs|Нет входных данных|无输入'));
 let state=tr('The two optical paths update pose independently in time.|У каждого оптического канала свой график поправок позы.|两条光路按各自的时间表校正位姿。');
 if((mask&3)===1)state=tr('Lighthouse can still correct the full pose.|Lighthouse ещё может уточнять всю позу.|Lighthouse 仍可校正完整位姿。');
 if((mask&3)===2)state=tr('Camera views can still correct the full pose.|Камеры ещё могут уточнять всю позу.|相机仍可校正完整位姿。');
 if((mask&3)===3)state=(mask&8?tr('Constant velocity, rotation held.|Сохраняем скорость и последний поворот.|按恒速外推，方向保持不变。'):tr('IMU carries the motion and rotation.|Движение и поворот считаем по IMU.|IMU 推算位移与旋转。'))+' '+(mask&4?tr('No new radio fixes.|Новых радиозамеров нет.|无新的无线定位。'):tr('Radio can adjust position only.|Радио может уточнить только XYZ.|无线电只能修正位置。'));
 put('flowPose',state);
 put('lastF',a<0?'—':timing(a-lag/2)+' → '+timing(a));
 const label=Array.from('XYZ').filter((_,i)=>axes&1<<i).join('');
 let reason=a<0?tr('Waiting for the first fix.|Ждём первый замер.|等待首个定位。'):age<24?tr('Skipped. Optical age at capture was |Пропуск. В момент замера оптике было |跳过。采样时光学数据时龄为 ')+age+' ms < 24 ms.':!axes?tr('Skipped. Every axis differed by over 400 mm.|Пропуск. По каждой оси расхождение больше 400 мм.|跳过。各轴残差均超过 400 毫米。'):tr('Optical age |Возраст оптики |光学时龄 ')+age+' ms ≥ 24 ms. '+tr('Corrected |Поправка по |校正 ')+label+tr('. Steps replayed · |. Повторено шагов · |。重放步数 ')+lag/2+'.';
 put('packetF',reason);
 put('deltaF',a>=0&&axes?'Δ (X, Y, Z) = ('+[3,4,5].map(i=>packets[r+i].toFixed(1)).join(', ')+') mm':'');
 put('gateF',tr('Optical age |Возраст оптики |光学时龄 ')+time+' ms · '+(time>80?tr('Output held|Вывод остановлен|暂停输出'):tr('Age test passed|Таймер разрешает вывод|时龄达标')));
 $('gateF').classList.toggle('red',time>80);
 put('actualF',tr('Current |Сейчас |当前 ')+mm(data[tick+16]));
 put('controlF',tr('No UWB |Без UWB |无 UWB ')+mm(withoutRadio[tick+16]));
 put('comparisonF',tr('Peak XYZ over 12 s |Пик XYZ за 12 с |12 秒内的尖端峰值 ')+mm(total.max)+tr(' versus | против |，对照组为 ')+mm(comparison.max)+'.');
 const change=withoutRadio[tick+16]-data[tick+16];
 put('instantF',Math.abs(change)<.05?tr('At this frame the two tip errors coincide to 0.1 mm.|На этом кадре ошибки совпадают с точностью до 0,1 мм.|此帧两组误差之差小于 0.05 毫米。'):(change>0?tr('At this frame UWB reduces the error by |На этом кадре с UWB ошибка меньше на |此帧使用 UWB 后误差减少 '):tr('At this frame UWB increases the error by |На этом кадре с UWB ошибка больше на |此帧使用 UWB 后误差增加 '))+mm(Math.abs(change))+'.');
 put('countF',tr('UWB packets used on arrival, at least one axis |Пакетов UWB с поправкой хотя бы по одной оси при получении |到达时至少校正一个轴的 UWB 数据包 ')+countsF.join(' / ')+'.')
}
