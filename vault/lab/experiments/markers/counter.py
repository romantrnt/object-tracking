"""Counterbalance path, physical code and a second passive pattern with fixed camera and noise."""
from images import *
# Use the identical exposure routine. Moving a plate beyond the raster only removes its pixels.
def run(dest):
    sanity();rev=ready()
    g={d:truth(d,shift=2) for d in IDS}
    depth={d:g[d]['p'][:,1] for d in IDS}
    src=dest/'source';src.mkdir()
    for f in [Path(__file__),Path(__file__).with_name('images.py'),Path(__file__).with_name('scan.py'),
        Path(__file__).with_name('scanner.c'),Path(__file__).parent.parent/'paired/room.py',Path(__file__).parent.parent/'paired/wire.py']:
        shutil.copy(f,src/f.name)
    shots=range(2,T,4)
    dump(dest/'design.json',dict(seed=SEED,cv=cv.__version__,april=rev,shift=2,camera=5,ticks=list(shots),side_mm=60,exposure_ms=1,
           variants=['original','exchanged'],subjects=['both','OT-17','OT-42'],
           note='Physical IDs remain fixed. The second code book is registered before the trial. Intersect only frames where the same subject is present.'))
    rows=[];decodes=[];start=time.monotonic()
    for family in (FAM,AR):
        active=[('cv-subpix',Open(family,True))]
        if family==FAM:active += [('april-contrast',April(1,2,25))]
        for swap in [False,True]:
            labels=dict(zip(IDS,[42,17])) if swap else TAG
            for profile in ('both',*IDS):
                q={d:quad(g[d],5,60,1)+(0 if profile in ('both',d) else 10000) for d in IDS}
                for tick in shots:
                    img=compose(depth,q,family,labels,1,1,5,tick,SEED)
                    digest=hashlib.sha256(img).hexdigest()
                    for key,dec in active:
                        hits=dec(img)
                        common=dict(profile=profile,swap=swap,family=family,method=key,tick=tick)
                        for code,pts,ham,margin in hits:
                            u=correspondence(key,pts)
                            decodes.append(dict(**common,code=code,ham=ham,margin=margin,**{'u'+str(i):e for i,e in enumerate(u.flat)}))
                        for d in IDS:
                            pairs=[(code,correspondence(key,p)) for code,p,*rest in hits if code==labels[d]]
                            present=profile in ('both',d)
                            # Compare a unique accepted ID with the centre of its own projected patch only during scoring.
                            single=len(pairs)==1
                            dx=norm(pairs[0][1].mean(0)-q[d][tick].mean(0)) if single and present else np.nan
                            rows.append(dict(**common,device_id=d,code=labels[d],present=present,count=len(pairs),
                              emitted=single,correct=bool(single and present and dx<=3),error_px=dx,sha256=digest))
                print(family,swap,profile,round(time.monotonic()-start,1),flush=True)
        for _,d in active:d.close()
    table=pd.DataFrame(rows)
    table.to_csv(dest/'exposures.csv',index=False,float_format='%.12g')
    pd.DataFrame(decodes).to_csv(dest/'decoded.csv',index=False,float_format='%.12g')
    ref=ROOT/'runs/MI-001'
    if not ref.exists():ref=ROOT/'results/MI-001'
    for family in (FAM,AR):
        key=ref/f's1-60-1-{family}-frames.csv'
        if key.is_file():
            t=pd.read_csv(key)
            verify=(table[(table.family==family)&(table.profile=='both')&~table.swap].merge(t[t.camera==5],on=['method','tick'],validate='many_to_one'))
            assert len(verify)==(800 if family==FAM else 400)
            assert (verify.sha256_x==verify.sha256_y).all()
    comparisons=[]
    for key,sub in table.groupby(['family','method','device_id','code']):
        d=key[2]
        grid=sub.pivot(index='tick',columns='profile',values='correct')
        joint=grid.both;solo=grid[d]
        comparisons.append(dict(zip(('family','method','device_id','code'),key),n=len(grid),
           solo=solo.sum(),joint=joint.sum(),loss=(solo&~joint).sum(),gain=(joint&~solo).sum(),
           wrong_present=sum(sub.present&sub.emitted&~sub.correct),phantom=sum(~sub.present&sub.emitted)))
    result=pd.DataFrame(comparisons)
    result.to_csv(dest/'contrast.csv',index=False)
    print(result.to_string(index=False))
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('MC-[A-Za-z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    run(dest)
