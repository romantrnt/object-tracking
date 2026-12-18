let focusMode=0,limits=[0,6000],bench=null,benchLang=-1;
const timing=n=>n<0?'—':(n/500).toFixed(3)+' s';
const entries=()=>[
 ['onset',tr('Optics lost|Перекрытие|光学中断')],['gap',tr('Output held|Стоп вывода|暂停输出')],
 ['firstOver',tr('First >20 mm|Первый >20 мм|首次超限')],['worst',tr('XYZ peak|Пик XYZ|尖端峰值')],
 ['release',tr('Output resumes|Вывод открыт|恢复输出')],['stable',tr('Within 20 mm for 100 ms|100 мс в допуске|连续达标 100 毫秒')]];
function inspect(n,focus){
 if(n<0)return;
 frame=n;playing=false;focusMode=focus;update()
}
function replayCase(mask,duration=2000,after=false){
 $('clear').click();frozen=mask;$('length').value=duration/1000;tab(1);model();
 if(after&&total.release>=0)inspect(total.release,3);
 else {frame=mask?1850:0;playing=true;rate=duration<=250?.25:1;update()}
 (after?$('scale'):$('room')).scrollIntoView({block:after?'center':'start'})
}
function fixedCases(){
 if(!bench)bench={cases:scenarios.map(mask=>measure(standard(rust,mask))),times:[50,100,250,500,1000,1500,2000,3000].map(t=>[t,measure(standard(rust,3,t))])};
 if(benchLang===lang)return;
 benchLang=lang;
 const labels=['None|Все работают|无','IR cameras|ИК-камеры|红外相机','Lighthouse|Lighthouse|Lighthouse','Both optical paths|Оба ИК-канала|两条光路','Optics and UWB|Оптика и UWB|光学及 UWB','All four inputs|Все четыре входа|全部四路'];

 const row=a=>a.map(v=>'<span>'+v+'</span>').join('');
 $('cases').innerHTML='<div>'+row([tr('Inputs removed|Отключено|停用输入'),tr('Tip peak|Пик XYZ|尖端峰值'),tr('Plane peak|Пик проекции|投影峰值'),tr('Shown on wall|На стене|实际显示'),tr('Output gap|Пауза|暂停时长')])+'</div>'+bench.cases.map((m,i)=>'<button>'+row([tr(labels[i]),mm(m.max),mm(m.peak),mm(m.maxWall),m.drop*2+' ms'])+'</button>').join('');
 wire('cases',i=>replayCase(scenarios[i]));
 $('durations').innerHTML=bench.times.map(([t,m])=>'<button><span>'+t+' ms</span><strong class="'+(m.max>20?'red':'mint')+'">'+mm(m.max)+'</strong></button>').join('');
 wire('durations',i=>replayCase(3,bench.times[i][0]));
 $('recover').onclick=()=>replayCase(3,2000,true);
}
function reportEvents(){
 fixedCases();
 let focus=[0,total.worst,total.planeFrame,total.release];
 if(focus[focusMode]<0)focusMode=0;
 group('scale',focusMode);
 $('scale').lastElementChild.disabled=total.release<0;
 const t=focus[focusMode],r=focusMode===3?60:175;
 limits=focusMode?[Math.max(0,t-r),Math.min(6000,t+r)]:[0,6000];
 const events=entries();
 $('events').innerHTML=events.map(([k,label])=>'<button '+(total[k]<0?'disabled':'')+'><span>'+label+'</span><strong>'+timing(total[k])+'</strong></button>').join('');
 wire('events',i=>{let k=events[i][0];inspect(total[k],k==='stable'||k==='release'?3:k==='worst'?1:0)});
 wire('scale',i=>inspect(i?focus[i]:frame,i));
 $('stats').innerHTML=[[tr('Tip peak|Пик XYZ|尖端峰值'),mm(total.max)],[tr('Tip P95|XYZ P95|尖端 P95'),mm(total.p95)],[tr('Plane peak|Пик проекции|投影峰值'),mm(total.peak)],[tr('Shown on wall|На стене|实际显示'),total.maxWall<0?'—':mm(total.maxWall)],[tr('Output held|Пауза|暂停'),2*total.drop+' ms'],[tr('Fresh and ≤20 mm|Свежие и ≤20 мм|有效且达标'),(total.within/60.01).toFixed(1)+'%']].map(([l,v])=>'<div>'+l+'<strong>'+v+'</strong></div>').join('')
}
function chart(n){
 let {w,h,g,line,dot,txt}=canvas('chart'),[lo,hi]=limits;
 if(n<lo||n>hi){focusMode=0;limits=[lo=0,hi=6000];group('scale',0)}
 let top=20;
 for(let i=lo;i<=hi;i++)top=Math.max(top,data[i*20+16],data[i*20+17]);
 const inc=10**Math.floor(Math.log10(top))/2,mx=Math.ceil(top*1.07/inc)*inc;
 const X=i=>42+(w-64)*(i-lo)/(hi-lo),Y=v=>h-32-(h-48)*v/mx;
 let start=-1;
 for(let i=lo;i<=hi+1;i++){
   if(i<=hi&&(data[20*i+19]&3)===3){if(start<0)start=i}
   else if(start>=0){g.fillStyle=G+'1a';g.fillRect(X(start),10,X(i)-X(start),h-42);start=-1}
 }
 for(const [a,b] of total.spans)if(a<hi&&b>lo)line([[X(Math.max(a,lo)),h-28],[X(Math.min(b,hi)),h-28]],D,3);
 const ticks=w<560?4:8;
 for(let j=0;j<=ticks;j++){let i=Math.round(lo+(hi-lo)*j/ticks);line([[X(i),9],[X(i),h-32]],grid,.7);txt((i/500).toFixed(focusMode?3:1),X(i),h-6,D,12)}
 for(let y of [0,mx/2,mx]){line([[42,Y(y)],[w-22,Y(y)]],grid,.8);txt(y>=10000?(y/1000).toFixed(1)+'k':+y.toFixed(1)+'',37,Y(y)+4,D,12,'right')}
 line([[42,Y(20)],[w-22,Y(20)]],R,1,[4,4]);
 for(const k of [17,16]){
   g.beginPath();for(let i=lo;i<=hi;i++)g.lineTo(X(i),Y(data[i*20+k]));
   g.strokeStyle=k===16?M:G;g.lineWidth=1.6;g.setLineDash([]);g.stroke();
   const peak=k===16?total.worst:total.planeFrame;
   if(peak>=lo&&peak<=hi){dot([X(peak),Y(data[peak*20+k])],4,k===16?M:G);dot([X(peak),Y(data[peak*20+k])],2,night?'#111':'white')}
 }
 line([[X(n),6],[X(n),h-24]],W,1.1);
 for(let k of [17,16])dot([X(n),Y(data[n*20+k])],4,k===16?M:G);
 const d=data.subarray(n*20,n*20+20);
 $('now').textContent=timing(n)+'    ·    XYZ '+mm(d[16])+'    ·    '+tr('Plane |Проекция |投影 ')+mm(d[17])+'    ·    '+tr('Optical age |Возраст оптики |光学时龄 ')+d[18]+' ms';
}
