// Time is indexed in 2 ms ticks. Scan every sample, including suppressed estimates.
export function measure(d){
 const e=[],peak=[0,0],n=d.length/20;
 let gap=-1,release=-1,firstOver=-1,drop=0,within=0,wallSamples=0,gatePeak=-1,maxWall=-1;
 let onset=-1,end=-1,stable=-1,run=0;
 const spans=[];
 for(let i=0;i<n;i++){
   const k=i*20,v=d[k+16],plane=d[k+17],age=d[k+18];
   if(!Number.isFinite(v+plane))throw Error('Non-finite error at '+2*i);
   e.push(v);
   for(let j=0;j<2;j++)if(d[k+16+j]>d[peak[j]*20+16+j])peak[j]=i;
   if(v>20&&firstOver<0)firstOver=i;
   const blind=(d[k+19]&3)===3;
   if(blind&&onset<0)onset=i;
   if(!blind&&onset>=0&&end<0)end=i;
   if(age>80){
    if(gap<0)gap=i;
    drop++;
    if(!i||d[k-2]<=80)spans.push([i,i+1]);else spans.at(-1)[1]=i+1;
   }else{
    if(gap>=0&&release<0)release=i;
    if(v<=20)within++;
    gatePeak=Math.max(gatePeak,v);
    if(d[k+14]>=0&&d[k+14]<=10&&d[k+15]>=0&&d[k+15]<=3){
     wallSamples++;maxWall=Math.max(maxWall,plane)
    }
   }
   if(end>=0&&stable<0){
    run=age<=80&&v<=20&&!blind?run+1:0;
    if(run===51)stable=i-50;
   }
 }
 e.sort((a,b)=>a-b);
 return {onset,end,gap,release,firstOver,stable,drop,within,wallSamples,gatePeak,maxWall,spans,
 worst:peak[0],planeFrame:peak[1],max:e[n-1],peak:d[20*peak[1]+17],p95:e[Math.ceil(.95*n)-1]};
}
export const scenarios=[0,1,2,3,7,15];
export const names=['baseline','cameras','lighthouse','blackout','inertial','hold'];
export function standard(r,mask,duration=2000,start=4000){
 const ptr=r.lab(mask,48,0,0,0,5,3.4,6,2.4,start,start+duration,1,1,5,4,1.5,0,0,0,0,0);
 const d=new Float64Array(r.memory.buffer,ptr,120020).slice();
 r.release(ptr);
 return d;
}
