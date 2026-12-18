// Colour identifies an instrument. Arrow direction identifies the emitter.
// Both optical paths use the same reference point in the geometric sandbox.
let layer=0,covered=0;
const parts=j=>j<4?[0,1,2]:j===8?[0,1,3,4]:[0,1,3];
const chip=(k,compact=false)=>'<span class="sensor k'+k+'">'+(compact?['IR','U','L','D*','S']:['IR','UWB','Valve','D*','Sync'])[k]+'</span>';
const colors=()=>night?['#81c9fd','#c8a7ff','#9edb91','#ffcb72','#69d6cb']:['#175f9e','#7244a3','#32702d','#985807','#00706d'];
function opticsControl(){
 wire('routes',i=>{layer=i;if(view===2)view=0;update()});
 wire('cover',i=>{covered^=i===0?2:1;model()});
 $('bothOff').onclick=()=>{covered=covered===3?0:3;model()};
 $('returnRoom').onclick=()=>{view=0;layer=0;chosen=0;tab(3);update();$('room').scrollIntoView()};
}
function opticalState(seen,mask){
 group('routes',layer);
 let a=pop(seen&15),b=pop(seen);
 let status=(bit,hits,max)=>covered&bit?tr('Covered|Закрыто|已遮盖'):mask&bit?(hits<(bit===1?2:1)?tr('Too few views|Мало ракурсов|视角不足'):tr('Frozen|Пауза|冻结')):hits+'/'+max;
 for(let [idx,bit] of [2,1].entries()){
  let state=status(bit,bit===2?a:b,bit===2?4:9),on=!(mask&bit);
  for(let id of [idx?'up':'down',idx?'up2':'down2']){
    if($(id).textContent!==state)$(id).textContent=state;
    $(id).classList.toggle('red',!on)
  }
  $('optical').classList.toggle('lost'+bit,!on);
  document.getElementById('optical').classList.toggle('covered'+bit,!!(covered&bit));
  const control=$('cover').children[idx], label=tr(idx===0?(covered&bit?'Uncover Tundra|Открыть Tundra|露出 Tundra':'Cover Tundra|Закрыть Tundra|遮住 Tundra'):(covered&bit?'Uncover LEDs|Открыть диоды|露出发光点':'Cover LEDs|Закрыть диоды|遮住发光点'));
  if(control.firstChild.textContent!==label)control.firstChild.textContent=label;
  control.setAttribute('aria-pressed',!!(covered&bit))
 }
 let both=covered===3;
 $('bothOff').textContent=both?tr('Uncover both|Открыть оба|移除遮挡'):tr('Cover both|Закрыть оба|全部遮挡');
 $('bothOff').setAttribute('aria-pressed',both);
 let state=mask&3;
 let message=[
 'Both channels supply pose observations.|Оба канала дают наблюдения позы.|两条通道均提供位姿观测。',
 'Only the sweep reaches a tracked receiver. SteamVR still has optical input.|Остался проход лазера по Tundra. У SteamVR есть оптические измерения.|仅 Tundra 接收扫描光，SteamVR 仍有光学输入。',
 'The cameras still see the LEDs. Their views can recover the pose.|Камеры по-прежнему видят диоды. По их ракурсам можно восстановить позу.|相机仍能看见发光点，可以多视角估计位姿。',
 'No fresh optical pose. The model holds the stroke after 80 ms without optical updates.|Новых оптических измерений нет. Через 80 мс без обновлений модель прерывает штрих.|光学观测中断，模型在失去光学更新 80 毫秒后停止绘制。'
 ][state];
 if($('verdict').textContent!==tr(message))$('verdict').textContent=tr(message);
 $('optical').classList.toggle('paused',!playing)
}
function ray(g,line,dot,A,Z,color,offset,near,cut,flow,selected){
 let dx=Z[0]-A[0],dy=Z[1]-A[1],len=Math.hypot(dx,dy);
 if(len<5)return;
 let ux=dx/len,uy=dy/len,at=t=>[A[0]+dx*t-uy*offset,A[1]+dy*t+ux*offset];
 let a=at(0),b=at(cut),dark=selected?'ff':near?'93':'70';
 line([a,b],color+dark,selected?2:1.1,near?[]:[4,3]);
 if(cut<1){let [x,y]=b;line([[x-4,y-4],[x+4,y+4]],R,2);line([[x+4,y-4],[x-4,y+4]],R,2)}
 if(len*cut<22)return;
 let [x,y]=at(cut*(near?.4:.43)),l=selected?9:7;
 g.beginPath();g.moveTo(x+ux*l*.65,y+uy*l*.65);
 g.lineTo(x-ux*l*.55-uy*l*.48,y-uy*l*.55+ux*l*.48);
 g.lineTo(x-ux*l*.55+uy*l*.48,y-uy*l*.55-ux*l*.48);
 g.closePath();g.fillStyle=color;g.fill();
 dot(at(cut*(.06+.88*flow)),selected?3.2:2.1,color)
}
function labelParts(g,b,w,mask){
 const {j,x,y,w:width,h:height,label,on}=b,small=w<530,big=w>=690;
 const tags=parts(j),names=big?['IR','UWB','Valve','D*','Sync']:['IR','U','L','D*','S'];
 const picked=j===chosen,ink=colors(),paper=night?'#08090a':'#fff';
 g.save();g.setLineDash([]);g.fillStyle=paper;g.lineWidth=picked?1.6:.75;
 g.strokeStyle=picked?W:on?grid:D;
 g.beginPath();g.roundRect(x-width/2,y-height/2,width,height,4);g.fill();g.stroke();
 g.textAlign='center';g.font='600 11px system-ui';
 let cx=small?x:x-width/2+16,cy=small?y-3:y+4;
 if(picked){g.fillStyle=W;g.beginPath();g.roundRect(cx-13,cy-11,26,14,2);g.fill()}
 g.fillStyle=picked?paper:on?W:D;g.fillText(label,cx,cy);
 g.font=small?'bold 10px system-ui':'600 11.5px system-ui';
 let gap=small?4:7,ws=tags.map(k=>g.measureText(names[k]).width);
 let left=x+(small?0:14)-(ws.reduce((sum,n)=>sum+n,0)+(tags.length-1)*gap)/2;
 tags.forEach((k,i)=>{
  let inactive=!on||(k===0&&(mask&1))||(k===2&&(mask&2))||(k===1&&(mask&4));
  let yy=y+(small?11:4);
  g.fillStyle=on?ink[k]:D;g.fillText(names[k],left+ws[i]/2,yy);
  if(inactive)g.fillRect(left-1,yy-4,ws[i]+2,1.2);
  left+=ws[i]+gap
 });
 g.restore()
}

