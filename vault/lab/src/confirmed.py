"""Separate the first emitted pose from a retrospective streak of in-budget answers.
Use the independent square-root runs with no additional observations.
"""
from common import *
import pandas as pd

def score():
    base=RUN/'wifi'
    raw=np.load(base/'return-cue.npz')
    settings=get(base/'return-config.json')['cases']
    t=np.arange(10,4201,10)
    rows=[]
    for case,seed,rate,start,duration,jitter in settings:
        end=(start+duration)*10
        lost=(t>=10*start)&(t<end)
        for mode in ['biased','gate','inertial','ranges']:
            field=lambda k:raw['_'.join((case,mode,k))]
            age=field('age')
            trusted=(field('q')<=20)&((t>=60)&(age<100000))[:,None]
            base_ok=trusted&(age<=80)[:,None]
            exclude=np.zeros_like(base_ok)
            for d in range(32):
                index=np.flatnonzero((t>=end)&base_ok[:,d])
                exclude[index[:base_ok[lost,d].sum()],d]=True
            choices=dict(confidence=trusted,confidence_hint=trusted&~lost[:,None],fresh80=base_ok,
                         exact=base_ok&~lost[:,None],equal=base_ok&~exclude)
            for k in [20,70,90,150]:
                choices['hold'+str(k)]=base_ok&(field('elapsed')>=k)[:,None]
            good=(field('centre')<=20)&(field('tip')<=20)&(field('forecast')<=50)
            for key,mask in choices.items():
                for d in range(32):
                    sent=np.flatnonzero(mask[:,d]&(t>=end))
                    valid=(mask[:,d]&good[:,d]&(t>=end))
                    confirmed=np.flatnonzero(np.convolve(valid.astype(int),np.ones(5,int),'full')[:len(t)]==5)
                    after=confirmed[0]+1 if confirmed.size else len(t)
                    rows.append(dict(case=case,mode=mode,rule=key,draw=d,sent=mask[:,d].sum(),
                       wrong=(mask[:,d]&~good[:,d]).sum(),first_ms=t[sent[0]]-end if sent.size else None,
                       confirmed_ms=t[confirmed[0]]-end if confirmed.size else None,
                       later_wrong=(mask[after:,d]&~good[after:,d]).sum(),
                       later_withheld=(~mask[after:,d]).sum(),remaining=len(t)-after))
    table=pd.DataFrame(rows)
    assert len(table)==5760
    table.to_csv(base/'confirmed.csv',index=False)
    report=table.groupby(['case','mode','rule']).agg(
        first_ms=('first_ms','median'),confirmed=('confirmed_ms','count'),median=('confirmed_ms','median'),
        p95=('confirmed_ms',lambda x:x.quantile(.95)),max_ms=('confirmed_ms','max'),
        later_violations=('later_wrong',lambda x:(x>0).sum()),bad=('later_wrong','sum'),withheld=('later_withheld','sum'))
    report.to_csv(base/'streak.csv')
    print(report.query("mode=='biased' and rule in ['fresh80','hold90']"))
    print('Failures following confirmation',report.loc[report.bad>0].sort_values('bad',ascending=False).head())
if __name__=='__main__':score()
