/* Proper rigid transforms in millimetres. Unit quaternion, scalar first.
   Each recording is registered independently. Only the four selected
   controls enter the eigensystem. No centroid from a check point. */
function properRotation(M){
 const U=new Float64Array(16); for(let i=0;i<4;i++)U[5*i]=1;
 for(let s=0;s<22;s++){
  let moved=false;
  for(let i=0;i<3;i++)for(let j=i+1;j<4;j++){
   const b=M[4*i+j];if(Math.abs(b)<1e-13)continue;
   const z=(M[5*j]-M[5*i])/(2*b),t=(z>=0?1:-1)/(Math.abs(z)+Math.hypot(1,z));
   const c=1/Math.sqrt(1+t*t),d=t*c;
   M[5*i]-=t*b;M[5*j]+=t*b;M[4*i+j]=M[4*j+i]=0;
   for(let k=0;k<4;k++){
    if(k!==i&&k!==j){
     const x=M[4*k+i],y=M[4*k+j];
     M[4*i+k]=M[4*k+i]=x*c-y*d;M[4*j+k]=M[4*k+j]=x*d+y*c
    }
    const x=U[4*k+i],y=U[4*k+j];
    U[4*k+i]=x*c-y*d;U[4*k+j]=x*d+y*c
   }
   moved=true
  }
  if(!moved)break
 }
 let col=0;
 for(let i=1;i<4;i++)if(M[5*i]<M[5*col])col=i;
 const w=U[col],x=U[4+col],y=U[8+col],z=U[12+col];
 return [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]
}
function rigidFit(X,Y,c){
 const centre=P=>[0,1,2].map(k=>(P[c[0]-1][k]+P[c[1]-1][k]+P[c[2]-1][k]+P[c[3]-1][k])/4);
 const a=centre(X),b=centre(Y),M=new Float64Array(16);
 for(const id of c){
  const p=X[id-1],q=Y[id-1];
  const x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2],i=q[0]-b[0],j=q[1]-b[1],k=q[2]-b[2];
  const D=[0,x-i,y-j,z-k, i-x,0,-k-z,j+y, j-y,k+z,0,-i-x, k-z,-j-y,i+x,0];
  for(let r=0;r<16;r+=4)for(let l=0;l<4;l++)for(let h=0;h<4;h++)M[l*4+h]+=D[r+l]*D[r+h]
 }
 const R=properRotation(M);
 return X.map(([u,v,s],n)=>{
  const x=u-a[0],y=v-a[1],z=s-a[2],q=Y[n];
  const dx=x*R[0]+y*R[1]+z*R[2]+b[0]-q[0],dy=x*R[3]+y*R[4]+z*R[5]+b[1]-q[1],dz=x*R[6]+y*R[7]+z*R[8]+b[2]-q[2];
  return dx*dx+dy*dy+dz*dz
 })
}
function geometryScores(D,name,c,summary=false){
 const runs=D.systems[name],sums=new Float64Array(36),test=[];
 let a=0,b=0,out=0;
 for(const X of runs){
  const E=rigidFit(X,D.target,c);
  for(const i of c)a+=E[i-1];
  for(const i of D.checks){
   const d=E[i-1];b+=d;
   if(d>400)out++;
   if(!summary){test.push(Math.sqrt(d));sums[i-1]+=d}
  }
 }
 const n=runs.length*D.checks.length;
 const result={fit:Math.sqrt(a/runs.length/c.length),test:Math.sqrt(b/n),out};
 if(!summary){
  test.sort((x,y)=>x-y);
  const u=.95*(n-1),k=Math.floor(u);
  result.p95=test[k]+(test[k+1]-test[k])*(u-k);
  result.points=Array.from(sums,x=>Math.sqrt(x/runs.length));result.sorted=test
 }
 return result
}
function seatSets(D,key,degrees){
 const lim=D.bounds[key],state=i=>lim[i][0]>degrees?2:lim[i][1]>degrees?1:0;
 let count=0,maybe=0,first=-1;
 D.ranks.forEach((c,k)=>{
  const valid=c.every(i=>state(i)===2);
  if(valid){count++;if(first===-1)first=k}
  if(c.every(i=>state(i)>0))maybe++
 });
 return {count,maybe,first,state}
}
if(typeof module!=='undefined'&&module.exports)module.exports={geometryScores,seatSets,rigidFit};
