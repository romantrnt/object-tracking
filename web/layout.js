const plates=@@BODIES@@;
let ledMode=0,sliceMode=1;
const sliceData=[.65,1.5,2.5].map(z=>stationSlice(rust,z));
wire('ledCount',i=>{ledMode=i;drawGrip()});
wire('slices',i=>{sliceMode=i;drawSlices()});
function drawLayouts(){
 const plate=$('bodyPlate');
 if(plate.dataset.locale!==String(lang)){
  plate.src='data:image/png;base64,'+plates[lang];plate.dataset.locale=lang;
  plate.alt=tr('Section from the antenna, cell and IMU to the Tundra and tip P|Разрез от антенны, батареи и IMU до Tundra и кончика P|从天线、电池和 IMU 到 Tundra 与尖端 P 的剖面')
 }
 drawGrip();drawSlices()
}
function drawGrip(){
 group('ledCount',ledMode);
 const n=ledMode?8:4,c=val('hand'),{free,lo,hi,remaining}=gripTest(c,36,n);
 $('handV').textContent=c+'%';
 const {w,h,g,line,txt,dot}=canvas('handMap'),x=v=>47+(w-74)*v/100,y=a=>h-32-(h-58)*a/360;
 g.fillStyle=night?'#493925':'#f6ead7';g.fillRect(x(lo),y(360),x(hi)-x(lo),y(0)-y(360));
 for(const a of [0,90,180,270,360]){
  line([[x(0),y(a)],[x(100),y(a)]],grid);txt(a+'°',38,y(a)+4,D,13,'right')
 }
 for(const v of [0,25,50,75,100])txt(v+'%',x(v),h-9,D,13);
 txt(lo+'–'+hi+'%',x(c),16,G,14);
 free.forEach((f,i)=>{
  const [s,a]=pattern[i],u=x(s),v=y(a);
  if(f)dot([u,v],5,M);
  else for(const sign of [-1,1])line([[u-4,v+sign*4],[u+4,v-sign*4]],R,2)
 });
 const status=tr('Uncovered|Открыто|未遮挡')+' '+remaining+' / '+n+'. ';
 const note=remaining<3?tr('Two 3D points leave rotation about their line undetermined.|По двум точкам в пространстве нельзя определить поворот вокруг соединяющей их прямой.|仅凭两个三维点不能确定绕连线的旋转。'):tr('Three identified, non-collinear 3D points suffice for a rigid pose. The cameras must still see and triangulate them.|Для позы достаточно трёх опознанных 3D-точек вне одной прямой. Камерам ещё нужно увидеть их и восстановить координаты.|三个已识别且不共线的三维点可确定位姿。相机还需要看到这些点并进行三角测量。');
 $('handResult').textContent=status+note;
 $('handMap').setAttribute('aria-label',status+tr('Covered LEDs|Закрыты диоды|被遮挡的发光点')+' '+free.map((ok,i)=>ok?'':i+1).filter(Boolean).join(', '))
}
function drawSlices(){
 group('slices',sliceMode);
 const {w,h,g,line,txt,dot}=canvas('slicesMap'),{cells,counts,z,exterior}=sliceData[sliceMode];
 const swatches=['#f9eeee','#e0edf5','#a5c9e2','#5593bc','#1b557f'];
 const size=Math.floor(Math.min(w/2-18,h-79)),top=30,step=size/40;
 const totals=counts.map(row=>row.slice(2).reduce((a,b)=>a+b,0));
 for(let k=0;k<2;k++){
  const cx=w*(.25+.5*k),x=Math.round(cx-size/2);
  txt(k?'N1 – N4':'N1 + N3',cx,18,W,15);
  cells.forEach((pair,i)=>{
   g.fillStyle=pair?swatches[pair[k]]:'#eceae5';
   g.fillRect(x+i%40*step,top+Math.floor(i/40)*step,step+.35,step+.35)
  });
  line([[x+size*.2,top+size*.66],[x+size*.8,top+size*.66]],'#a36009',2,z>2.4?[4,4]:[]);
  corner.forEach(([a,b],j)=>{if(k||j%2===0){const pt=[x+size*a/10,top+size*(1-b/10)];dot(pt,5,'#fff');dot(pt,3.8,'#346e39')}});
  txt(totals[k]+' / '+exterior,cx,top+size+20,M,15)
 }
 for(let i=1;i<=4;i++){const u=w/2+(i-2.5)*49;g.fillStyle=swatches[i];g.fillRect(u-15,top+size+31,15,10);txt(String(i),u+10,top+size+41,D,13)}
 const sentence=tr('Points with at least two clear paths|Точки с двумя и более открытыми лучами|至少两条光路畅通的点数')+' · '+totals.join(' → ')+tr(' of | из | / ')+exterior+'. '+(z>2.4?tr('The slice passes above the screen.|Срез проходит выше ширмы.|切面高于屏风。'):tr('24 points lie inside the screen and are excluded.|24 точки внутри ширмы исключены.|已排除屏风内的 24 个点。'));
 $('sliceResult').textContent=sentence;$('slicesMap').setAttribute('aria-label',sentence)
}
