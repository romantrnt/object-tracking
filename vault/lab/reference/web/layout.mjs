// Axial positions (% of body length), azimuth (degrees). Illustrative labelled markers.
export const pattern=[[9,20],[31,149],[56,276],[87,87],[18,217],[38,345],[67,61],[78,205]];
export function gripTest(center,span,count){
 const lo=center-span/2,hi=center+span/2;
 const free=pattern.slice(0,count).map(([s])=>s<lo||s>hi);
 return {lo,hi,free,remaining:free.filter(Boolean).length}
}
// Both station subsets come from the same visibility result. No camera or UWB state is touched.
export function stationSlice(wasm,z,screenY=3.4){
 const cells=[],counts=[[0,0,0],[0,0,0,0,0]];
 for(let j=0;j<40;j++)for(let i=0;i<40;i++){
  const x=(i+.5)/4,y=10-(j+.5)/4;
  if(z<=2.4&&x>=2&&x<=8&&Math.abs(y-screenY)<=.035){cells.push(null);continue}
  const bits=wasm.visible(x,y,z,1,5,screenY,6,2.4,0);
  cells.push([5,15].map((mask,k)=>{
   const n=(bits&mask).toString(2).replaceAll('0','').length;
   counts[k][n]++;return n
  }))
 }
 return {cells,counts,z,screenY,exterior:counts[0].reduce((a,b)=>a+b,0)}
}