// Stable order for scene links. Explicit ranges also bound untrusted URL input.
function sceneFields(){return Object.values(settings).flat().map(([key])=>key)}
function sceneLink(){
 const panes=all('.pane'), tabIndex=panes.findIndex(p=>!p.hidden);
 const values=[lang,Math.round(frame),mode,ob,off,view,chosen,layer,covered,frozen,rate,yaw,tilt,zoom,tabIndex,...sceneFields().map(val)];
 const u=new URL(location.href);
 u.search='';u.hash='room';u.searchParams.set('scene',values.map(n=>+n.toFixed(6)).join('_'));
 if(radioHz!==20)u.searchParams.set('hz',radioHz);
 return u.href
}
function restoreScene(){
 const saved=new URL(location.href).searchParams.get('scene');
 if(!saved||saved.length>520)return;
 const v=saved.split('_').map(Number),keys=sceneFields();
 if(v.length!==15+keys.length||!v.every(Number.isFinite))return;
 const limits=[2,6000,3,2,511,3,8,3,3,15];
 if(limits.some((m,i)=>v[i]<0||v[i]>m||!Number.isInteger(v[i])))return;
 [lang,frame,mode,ob,off,view,chosen,layer,covered,frozen]=v;
 rate=[.25,.5,1,2].includes(v[10])?v[10]:1;
 yaw=v[11]%(Math.PI*2);tilt=clamp(v[12],.1,1.56);zoom=clamp(v[13],.65,2.8);
 $('length').max=12;
 keys.forEach((k,i)=>$(k).value=v[i+15]);
 const hz=Number(new URL(location.href).searchParams.get("hz"));
 radioHz=radioRates.includes(hz)?hz:20;
 playing=false;model();tab(clamp(Math.round(v[14]),0,3));translate(lang)
}
function sharing(){
 let timer;
 $('share').onclick=async()=>{
  playing=false;update();
  const url=sceneLink(),out=$('linkOut');
  out.value=url;out.hidden=false;out.select();
  try{await navigator.clipboard.writeText(url);$('share').textContent=tr('Copied|Скопировано|已复制')}
  catch{$('share').textContent=tr('Select URL|Выделить ссылку|选择链接')}
  clearTimeout(timer);timer=setTimeout(()=>{$('share').textContent=tr('Copy scene|Ссылка на сцену|复制场景')},2400);
 }
}

