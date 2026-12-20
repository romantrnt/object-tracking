// The web layout uses only the wiki edges in the public note graph. Positions
// are prepared once per edition. Switching topics never randomises the view.
function graphView(host,graph,selected,depth,open,tr,view) {
 const ns='http://www.w3.org/2000/svg';
 function append(parent,name,attrs={},text){
  const n=document.createElementNS(ns,name);
  for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
  if(text!==undefined)n.textContent=text;
  parent.append(n);return n
 }
 const svg=append(host,'svg',{role:'group',tabindex:0,'aria-label':tr('Linked notes. Arrow keys pan, plus and minus zoom.|Связи заметок. Стрелки сдвигают граф, плюс и минус меняют масштаб.|笔记关系图。方向键平移，加减号缩放。')});
 const {notes,edges,neighbours,colour}=graph;
 const tip=document.createElement('output');
 tip.className='pointTitle';tip.hidden=true;host.append(tip);
 const visible=new Set([selected]);
 for(let i=0;i<depth;i++)for(const key of [...visible])for(const p of neighbours[key])visible.add(p);
 const keys=Object.keys(neighbours).filter(p=>!depth||visible.has(p));
 const lookup=new Set(keys),active=neighbours[selected];
 const pairs=edges.filter(([a,b])=>lookup.has(a)&&lookup.has(b));
 const box=document.createElement('div');box.className='lens';host.append(box);
 for(const [label,body] of [['Zoom in|Приблизить|放大','+'],['Zoom out|Отдалить|缩小','−'],['Fit graph|Вписать граф|适合画布','⊡']]){
  const btn=document.createElement('button');btn.textContent=body==='⊡'?tr('Fit|Вписать|适应'):body;btn.title=tr(label);btn.setAttribute('aria-label',btn.title);
  btn.onclick=()=>body==='⊡'?reset():zoom(body==='+'?1.38:1/1.38);
  box.append(btn)
 }
 const number=document.createElement('span');number.className='mapSize';host.append(number);
 const points={};
 const maxDegree=Math.max(...Object.values(neighbours).map(x=>x.size));
 const weight=k=>k===selected?1e5:(active.has(k)?700:0)+neighbours[k].size+(notes[k].group==='sensors'?170:0)+(notes[k].group==='journal'?-10:0);
 const priority=keys.slice().sort((a,b)=>weight(b)-weight(a)||a.localeCompare(b));
 const links=append(svg,'path',{class:'net'}),adjacent=append(svg,'path',{class:'nearby'});
 const hoverLinks=append(svg,'path',{class:'hoverLinks'});
 const pin=append(svg,'circle',{class:'selectedRing'});
 const circleLayer=append(svg,'g'),labelLayer=append(svg,'g');
 let width=0,height=0,hot=null,move=null,dragged=false,pending=0;
 const keyAt=e=>e.target.closest('[data-node]')?.dataset.node;
 for(const k of priority.slice().reverse()){
  const note=notes[k],neighbour=active.has(k);
  const r=k===selected?9:2.65+Math.sqrt(neighbours[k].size/maxDegree)*7.5+(neighbour?1:0);
  const g=append(circleLayer,'g',{'data-node':k,role:'button','aria-label':note.name,class:'node'});
  append(g,'circle',{r:Math.max(r+3,9),fill:'transparent'});
  append(g,'circle',{r,fill:'var(--'+colour(k)+')',class:'dot'});
  const text=append(labelLayer,'text',{'data-node':k,class:k===selected?'primaryNode':neighbour?'nearNode':'',role:'button'},note.name);
  const p=points[k]={g,text,r,x:0,y:0,original:note.point};
  if(k===selected){g.setAttribute('aria-current','true');text.setAttribute('aria-current','true')}
 }
 const a=points[selected];
 function reset(){
  Object.assign(view,{scale:1,x:0,y:0});paint()
 }
 function zoom(factor,x=width/2,y=height/2){
  const old=view.scale;
  view.scale=Math.min(6,Math.max(.62,view.scale*factor));
  const m=view.scale/old;
  view.x=m*view.x+(x-width/2)*(1-m);
  view.y=m*view.y+(y-height/2)*(1-m);
  paint()
 }
 const line=(x,y)=>'M'+x.x+','+x.y+'L'+y.x+','+y.y;
 function highlight(k){
  hot=k;tip.hidden=!k;
  if(!k){hoverLinks.setAttribute('d','');return}
  const p=points[k];
  hoverLinks.setAttribute('d',[...neighbours[k]].filter(b=>points[b]).map(b=>line(p,points[b])).join(''));
  tip.textContent=notes[k].name;
  tip.style.left=Math.max(3,Math.min(width-tip.offsetWidth-3,p.x-tip.offsetWidth/2))+'px';
  tip.style.top=(p.y>54?p.y-tip.offsetHeight-14:p.y+13)+'px'
 }
 function paint(){
  width=host.clientWidth;height=host.clientHeight;if(!width||!height)return;
  svg.setAttribute('viewBox','0 0 '+width+' '+height);
  number.textContent=keys.length+' '+tr('notes|заметок|篇笔记')+' · '+pairs.length+' '+tr('links|связей|条连线');
  const narrow=width<550;
  const outerW=width-(narrow?44:88),outerH=height-105;
  const centerX=width/2,centerY=height/2-4;
  const local=depth===1&&keys.length<50;
  const others=priority.slice(1).sort((l,r)=>Math.atan2(points[l].original[1]-.5,points[l].original[0]-.5)-Math.atan2(points[r].original[1]-.5,points[r].original[0]-.5));
  view.x=Math.max(-.48*width*view.scale,Math.min(view.x,.48*width*view.scale));
  view.y=Math.max(-.48*height*view.scale,Math.min(view.y,.48*height*view.scale));
  for(const k of keys){
   const p=points[k],n=others.indexOf(k),angle=2*Math.PI*(n/others.length-.25);
   let [u,v]=p.original;
   if(local){
    const radius=k===selected?0:others.length>12?(.53-.19*(n%2)):.45;
    u=.5+Math.cos(angle)*radius;v=.5+Math.sin(angle)*radius
   }
   p.x=Math.round(centerX+view.x+(u-.5)*outerW*view.scale);
   p.y=Math.round(centerY+view.y+(v-.5)*outerH*view.scale);
  }
  // Keep dense nodes individually selectable at the initial zoom. Each
  // repaint starts from the same layout, including while panning.
  const all=keys.map(k=>points[k]);
  if(!local&&view.scale<2.5){
   for(let pass=0;pass<9;pass++)for(let i=1;i<all.length;i++)for(let j=0;j<i;j++){
    const x=all[i],y=all[j],dx=x.x-y.x,dy=x.y-y.y;
    const min=x.r+y.r+(narrow?1.3:2.4);
    if(Math.abs(dx)>=min||Math.abs(dy)>=min)continue;
    const d=Math.hypot(dx,dy);if(d>=min)continue;
    const shift=(min-d)/2,sx=d?shift*dx/d:shift,sy=d?shift*dy/d:0;
    x.x+=sx;x.y+=sy;y.x-=sx;y.y-=sy
   }
  }
  for(const p of all){
   p.x=Math.round(p.x);p.y=Math.round(p.y);
   p.g.setAttribute('transform','translate('+p.x+' '+p.y+')')
  }
  pin.setAttribute('r',a.r+4);pin.setAttribute('cx',a.x);pin.setAttribute('cy',a.y);
  const plain=[],bright=[];
  for(const [k,l] of pairs)(k===selected||l===selected?bright:plain).push(line(points[k],points[l]));
  links.setAttribute('d',plain.join(''));adjacent.setAttribute('d',bright.join(''));
  const reserved=[[0,0,box.offsetWidth+3,46],[0,height-33,190,height]];
  const overlaps=(b,r,margin)=>b[2]+margin>r[0]&&b[0]-margin<r[2]&&b[3]+margin>r[1]&&b[1]-margin<r[3];
  const dots=keys.map(k=>{const t=points[k];return [t.x-t.r,t.y-t.r,t.x+t.r,t.y+t.r]});
  let named=0;
  const limit=local?keys.length:Math.floor((width*height)/(narrow?12200:13600)*Math.min(view.scale,2.3));
  for(const k of priority){
   const p=points[k],label=p.text;
   label.style.visibility='hidden';
   if(p.x<0||p.x>width||p.y<0||p.y>height||named>=limit)continue;
   const w=Math.ceil(label.getComputedTextLength())+4;
   const gap=p.r+5;
   let spots=[[p.x-w/2,p.y+gap],[p.x+gap,p.y-10],[p.x-gap-w,p.y-10],[p.x-w/2,p.y-gap-19]];
   if(local&&p.x<width/2)spots=[spots[2],spots[0],spots[3],spots[1]];
   for(const [x,y] of spots){
    const pos=[x,y,x+w,y+19];
    if(x<3||y<2||x+w>width-3||y+18>height-3)continue;
    if(reserved.some(b=>overlaps(pos,b,narrow?5:7)))continue;
    if(k!==selected&&dots.some(b=>overlaps(pos,b,1)))continue;
    reserved.push(pos);named++;label.setAttribute('x',x+2);label.setAttribute('y',y+14);
    label.style.visibility='visible';break
   }
  }
  if(hot)highlight(hot)
 }
 function schedule(){if(!pending)pending=requestAnimationFrame(()=>{pending=0;paint()})}
 svg.addEventListener('wheel',e=>{
  if(!e.ctrlKey&&!e.metaKey&&document.activeElement!==svg)return;
  e.preventDefault();const b=svg.getBoundingClientRect();
  zoom(Math.exp(-.002*e.deltaY),e.clientX-b.left,e.clientY-b.top)
 },{passive:false});
 svg.onkeydown=e=>{
  if(e.key==='+'||e.key==='=')zoom(1.3);
  else if(e.key==='-')zoom(1/1.3);
  else if(e.key==='0')reset();
  else if(e.key.startsWith('Arrow')){
   view.x+=e.key==='ArrowLeft'?36:e.key==='ArrowRight'?-36:0;
   view.y+=e.key==='ArrowUp'?36:e.key==='ArrowDown'?-36:0;
   paint()
  }else return;
  e.preventDefault()
 };
 svg.onpointerdown=e=>{
  if(e.button!==0)return;
  move={x:e.clientX,y:e.clientY,a:view.x,b:view.y,id:e.pointerId,key:keyAt(e)};
  dragged=false;svg.setPointerCapture(e.pointerId);highlight(null)
 };
 svg.onpointermove=e=>{
  if(!move){if(e.pointerType!=='touch'&&hot!==keyAt(e))highlight(keyAt(e));return}
  if(e.pointerId!==move.id)return;
  const dx=e.clientX-move.x,dy=e.clientY-move.y;
  if(Math.hypot(dx,dy)>5)dragged=true;
  if(dragged){view.x=move.a+dx;view.y=move.b+dy;schedule()}
 };
 svg.onpointerup=e=>{
  if(!move||move.id!==e.pointerId)return;
  const key=move.key;move=null;
  if(!dragged&&key)open(key)
 };
 svg.onpointercancel=()=>{move=null};
 svg.onpointerleave=()=>highlight(null);
 const resize=new ResizeObserver(schedule);resize.observe(host);
 paint();
 document.fonts.ready.then(schedule);
 return ()=>{resize.disconnect();cancelAnimationFrame(pending)}
}
