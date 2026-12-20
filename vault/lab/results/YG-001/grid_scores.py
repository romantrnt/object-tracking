"""Compare equal image inputs. Report rejected poses and a detector fallback on a common denominator."""
from grid_rays import *
from independent_score import source,seal,start,get,write
import sys,pandas as pd
cols=['u'+str(i) for i in range(8)]
group=['frame','code']
def stereo_matrix(tab):
    P=tab.set_index(['frame','code','camera'])
    assert P.index.is_unique
    u=P[P.index.get_level_values('camera')==0].droplevel('camera')
    v=P[P.index.get_level_values('camera')==1].droplevel('camera')
    keys=u.index.intersection(v.index).sort_values()
    return keys,u.loc[keys,cols].to_numpy().reshape(-1,4,2),v.loc[keys,cols].to_numpy().reshape(-1,4,2)
def inputs(src,s,fits):
    d=pd.read_csv(src/(s+'-corners.csv.gz'));d=d[d.registered]
    for reader in ('thin','full','gain','cv','grid'):
        seed=d[d.reader==reader]
        k,x,y=stereo_matrix(seed)
        yield reader,'raw',k,x,y
        if reader not in fits:continue
        refined=pd.read_csv(fits[reader]/(s+'-fits.csv.gz'))
        for alg in ('subpix','edge','photo'):
            keep=refined[refined.method==alg]
            assert len(keep)==len(k)*2
            work,u,v=stereo_matrix(keep[keep.solved])
            yield reader,alg,work,u,v
            good=k.get_indexer(work)
            assert np.all(good>=0)
            a=x.copy();b=y.copy()
            a[good]=u;b[good]=v
            yield reader,alg+'+raw',k,a,b
def pitch(row):
    p=row[row.positive].set_index(['frame','code'])
    left=p[['c0','c1','c2']]
    items=[]
    for delta in (1,6):
        src=left.reset_index()
        if delta==1:src=src[src.code%6!=5]
        src['id']=src.code+delta
        target=src.join(left,on=['frame','id'],rsuffix='_neighbour',how='inner')
        x=target[['c0','c1','c2']].to_numpy()
        y=target[['c0_neighbour','c1_neighbour','c2_neighbour']].to_numpy()
        items.append(pd.DataFrame(dict(frame=target.frame,code=target.code,other=target.id,pitch_mm=1000*norm(x-y))))
    return pd.concat(items,ignore_index=True)
def stats(tab):
    sel=tab[tab.positive]
    edges=pitch(tab)
    out=dict(n=len(tab),valid=len(sel),frames=sel.frame.nunique(),adjacent=len(edges),
             pitch_mae_p50=(edges.pitch_mm-114.4).abs().median(),
             pitch_mae_p95=(edges.pitch_mm-114.4).abs().quantile(.95))
    for measure in ['side_mm','side_mae_mm','epipolar_mrad','size_px','gap_mm']:
        out[measure+'_p50']=sel[measure].median()
        out[measure+'_p95']=sel[measure].quantile(.95)
    return out
def benchmark(s,root,fits,cal,T):
    frames=pd.read_csv(root/(s+'-frames.csv.gz'))
    assert frames.groupby(['frame','camera']).sha256.nunique().max()==1
    count=frames.frame.nunique()
    reads=[];rows=[];summaries=[];paired=[]
    for reader,method,keys,x,y in inputs(root,s,fits):
        label=dict(sequence=s,reader=reader,method=method)
        if method=='raw':
            q=frames[frames.reader==reader]
            assert len(q)==2*count
            reads.append(dict(sequence=s,reader=reader,pairs=count,calls=len(q),hits=q.found.sum(),unique=q.unique.sum(),paired=len(keys),
                         both_views=keys.get_level_values(0).nunique(),ms_p50=q.ms.median(),ms_p95=q.ms.quantile(.95)))
        if not len(keys):continue
        tab=keys.to_frame(index=False)
        for k,v in geometry(cal,T,x,y).items():tab[k]=v
        if method=='raw':base=tab.set_index(group)
        tab['initial_px']=base.loc[keys,'size_px'].values
        rows.append(tab.assign(**label))
        summaries.append(dict(**label,frames_total=count,native_pairs=len(base),**stats(tab)))
        if method=='raw' or '+' in method:continue
        # A same-subset comparison for each individual estimator. Use initial size even after refinement.
        pair=tab.set_index(group)
        ok=pair.positive&base.loc[keys,'positive']
        for label2,lo,hi in [('all',0,np.inf),('small',0,18),('medium',18,28),('large',28,np.inf)]:
            subset=ok&(pair.initial_px>=lo)&(pair.initial_px<hi)
            trial=pair[subset]
            orig=base.loc[trial.index]
            if trial.empty:continue
            p=dict(**label,band=label2,n=len(trial),frames=trial.index.get_level_values('frame').nunique())
            for v in ('side_mae_mm','epipolar_mrad'):
                delta=(trial[v]-orig[v]).groupby(level='frame').mean()
                p.update({v+'_native':orig[v].median(),v+'_updated':trial[v].median(),v+'_frame_delta':delta.median(),
                          v+'_improved_frames':(delta<0).sum()})
            paired.append(p)
    return reads,rows,summaries,paired
def run(origin,dest,more):
    test()
    cal,T=calibration()
    src=source(origin);base=get(src/'setup.json')
    fits={}
    for key in more:
        f=source(key);u=get(f/'setup.json')
        assert u['input_id']==origin and u['input_sha']==sha(src/'manifest.json')
        assert u['probe']==base['probe'] and u['reader'] not in fits
        fits[u['reader']]=f
    q=[];m=[];scores=[];pairs=[]
    for s in ('cam3','imu4'):
        readers,rows,summary,matched=benchmark(s,src,fits,cal,T)
        q+=readers;m+=rows;scores+=summary;pairs+=matched
    out=start(dest,'GB')
    print(pd.DataFrame(q).to_string(index=False))
    write(out,pd.concat(m,ignore_index=True),'geometry.csv.gz')
    write(out,scores,'scores.csv')
    write(out,q,'readers.csv')
    if pairs:write(out,pairs,'matched.csv')
    seal(out,dict(attribution=base['attribution'],inputs={k:sha(source(k)/'manifest.json') for k in [origin,*more]},
        convention='Nearest points on the two oriented rays, midpoint in camera 1. Each edge length compared to 88 mm. Pitch between averaged 3D corners on adjacent tags compared to 114.4 mm.',
        support='One sample per unique stereo tag. Discard a square with any nonpositive range. Detector fallback replaces both views for a failed complete pair. No surveyed wall or tool pose.'),
        ['grid_rays.py','grid_scores.py'])
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3:])
