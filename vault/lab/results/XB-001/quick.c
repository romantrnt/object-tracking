/* Accumulate one complete pattern refinement. See photo.py for the SVD reference.
 * The fast path is conditional. Any unresolvable normal system returns -1 for that
 * reference. A normal fit rejection returns 0. All storage is per call.
 */
#include "blur.c"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct {double x,y,t,z,j[8];} sample;
static int solve10(double A[10][11]){
    /* Normalize columns before Cholesky, reject a poorly conditioned trial. */
    double s[10],b[10];
    for(int i=0;i<10;++i){
        if(!(A[i][i]>1.e-12))return 0;
        s[i]=1./sqrt(A[i][i]);
    }
    for(int i=0;i<10;++i){
        for(int j=0;j<=i;++j){
            double v=A[i][j]*s[i]*s[j];
            for(int k=0;k<j;++k)v-=A[i][k]*A[j][k];
            if(i==j){
                if(!(v>1.e-6))return 0;
                A[i][j]=sqrt(v);
            }else A[i][j]=v/A[j][j];
        }
        double g=A[i][10]*s[i];
        for(int j=0;j<i;++j)g-=A[i][j]*b[j];
        b[i]=g/A[i][i];
    }
    for(int i=9;i>=0;--i){
        for(int j=i+1;j<10;++j)b[i]-=A[j][i]*b[j];
        b[i]/=A[i][i];
        A[i][10]=b[i]*s[i];
        if(!isfinite(A[i][10]))return 0;
    }
    return 1;
}
static inline void span(double x,double sd,int m,double *v,double *d,int *first,int *end){
    int lo=(int)floor(fmax(0.,fmin((x+1.-9.*sd)*(.5*m),m)));
    int hi=(int)ceil(fmax(0.,fmin((x+1.+9.*sd)*(.5*m),m)));
    double prev=0.,slope=0.;
    for(int k=lo;k<=hi;++k){
        double f,g;
        fast((x+1.-k*(2./m))/sd,&f,&g);g/=sd;
        if(k>lo){v[k-1]=prev-f;d[k-1]=slope-g;}
        prev=f;slope=g;
    }
    *first=lo;*end=hi;
}
static int fit(sample *a,int n,int m,const double *tag,double scale,double *h,double *out){
    double best=INFINITY;
    int accepted=0;
    for(int iter=0;iter<=7;++iter){
        double sx=.68/scale*hypot(h[0]-h[2]*h[6],h[1]-h[2]*h[7]);
        double sy=.68/scale*hypot(h[3]-h[5]*h[6],h[4]-h[5]*h[7]);
        if(!(sx>1.e-10&&sy>1.e-10))return -1;
        double zt=0.,zz=0.,sum=0.,obs=0.;
        for(int i=0;i<n;++i){
            sample *p=a+i;
            double c=p->x,d=p->y,r=1./(c*h[6]+d*h[7]+1.);
            double x=(c*h[0]+d*h[1]+h[2])*r,y=(c*h[3]+d*h[4]+h[5])*r;
            if(!isfinite(x+y))return -1;
            double fx[12],fy[12],dx[12],dy[12];int x0,x1,y0,y1;
            span(x,sx,m,fx,dx,&x0,&x1);span(y,sy,m,fy,dy,&y0,&y1);
            double z=0.,u=0.,v=0.;
            for(int k=y0;k<y1;++k){
                double f=0.,g=0.;
                for(int l=x0;l<x1;++l){f+=tag[k*m+l]*fx[l];g+=tag[k*m+l]*dx[l];}
                z+=f*fy[k];u+=g*fy[k];v+=f*dy[k];
            }
            p->z=z;
            double *q=p->j;
            q[0]=r*u*c;q[1]=r*u*d;q[2]=r*u;
            q[3]=r*v*c;q[4]=r*v*d;q[5]=r*v;
            q[6]=-r*c*(u*x+v*y);q[7]=-r*d*(u*x+v*y);
            sum+=z;obs+=p->t;zt+=z*p->t;zz+=z*z;
        }
        if(!(n*zz-sum*sum>1.e-7))return -1;
        double b=(n*zt-sum*obs)/(n*zz-sum*sum),base=(obs-b*sum)/n;
        if(b>=-30.)return 0;
        double loss=0.,A[10][11]={{0}};
        for(int i=0;i<n;++i){
            sample *p=a+i;
            double e=p->t-base-b*p->z,w=sqrt(1.+e*e/144.);
            loss+=w-1.;
            double g[10];
            for(int k=0;k<8;++k)g[k]=p->j[k]*b;
            g[8]=1.;g[9]=p->z;
            for(int k=0;k<10;++k){
                double f=g[k]/w;
                for(int j=0;j<=k;++j)A[k][j]+=f*g[j];
                A[k][10]+=f*e;
            }
        }
        if(!isfinite(loss))return -1;
        if(loss>=best)break;
        best=loss;
        memcpy(out,h,9*sizeof(double));accepted=iter+1;
        if(iter==7)break;
        if(!solve10(A))return -1;
        double q=0.;
        for(int i=0;i<8;++i){h[i]+=A[i][10];q+=A[i][10]*A[i][10];}
        if(q*scale*scale<1.e-6)break;
    }
    return accepted;
}
int pattern8(int width,int height,int stride,const uint8_t *img,double cx,double cy,
             double scale,int m,const double *tag,double *h,double *out){
    if(!ready||width<1||height<1||width>72||height>72||stride<width||m<2||m>12||!(scale>=6))return -1;
    sample *a=malloc((size_t)(width*height)*sizeof(sample));if(!a)return -1;
    int n=0;double rim=1.+fmin(.27,2.75/scale);
    for(int v=0;v<height;++v)for(int u=0;u<width;++u){
        double x=(u-cx)/scale,y=(v-cy)/scale,limit=fabs(x*h[6]+y*h[7]+1.)*rim;
        if(fabs(x*h[0]+y*h[1]+h[2])>limit||fabs(x*h[3]+y*h[4]+h[5])>limit)continue;
        sample *p=a+n++;p->t=img[v*stride+u];p->x=x;p->y=y;
    }
    int ans=n<100 ? 0 : fit(a,n,m,tag,scale,h,out);
    free(a);
    return ans;
}
