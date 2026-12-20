"""Calibrated equidistant rays. Triangulation is unconstrained by the target dimensions."""
from common import sha,norm
from tum_fetch import RAW,check,files
import zipfile,yaml,numpy as np
def calibration():
    c={}
    for k in files:
        if not k.endswith('.zip'):continue
        check(RAW/k,k)
        with zipfile.ZipFile(RAW/k) as z:
            if k.startswith('april'):grid=yaml.safe_load(z.read('april_6x6_80x80cm.yaml'))
            else:c=yaml.safe_load(z.read('pinhole-equi-512/camchain-imucam-imucalib.yaml'))
    assert grid['tagSize']==.088 and grid['tagSpacing']==.3 and grid['tagRows']==grid['tagCols']==6
    for v in c.values():assert v['resolution']==[512,512] and v['distortion_model']=='equidistant' and v['camera_model']=='pinhole'
    T=np.array(c['cam1']['T_cn_cnm1'])
    assert np.allclose(T,np.array(c['cam1']['T_cam_imu'])@np.linalg.inv(c['cam0']['T_cam_imu']),atol=1.e-7)
    return c,T
def distortion(v,t):
    a,b,c,d=v['distortion_coeffs'];s=t*t
    return t*(1+s*(a+s*(b+s*(c+s*d)))),1+s*(3*a+s*(5*b+s*(7*c+9*s*d)))
def pixels(v,x):
    fx,fy,cx,cy=v['intrinsics']
    a=x[...,:2];q=norm(a)
    t=np.arctan2(q,x[...,2])
    f,_=distortion(v,t)
    return a*np.divide(f,q,out=np.ones_like(q),where=q>0)[...,None]*[fx,fy]+[cx,cy]
def lift(v,u):
    fx,fy,cx,cy=v['intrinsics']
    a=(u-[cx,cy])/[fx,fy]
    q=norm(a);t=q.copy()
    for i in range(8):
        f,d=distortion(v,t)
        assert np.min(d)>.4
        t-=(f-q)/d
    x=a*np.divide(np.sin(t),q,out=np.ones_like(q),where=q>0)[...,None]
    p=np.concatenate((x,np.cos(t)[...,None]),axis=-1)
    assert np.max(norm(pixels(v,p)-u))<1e-6
    return p
def dot(a,b):return np.sum(a*b,axis=-1)
def triangulate(cal,T,u,v):
    # Both rays expressed in camera 1, in metres. Positive distance along a ray,
    # not the z sign, defines a valid solution for a wide-angle lens.
    a=lift(cal['cam0'],u)@T[:3,:3].T
    b=lift(cal['cam1'],v)
    t=T[:3,3]
    c=dot(a,b);w=1-c*c
    da=dot(a,t);db=dot(b,t)
    s=(-da+c*db)/np.maximum(w,1e-15);r=(db-c*da)/np.maximum(w,1e-15)
    ok=(w>1e-10)&(s>0)&(r>0)
    x=a*s[...,None]+t;y=b*r[...,None]
    def angular(d,e):
        cross=np.cross(t,d)
        return np.arcsin(np.clip(np.abs(dot(cross,e))/np.maximum(norm(cross),1.e-15),0.,1.))
    return (x+y)*.5,ok,(angular(a,b)+angular(b,a))*500,norm(x-y)*1000
def geometry(cal,T,x,y):
    p,ok,angle,skew=triangulate(cal,T,x,y)
    valid=np.all(ok,axis=1)
    size=norm(p-np.roll(p,1,axis=1))*1000
    scale=lambda q:norm(q-np.roll(q,1,axis=1)).mean(1)
    width=np.minimum(scale(x),scale(y))
    mean=np.mean(p,axis=1)
    return dict(positive=valid,size_px=width,epipolar_mrad=angle.mean(1),gap_mm=skew.mean(1),
                side_mm=np.mean(size,axis=1),side_mae_mm=np.mean(abs(size-88.),axis=1),
                **{'c'+str(i):mean[:,i] for i in range(3)})
def test():
    cal,T=calibration()
    rng=np.random.default_rng(94042)
    p=rng.uniform([-.7,-.6,.2],[.7,.6,2.],(60,4,3))
    target=p@T[:3,:3].T+T[:3,3]
    x=pixels(cal['cam0'],p)
    y=pixels(cal['cam1'],target)
    r,valid,epi,gap=triangulate(cal,T,x,y)
    print('Round trip max metres, mrad, gap mm',np.max(norm(r-target)),epi.max(),gap.max())
    assert valid.all() and np.max(norm(r-target))<1e-9 and epi.max()<1.e-7
    assert np.median(triangulate(cal,T,x,np.roll(y,1,axis=1))[2])>15.
    # The equidistant model continues beyond the forward hemisphere.
    for v in cal.values():
        u=np.array([[5.,3.],v['intrinsics'][2:],[511.,505.]])
        assert np.count_nonzero(lift(v,u)[:,2]<0)==2
    print('Baseline m',norm(T[:3,3]))
if __name__=='__main__':test()
