"""Post hoc two-start check on all archived windows. No reference used to pick the solution."""
from tdoa_refine import *
def run():
    out=folder('tdoa')
    a=anchors()
    lo=a.min(0)-.5;hi=a.max(0)+.5
    base=pd.read_csv(out/'tag-paths.csv.gz')
    parts=[]
    for p in sorted((out/'series').glob('const4*.npz')):
        obs=np.load(p)
        g=pack(obs['t'],obs['i'],obs['j'],obs['obs_m'])
        u=base[base.key==p.stem].copy()
        x,st,count,step,cost=converge(g,a,True,warmup=0)
        possible=(st=='small step')&((x[:,:3]>=lo)&(x[:,:3]<=hi)).all(1)
        isold=u.eligible.values
        # Compare energies only when numerically distinguishable. Keep the original on a tie.
        replace=possible&((~isold)|(cost+1.e-5<u.loss.values))
        emit=possible|isold
        selected=np.where(replace[:,None],x[:,:3],u[['x','y','z']].values)
        ref=u[['ref_x','ref_y','ref_z']].values
        np.testing.assert_equal(emit,isold|replace)
        err=1.e3*norm(selected-ref)
        d=1.e3*norm(u[['x','y','z']].values-x[:,:3])
        u['both']=isold&possible
        u['alternative']=replace
        u['release']=emit
        u['cost_alt']=cost
        u['disagreement_mm']=np.where(u.both,d,np.nan)
        u['final_mm']=np.where(emit,err,np.nan)
        u[['tag_x','tag_y','tag_z']]=selected
        parts.append(u)
        print(p.stem,'selected alternate',sum(replace),flush=True)
    table=pd.concat(parts)
    table.to_csv(out/'two-starts.csv.gz',index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
    reports=[]
    for title,m in [('all',table),*list(table.groupby('trial'))]:
        for policy,mask in [('plain',m.release),('agreement',m.both&(m.disagreement_mm<=100))]:
            q=m[mask]
            both=q[q.ref&q.eligible]
            z=q.final_mm
            reports.append(dict(trial=title,policy=policy,requested=len(m),published=len(q),verifiable=z.notna().sum(),
                selected=q.alternative.sum(),changes_above20=(both.final_mm<both.error_mm-20).sum(),
                worse_by20=(both.final_mm>both.error_mm+20).sum(),p50_mm=z.median(),p95_mm=z.quantile(.95),
                max_mm=z.max(),ok20=(z<=20).sum(),above100=(z>100).sum()))
    r=pd.DataFrame(reports)
    r.to_csv(out/'dual-summary.csv',index=False)
    print(r.round(2).to_string(index=False))
    print(table.query('key=="const4-trial3-tdoa3-traj1" and t==99.8')[['error_mm','final_mm','loss','cost_alt','alternative','release']].to_string(index=False))
if __name__=='__main__':run()
