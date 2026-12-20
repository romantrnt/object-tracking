"""A texture control for the selective scanner on real stereo exposures."""
from grid import *
from independent_score import source,start,seal,write,get,sha
from contrast import selective
from level import prepare
import sys,hashlib,pandas as pd
def run(key,outid):
    base=source(key);s=get(base/'setup.json')
    assert {f:check(RAW/f,f) for f in files}==s['files']
    assert s['readers']['gain']=='p90'
    out=start(outid,'GU');rows=[]
    a=Grid(2)
    for label in ('cam3','imu4'):
        meta=pd.read_csv(base/(label+'-frames.csv.gz'));obs=pd.read_csv(base/(label+'-corners.csv.gz'))
        registered=obs[(obs.reader=='gain')&obs.registered].groupby(['frame','camera']).code.agg(set).to_dict()
        with tarfile.open(RAW/('dataset-calib-'+label+'_512_16.tar'),'r') as z:
            index,ticks=read_index(z)
            for i,r in enumerate(meta[meta.reader=='gain'].itertuples(index=False)):
                u=raw(z,index[r.stamp_ns,r.camera]);assert hashlib.sha256(u).hexdigest()==r.sha256
                im=prepare(u,'p90')
                rawhits=hits=None
                for window in [bool((r.frame+r.camera)%2),not bool((r.frame+r.camera)%2)]:
                    t=time.perf_counter_ns()
                    if window:
                        hits,size,n=selective(im,a)
                        proposal=(time.perf_counter_ns()-t)*1e-6
                    else:
                        rawhits=a(im)
                        full=(time.perf_counter_ns()-t)*1e-6
                def codes(items):return {k for k,v in Counter(x[0] for x in items).items() if 0<=k<36 and v==1}
                expected=codes(rawhits)
                assert registered.get((r.frame,r.camera),set())==expected
                seen=codes(hits)
                rows.append(dict(sequence=label,frame=r.frame,camera=r.camera,full_ms=full,proposed_ms=proposal,
                                 fraction=size/im.size,windows=n,matched=len(seen&expected),lost=len(expected-seen),added=len(seen-expected)))
                if i%400==0:print(label,i,flush=True)
    a.close()
    d=pd.DataFrame(rows)
    write(out,d,'contrast.csv')
    result=d.groupby('sequence').agg(frames=('frame','size'),full=('full_ms','median'),proposed=('proposed_ms','median'),fraction=('fraction','mean'),
           matched=('matched','sum'),lost=('lost','sum'),added=('added','sum'),fallback=('fraction',lambda v:(v==1).sum())).reset_index()
    write(out,result,'summary.csv');print(result.to_string(index=False))
    seal(out,dict(source=key,digest=sha(base/'manifest.json'),attribution=s['attribution'],treatment='Gain reader, both passes in alternating order. Full selection can differ at crop boundaries. No object association claim.'),['grid_contrast.py','contrast.py'])
if __name__=='__main__':run(*sys.argv[1:])
