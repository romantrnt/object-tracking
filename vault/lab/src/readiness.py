"""Compare full-session scoring against conditional readiness windows."""
import numpy as np
import pandas as pd
from common import RUN,folder
from ink import *
from plates import two,head
def main():
    out=folder('field')
    results=[]
    for mode in ['visible','ir','lighthouse','inertial','ranges','arrival','biased','gate']:
        d=np.load(RUN/'chain'/(mode+'.npz'))
        trace=pd.read_csv(RUN/'chain'/(mode+'.csv'))
        for label,start,end in [('whole',10,4210),('first_IR',30,4210),('first_both',60,4210),('gap_only',1500,3500)]:
            mask=(trace.time_ms>=start)&(trace.time_ms<end)
            e=d['tip_mm'][mask].max(axis=0)
            w=d['predict30_mm'][mask].max(axis=0)
            results.append([mode,label,start,end,int(mask.sum()),np.median(e),np.max(e),int((e<=20).sum()),
                np.median(w),np.max(w),int((w<=20).sum())])
    tab=pd.DataFrame(results,columns='mode scoring from_ms to_exclusive_ms slots median_tip_mm peak_tip_mm pass_tip median_wall_mm peak_wall_mm below20_wall'.split())
    tab.to_csv(out/'readiness.csv',index=False)
    print(tab[tab['mode'].isin(['visible','ranges','gate'])].round(2).to_string(index=False))
    d=np.load(RUN/'chain/visible.npz')
    fig,(a,b)=two(h=3.73)
    t=np.arange(10,201,10)
    for ax,key,title in [(a,'tip_mm','A.  Published tip'),(b,'predict30_mm','B.  Wall at +30 ms')]:
        y=d[key][:len(t)]
        ax.plot(t,y,color=MUTED,alpha=.22,lw=.75)
        ax.plot(t,y[:,0],color=IR,lw=2.,label='Draw 0')
        ax.plot(t,np.median(y,axis=1),color=IMU,ls='--',label='Median')
        ax.axvline(30,color=IR,ls=':',lw=1.2);ax.axvline(60,color=LH,ls=':',lw=1.2)
        if ax is a:ax.axhline(20,color=BAD,lw=1.2,ls='--')
        head(ax,title);ax.set(xlim=(7,201),xlabel='Time from initial state (ms)',ylabel='Error (mm)',xticks=[10,30,60,100,150,200])
        ax.legend(loc='upper right')
    save(fig,'cold-start')
if __name__=='__main__':main()
