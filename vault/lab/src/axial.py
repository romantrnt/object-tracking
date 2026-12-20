"""A known origin and signed direction specify a centred ray. It cannot identify the axial rotation.
All vectors are in metres. No measured emitter, frequency or noise parameters are fitted.
"""
from common import *
from scipy.spatial.transform import Rotation
import pandas as pd

X,Y,Z=np.eye(3)
# Three triaxial samples in a generic 70 mm layout. No hardware drawing is used.
SENSORS=np.array([[-.035,.0,.005],[.035,-.012,.002],[.009,.022,-.026]])
BASE=np.array([.13,.95,.24])
BASE/=norm(BASE)
R0=Rotation.from_euler('zxy',[17.,-9.,8.],degrees=True).as_matrix()
MOMENTS=np.stack([Y,X])

def fields(p,R,axes=1,magnitude=False):
    """Relative vector field of distinguishable co-centred dipoles, scaled to 0.12 m.
    The small-source approximation is used to exhibit invariances, not voltage or SNR.
    """
    diff=SENSORS-np.asarray(p)
    r=norm(diff)
    assert r.min()>.015
    v=diff/r[:,None]
    m=R@MOMENTS[:axes].T
    h=(3*v[:,:,None]*(v@m)[:,None,:]-m)*(.12/r[:,None,None])**3
    return (abs(h) if magnitude else h).reshape(-1)

def linear(p,R,axes,magnitude,h=1e-3):
    # 1 mm translation and 0.1 degree orientation per scaled coordinate.
    def reading(q):
        return fields(p+q[:3]*.001,R@Rotation.from_rotvec(np.deg2rad(.1*q[3:])).as_matrix(),axes,magnitude)
    return np.array([(reading(e*h)-reading(-e*h))/(2*h) for e in np.eye(6)]).T

def project(depth,theta,roll,offset=0.,tilt=0.,flip=False):
    """Ray in the room. The pivot sits on the midline at distance depth from the Y wall.
    Offset is in mm and angles are in degrees. Roll is about body +Y, tilt about local −Z.
    """
    pivot=np.array([5.,10.-depth,1.5])
    R=Rotation.from_euler('z',-theta,degrees=True).as_matrix()@Rotation.from_rotvec(np.deg2rad(roll)[...,None]*Y).as_matrix()
    if flip:R=R@np.diag([-1.,-1.,1.])
    t=pivot+R@(TIP+X*(offset*.001))
    u=R@(np.sin(np.deg2rad(tilt))*X+np.cos(np.deg2rad(tilt))*Y)
    mu=u[...,1]
    parallel=abs(mu)<1.e-8
    s=(10.-t[...,1])/np.where(parallel,1.,mu)
    q=t+u*s[...,None]
    outside=np.any((q[...,[0,2]]< -1e-9)|(q[...,[0,2]]>[10.+1e-9,3.+1e-9]),axis=-1)
    status=np.select([parallel,s<0,outside],['parallel','behind','outside'],default='ok')
    return t,u,np.where((status=='ok')[...,None],q,np.nan),status

def check_channels():
    rows=[]
    for radius in (.081,.123,.156,.30,.46,.55,.61):
        p=radius*BASE
        for n in (1,2):
            for rectified in (False,True):
                A=linear(p,R0,n,rectified)
                B=linear(p,R0,n,rectified,h=5.e-4)
                np.testing.assert_allclose(A,B,atol=3.e-10,rtol=2.e-7)
                s=np.linalg.svd(A,compute_uv=False)
                rank=int(sum(s>s[0]*1.e-7))
                assert rank==4+n
                raw=fields(p,R0,n,rectified)
                assert min(abs(raw))>1.e-9
                # A 180-degree rotation about X flips only the dipole aligned with Y.
                antipode=fields(p,R0@np.diag([1.,-1.,-1.]),n,rectified)
                roll=fields(p,R0@np.diag([-1.,1.,-1.]),n,rectified)
                if rectified:np.testing.assert_array_equal(raw,antipode)
                if rectified or n==1:np.testing.assert_array_equal(raw,roll)
                rows.append(dict(range_mm=int(round(radius*1000)),axes=n,rectified=rectified,rank=rank,
                         field_norm=norm(raw),sigma_first=s[0],sigma_observed=s[rank-1],sigma_last=s[-1],
                         roll_column_norm=norm(A[:,4]),reversal_distance=norm(raw-antipode),half_turn_distance=norm(raw-roll)))
    return pd.DataFrame(rows)

def run():
    target=folder('axis')
    channels=check_channels()
    channels.to_csv(target/'channels.csv',index=False,float_format='%.13g')
    angles=np.linspace(0.,360.,721)
    parts=[]
    for depth,theta in [(5,0),(5,30),(5,44.8),(.5,0),(.5,70),(.5,84),(.5,85),(.5,90),(.5,100)]:
        for name,e,beta in [('coaxial',0.,0.),('radial',12.,0.),('tilted',0.,.30),('both',12.,.30),('opposed',12.,-.30)]:
            t,u,q,st=project(depth,theta,angles,e,beta)
            t0,u0,q0,s0=project(depth,theta,0.,e,beta)
            drift=norm(t-t0)*1000
            angle=np.rad2deg(np.arctan2(norm(np.cross(u,u0)),u@u0))
            wall=norm(q-q0)*1000
            np.testing.assert_allclose(drift,2*e*np.sin(np.deg2rad(angles/2)),atol=2.e-12)
            if theta==0:
                radius=e+(1000*depth-180)*np.tan(np.deg2rad(beta))
                np.testing.assert_allclose(wall,2*abs(radius)*np.sin(np.deg2rad(angles/2)),atol=3.e-12)
            parts.append(pd.DataFrame(dict(case=name,depth_m=depth,incidence_deg=theta,roll_deg=angles,
                tip_offset_mm=e,axis_tilt_deg=beta,tip_mm=drift,beam_deg=angle,wall_mm=wall,
                hit_x_m=q[...,0],hit_z_m=q[...,2],zero_roll=str(s0),status=st)))
    df=pd.concat(parts,ignore_index=True)
    df.to_csv(target/'roll.csv',index=False,float_format='%.10g')
    # Missing wall distances are retained. In particular the assumed zero-roll solution may be invalid.
    report=df.groupby(['case','depth_m','incidence_deg'],sort=False).agg(
        valid=('status',lambda s:sum(s=='ok')),paired=('wall_mm','count'),
        tip_peak_mm=('tip_mm','max'),beam_peak_deg=('beam_deg','max'),wall_peak_mm=('wall_mm','max')).reset_index()
    report.to_csv(target/'limits.csv',index=False,float_format='%.12g')
    print(report.query('depth_m==5 and incidence_deg==0').to_string(index=False))
    print(channels.query('range_mm==123').to_string(index=False))
    for back,status in [(False,'ok'),(True,'behind')]:
        assert project(5,0,0,flip=back)[-1]==status
    dump(target/'scope.json',dict(seed=None,roll_step_deg=.5,bands=len(report),rows=len(df),
         scoring='Discrepancy from a zero-roll assumption, pixels absent. No accuracy probability.',
         layout=SENSORS,reference_direction=BASE,source_rotation=R0,exact='Normal incidence only',
         validity=df.status.value_counts().to_dict(),paired=df.wall_mm.count(),
         radius_50_margin_mm=25,threshold_tilt_deg_at_5m=float(np.rad2deg(np.arctan(25/4820)))))
if __name__=='__main__':run()
