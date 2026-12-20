"""Offline checks, matched synthetic experiments and a fresh local rebuild. See README.md."""
from __future__ import annotations
from pathlib import Path
import csv, os, sys, hashlib, json, subprocess, shutil, shlex, argparse, datetime, re
ROOT=Path(__file__).resolve().parent
VAULT=ROOT.parent
REF='5e98fcf37e4c6dd621b0ee91a004971c18347181'
EDITION='a1b4f0b02a072add1b7d21f3f60de26fedce2664'
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'src'))
if not __debug__:raise SystemExit('Run with assertions enabled.')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(OT_RUN='results',PYTHONPATH=str(ROOT/'src'),PYTHONDONTWRITEBYTECODE='1',
                  RAYON_NUM_THREADS='2',MPLBACKEND='Agg',MPLCONFIGDIR=str(ROOT/'.runtime/mpl'),
                  RERUN_ANALYTICS_ENABLED='false',PYTHONHASHSEED='0',LAB=str(ROOT))
sys.dont_write_bytecode=True
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def meta(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,data):
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
def inspect_bundle():
    """No network or optional packages. Validate covered files, cross-check linked notes and score 32 trajectories."""
    data=meta(ROOT/'provenance/files.json')
    assert data['baseline']==REF and data['edition']==EDITION
    files=data['files']
    for key,h in files.items():
        p=VAULT/key
        assert p.is_file() and p.resolve().is_relative_to(VAULT) and sha(p)==h,key
    notes=[p for p in VAULT.rglob('*.md') if p.relative_to(VAULT).parts[0] not in ('lab','.obsidian')]
    names={p.stem for p in notes}
    assert len(names)==len(notes)
    assert {'Start Here','Lab Notebook','Sources'}<=names
    assets={p.name for p in (VAULT/'Figures').iterdir() if p.is_file()}
    pairs=set()
    for n in notes:
        txt=n.read_text(encoding='utf8')
        for item in re.findall(r'\[\[([^\[\]\n]+)\]\]',txt):
            key=item.replace('\\|','|').split('|')[0].split('#')[0].split('/')[-1]
            if not key:continue
            assert key in names|assets,(n,key)
            if key in names and key!=n.stem:pairs.add(tuple(sorted((n.stem,key))))
    with (ROOT/'results/chain/draws.csv').open() as f:
        rows=list(csv.DictReader(f))
    import statistics
    for mode in ('inertial','ranges','biased','gate'):
        tips=sorted(float(r['tip_mm']) for r in rows if r['mode']==mode)
        assert len(tips)==32
        print(f'{mode:10}  {statistics.median(tips):8.3f} mm   {sum(t<=20 for t in tips):2} / 32 at or below 20 mm')
    print(f'Checked {len(files)} file digests, {len(notes)} notes and {len(pairs)} distinct note pairs.')
def replay():
    """Regenerate all paired IMU and range noise, propagate a 15-state ESKF and compare every peak."""
    import numpy as np, pandas as pd
    from synthetic import create
    from navigation import score,standard
    target=pd.read_csv('results/chain/draws.csv')
    checks=pd.read_csv('results/chain/against_source.csv').set_index('experiment')
    truth,measurements=create('chain',root=6319)
    for mode in ('inertial','ranges','biased','gate'):
        trial=score(truth,measurements,standard('chain',mode))
        test=trial['by_seed'].sort_values('draw').tip_mm.to_numpy()
        record=target.query('mode==@mode').sort_values('draw').tip_mm.to_numpy()
        np.testing.assert_allclose(test,record,rtol=0,atol=1e-6)
        m=np.median(test)
        assert abs(m-checks.loc[mode,'upstream_mm'])<1e-6
        print(f'{mode:10}  median peak {m:8.3f} mm    worst {max(test):8.3f} mm    within 20 mm {sum(test<=20):2}/32',flush=True)
    print('128 independently recomputed peaks agree with archived draws and all four medians match the baseline.')
