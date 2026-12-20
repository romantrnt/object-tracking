"""Admit one return only when every board has one possible wrap count.
Test the logic on controlled erasures. Availability here describes a single return, not a continuous stream.
"""
from reentry import *

def candidates(step,dt,v,e_mm):
    limit=2*v*np.asarray(dt)[...,None]*1000+e_mm
    period=LAMBDA*1e3
    lo=np.ceil((-limit-step)/period)
    hi=np.floor((limit-step)/period)
    return np.maximum(0,hi-lo+1).astype(int),step+lo*period

def sweep():
    out=folder('channel')
    s=pd.read_csv(out/'erasures.csv')
    rows=[];natural=[]
    for i in [1,2,3]:
        a=record(i)
        raw=a['raw'];z=readings(raw);m=raw['accum_phasediff'];t,boards=board_times(i)
        for L,g in s[s.test==i].groupby('missed'):
            k=g.last_packet.to_numpy()-1;j=g.return_packet.to_numpy()-1
            assert (j-k==L+1).all()
            delta=t[j]-t[k]
            step=wrap(z[j]-z[k])*MM
            actual=(m[j]-m[k])*MM
            for speed in (.35,.65,1.45):
                for noise in (0.,4.,8.):
                    n,chosen=candidates(step,delta,speed,noise)
                    accepted=(n==1).all(1)
                    impossible=(n==0).any(1)
                    ambiguous=~(accepted|impossible)
                    error=np.max(abs(chosen-actual),axis=1)
                    fault=error>LAMBDA*500
                    bad=np.max(abs(actual),axis=1)>2*speed*delta*1000+noise+1.e-8
                    assert not (accepted&fault&~bad).any()
                    rows.append(dict(test=i,missed=L,max_speed_m_s=speed,guard_mm=noise,total=len(g),
                         impossible=impossible.sum(),ambiguous=ambiguous.sum(),unique=accepted.sum(),wrong=(fault&accepted).sum(),
                         exceeds_model=bad.sum(),separation_ms=np.median(delta)*1000))
        _,events=roll(z,'released')
        for e in events:
            j=e['packet']-1;k=j-e['missed']-1;ix=e['board']-1
            n,q=candidates(np.array([e['observed_change_mm']]),t[j]-t[k],.65,4.)
            natural.append(dict(test=i,**e,candidates=n.item(),gap_ms=(t[j]-t[k])*1000,
                complete_history=bool(k>=4 and np.isfinite(z[k-4:k+1,ix]).all())))
    b=pd.DataFrame(rows)
    b.to_csv(out/'branch-counts.csv',float_format='%.10g',index=False)
    a=pd.DataFrame(natural)
    a.to_csv(out/'observed-gaps.csv',float_format='%.10g',index=False)
    print(a.groupby(['test','candidates']).size())
    print(b.query('max_speed_m_s==.65 and guard_mm==4').groupby('missed')[['total','impossible','ambiguous','unique','wrong','exceeds_model']].sum())
    f=pd.read_csv(out/'phase-frames.csv')
    f['inside']=f.x_m.between(0,1.5)&f.y_m.between(0,.8)&f.z_m.between(0,.8)
    mask=f[f.held_out].copy()
    mask['valid']=mask.inside&(mask.refit_mm<=20)
    g=mask.groupby(['test','policy']).agg(frames=('packet','size'),within=('inside','sum'),good=('valid','sum'))
    g['outside']=g.frames-g.within
    g.to_csv(out/'desk.csv');print(g)
if __name__=='__main__':sweep()
