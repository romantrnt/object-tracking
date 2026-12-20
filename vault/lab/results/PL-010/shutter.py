"""Counts including missing observations. No labels affect the subpixel estimator."""
from codes_plot import *
from common import dump,sha,RUN
import shutil,csv
def six():
    def values(label):
        root=result(label)
        df=pd.read_csv(root/'scores.csv')
        sub=df.query("solver=='stereo' and rule=='all'")
        a=sub.groupby('method')[['joint','pose','n']].sum()
        assert np.all(a.n==400)
        return a.loc[['april-full' if 'april-full' in a.index else 'cv-subpix','edge','photometry']].values
    ids=['MF-%03d'%k for k in (3,1,4,5,6,2)]
    source={k:sha(result(k)/'scores.csv') for k in ids}
    series=[values(k) for k in ids]
    fig=plt.figure(figsize=(11.25,6.38))
    fig.text(.04,.957,'07     /     OPTICS    ·    MF-001 – 006',fontsize=11.7,color=MUTED,va='top')
    fig.text(.04,.89,'The cost of an open shutter',size=23.7,va='top')
    fig.text(.04,.795,'Both instruments, 200 exposures each. A missing pose cannot pass the three geometric tests.',color=MUTED,size=13.2)
    for j,(title,c) in enumerate(zip(['Detector','Edge fit','Module fit'],[IR,IMU,LH])):
        a=fig.add_axes([.237+.253*j,.212,.208,.479])
        a.set_xlim(0,432);a.set_ylim(-.55,5.6)
        a.set_title(title,loc='left',color=c,pad=9)
        a.set_xticks([0,100,200,300,400]);a.grid(False,axis='y');a.grid(True,axis='x',lw=.6,color=RULE)
        a.set_yticks([5,4,3,2,1,0],['  900 px   ·   1 ms','1,800 px   ·   1 ms','3,600 px   ·   1 ms','1,800 px   ·   8 ms','3,600 px   ·   8 ms','1,800 px   ·   1 ms   *'] if not j else ['']*6)
        a.tick_params(axis='y',labelsize=12.5,pad=14)
        for y,x in enumerate(series):
            u,v,n=x[j];p=5-y
            a.plot([0,v],[p,p],lw=5,color=RULE,solid_capstyle='butt')
            a.plot([0,u],[p,p],lw=3.2,color=c,solid_capstyle='butt')
            a.scatter([u],[p],s=22,c=c,zorder=4,clip_on=False)
            a.text(u+9 if u<330 else u-11,p+.225,str(u),ha='left' if u<330 else 'right',va='center',size=11.8,color=c)
        for y in [2.5,.5]:a.axhline(y,color=RULE,lw=.65)
    fig.text(.04,.095,'Grey shows every stereo solution. Colour counts centre and tip within 20 mm and a forward wall hit within 50 mm.',color=MUTED,size=11.9)
    fig.text(.04,.038,'60 mm square    ·    36h11 with AprilTag 3    ·    * 4 × 4 with OpenCV subpixel detection    ·    Ideal intrinsics    ·    Synthetic',color=MUTED,size=11.6)
    save(fig,'open-shutter')
    dump(RUN/'inputs.json',source)
    shutil.copyfile(__file__,RUN/'shutter.py')
    dump(RUN/'manifest.json',{str(f.relative_to(RUN)):sha(f) for f in sorted(RUN.rglob('*')) if f.is_file()})
if __name__=='__main__':six()