def run(mode,name):
    if not name or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,47}',name) or name=='results':
        raise SystemExit('Supply a new run ID, for example trial-001.')
    out=ROOT/'runs'/name
    if out.exists():raise SystemExit(f'{name} already exists. Choose a new identifier.')
    if mode=='util':
        subprocess.run([sys.executable,'tools/data.py','verify','util'],check=True)
    if mode=='full':
        subprocess.run([sys.executable,'tools/data.py','verify','all'],check=True)
        if not (ROOT/'.runtime/original/.git').exists():raise SystemExit('Fetch the pinned checkout first. See DATA.md.')
    (out/'logs').mkdir(parents=True,exist_ok=False)
    (ROOT/'.runtime').mkdir(exist_ok=True)
    os.environ['OT_RUN']=name
    plan=[s.split('\t',1) for s in Path('tools/plan.tsv').read_text().splitlines() if s]
    if mode=='util':
        plan=[r for r in plan if r[0].startswith('tdoa') or r[0]=='flight_view']
        assert len(plan)==7
    if mode=='core':
        chosen={'timing','restart','geometry','challenges','refit','navigation','ablations'}
        plan=[r for r in plan if r[0] in chosen]
        (out/'browser').mkdir()
        for a in ('installed','commit'):
            f=Path('results/browser')/(a+'-blackout.csv')
            shutil.copyfile(f,out/'browser'/f.name)
    state=dict(run=name,mode=mode,baseline=REF,publication=EDITION,began=now(),steps=[])
    save(out/'execution.json',state)
    for i,(label,cmd) in enumerate(plan,1):
        args=shlex.split(cmd)
        if args[0]=='python':args[0]=sys.executable
        if args[0]=='geometry-python':args[0]=os.getenv('OT_GEOMETRY_PYTHON',str(ROOT/'.geometry/bin/python'))
        print(f'{i}/{len(plan)}  {label}',flush=True)
        log=out/'logs'/(label+'.log')
        row=dict(step=label,command=cmd,start=now())
        state['steps'].append(row)
        save(out/'execution.json',state)
        with log.open('wb') as f:
            code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT).returncode
        row.update(exit=code,stop=now())
        save(out/'execution.json',state)
        if code:
            print(log.read_text(errors='replace')[-1800:])
            raise SystemExit(f'{label} failed. See runs/{name}/logs/{label}.log')
    state['finished']=now()
    save(out/'execution.json',state)
    save(out/'manifest.json',{str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*')) if p.is_file()})
    print('Complete',str(out.relative_to(ROOT)))
def pair(name):
    """Check the downstream API or repeat the paired experiment and audit the saved stream."""
    folder=ROOT/'experiments/paired'
    for test in ['test_wire.py','test_room.py','test_phase.py','paired.py']:
        subprocess.run([sys.executable,str(folder/test)],check=True)
    d=ROOT/'results/DP-001'
    if name:
        if not re.fullmatch('DP-[A-Za-z0-9-]{1,42}',name):raise SystemExit('Choose a fresh DP- name, e.g. DP-local')
        d=ROOT/'runs'/name
        if d.exists():raise SystemExit('Output directory already exists')
        subprocess.run([sys.executable,'-u',str(folder/'evaluate_pair.py'),name],check=True)
    subprocess.run([sys.executable,str(folder/'inspect_stream.py'),str(d)],check=True)
    with (d/'parity.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==18 and all(r['exact']=='True' for r in rows)
    print('Verified sixteen paired vs solo histories plus two message-order controls.')
    if name:
        import numpy as np,pandas as pd
        for filename in ('per-draw.csv','joint.csv','recovery.csv','schedule-scores.csv','phase-scan.csv'):
            a=pd.read_csv(ROOT/'results/DP-001'/filename)
            b=pd.read_csv(d/filename)
            pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1.e-7,atol=1.e-7)
            print('Matches archived scores',filename,len(b))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=('verify','pair','smoke','core','util','full','test','check-run'))
    p.add_argument('name',nargs='?')
    a=p.parse_args()
    if a.task=='verify':inspect_bundle()
    elif a.task=='pair':pair(a.name)
    elif a.task=='smoke':replay()
    elif a.task=='test':
        subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','tests'],check=True)
    elif a.task=='check-run':
        if not a.name or not re.fullmatch('[A-Za-z0-9_-]+',a.name):p.error('Provide the run ID.')
        d=ROOT/'runs'/a.name
        sel=meta(d/'manifest.json')
        for path,digest in sel.items():
            f=d/path
            assert f.resolve().is_relative_to(d) and sha(f)==digest,path
        print(f'Checked {len(sel)} outputs in {a.name}')
    else:run(a.task,a.name)
if __name__=='__main__':main()
