"""A matched room, receiver and display study. Input values are read from the final score tables."""
import numpy as np
import pandas as pd
from common import ROOT
from ink import *
def table(key):
    return ROOT/'runs'/key if (ROOT/'runs'/key).exists() else ROOT/'results'/key
def plate(label,title,sub):
    f=plt.figure(figsize=(11.5,6.6))
    f.text(.05,.96,label,fontsize=11.7,color=MUTED,va='top')
    f.text(.05,.895,title,size=23.2,va='top')
    f.text(.05,.815,sub,size=13.4,va='top',color=MUTED)
    return f
def note(f,t):
    f.text(.05,.035,t,fontsize=11.5,color=MUTED)
def bands(a,y,where,c):
    change=np.diff(np.r_[0,np.asarray(where,int),0])
    for left,right in zip(np.flatnonzero(change==1),np.flatnonzero(change==-1)):
        a.fill_between([left/100,right/100],y-.19,y+.19,color=c,lw=0)
def pair():
    f=plate('03     /     TWO INSTRUMENTS    ·    DP-001','A new visit belongs to one instrument',
       'The trigger stays down. Each gap ends a stroke. OT-42 leaves twice while OT-17 remains registered.')
    f.text(.149,.721,'Current',color=LH,size=12);f.text(.29,.721,'Preview',color=IMU,size=12)
    f.text(.434,.721,'Withheld',color=MUTED,size=12);f.text(.619,.721,'Absent',color=INK,size=12)
    f.text(.74,.721,'Shared outages',color=BAD,size=12)
    x=pd.read_csv(table('DP-001')/'visits-first/timeline.csv')
    a=f.add_axes([.15,.494,.79,.18]);b=f.add_axes([.15,.193,.79,.211])
    for ax in (a,b):
        ax.set_xlim(0,8)
        for lo,hi in [(1.68,3.68),(6.96,7.53)]:ax.axvspan(lo,hi,color=BAD,alpha=.115,lw=0)
    for y,d,c in [(1,'OT-17',IR),(0,'OT-42',UWB)]:
        g=x[x.device_id==d]
        for cond,col in [(g.visit==0,INK),((g.visit>0)&~g.issued,RULE),(g.predicted,IMU),(g.current,LH)]:
            bands(a,y,cond,col)
        b.plot(g.time_ms/1000,g.tip_mm.where(g.visit>0),lw=1.2,label=d,color=c)
        b.scatter(g.time_ms[g.issued]/1000,g.tip_mm[g.issued],color=c,s=6,linewidths=0)
    a.set_ylim(-.46,1.44);a.set_yticks([1,0],['OT-17','OT-42']);a.grid(False);a.spines['bottom'].set_visible(False);a.set_xticks([])
    a.annotate('20 ms exit',xy=(3.88,-.16),xytext=(3.28,-.75),ha='center',va='center',fontsize=11.2,arrowprops=dict(arrowstyle='-',lw=.8,color=MUTED))
    b.axhline(20,color=BAD,ls=(0,(3,3)),lw=1.05);b.set_ylabel('Tip error (mm)',labelpad=7)
    b.set_xlabel('Time (s)',labelpad=5);b.legend(loc='upper right',ncols=2,frameon=False,handlelength=1.2)
    b.set_ylim(0,max(70,np.nanmax(x.tip_mm)*1.1))
    note(f,'Draw 0    /    Internal estimates. Dots mark issued geometry. OT-17 also loses optics alone at 4.50–5.60 s.')
    save(f,'two-visits')
