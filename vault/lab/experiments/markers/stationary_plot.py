"""Static TUM VI measurements on two time scales. No motion or position labels."""
from codes_plot import *
from common import dump,sha,RUN,get
import shutil,sys
def curves(av):
    raw=pd.read_csv(av/'oadev.csv')
    params=pd.read_csv(av/'fit.csv').query("clock=='nominal' and axes=='paper'")
    fig=plt.figure(figsize=(11.34,6.53))
    fig.text(.044,.953,'11     /     STATIONARY IMU    ·    AV-001',fontsize=11.7,color=MUTED,va='top')
    fig.text(.044,.879,'Which time scale sets the noise?',size=23.4,va='top')
    fig.text(.044,.79,'Overlapping Allan deviation on all 79,964,381 samples. Black segments show fixed slopes only in the fitted intervals.',size=12.75,color=MUTED)
    for j,(channel,s,title,units) in enumerate([('accel','a','Acceleration','m/s²'),('gyro','g','Angular rate','rad/s')]):
        ax=fig.add_axes([.107+j*.482,.249,.35,.399])
        ax.set_title(title+'   ('+units+')',loc='left',size=15.9,pad=16)
        ax.set_xscale('log');ax.set_yscale('log')
        ax.set_xlim(.004,8200)
        ax.set_xticks([.01,.1,1,10,100,1000,6000],['0.01','0.1','1','10','100','1,000','6,000'])
        ax.minorticks_off()
        for lo,hi in [(.02,1),(1000,6000)]:ax.axvspan(lo,hi,color=TINT,zorder=-2)
        for i,(axis,c) in enumerate(zip('xyz',[IR,IMU,UWB])):
            ax.plot(raw.tau_s,raw[s+axis],color=c,marker='o',markersize=2.8,lw=1.36)
            ax.text(.743+.094*i,1.082,axis.upper(),color=c,ha='center',transform=ax.transAxes,size=13.5)
        for r in params[params.sensor==channel].itertuples():
            x=np.geomspace(r.first,r.last,18)
            y=r.estimate*x**r.slope_fixed
            if r.term=='bias':y/=np.sqrt(3)
            ax.plot(x,y,c=INK,lw=2.0,ls=(0,(4,2)),zorder=5)
        ax.set_xlabel('Nominal averaging time  (s)',labelpad=7)
    fig.text(.044,.081,'0.02 – 1 s    all axes                 1,000 – 6,000 s    all accelerometer axes, gyro Y and Z                 Measured mean period   5.016 ms',color=MUTED,size=11.6)
    fig.text(.044,.032,'TUM VI   ·   Schubert et al., IROS 2018   ·   CC BY 4.0   ·   Each point reuses data from its neighbours.',color=MUTED,size=11.6)
    save(fig,'stationary-noise')
def drifts(ba):
    summ=pd.read_csv(ba/'stats.csv');allrows=pd.read_csv(ba/'draws.csv.gz')
    fig=plt.figure(figsize=(11.42,6.5))
    fig.text(.044,.953,'12     /     TWO SECONDS AT REST    ·    BA-001',fontsize=11.7,color=MUTED,va='top')
    fig.text(.044,.881,'How long does a calibration last?',size=23.4,va='top')
    fig.text(.044,.792,'The sensor stays still. Each test starts at zero velocity. A free integration can drift even with no true displacement.',color=MUTED,size=12.9)
    ax=fig.add_axes([.091,.235,.471,.411])
    right=fig.add_axes([.679,.235,.272,.411])
    ax.set_title('Peak displacement   /   2 s',loc='left',size=15.2,pad=14)
    right.set_title('95th percentile',loc='left',size=15.2,pad=14)
    for j,(method,name,c) in enumerate([('frozen','Initial',UWB),('mean','Mean',IMU),('thermal','Thermal',IR),('local','Local',LH)]):
        a=allrows[(allrows.method==method)&(allrows.end_s==2)]
        u=summ[summ.method==method].sort_values('end_s')
        x,y=np.sort(a.peak_mm),np.arange(1,len(a)+1)/len(a)
        ax.plot(x,y,lw=1.85,c=c)
        right.plot(u.end_s,u.peak_mm_p95,c=c,marker='o',markersize=4,lw=1.45)
        fig.text(.71+.069*j,.706,name,size=11.8,color=c,ha='center')
    ax.set_xscale('log');ax.set_xlim(.08,600);ax.set_xticks([.1,.5,1,5,10,20,50,100,500],['0.1','0.5','1','5','10','20','50','100','500'])
    ax.minorticks_off();ax.set_ylim(0,1.02);ax.set_yticks([0,.25,.5,.75,1],['0','25','50','75','100'])
    ax.axvline(20,color=BAD,lw=1,ls=(0,(4,3)))
    ax.set_xlabel('Peak drift  (mm)');ax.set_ylabel('At or below  (%)')
    right.set_xlabel('Time  (s)');right.set_yscale('log');right.set_ylabel('Peak drift  (mm)')
    right.set_xticks([.25,.5,1,2],['0.25','0.5','1','2'])
    right.set_yticks([.1,1,10,100],['0.1','1','10','100']);right.minorticks_off()
    right.axhline(20,color=BAD,lw=1,ls=(0,(4,3)))
    fig.text(.044,.085,'3,198 later windows   ·   First 10 s, early mean, linear thermal fit or a fresh 10 s average with known rest.',color=MUTED,size=12.1)
    fig.text(.044,.032,'Derived from TUM VI   ·   Schubert et al., IROS 2018   ·   CC BY 4.0   ·   The position traces are computed from measured rates.',color=MUTED,size=11.6)
    save(fig,'stationary-drift')
if __name__=='__main__':
    a,b=sys.argv[1:3];av,ba=result(a),result(b)
    for p in [av,ba]:
        for k,v in get(p/'manifest.json').items():assert sha(p/k)==v
    assert sha(av/'manifest.json')==get(ba/'setup.json')['manifest']
    RUN.mkdir(exist_ok=False,parents=True)
    curves(av);drifts(ba)
    dump(RUN/'inputs.json',{k:sha(result(k)/'manifest.json') for k in [a,b]})
    shutil.copy(__file__,RUN)
    dump(RUN/'manifest.json',{str(f.relative_to(RUN)):sha(f) for f in sorted(RUN.rglob('*')) if f.is_file()})
    print(RUN.name,sha(RUN/'manifest.json'))
