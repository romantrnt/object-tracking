"""Disentangle projector transfer from access to test labels or future packets.
Use only 60 s per calibration and score exactly the last 500 seconds of the same route.
"""
from planar import *
def elapsed():
    origins={k:next(packets(k))[0] for k in IDS if path_for(k).exists()}
    return {k:v-min(origins.values()) for k,v in origins.items()}
def take_span(key,start,end):
    c=[];t0=None
    for t,tx,_,r,h in usable_blocks(key):
        if t0 is None:t0=t[0]
        s=t-t0
        ok=(s>=start)&(s<end)
        if ok.any():c.append((tx[ok],weighted(r[ok],h[ok])))
        if s[-1]>=end:break
    return np.concatenate([q[0] for q in c]),np.concatenate([q[1] for q in c])
def projector(tx,x):
    g=pd.DataFrame(dict(tx=tx))
    return basis(g,x)[0]
def main():
    origins=elapsed()
    dump(OUT/'starts.json',dict(origin='Relative seconds to first recording by packet clock. Different recordings, no verified common epoch error bound.',delta_s=origins))
    assert origins['nw']+60<origins['walk'] and origins['sw']+60<origins['walk']
    f,x=data('walk')
    tx=f.tx.to_numpy()
    t=f.t.to_numpy()
    g,pairs=bins(f,1.)
    assert g.usable.all() and len(g)==560
    base_v=projector(tx[t<60],x[t<60])
    scores=[];indices=[]
    def project(tag,v,a,b,source,lo):
        start=pairs[a][0]
        end=pairs[b-1][1]
        sub=f.iloc[start:end]
        z=per_packet(x[start:end],tx[start:end],v)
        R=reduce_groups(sub,z,[(i-start,j-start) for i,j in pairs[a:b]])
        q=beam(front(R))
        ref=g.iloc[a:b][['x','y']].to_numpy()
        match=(np.abs(np.einsum('bmk,bml->bkl',v.conj(),base_v))**2).sum((1,2))/2
        rankone=np.abs((v[:,:,0].conj()*base_v[:,:,0]).sum(1))**2
        indices.append(dict(tag=tag,source=source,cal_start_s=lo,cal_end_s=lo+60,start_s=a,stop_s=b,
             buffer_s=origins['walk']+a-origins[source]-lo-60,overlap_1=rankone.mean(),overlap_2=match.mean()))
        scores.append(pd.DataFrame(dict(tag=tag,sec=np.arange(a,b),x=q[:,0],y=q[:,1],err=norm(q-ref))))
    for tag,key,lo in [('empty_early','empty',30),('empty_late','empty',2990),('nw','nw',0),('sw','sw',0),('onset','walk',0)]:
        print(tag,flush=True)
        v=base_v if tag=='onset' else projector(*take_span(key,lo,lo+60))
        project(tag,v,60,560,key,lo)
    for a in range(60,560,30):
        b=min(a+30,560)
        prev=(t>=a-60)&(t<a)
        v=projector(tx[prev],x[prev])
        project('rolling',v,a,b,'walk',a-60)
    scores=pd.concat(scores,ignore_index=True)
    stats=[]
    for k,xq in scores.groupby('tag'):
        assert np.array_equal(xq.sec.values,np.arange(60,560))
        stats.append(dict(tag=k,**summary(xq.err.values)))
    for name,q in [('background-tracks',scores),('background-spans',pd.DataFrame(indices)),('background',pd.DataFrame(stats))]:
        q.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    print(pd.DataFrame(indices).round(5).head(6).to_string(index=False))
    print(pd.DataFrame(stats).round(5).to_string(index=False))
if __name__=='__main__':main()
