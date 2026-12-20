/* Adaptive optical width. The capped 10 + d parameter normal system is
 * rejected on weak pivots. See focus.py for output semantics and tests.
 */
#include "blur.c"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct {double x,y,t,z,j[10];} sample;
static int solve12(double A[12][13],int n){
    /* Normalize columns before Cholesky, reject a poorly conditioned trial. */
    double s[12],b[12];
    for(int i=0;i<n;++i){
        if(!(A[i][i]>1.e-12))return 0;
        s[i]=1./sqrt(A[i][i]);
    }
    for(int i=0;i<n;++i){
        for(int j=0;j<=i;++j){
            double v=A[i][j]*s[i]*s[j];
            for(int k=0;k<j;++k)v-=A[i][k]*A[j][k];
            if(i==j){
                if(!(v>1.e-6))return 0;
                A[i][j]=sqrt(v);
            }else A[i][j]=v/A[j][j];
        }
        double g=A[i][n]*s[i];
        for(int j=0;j<i;++j)g-=A[i][j]*b[j];
        b[i]=g/A[i][i];
    }
    for(int i=n-1;i>=0;--i){
        for(int j=i+1;j<n;++j)b[i]-=A[j][i]*b[j];
        b[i]/=A[i][i];
        A[i][n]=b[i]*s[i];
        if(!isfinite(A[i][n]))return 0;
    }
    return 1;
}
static inline void span(double x,double sd,int m,double *v,double *d,double *w,int *first,int *end){
    int lo=(int)floor(fmax(0.,fmin((x+1.-9.*sd)*(.5*m),m)));
    int hi=(int)ceil(fmax(0.,fmin((x+1.+9.*sd)*(.5*m),m)));
    double prev=0.,slope=0.,wid=0.;
    for(int k=lo;k<=hi;++k){
        double f,g;
        double z=(x+1.-k*(2./m))/sd;
        fast(z,&f,&g);
        double next=-z*g;g/=sd;
        if(k>lo){v[k-1]=prev-f;d[k-1]=slope-g;w[k-1]=wid-next;}
        prev=f;slope=g;wid=next;
    }
    *first=lo;*end=hi;
}
static int model(sample *a,int n,int m,const double *tag,double sx,double sy,const double *h){
    double ax=h[0]-h[2]*h[6],bx=h[1]-h[2]*h[7],ay=h[3]-h[5]*h[6],by=h[4]-h[5]*h[7];
    double xx=ax*ax+bx*bx,yy=ay*ay+by*by;
    sx*=sqrt(xx);sy*=sqrt(yy);
    if(!(sx>1.e-10&&sy>1.e-10))return -1;
    for(int i=0;i<n;++i){
        sample *p=a+i;
        double c=p->x,d=p->y,r=1./(c*h[6]+d*h[7]+1.);
        double x=(c*h[0]+d*h[1]+h[2])*r,y=(c*h[3]+d*h[4]+h[5])*r;
        if(!isfinite(x+y))return -1;
        double fx[12],fy[12],dx[12],dy[12],wx[12],wy[12];int x0,x1,y0,y1;
        span(x,sx,m,fx,dx,wx,&x0,&x1);span(y,sy,m,fy,dy,wy,&y0,&y1);
        double z=0.,u=0.,v=0.,ex=0.,ey=0.;
        for(int k=y0;k<y1;++k){
            double f=0.,g=0.,w=0.;
            for(int l=x0;l<x1;++l){f+=tag[k*m+l]*fx[l];g+=tag[k*m+l]*dx[l];w+=tag[k*m+l]*wx[l];}
            z+=f*fy[k];u+=g*fy[k];v+=f*dy[k];ex+=w*fy[k];ey+=f*wy[k];
        }
        p->z=z;
        double *q=p->j;
        double da=ex*ax/xx,db=ex*bx/xx,dc=ey*ay/yy,dd=ey*by/yy;
        q[0]=r*u*c+da;q[1]=r*u*d+db;q[2]=r*u-da*h[6]-db*h[7];
        q[3]=r*v*c+dc;q[4]=r*v*d+dd;q[5]=r*v-dc*h[6]-dd*h[7];
        q[6]=-r*c*(u*x+v*y)-da*h[2]-dc*h[5];
        q[7]=-r*d*(u*x+v*y)-db*h[2]-dd*h[5];
        q[8]=ex;q[9]=ey;
    }
    return 0;
}
int derivatives(int n,int m,const double *xy,const double *h,const double *tag,double sx,double sy,double *z,double *J){
    if(!ready||n<1||n>100000||m<1||m>12)return -1;
    sample *a=malloc(sizeof(sample)*(size_t)n);if(!a)return -1;
    for(int i=0;i<n;++i){a[i].x=xy[i*2];a[i].y=xy[i*2+1];}
    int ret=model(a,n,m,tag,sx,sy,h);
    if(!ret)for(int i=0;i<n;++i){z[i]=a[i].z;memcpy(J+i*10,a[i].j,sizeof(double)*10);}
    free(a);return ret;
}
static double advance(double x,double inc){
    return fmin(2.5,fmax(.35,x*exp(fmin(.35,fmax(-.35,inc)))));
}
static int fit(sample *a,int n,int m,const double *tag,double scale,double *h,double *out,int dims){
    double best=INFINITY,sx=.68,sy=.68;
    int accepted=0,dim=10+dims;
    for(int iter=0;iter<=7;++iter){
        if(model(a,n,m,tag,sx/scale,sy/scale,h))return -1;
        double zt=0.,zz=0.,sum=0.,obs=0.;
        for(int i=0;i<n;++i){
            double z=a[i].z;sum+=z;obs+=a[i].t;zt+=z*a[i].t;zz+=z*z;
        }
        if(!(n*zz-sum*sum>1.e-7))return -1;
        double b=(n*zt-sum*obs)/(n*zz-sum*sum),base=(obs-b*sum)/n;
        if(b>=-30.)return 0;
        double loss=0.,A[12][13]={{0}},ss=0.;
        for(int i=0;i<n;++i){
            sample *p=a+i;
            double e=p->t-base-b*p->z,w=sqrt(1.+e*e/144.);
            loss+=w-1.;ss+=e*e;
            double g[12];
            for(int k=0;k<10;++k)g[k]=p->j[k]*b;
            if(dims==1)g[8]+=g[9];
            g[dim-2]=1.;g[dim-1]=p->z;
            for(int k=0;k<dim;++k){
                double f=g[k]/w;
                for(int j=0;j<=k;++j)A[k][j]+=f*g[j];
                A[k][dim]+=f*e;
            }
        }
        if(!isfinite(loss))return -1;
        if(loss>=best)break;
        best=loss;memcpy(out,h,9*sizeof(double));accepted=iter+1;
        out[9]=sx;out[10]=sy;out[11]=sqrt(ss/n);out[12]=b;
        if(iter==7)break;
        if(!solve12(A,dim))return -1;
        double q=0.;
        for(int i=0;i<8;++i){h[i]+=A[i][dim];q+=A[i][dim]*A[i][dim];}
        double u=dims?advance(sx,A[8][dim]):sx,v=dims?advance(sy,A[7+dims][dim]):sy;
        if(q*scale*scale+(u-sx)*(u-sx)+(v-sy)*(v-sy)<1.e-6)break;
        sx=u;sy=v;
    }
    return accepted;
}
int adaptive(int dims,int width,int height,int stride,const uint8_t *img,double cx,double cy,
             double scale,int m,const double *tag,double *h,double *out){
    if(!ready||dims<0||dims>2||width<1||height<1||width>512||height>512||stride<width||m<2||m>12||!(scale>=6))return -1;
    sample *a=malloc((size_t)(width*height)*sizeof(sample));if(!a)return -1;
    int n=0;double rim=1.+fmin(.27,2.75/scale);
    for(int v=0;v<height;++v)for(int u=0;u<width;++u){
        double x=(u-cx)/scale,y=(v-cy)/scale,limit=fabs(x*h[6]+y*h[7]+1.)*rim;
        if(fabs(x*h[0]+y*h[1]+h[2])>limit||fabs(x*h[3]+y*h[4]+h[5])>limit)continue;
        sample *p=a+n++;p->t=img[v*stride+u];p->x=x;p->y=y;
    }
    int ans=n<100 ? 0 : fit(a,n,m,tag,scale,h,out,dims);
    free(a);
    return ans;
}
