"""Recover observed pixels from MI, verify frame hashes and retain a decoder-centred window.

The renderer knows the simulated motion. Windows, however, come only from message content.
The estimator reads these windows, with no access to the image generation trajectories.
"""
from images import *
from common import get
from measure import extract
def make(source,dest,scale,shutter,family,limit=0):
    key=f's{scale}-60-{shutter}-{family}'
    label='april-full' if family==FAM else 'cv-subpix'
    frames=pd.read_csv(source/(key+'-frames.csv'))
    dec=pd.read_csv(source/(key+'-detected.csv'))
    settings=get(source/'setup.json')
    assert settings['cv']==cv.__version__ and settings['id_map']==TAG
    assert scale in (1,2,4) and shutter in (1,8)
    series=frames[frames.method==label]
    ticks=settings['shots'][:limit or None]
    calls=series[series.tick.isin(ticks)]
    assert len(calls)==len(ticks)*3 and not calls.duplicated(['camera','tick']).any()
    det=dec[(dec.method==label)&dec.code.isin(TAG.values())]
    unique=det[~det.duplicated(['camera','tick','code'],keep=False)]
    lookup={(r.camera,r.tick,r.code):extract(r) for r in unique.itertuples(index=False)}
    g={d:truth(d,shift=settings['shift_ticks']) for d in IDS}
    depth={d:g[d]['p'][:,1] for d in IDS}
    records=[];images=[];stamp=time.monotonic();half=15*scale
    dest.mkdir(parents=True,exist_ok=False)
    for x,rows in calls.groupby('camera'):
        q={d:quad(g[d],x,60,scale) for d in IDS}
        for row in rows.itertuples(index=False):
            k=row.tick
            pix=compose(depth,q,family,TAG,shutter,scale,x,k,settings['seed'])
            assert hashlib.sha256(pix).hexdigest()==row.sha256,(x,k)
            for code in TAG.values():
                obs=lookup.get((x,k,code))
                if obs is None:continue
                left,top=np.round(obs.mean(axis=0)).astype(int)-half
                w=pix[top:top+2*half,left:left+2*half].copy()
                assert w.shape==(2*half,2*half)
                records.append([x,k,code,left,top,*obs.ravel()])
                images.append(w)
        print(key,'X',x,'Verified',len(rows),'whole frames. Total windows',len(images),round(time.monotonic()-stamp,1),flush=True)
    np.savez_compressed(dest/'windows.npz',frames=np.array(records),image=np.stack(images),K=optics(scale)[2])
    dump(dest/'setup.json',dict(source=source.name,regime=key,scale=scale,shutter_ms=shutter,side_mm=60,family=family,method=label,
          frames=len(calls),verified=len(calls),windows=len(images),ticks=ticks,codes=sorted(TAG.values()),
          columns=['camera_x_m','tick','code','left','top']+['u'+str(i) for i in range(8)],
          inputs={p.name:sha(p) for p in (source/'setup.json',source/(key+'-frames.csv'),source/(key+'-detected.csv'))},
          rule='Keep one patch for each unique registered code per frame. No ground truth passed to the refinement step.'))
    shutil.copyfile(Path(__file__),dest/'pixels.py')
    dump(dest/'manifest.json',{f.name:sha(f) for f in dest.iterdir() if f.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    a,b,s,ms,fd,*n=sys.argv[1:]
    assert re.fullmatch('MI-[A-Za-z0-9-]+',a) and re.fullmatch('MW-[A-Za-z0-9-]+',b)
    source=ROOT/'runs'/a
    if not source.is_dir():source=ROOT/'results'/a
    make(source,ROOT/'runs'/b,int(s),int(ms),{'april':FAM,'aruco':AR}[fd],*map(int,n))
