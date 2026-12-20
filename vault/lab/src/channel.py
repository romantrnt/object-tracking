"""Replay the authors' UTrack3D CIR pipeline from the immutable, licensed archive.
Cao & Dhekne, Zenodo v1, 10.5281/zenodo.11496545 (CC BY 4.0).
Only reviewed text sources and chosen measurements are staged. No archive outputs are used as inputs.
"""
from common import *
import sys, subprocess, tempfile, zipfile, io, shutil
from scipy.io import loadmat

ARCH=ROOT/'library/datasets/UTrack3D/UTrack3D-main.zip'
DIGEST='f4733fe402ebfeb97bd27ac7a4cab622f3feb9430dc11e1b26141bf1f27eaf7a'
TOP='UTrack3D-main/'
def protected():
    if sha(ARCH)!=DIGEST:raise ValueError('Unexpected archive, never execute')
    return zipfile.ZipFile(ARCH)
def original(name):
    with protected() as z:return z.read(TOP+name)

def replay(i,blind=True):
    if i not in [1,2,3]:raise ValueError(i)
    out=folder('channel')
    key=f'test{i}'+('' if blind else '-with-reference')
    stage=f'raw_data/test{i}/'
    script='run_offline_track.py'
    spec=dict(archive=ARCH,sha256=DIGEST,origin='https://doi.org/10.5281/zenodo.11496545',
        case=key,inputs={},manual_start_m=[.74,.17,0],path_selector=stage,reference_available=not blind,
        changes=['Select only the named example using file_dir.']+(['Clear groundtruth_file and exclude gt.csv. Keep the final crop for scoring only.'] if blind else []))
    with tempfile.TemporaryDirectory(dir=ROOT/'.runtime',prefix='cir-') as name,protected() as z:
        wd=Path(name)
        (wd/'output').mkdir()
        for p in z.namelist():
            if not p.startswith(TOP):continue
            rel=p[len(TOP):]
            if not (rel==script or (rel.startswith(('data_structure/','utils/')) and rel.endswith('.py'))
                    or rel.startswith(stage) and (rel.endswith(('.json','.log')) or (not blind and rel.endswith('/gt.csv')))):continue
            q=wd/rel
            if not q.resolve().is_relative_to(wd):raise ValueError(rel)
            q.parent.mkdir(parents=True,exist_ok=True)
            data=z.read(p)
            spec['inputs'][rel]=hashlib.sha256(data).hexdigest()
            if rel==script:
                assert data.count(b'./raw_data/test2/')==1
                data=data.replace(b'./raw_data/test2/',('./'+stage).encode())
            if rel.endswith('expr_description.json') and blind:
                cfg=json.loads(data)
                assert cfg.pop('groundtruth_file').endswith('/gt.csv')
                data=json.dumps(cfg).encode()
            q.write_bytes(data)
        if blind:assert not list(wd.rglob('gt.csv'))
        spec['command']=[sys.executable,'-I','-B','-u',script]
        dump(out/(key+'.json'),spec)
        with (out/(key+'.log')).open('w') as logfile:
            p=subprocess.run(spec['command'],cwd=wd,stdout=logfile,stderr=subprocess.STDOUT,timeout=480)
        if p.returncode:
            print((out/(key+'.log')).read_text()[-1250:])
            p.check_returncode()
        mat=out/(key+'.mat')
        shutil.copyfile(wd/'output/tracking_results.mat',mat)
        result=loadmat(mat,squeeze_me=True)
        assert ('gt_marker_positions' in result)==(not blind)
        assert np.isfinite(result['est_positions']).all()
        print(key,result['est_positions'].shape,flush=True)
        return result

def run():
    rows=[]
    for i in (2,1,3):
        data=replay(i)
        row=dict(experiment=i,samples=len(data['est_positions']),receivers=len(data['antenna_positions']))
        if i==2:
            for kind,r in [('archive',loadmat(io.BytesIO(original('output/tracking_results.mat')),squeeze_me=True)),
                          ('with_reference',replay(i,False))]:
                delta=norm(data['est_positions']-r['est_positions'])*1000
                row[kind]=dict(position_max_mm=delta.max(),position_p95_mm=np.quantile(delta,.95),
                  phase_max_rad=abs(data['accum_phasediff']-r['accum_phasediff']).max())
                if kind=='with_reference':np.testing.assert_array_equal(data['est_positions'],r['est_positions'])
        print(row,flush=True)
        rows.append(row)
    dump(folder('channel')/'replay.json',rows)
if __name__=='__main__':run()