def risk():
    f=plate('04     /     IMAGE CROSSING    ·    DC-002','When both labels agree on the wrong body',
            'Four projected overlaps cost four exposures. A valid but transposed identity can corrupt the rest of the stroke.')
    a=f.add_axes([.079,.24,.404,.43]);b=f.add_axes([.557,.24,.386,.43])
    a.set_title('Image separation (px)',loc='left');b.set_title('Wrong current answers (%)',loc='left')
    z=np.load(table('DC-002')/'cross-2.npz')
    p,q=[z[d] for d in ['OT-17','OT-42']]
    t=np.arange(len(p))/100
    r=np.linalg.norm(p-q,axis=1)
    a.plot(t,r,color=IR)
    sample=(np.arange(len(p))%4==2)&(t>2.46)&(t<2.8)
    for keep,c in [(z['merged'],BAD),(~z['merged'],IR)]:
        take=sample&keep
        a.scatter(t[take],r[take],s=46,color=c,zorder=4,edgecolor='none')
    a.set_xlabel('Time (s)');a.set_xlim(2.48,2.76);a.set_ylim(-5,97);a.set_xticks([2.5,2.56,2.62,2.68,2.74])
    a.annotate('Merged',xy=(2.62,1),xytext=(2.62,50),color=BAD,ha='center',arrowprops=dict(arrowstyle='-',lw=1,color=BAD))
    x=pd.read_csv(table('DS-001')/'limits.csv')
    for u,(d,c) in enumerate([('OT-17',IR),('OT-42',UWB)]):
        names=['swap-coded','swap-confirm','both_swapped']
        g=x.query('device_id==@d').set_index('plan').loc[names]
        x0=np.arange(3)+(u-.5)*.326
        values=100*g.wrong_current/g.current
        b.bar(x0,values,color=c,width=.29,label=d)
        for i,(k,v) in enumerate(zip(x0,values)):
            b.text(k,v+2,'%.1f'%v if v>=.1 else f'{v:.3f}',ha='center',size=11,color=c)
    b.set_xticks([0,1,2],['Trust code','Require\nmatch','Both\nswapped'])
    b.set_ylim(0,96);b.set_yticks([0,20,40,60,80])
    b.legend(loc='upper left',ncols=2,frameon=False,handlelength=1.2)
    note(f,'32 draws    /    Centre or tip >20 mm, or no wall hit within 50 mm. Match required, 1 and 3 failures in 22,976 current answers each.')
    save(f,'two-codes')
def deadline():
    f=plate('05     /     TIME OF USE    ·    DT-001   +   DX-001','Which pose reaches the wall in time?',
            'Left, both devices have a current answer at +10 ms. Right, geometry scored at the scheduled display time.')
    a=f.add_axes([.076,.26,.383,.418]);b=f.add_axes([.554,.26,.393,.418])
    a.set_title('Clear view, joint requests (%)',loc='left');b.set_title('Mixed loss, wrong outputs (%)',loc='left')
    g=pd.read_csv(table('DT-001')/'joint.csv').set_index('plan').loc[['clear-tandem','clear-fast','clear-select']]
    for k,c,z in [('current',RULE,'Producer'),('candidate',IMU,'Fresh'),('delivered',LH,'Delivered')]:
        a.bar(range(3),100*g[k]/g.present,width=.55,color=c,label=z)
    for i,v in enumerate(100*g.delivered/g.present):a.text(i,v*.45,f'{v:.1f}',ha='center',color='#fefefe')
    a.set_xticks(range(3),['Staggered','Fast','Selective']);a.set_ylim(0,130);a.set_yticks([0,25,50,75,100])
    a.legend(loc='upper left',ncols=3,frameon=False,handlelength=.85,columnspacing=.85,fontsize=10.85)
    g=pd.read_csv(table('DX-001')/'summary.csv').query("plan=='mixed-select'").groupby(['display_ms','forecast_ms'])[['used','wrong']].sum()
    u=np.arange(5);val=100*g.wrong/g.used
    b.bar(u,val,width=.55,color=[IMU,LH,IMU,IR,LH])
    b.set_xticks(u,['0 → 10','10 → 10','0 → 20','10 → 20','20 → 20'],rotation=15)
    for i,x in enumerate(val):b.text(i,x*1.34,'%.2f'%x,ha='center',size=11.3)
    b.set_xlabel('Forecast → display (ms)',labelpad=5)
    b.set_yscale('log');b.set_ylim(.01,165);b.set_yticks([.01,.1,1,10,100],['0.01','0.1','1','10','100'])
    note(f,'Local worker, four passes × 800 requests.      Synthetic geometry, 32 draws × 2 devices. Right axis is logarithmic. No CPU losses at right.')
    save(f,'two-deadlines')
if __name__=='__main__':
    pair();risk();deadline()
