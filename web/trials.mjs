// Input mask bits are disabled channels. All experiments use the same path and clock.
export function compareTrial(engine,mask,start=4000,duration=2000,off=0){
  const p=engine.lab(mask,48,0,off,0,5,3.4,6,2.4,start,start+duration,1,1,5,4,1.5,0,0,0,0,0);
  const d=new Float64Array(engine.memory.buffer,p,120020).slice();
  const arrivals=new Float64Array(engine.memory.buffer,engine.arrivals(),36006).slice();
  engine.release(p);
  return {d,arrivals}
}
export function scoreTrial(engine,trial){
  const {d}=trial;
  let tip=0,wall=0,angle=0,held=0,breach=-1,shown=0;
  for(let i=0;i<6001;i++){
    const j=i*20,v=d[j+16];
    if(v>20&&breach<0)breach=2*i;
    if(d[j+18]>80)held+=2;
    else shown=Math.max(v,shown);
    tip=Math.max(tip,v);wall=Math.max(wall,d[j+17]);
    angle=Math.max(angle,engine.rotation_error(d[j+3],d[j+4],d[j+5],d[j+9],d[j+10],d[j+11]))
  }
  return {tip,wall,angle,held,breach,shown}
}
// A confirmation means a delivery tick with one or more fresh optical packets.
// Two simultaneous packets count as one. Ground truth is used only to score decisions.
export function restartTrial(trial,end){
  const {d,arrivals}=trial,events=[];
  for(let i=end/2;i<=6000&&events.length<6;i++){
    if(!(arrivals[i*6]&3))continue;
    const j=i*20;
    events.push({ms:2*i-end,tip:d[j+16],wall:d[j+17],sources:arrivals[i*6]&3})
  }
  return events
}
