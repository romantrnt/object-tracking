"""The public fixture exercise uses anonymous local coordinates, nominal CAD bounds and no operator labels."""
from fixture import *
from register import held,pool
from itertools import combinations
def verified(name):
    p=base/'runs'/name
    if not p.exists():p=base/'results'/name
    for key,h in json.loads((p/'manifest.json').read_text()).items():assert sha((p/key).read_bytes())==h
    return p
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def main(target,space='TG-001',access='TR-001',view='TM-001'):
    seeds=702015
    plans=verified(space)
    mechanical=verified(access)
    spec=verified(view)
    cone=rows(mechanical/'bounds.csv')
    config=json.loads((spec/'setup.json').read_text())['capsule_start_end_radius_mm']
    m=begin(target,source_runs=[space,access,view],seed=seeds,operator_labels=False,
        coordinates='Rigid change into local axes per file, remove three frame points, permute file order, round to 8 decimals in mm. Procrustes scores are invariant under this operation.')
    q,x,info=batches()
    Y=local(q)[3:].round(8);X=local(x)[:,3:].round(8)
    checks=[i-2 for i in held];choices=[i-2 for i in pool]
    devices=['HoloLens','RealSense']
    rng=np.random.default_rng(seeds)
    output=dict(source='Federico Salerno, Mendeley Data v2, 10.17632/jxww2xj2dr.2, CC BY 4.0',units='mm',version=1,
        runs=[space,access,view],target=Y.tolist(),checks=checks,choices=choices,systems={},bounds={},capsules=config)
    for label in devices:
        measured=X[[i for i,k in enumerate(info) if k['system']==label]]
        assert measured.shape==(60,36,3)
        output['systems'][label]=rng.permutation(measured).tolist()
    for r in cone:output['bounds'].setdefault(r['extra_mm'],{})[r['point']]=[round(float(r[k]),7) for k in ('low','high')]
    G=rows(plans/'sets.csv')
    refs=[r for r in G if r['system']==devices[0]]
    output['ranks']=[list(map(int,r['ids'].split())) for r in refs]
    assert sorted(map(tuple,output['ranks']))==list(combinations(choices,4))
    output['predicted']=[round(float(r['predicted']),9) for r in refs]
    err=0.
    for label in devices:
        X=np.array(output['systems'][label])
        for r in [a for a in G if a['system']==label]:
            c=[int(i)-1 for i in r['ids'].split()]
            e=fit(X,Y,c)-Y
            rms=lambda ids:np.sqrt(np.mean(np.sum(e[:,ids]**2,axis=-1)))
            err=max(err,abs(rms(c)-float(r['fit'])),abs(rms([i-1 for i in checks])-float(r['test'])))
    print('Max RMS change mm across all systems and sets',err)
    assert err<1e-5
    (m/'fixture.json').write_text(json.dumps(output,separators=(',',':'),sort_keys=True,allow_nan=False)+'\n')
    print('Bytes', (m/'fixture.json').stat().st_size,'sha256',sha((m/'fixture.json').read_bytes()))
    finish(m)
if __name__=='__main__':main(*sys.argv[1:])
