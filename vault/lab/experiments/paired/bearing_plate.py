"""Cross-check two special cases independently of solver choices and show the actual finite wall."""
from directions import *
from ink import *
from common import RUN,get
def control(out):
    # Exact directional inputs. At zero yaw the unobserved roll of a coaxial ray leaves its hit unchanged.
    world=np.array([Y,Z])
    rows=[]
    for accel in (0.,.5,1.5,3.):
        for yaw in np.arange(-10,10.01,.25):
            A=Rotation.from_rotvec(yaw*DEG*Z)
            s=A.inv().apply([Y,unit(-G+accel*X)])
            fit,_=Rotation.align_vectors(world,s)
            rr=A.as_matrix();q=fit.as_matrix()
            known=np.arctan(accel/norm(G))
            expected=10*abs(np.tan(yaw*DEG))*np.sin(known/2)
            actual=norm(ray(P,q)[1]-ray(P,rr)[1])
            err=(fit*A.inv()).magnitude()
            assert abs(expected-actual)<1e-13 and abs(err-known)<1e-13
            rows.append(dict(accel=accel,yaw=yaw,true_tilt=err/DEG,miss_mm=actual*1000,predicted_mm=expected*1000))
    t=pd.DataFrame(rows)
    t.to_csv(out/'acceleration.csv',index=False)
    print('max miss by acceleration',t.groupby('accel').miss_mm.max().round(3).to_dict())
def render(src):
    a=pd.read_csv(src/'family.csv')
    f=pd.read_csv(src/'bearings.csv')
    g=f[(f.trial=='two')&(f.fault=='clean')&(f['rank']==3)]
    fig=plt.figure(figsize=(11.25,6.45))
    fig.text(.043,.954,'10     /     DIRECTION    ·    BR-001',fontsize=11.7,color=MUTED,va='top')
    fig.text(.043,.88,'The angle that a single link leaves open',size=23.3,va='top')
    fig.text(.043,.791,'The room centre is given exactly. A vertical sightline leaves every yaw equally possible.',size=13.4,color=MUTED)
    l=fig.add_axes([.047,.214,.35,.456])
    l.set_title('One ray   /   plan view',loc='left',pad=16)
    l.set_xlim(-1.62,1.62);l.set_ylim(-.8,5.63);l.axis('off')
    l.plot([-1.45,1.45],[5,5],lw=2.6,c=INK)
    colors=[IR,UWB,IMU]
    for q,c in zip([-12,0,12],colors):
        v=a[a.yaw_deg==q].iloc[0]
        x=v.wall_x-5
        l.plot([0,x],[0,5],color=c,lw=1.7)
        l.scatter([x],[5],s=37,color=c,zorder=3)
        l.text(x,5.38,f'{int(q):+d}°' if q else '0°',ha='center',c=c,size=12.4)
    l.scatter([0],[0],facecolor='white',edgecolor=UWB,lw=1.9,s=124,zorder=5)
    l.scatter([0],[0],color=UWB,s=12,zorder=6)
    l.text(0,-.62,'Radio directly above the tool',ha='center',color=MUTED,size=12)
    l.text(-1.42,.73,'5 m',size=12)
    l.annotate('',(-1.25,4.82),(-1.25,1.17),arrowprops=dict(arrowstyle='->',lw=1,color=MUTED))
    l.set_aspect('equal',adjustable='box')
    r=fig.add_axes([.514,.243,.425,.427])
    r.set_title('Two rays   /   P95 wall error',loc='left',pad=14)
    for sd,c in [(.2,IR),(1.,UWB)]:
        z=g[g.sd_deg==sd]
        r.plot(z.angle_deg,z.wall_p95_mm,color=c,marker='o',ms=4,lw=1.7)
    r.set_yscale('log');r.set_ylim(16,7500)
    r.set_yticks([20,50,100,500,2000],['20','50','100','500','2,000'])
    r.minorticks_off();r.set_ylabel('Wall error  (mm)',labelpad=8)
    r.set_xticks([0,30,60,90,120,150,180]);r.set_xlim(-3,183)
    assert set(g.loc[np.isinf(g.wall_p95_mm),'angle_deg'])=={1,2,178,179}
    for x in [2,178]:r.scatter([x],[4950],color=UWB,s=33,marker='^',zorder=4)
    r.text(90,3440,'No finite P95 at 1°, 2°, 178°, 179°',size=10.8,ha='center',color=UWB)
    r.set_xlabel('Separation of true directions  (degrees)',labelpad=6)
    r.axhline(50,ls=(0,(4,4)),color=BAD,lw=1)
    for u,x,y,c in [('1°',92,290,UWB),('0.2°',90,20,IR)]:r.text(x,y,u,c=c,ha='center',size=12.2)
    fig.text(.043,.091,'Left    Three possible headings    /    Right    Two observations per direction, 8,192 trials, independent tangent noise.',size=12.05,color=MUTED)
    fig.text(.043,.039,'The 50 mm line is exploratory. Misses beyond the wall count as infinite. Collinear pairs withhold orientation.',size=11.9,color=MUTED)
    save(fig,'twist')
def main_plate(key):
    src=ROOT/'runs'/key
    if not src.exists():src=ROOT/'results'/key
    for v,d in get(src/'manifest.json').items():assert sha(src/v)==d
    RUN.mkdir(exist_ok=False,parents=True)
    control(RUN);render(src)
    dump(RUN/'inputs.json',{key:sha(src/'manifest.json')})
    for p in [__file__,str(__file__).replace('bearing_plate.py','directions.py')]:
        shutil.copy(p,RUN)
    dump(RUN/'manifest.json',{str(f.relative_to(RUN)):sha(f) for f in sorted(RUN.rglob('*')) if f.is_file()})
if __name__=='__main__':main_plate(sys.argv[1])
