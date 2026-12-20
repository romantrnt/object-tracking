"""Apply three fixed refinements to two independent sets of detector proposals."""
from grid import *
from independent_score import source,start,seal,write,extract,get
from level import prepare
from common import sha
import sys,hashlib,pandas as pd
from functools import lru_cache

@lru_cache(maxsize=36)
def glyph(code):
    # One additional black rim on every side, no fitted bits.
    M=np.pad(pattern(FAM,code),1,constant_values=1.)
    oracle=cv.aruco.generateImageMarker(codebook(FAM),code,10,borderBits=2)
    assert np.array_equal(M,1.-oracle/255.)
    return M
def estimate(im,q,code,method):
    if method=='subpix':
        # Kalibr parameter-level comparator. Keep/reject a full square for stereo, not individual corners.
        if np.min(q)<4 or np.max(q)>507:return
        z=cv.cornerSubPix(im,q.astype('f4'),(2,2),(-1,-1),(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_MAX_ITER,30,.1))
        if max(norm(z-q)**2)>1.5:return
        return z
    lo=np.maximum(np.floor(q.min(axis=0)-11).astype(int),0)
    hi=np.minimum(np.ceil(q.max(axis=0)+12).astype(int),[512,512])
    patch=im[lo[1]:hi[1],lo[0]:hi[0]]
    if method=='edge':return edge(patch,lo,q)
    if method=='photo':
        result=refine(patch,lo,q,glyph(code))
        return result[0] if result is not None else None
    raise ValueError(method)
def run(key,outid,reader,probe=False,resume=None):
    src=source(key);setup=get(src/'setup.json')
    assert reader in ('cv','gain','grid')
    assert not setup['probe'] or probe
    hashes={k:check(RAW/k,k) for k in files}
    assert hashes==setup['files']
    out=start(outid,'GV');start_time=time.monotonic()
    for sequence in ('cam3','imu4'):
        frames=pd.read_csv(src/(sequence+'-frames.csv.gz'))
        table=pd.read_csv(src/(sequence+'-corners.csv.gz'))
        props=table[(table.reader==reader)&table.registered]
        available=set(zip(props.frame,props.code,props.camera))
        # A stereo side-length estimate requires a pair. Retain unpaired counts in TV-001.
        jobs={}
        for row in props.itertuples(index=False):
            if (row.frame,row.code,1-row.camera) not in available:continue
            jobs.setdefault((row.frame,row.camera),[]).append(row)
        if resume and sequence=='cam3':
            from shutil import copyfile
            old=src.parent/resume/(sequence+'-fits.csv.gz')
            assert reader=='gain' and key=='TV-001' and resume=='GV-001' and not probe
            assert sha(src/'manifest.json')=='904f3a4828fbb44828354e1878f343072292fa3695c412730ea9061673022df5'
            assert sha(old)=='808b880818cbd4563084074fbeeb12f9c02a3b1b8cd187cff4cd87ce24ac4833'
            saved=pd.read_csv(old)
            needed={(k,c,i.code,m) for (k,c),group in jobs.items() for i in group for m in ('subpix','edge','photo')}
            assert len(saved)==len(needed)==5742
            assert set(zip(saved.frame,saved.camera,saved.code,saved.method))==needed
            assert saved.loc[saved.solved,['u'+str(i) for i in range(8)]].notna().all().all()
            copyfile(old,out/old.name)
            assert sha(out/old.name)==sha(old)
            print('Preserved',resume,old.name,sha(old),len(needed))
            continue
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
                    for method in ('subpix','edge','photo'):
                        t=time.perf_counter_ns()
                        r=estimate(im,q,row.code,method)
                        spent=(time.perf_counter_ns()-t)*1e-6
                        event=dict(frame=f.frame,camera=f.camera,code=row.code,method=method,ms=spent,solved=r is not None)
                        if r is not None:
                            assert np.isfinite(r).all()
                            event.update({'u'+str(i):v for i,v in enumerate(r.ravel())})
                        rows.append(event)
                seen+=1
                if seen%100==0:print(sequence,seen,len(jobs),len(rows),round(time.monotonic()-start_time,2),flush=True)
        r=pd.DataFrame(rows)
        if not probe:assert len(r)==3*sum(map(len,jobs.values()))
        if rows:print(sequence,len(rows),r.groupby('method').solved.sum().to_dict(),flush=True)
        write(out,r,sequence+'-fits.csv.gz')
    seal(out,dict(input_id=key,input_sha=sha(src/'manifest.json'),attribution=setup['attribution'],reader=reader,probe=probe,
       restored_cam3=resume,configuration='Unique two-view proposals. Each pose needs all four corners. Fixed 0.68 px spread, correctly padded Kalibr print. No grid pose, IMU or neighbouring observations in any fit.',
       subpix='Kalibr cornerSubPix half-window 2, 30 iterations, 0.1 eps, 1.5 px^2 maximum displacement, all corners required for this score.',
       parameter_source='https://github.com/ethz-asl/kalibr/blob/1f60227442d25e36365ef5f72cd80b9666d73467/aslam_cv/aslam_cameras_april/src/GridCalibrationTargetAprilgrid.cpp#L218-L222'),
       ['grid_refine.py','edge.py','TAS-LICENSE','photo.py'])
if __name__=='__main__':run(*sys.argv[1:4],'--probe' in sys.argv,'GV-001' if '--resume-gain' in sys.argv else None)
