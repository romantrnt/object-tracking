"""Cross-sections and roll disagreement in the calibrated room frame."""
from plates import *

def draw():
    s=csv('axis/roll')
    central=s.query('incidence_deg==0 and depth_m==5')
    fig,(a,b)=two((1.,1.28),4.28)
    head(a,'A.  End view at the wall')
    head(b,'B.  Error if roll is set to zero')
    rows=[('both',BAD,'12 mm and 0.30°'),('tilted',UWB,'0.30° cant'),('radial',IMU,'12 mm offset'),('coaxial',IR,'On the axis')]
    for name,col,desc in rows:
        d=central[central['case']==name]
        x=1000*(d.hit_x_m-5);z=1000*(d.hit_z_m-1.5)
        if name!='coaxial':
            a.plot(x,z,color=col,lw=1.55)
            a.scatter(x.iloc[0],z.iloc[0],edgecolor=col,facecolor='white',s=54,zorder=4,lw=1.6)
            a.scatter(x.iloc[360],z.iloc[360],color=col,s=40,zorder=4)
        else:a.scatter(0,0,color=IR,s=45,zorder=5)
        b.plot(d.roll_deg,d.wall_mm,color=col,label=desc,lw=1.85)
    a.set(xlabel='Wall X relative to centre (mm)',ylabel='Height from centre (mm)',
          xticks=np.arange(-40,41,20),yticks=np.arange(-40,41,20),xlim=(-44,44),ylim=(-44,44))
    a.grid(True,axis='x');a.set_aspect('equal',adjustable='box')
    for x,text in [(-34,'180°'),(34,'0°')]:
        a.text(x,6,text,fontsize=11,color=INK,ha='center',bbox=dict(facecolor='white',edgecolor='none',pad=.5))
    b.axhline(50,color=MUTED,lw=1,ls='--')
    b.text(4,52.5,'50 mm',color=MUTED,fontsize=10.8)
    b.set(xlim=(-2,362),ylim=(-3,82),xticks=[0,90,180,270,360],yticks=[0,20,40,60,80],
          xlabel='Axial rotation (°)',ylabel='Wall discrepancy (mm)')
    b.legend(loc='upper center',bbox_to_anchor=(.5,-.19),ncol=2,columnspacing=1.4,fontsize=10.7)
    save(fig,'axial-roll')
if __name__=='__main__':draw()
