"""Local pipeline. The log names are part of the navigation contract in the vault."""
from pathlib import Path
from datetime import datetime,timezone
import os,sys,subprocess as sp,re,time,platform,shlex,shutil,json
from settings import BOOKS,VIEWS,STUDIOS,RELEASE,REFERENCE_BRANCH,SOURCE_TREES
from common import ROOT,RUN,LAB,REPO,COMMIT,BUILT,sha,dump,get

def utc():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def steps():
    yield 'reference',['python','src/reference.py']
    yield 'browser',['node','tools/simulator.cjs']
    yield 'tests',['python','-m','pytest','-q','-p','no:cacheprovider','tests']
    for x in ('timing restart return_plot geometry challenges refit navigation ablations physics gimbal camera pixels '
            'calibration transfer correlation capture field readiness wasm_audit grip grip_direct sweeps sweep_checks').split():
        yield x,['python',f'src/{x}.py']
    yield 'surface',[str(LAB/'.geometry/bin/python'),'src/surface.py']
    yield 'pad',['node','tools/pad.cjs']
    for x in ('output stroke endpoint matched scalar solution_check diversity_plot stylus stylus_plot '
              'opaque dependence_plot twins sensitivity ambiguity_plot cttc radio_control radio_plot '
              'vive returns_check vive_plot clusters cluster_holdout cluster_plot mixture mixture_plot '
              'tdoa tdoa_windows tdoa_refine tdoa_guard tdoa_dual tdoa_plot pnp pnp_pair leverage pnp_plot '
              'block carried block_plot axial axial_plot channel shape path_plot reentry branches phase_plot '
              'wifi esp air trial_transfer air_plot cue return_cue confirmed cue_plot chip chip_transfer chip_plot '
              'joints presence presence_plot passrec passive passive_plot planar planar_eval').split():
        yield x,['python',f'src/{x}.py']
    for x in ('planar','planar_eval'):
        yield x+'_empty',['python',f'src/{x}.py','empty']
    for x in ('planar_plot passive_alarm passive_age passive_robot passive_speed passive_alarm_plot '
              'plates optical_plates calibration_plots transfer_plates surface_plot diagrams recordings '
              'rig_view twin_view flight_view block_view path_view passive_view').split():
        yield x,['python',f'src/{x}.py']
    for x in ['compare_release','compare_measurements']:
        yield x,['python',f'tools/{x}.py']
    yield 'books',['python','tools/workbooks.py']
    yield 'studio',['node','tools/studio.cjs',*STUDIOS]
    yield 'viewer',['bash','tools/view-rerun.sh',*VIEWS]
    yield 'jupyter',['node','tools/jupyter.cjs',*BOOKS]
    yield 'validate',['python','tools/validate.py']
def packages():
    report=dict(architecture=platform.machine(),kernel=platform.release(),run=RUN.name,commit=COMMIT,lab=str(LAB),
        installed_release=str(BUILT),versions={},selected_environment={k:os.getenv(k) for k in
        'OT_RUN PYTHONHASHSEED OPENBLAS_NUM_THREADS OMP_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS RAYON_NUM_THREADS CARGO_NET_OFFLINE'.split()})
    def capture(args):
        return sp.check_output(args,text=True,stderr=sp.STDOUT,timeout=25).strip()
    for arg in ['git --version','rustc --version','cargo --version','node --version','octave-cli --version','chromium --version',
                'weston --version','pdftotext -v','pacman -Q obsidian electron43','rerun --version']:
        report['versions'][arg]=capture(shlex.split(arg)).splitlines()[:2]
    report['versions']['playwright-core']=get(LAB/'.toolchains/browser/node_modules/playwright-core/package.json')['version']
    pkgcode="import json,sys,importlib.metadata as m;print(json.dumps({'python':sys.version,'packages':dict(sorted((p.name,p.version) for p in m.distributions()))}))"
    for v in ['.repro','.research','.geometry']:
        report[v]=json.loads(capture([str(LAB/v/'bin/python'),'-c',pkgcode]))
    report['release']=RELEASE
    report['record_parser']=json.loads(capture([sys.executable,'-c',
        "import importlib.metadata as m,json;print(json.dumps({d.name:d.version for d in m.distributions(path=['.runtime/ot-record'])}))"]))
    return report
def paths(root):
    return sorted(x for x in root.rglob('*') if x.is_file() and not x.name.startswith('.'))
def archive_source():
    for tree in ('src','tests','tools'):
        for p in paths(ROOT/tree):
            if p.suffix not in ('.py','.css','.sh','.m','.js','.cjs','.mjs','.md','.json','.html','.toml'):continue
            out=RUN/'source'/p.relative_to(ROOT)
            out.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(p,out)
    # The expanded publication is an external comparison, separate from the pinned upstream reference.
    source=ROOT/'publication'/'work'
    names=sp.check_output(['git','-C',source,'ls-tree','--name-only',RELEASE+':docs']).decode().splitlines()
    for name in names:
        if Path(name).suffix in ('.py','.csv','.json','.md','.sh','.txt'):
            target=RUN/'source'/'published'/'docs'/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(sp.check_output(['git','-C',source,'show',RELEASE+':docs/'+name]))
    for f in ['run.sh','open.sh','README.md']:
        if (ROOT/f).is_file():shutil.copyfile(ROOT/f,RUN/'source'/f)
