"""Analytical figures. All evidence comes from a particular archive, without access to the network."""
from pathlib import Path
import numpy as np,pandas as pd
from common import ROOT,RUN,folder,dump,sha
from ink import *
def result(name):
    path=ROOT/'runs'/name
    if not path.exists():path=ROOT/'results'/name
    return path
def new(label,title,deck):
    fig=plt.figure(figsize=(11.3,6.45))
    fig.text(.055,.96,label,fontsize=11.5,color=MUTED,va='top')
    fig.text(.055,.89,title,size=23.5,va='top',color=INK)
    fig.text(.055,.807,deck,size=13,va='top',color=MUTED)
    return fig
def service():
    summ=pd.read_csv(result('RT-001')/'summary.csv').query("set=='same' and scene=='loss'")
    c=pd.read_csv(result('RT-002')/'cost.csv').query("mode=='ranges'")
    fig=new('01     /     HISTORY AND DEADLINES','What does a longer history buy?',
        'Left, peak tip error during two seconds without optics.  Right, local service including the queued wait.')
    l=fig.add_axes([.072,.235,.38,.438]);r=fig.add_axes([.558,.235,.38,.438])
    for a in (l,r):
        a.set_xlabel('Retained history (ms)',labelpad=9)
        a.set_xlim(5,295)
        a.set_xticks([20,50,80,120,200,280])
    l.set_ylim(15,60);r.set_ylim(0,16)
    l.set_title('Median peak per draw (mm)',loc='left')
    r.set_title('P99 to finish (ms)',loc='left')
    l.axhline(20,color=BAD,ls=(0,(3,3)),lw=1.3);l.text(289,21.5,'20 mm target',color=BAD,ha='right',size=11.5)
    r.axhline(10,color=BAD,ls=(0,(3,3)),lw=1.3);r.text(16,10.55,'10 ms deadline',size=11.5,color=BAD)
    for name,color,txt,delta in [('ranges',UWB,'Clean',-4.2),('gate',LH,'Biased, gated',3)]:
        d=summ.query('mode==@name').sort_values('window')
        l.plot(d.window,d.median_peak,'o-',ms=4.5,color=color)
        l.text(282,d.median_peak.iloc[-1]+delta,txt,ha='right',color=color,fontsize=12.5)
    for name,color,txt,xy in [('loss',UWB,'Both lost',(277,6)),('clear',IR,'Clear optics',(255,14))]:
        d=c.query('scene==@name').sort_values('window_ms')
        r.plot(d.window_ms,d.p99_finish_ms,'o-',ms=4.5,color=color)
        r.text(*xy,txt,color=color,ha='right')
    fig.text(.055,.047,'RT-001    /    32 paired draws, seed 6319.         RT-002    /    One draw, four repeats. Arrival and display clocks are simulated.',fontsize=11.5,color=MUTED)
    save(fig,'history-cost')
def transaction():
    mt=result('MT-002');x=pd.read_csv(mt/'transactions.csv');c=pd.read_csv(mt/'coverage.csv')
    fig=new('02     /     MEASURED UWB    ·    MILUV v1','One transaction can appear in two files',
            'Active endpoints log the same exchange. The chart counts each set of raw timestamps once.')
    l=fig.add_axes([.108,.26,.347,.41]);r=fig.add_axes([.59,.26,.36,.41])
    l.set_title('Range records',loc='left');r.set_title('Slots with ≥ 4 anchors (%)',loc='left')
    l.grid(False);l.grid(axis='x',color=RULE)
    labels=['One','Two','CIR']
    y=[2,1,0];l.set_yticks(y,labels);l.set_ylim(-.6,2.65)
    for j,(_,a) in enumerate(x.iterrows()):
        l.barh(y[j],a.transactions,color=UWB,height=.43)
        l.barh(y[j],a.raw-a.transactions,left=a.transactions,color=IMU,height=.43)
        l.text(a.raw+195,y[j],f'{a.raw:,}',va='center',size=11.4)
    l.set_xlim(0,13600);l.set_xticks([0,4000,8000,12000],['0','4,000','8,000','12,000'])
    l.text(.00,-.20,'Distinct',color=UWB,transform=l.transAxes)
    l.text(.35,-.20,'Repeated copy',color=IMU,transform=l.transAxes)
    for key,lab,color,m in [('one','One',IR,'o'),('two','Two',UWB,'s'),('cir','CIR',BAD,'^')]:
        s=c.query("case==@key and tag=='all'").copy()
        p=s.pivot(index='history_ms',columns='robot',values='four_or_more')*100/s.pivot(index='history_ms',columns='robot',values='slots')
        r.fill_between(p.index,p.min(axis=1),p.max(axis=1),alpha=.12,color=color,linewidth=0)
        r.plot(p.index,p.mean(axis=1),marker=m,ms=4.5,lw=1.8,color=color,label=lab)
    r.set_ylim(-3,104);r.set_xticks([50,280,500,1000]);r.set_xlim(10,1030)
    r.set_xlabel('Lookback (ms)',labelpad=9);r.legend(loc='center right',fontsize=11,frameon=False)
    fig.text(.054,.057,'One or two initiating tags per vehicle.  CIR also changes obstruction and logging.  Bands span the three vehicles.',size=11.6,color=MUTED)
    fig.text(.054,.019,'Shalaby et al.    /    CC BY 4.0    ·    MT-002    ·    A time window need not contain a simultaneous position fix.',size=10.7,color=MUTED)
    save(fig,'shared-radio')
if __name__=='__main__':service();transaction()
