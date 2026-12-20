"""Repeat the optical-width comparison on a physical TUM VI AprilGrid."""
from grid_refine import *
from grid_scores import stereo_matrix,geometry,stats,calibration
from focus import adapting,veto
METHODS=('locked','iso','axes')
def capture(src,setup,sequence,reader,probe,start_time):
    frames=pd.read_csv(src/(sequence+'-frames.csv.gz'))
    table=pd.read_csv(src/(sequence+'-corners.csv.gz'))
    props=table[(table.reader==reader)&table.registered]
    available=set(zip(props.frame,props.code,props.camera))
    # A stereo side-length estimate requires a pair. Retain unpaired counts in TV-001.
    jobs={}
    for row in props.itertuples(index=False):
        if (row.frame,row.code,1-row.camera) not in available:continue
        jobs.setdefault((row.frame,row.camera),[]).append(row)
    rows=[];seen=0
    with tarfile.open(RAW/('dataset-calib-'+sequence+'_512_16.tar'),'r') as z:
        index,ticks=read_index(z)
        for f in frames[frames.reader==reader].itertuples(index=False):
            if probe and not setup['probe'] and f.frame%83:continue
            if (f.frame,f.camera) not in jobs:continue
            assert ticks[f.frame]==f.stamp_ns
            u=raw(z,index[f.stamp_ns,f.camera]);assert hashlib.sha256(u).hexdigest()==f.sha256
            im=prepare(u,setup['readers'][reader])
            for row in jobs[f.frame,f.camera]:
                q=extract(row)
                for method in METHODS:
                    t=time.perf_counter_ns()
                    p,record=adapting(im,q,row.code,METHODS.index(method),glyph(row.code),board=True)
                    spent=(time.perf_counter_ns()-t)*1.e-6
                    v=dict(frame=f.frame,camera=f.camera,code=row.code,method=method,
                           solved=p is not None,ms=spent,reject=veto(record),iterations=record[0])
                    if p is not None:
                        m=record[1]
                        v.update(sx=m[0],sy=m[1],rms_gray=m[2],contrast=-m[3],**{'u'+str(i):x for i,x in enumerate(p.flat)})
                    rows.append(v)
            seen+=1
            if seen%300==0:print(sequence,seen,len(jobs),len(rows),round(time.monotonic()-start_time,2),flush=True)
    if not probe:assert len(rows)==3*sum(map(len,jobs.values()))
    if probe:props=props[props.frame%83==0]
    return props,pd.DataFrame(rows)
def comparisons(rows,props,old,s,probe):
    # The original camera model, including rays beyond 90 degrees.
    cal,T=calibration()
    buf={'raw':props}
    if probe:old=old[old.frame%83==0]
    for m in ['photo','subpix']:buf[m]=old[(old.method==m)&old.solved]
    for m in METHODS:
        t=rows[(rows.method==m)&rows.solved]
        buf[m]=t;buf[m+'_check']=t[~t.reject]
    results={};metrics=[];matched=[]
    for mode,tab in buf.items():
        keys,x,y=stereo_matrix(tab)
        if not len(keys):continue
        u=keys.to_frame(index=False)
        for k,v in geometry(cal,T,x,y).items():u[k]=v
        if mode=='raw':
            expected=len(u);frames=u.frame.nunique()
        metrics.append(dict(sequence=s,method=mode,available=expected,available_frames=frames,**stats(u)))
        results[mode]=u.set_index(['frame','code'])
    for mode,tab in results.items():
        if mode in ['raw','photo','subpix']:continue
        for base,other in results.items():
            if base not in ['raw','photo','subpix','locked'] or mode==base:continue
            a=other[other.positive];b=tab[tab.positive]
            same=b.index.intersection(a.index)
            comp=dict(sequence=s,method=mode,reference=base,same=len(same),frames=same.get_level_values(0).nunique())
            for feature in ['side_mae_mm','epipolar_mrad']:
                x=a.loc[same,feature];y=b.loc[same,feature]
                delta=(y-x).groupby(level=0).mean()
                comp.update({feature+'_old':x.median(),feature+'_new':y.median(),feature+'_old95':x.quantile(.95),
                       feature+'_new95':y.quantile(.95),feature+'_better':(delta<0).sum(),feature+'_d':delta.median()})
            matched.append(comp)
    return metrics,matched
def main(key,previous,dest,probe):
    src=source(key);old=source(previous)
    base=get(src/'setup.json');r=get(old/'setup.json')
    assert r['input_sha']==sha(src/'manifest.json') and r['reader']=='grid' and not r['probe']
    assert {k:check(RAW/k,k) for k in files}==base['files']
    out=start(dest,'YG');stamp=time.monotonic()
    metric=[];compare=[]
    for s in ['cam3','imu4']:
        props,rows=capture(src,base,s,'grid',probe,stamp)
        write(out,rows,s+'-fits.csv.gz')
        aa,bb=comparisons(rows,props,pd.read_csv(old/(s+'-fits.csv.gz')),s,probe)
        metric+=aa;compare+=bb
    write(out,metric,'scores.csv');write(out,compare,'matched.csv')
    print(pd.DataFrame(metric)[['sequence','method','n','frames','side_mae_mm_p50','side_mae_mm_p95','epipolar_mrad_p50']].round(4).to_string(index=False))
    seal(out,dict(attribution=base['attribution'],inputs={k:sha(source(k)/'manifest.json') for k in (key,previous)},probe=probe,
        linked='Same two-cell AprilGrid proposals, intensity windows, stereo calibration and scoring. Reports model-specific acceptances and pairwise intersections. Bound or 24-gray RMS veto tested separately.'),
        ['grid_width.py','grid_refine.py','grid_scores.py','grid_rays.py','focus.py','focus_controls.py','focus.c','blur.c','focus.sh','width.md'])
if __name__=='__main__':main(*sys.argv[1:4],'--probe' in sys.argv)