def preflight():
    if not __debug__:raise RuntimeError('Assertions must remain enabled')
    if Path.cwd()!=ROOT:raise RuntimeError('Start from project root')
    if shutil.disk_usage(ROOT).free<2*1024**3:raise RuntimeError('Insufficient working space for archive, renderers and outputs')
    if len(dict(steps()))!=len(list(steps())):raise ValueError('Duplicate log name')
    if COMMIT!=REFERENCE_BRANCH:raise ValueError('Wrong study version')
    for label,cmd in steps():
        if not shutil.which(cmd[0]):raise FileNotFoundError(cmd[0])
        for x in cmd[1:]:
            if x.endswith(('.sh','.py','.cjs')) and not Path(x).is_file():raise FileNotFoundError(x)
    if sp.check_output(['git','--no-optional-locks','-C',REPO,'rev-parse','HEAD'],text=True).strip()!=COMMIT:raise ValueError('Source commit mismatch')
    if sp.check_output(['git','--no-optional-locks','-C',REPO,'status','--porcelain']):raise ValueError('Checkout contains local changes')
    src=ROOT/'publication'/'work'
    if sp.check_output(['git','--no-optional-locks','-C',src,'rev-parse',RELEASE+'^{commit}']).decode().strip()!=RELEASE:raise ValueError('Missing release')
    for tree in SOURCE_TREES:
        if not paths(ROOT/tree):raise FileNotFoundError(tree)
    return packages()
def seal():
    paths0=paths(RUN)
    hashes={str(f.relative_to(RUN)):sha(f) for f in paths0}
    dump(RUN/'manifest.json',dict(experiment=RUN.name,source=COMMIT,algorithm='sha256',sealed_utc=utc(),files=hashes))
    print('Manifest',sha(RUN/'manifest.json'),'files',len(hashes),'MiB',round(sum(f.stat().st_size for f in paths0)/1024**2,2))
def verify():
    doc=get(RUN/'manifest.json')
    if doc['experiment']!=RUN.name:raise ValueError('Wrong manifest')
    listed=doc['files']
    inventory={str(p.relative_to(RUN)) for p in paths(RUN) if p!=RUN/'manifest.json'}
    extra=sorted(inventory-set(listed));missing=sorted(set(listed)-inventory)
    bad=[n for n in sorted(inventory&set(listed)) if (RUN/n).is_symlink() or sha(RUN/n)!=listed[n]]
    if bad or missing or extra:raise ValueError(dict(changed=bad,missing=missing,added=extra))
    if '--inputs' in sys.argv:
        locked=get(RUN/'inputs.json')['files']
        changed=[p for p,r in locked.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=r['sha256']]
        if changed:raise ValueError(dict(external_inputs=changed))
        print('Verified',len(locked),'external resources')
    print('Verified',len(listed),'files in',RUN)
    print('Manifest SHA-256',sha(RUN/'manifest.json'))
def run():
    if RUN.name=='dev':raise ValueError('Choose a new run ID')
    v=preflight()
    RUN.mkdir(exist_ok=False)
    (RUN/'logs').mkdir()
    print('Archiving code and calculating external data digests',flush=True)
    archive_source()
    inputs={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p))
            for tree in SOURCE_TREES for p in paths(ROOT/tree) if '__pycache__' not in p.parts}
    dump(RUN/'inputs.json',dict(release=RELEASE,files=inputs,
        note='Local data and catalogue inventory. The per-study scripts and logs identify the specific subset used in each analysis.'))
    dump(RUN/'environment.json',v)
    rec=dict(id=RUN.name,began_utc=utc(),source=COMMIT,working_directory=str(ROOT),state='running',steps=[])
    ledger=RUN/'execution.json'
    dump(ledger,rec)
    work=list(steps())
    for j,(key,cmd) in enumerate(work,1):
        out=RUN/'logs'/(key+'.log')
        start=time.monotonic()
        row=dict(index=j,step=key,command=shlex.join(cmd),log=out.relative_to(RUN).as_posix(),start_utc=utc())
        print(f"{j:02}/{len(work):02}",row['start_utc'],row['command'],flush=True)
        rec['steps'].append(row);dump(ledger,rec)
        with out.open('x') as stream:
            proc=sp.run(cmd,stdout=stream,stderr=sp.STDOUT,cwd=ROOT)
        row.update(exit=proc.returncode,stop_utc=utc(),elapsed_s=round(time.monotonic()-start,3))
        if proc.returncode:rec['state']='failed'
        dump(ledger,rec)
        if proc.returncode:
            print('Failed',key,'Evidence retained at',out,flush=True)
            raise SystemExit(proc.returncode)
    rec.update(state='complete',completed_utc=utc())
    dump(ledger,rec);seal();verify()
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='start':run()
    elif mode=='verify':verify()
    elif mode=='plan':
        for name,cmd in steps():print(name,shlex.join(cmd))
    elif mode=='check':print(json.dumps(preflight()['versions'],indent=1))
    elif mode=='versions':print(json.dumps(packages()['versions'],indent=1))
    else:raise ValueError(mode)
