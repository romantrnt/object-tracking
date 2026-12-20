"""Paired endpoints and causal, same-budget motion controls for ESPARGOS-0007."""
from passive import *
def table(name):
    return pd.read_csv(OUT/(name+'.csv'))
def paired(d):
    rows=[]
    rng=np.random.default_rng(SEED)
    for key,a in d[(d.model=='bartlett')].groupby('key'):
        joint=a.pivot(index='end',columns='width',values='error_end').dropna()
        for width,q in joint.items():
            rows.append(dict(key=key,width=width,match='complete',**summary(q.values)))
        both=d[(d.width==1)&(d.key==key)&d.model.isin(['angular','bartlett'])].pivot(
              index='end',columns='model',values='error_end').dropna()
        print('paired',key,'wins',sum(both.bartlett<both.angular),'of',len(both))
        # Circular moving blocks of 10 consecutive one-second comparisons. Within-route uncertainty only.
        if len(both)>=40:
            n=len(both)
            metric=lambda x:np.quantile(x,.95,axis=-1)
            v=(rng.integers(0,n,(4000,int(np.ceil(n/10)),1))+np.arange(10)).reshape(4000,-1)[:,:n]%n
            b=metric(both.bartlett.values[v])-metric(both.angular.values[v])
            rows.append(dict(key=key,width=1.,match='delta_p95',wins=sum(both.bartlett<both.angular),n=n,
                change=metric(both.bartlett.values)-metric(both.angular.values),low=np.quantile(b,.025),high=np.quantile(b,.975)))
    return pd.DataFrame(rows)
def filtered(d):
    output=[]
    for (key,width),f in d[d.model=='bartlett'].groupby(['key','width']):
        f=f.sort_values('slot').reset_index(drop=True)
        m=f[['x_est','y_est']].to_numpy()
        status=f.usable.to_numpy()
        assert np.array_equal(np.isfinite(m).all(1),status)
        # Same data, no future access. Observe at the actual mean packet time, predict to the window edge.
        q=np.full_like(m,np.nan);med=q.copy();gated=q.copy()
        z=np.zeros(4)
        P=np.eye(4)
        H=np.eye(4)[:2]
        R=np.eye(2)*.35**2
        last=None
        for i in np.flatnonzero(status):
            t=f.mean_s[i]
            part=m[max(i+1-int(1/width),0):i+1]
            med[i]=np.nanmedian(part,axis=0)
            if last is None or t-last>1.:
                P=np.diag([.35**2,.35**2,1.,1.]);z=np.r_[m[i],0.,0.]
            else:
                dt=t-last
                F=np.eye(4);F[:2,2:]=dt*np.eye(2)
                # White acceleration intensity 1 m²/s³, isotropic in XY.
                Q=np.kron([[dt**3/3,dt**2/2],[dt**2/2,dt]],np.eye(2))
                z=F@z;P=F@P@F.T+Q
                S=H@P@H.T+R
                residual=m[i]-H@z
                d2=residual@np.linalg.solve(S,residual)
                if d2>9.21:
                    # Reject this fix. Don't emit on a blocked slot. Carry forward from the last accepted state.
                    z=prev_z.copy();P=prev_P.copy()
                    continue
                K=np.linalg.solve(S,H@P).T
                z+=K@residual
                I=np.eye(4)-K@H
                P=I@P@I.T+K@R@K.T
            last=t;prev_z=z.copy();prev_P=P.copy()
            gated[i]=z[:2]
            q[i]=z[:2]+(f.end[i]-t)*z[2:]
        for name,u in [('single',m),('median',med),('gate',gated),('forecast',q)]:
            b=f[['slot','end','key','width','usable','x','y']].copy()
            b['method']=name;b['output']=np.isfinite(u).all(1)
            b['x_est']=u[:,0];b['y_est']=u[:,1]
            b['miss']=norm(u-b[['x','y']].values)
            output.append(b)
    return pd.concat(output,ignore_index=True)
def rates(f):
    out=[]
    for (key,width),a in f.groupby(['key','width']):
        t=a.pivot(index='end',columns='method',values='miss')
        for k,x in t.items():
            baseline=t.single[x.notna()]
            y=x.dropna().to_numpy()
            ok=x<=.5
            wrong=x>.5
            out.append(dict(key=key,width=width,method=k,scheduled=len(x),available=len(y),
                coverage=x.notna().mean(),base_p95_matched=baseline.quantile(.95),base_median_matched=baseline.median(),
                within_half_m=int(ok.sum()),outside_half_m=int(wrong.sum()),within_half_time=ok.mean(),
                withheld_s=x.isna().sum()*width,**summary(y)))
    return pd.DataFrame(out)
def main(tag):
    d=table('poses-'+tag)
    p=paired(d)
    x=filtered(d)
    q=rates(x)
    for name,frame in [('matched-',p),('sequential-',x),('sequential-scores-',q)]:
        frame.to_csv(OUT/(name+tag+'.csv'),index=False,float_format='%.12g')
    print(p.query("match=='delta_p95'")[['key','wins','n','change','low','high']].round(4).to_string(index=False))
    print(q.query("key=='walk'")[['width','method','scheduled','available','base_p95_matched','median','p95','maximum','within_half_m','outside_half_m','withheld_s']].round(4).to_string(index=False))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'nw')
