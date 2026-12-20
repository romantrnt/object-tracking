/* Same intensity integral and analytic Jacobian as photo.py. The matrix solve stays in LAPACK. */
#include <math.h>
#include <stddef.h>
/* Tabulate only a one-dimensional CDF and density. Cubic Hermite interpolation
   preserves both value and derivative at each knot. Use symmetry in the lower tail. */
#define SCALE 512
#define LENGTH (9*SCALE)
static double lut[LENGTH+1][2];
static int ready=0;
void init_curve(void) {
    for(int i=0;i<=LENGTH;++i){
        double z=i/(double)SCALE;
        lut[i][0]=.5*erfc(z*.7071067811865475244);
        lut[i][1]=.398942280401432678*exp(-.5*z*z);
    }
    ready=1;
}
static inline void fast(double z,double *cdf,double *pdf){
    double a=fabs(z)*SCALE;
    if(!(a<LENGTH)){*cdf=z>0.;*pdf=0.;return;}
    int i=(int)a;
    double p=a-i, q=1.-p;
    double s=p*p*(1.+2.*q),u=p*q*q/SCALE,v=-p*p*q/SCALE;
    double c=(1.-s)*lut[i][0]+s*lut[i+1][0]-u*lut[i][1]-v*lut[i+1][1];
    *cdf=(z<0.)?c:1.-c;
    *pdf=(1.-s-u*i/SCALE)*lut[i][1]+(s-v*(i+1)/SCALE)*lut[i+1][1];
}
static void cells(double x,double sd,int m,double *v,double *d){
    double last=0.,last_grad=0.;
    for (int i=0;i<=m;i++) {
        double z=(x+1.-i*(2./m))/sd;
        double cdf,g;
        fast(z,&cdf,&g);g/=sd;
        if(i){v[i-1]=last-cdf;d[i-1]=last_grad-g;}
        last=cdf;last_grad=g;
    }
}
int blur(int n,int m,const double *xy,const double *h,const double *tag,double sigma,double *out,double *j){
    if(!ready||n<=0||m<1||m>12||sigma<=0.||h[8]!=1.) return -1;
    double sx=sigma*hypot(h[0]-h[2]*h[6],h[1]-h[2]*h[7]);
    double sy=sigma*hypot(h[3]-h[5]*h[6],h[4]-h[5]*h[7]);
    if(sx<1.e-15||sy<1.e-15) return -2;
    for(int i=0;i<n;i++){
        double a=xy[2*i],b=xy[2*i+1],r=1./(a*h[6]+b*h[7]+1.);
        double x=(a*h[0]+b*h[1]+h[2])*r,y=(a*h[3]+b*h[4]+h[5])*r;
        double fx[12],fy[12],dx[12],dy[12];
        cells(x,sx,m,fx,dx);cells(y,sy,m,fy,dy);
        double z=0.,u=0.,v=0.;
        for(int k=0;k<m;k++){
            double f=0.,g=0.;
            for(int l=0;l<m;l++){ f+=tag[k*m+l]*fx[l];g+=tag[k*m+l]*dx[l]; }
            z+=f*fy[k];u+=g*fy[k];v+=f*dy[k];
        }
        out[i]=z;
        double *q=j+8*i;
        q[0]=r*u*a;q[1]=r*u*b;q[2]=r*u;
        q[3]=r*v*a;q[4]=r*v*b;q[5]=r*v;
        q[6]=-r*a*(u*x+v*y);q[7]=-r*b*(u*x+v*y);
    }
    return 0;
}
