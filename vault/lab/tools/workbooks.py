"""Create replayable notebooks with a deterministic ID per cell. Each can run from a clean kernel."""
from pathlib import Path
import hashlib,sys,textwrap,json,inspect
import nbformat as nb
from nbclient import NotebookClient
from common import RUN,ROOT,folder

def md(s):
    # Triple-quoted headings may start on the opening line. Keep paragraphs out of Markdown code blocks.
    v=inspect.cleandoc(s)
    assert not any(t.startswith('    ') for t in v.splitlines()),v[:80]
    return nb.v4.new_markdown_cell(v)
def py(s):return nb.v4.new_code_cell(textwrap.dedent(s).strip())
def base():
    return py(f"""from pathlib import Path
import os, sys, json
import numpy as np, pandas as pd
from IPython.display import display, Image
project = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src/common.py').is_file() and (p / 'reference').is_dir())
default = next((q.name for q in Path.cwd().parents if q.parent == project / 'runs'), 'results')
choice = os.environ.get('OT_RUN', default)
run = project / 'results' if choice == 'results' else project / 'runs' / choice
if not run.is_dir() or run.resolve().parent not in (project, project / 'runs'):
    raise ValueError('Open from the lab folder and choose an existing run')
sys.path.insert(0, str(project / 'src'))
os.environ['OT_RUN'] = run.name
def figure(name, width=900):
    display(Image(filename=str(run / 'figures' / (name + '.png')), width=width))
print('Object Tracking  / ', run.name, ' /  see the chapter for the data source')""")

def chapter(num,slug,title,question,*cells):
    return f'{num:02}-{slug}',[md(f'## Object Tracking  /  {num:02}  ·  {title}\n\n{question}'),base(),*cells,
        md('[All experiments](00-Index.ipynb)  ·  Object Tracking R&D  /  Local numerical laboratory')]

def first():
    yield chapter(1,'Blackout','The first 100 milliseconds',
    'Does a point below the 20 mm tip limit at the third optical delivery justify restarting a stroke? Compare the actual WASM export with the independent reconstruction before changing the loss duration.',
    py("""
    web = pd.read_csv(run / 'browser/installed-blackout.csv')
    replica = pd.read_csv(run / 'timing/blackout.csv')
    assert web.columns.equals(replica.columns) and web.shape == (6001, 36)
    np.testing.assert_allclose(web, replica, atol=1e-8, rtol=0)
    delta_m = web[['x','y','z']].values - web[['true_x','true_y','true_z']].values
    tip_mm = np.linalg.norm(delta_m, axis=1) * 1000
    np.testing.assert_allclose(tip_mm, web.tip_mm, atol=1e-8, rtol=0)
    print(f'{web.size:,} fields checked. First breach at {web.time_ms[tip_mm > 20].min()} ms.')
    """),
    md('### A longer gap reveals a false recovery\n\nIn this additional experiment optical capture returns at 6.822 s. Read the delivery mask, take the third distinct update and inspect all 51 state samples through +100 ms.'),
    py("""
    trace = pd.read_csv(run / 'timing/counterexample.csv').set_index('since_end_ms')
    arrivals = trace.loc[(trace.index >= 0) & ((trace.arrivals & 3) != 0)]
    release = arrivals.index[2]
    window = trace.loc[release:release+100, 'tip_mm']
    assert len(window) == 51 and window.iloc[0] < 20 < window.max()
    print(f'Release +{release} ms  ·  {window.iloc[0]:.2f} mm     Peak +{window.idxmax()} ms  ·  {window.max():.2f} mm')
    figure('return-test')
    """),
    md('### A repair that can run online\n\nRefit only the velocity. Centre packet times to avoid subtracting large epochs. Weight the rows by inverse noise amplitude. The arrays below contain no reference positions.'),
    py("""
    data = pd.read_csv(run / 'timing/optical_before_mask.csv')
    fresh = data.query('capture_ms >= 6822 and arrival_ms <= 6822 + @release')
    t = (fresh.capture_ms.to_numpy() - 6822) / 1000
    P = fresh[['x_m','y_m','z_m']].values
    w = fresh.amplitude_m.to_numpy() ** -2
    dt = t - np.average(t, weights=w)
    v = (w * dt) @ P / (w @ (dt * dt))
    trials = pd.read_csv(run / 'timing/slope_trials.csv').query('epoch == 3')
    case = trials.query('gap_ms == 2500 and start_ms == 4322').iloc[0]
    np.testing.assert_allclose(v, case[['vx','vy','vz']].to_numpy(float), atol=1e-10)
    display(trials.assign(before=trials.base_tip_mm>20, after=trials.new_tip_mm>20)
            .groupby('gap_ms')[['before','after']].sum())
    """),
    md('A smaller tip peak can coexist with a large wall error. Extend the scoring window or change the packet set before choosing a release rule. The 64 onsets share one deterministic motion, so their counts describe the tested phases.'))

def make():
    articles=list(first())
    for path in sorted((ROOT/'tools').glob('book_*.py')):
        articles.extend(__import__(path.stem).chapters())
    articles.sort()
    assert len(set(k[:2] for k,_ in articles))==len(articles)
    links=['## Object Tracking  /  Numerical laboratory',
        'Open any experiment and choose **Run → Run All Cells** with Python 3. Each notebook uses local data. See [Data sources](../DATA.md) for the downloads required by individual chapters before recalculating. Most trials are synthetic. Chapters 18, 20, 21, 23, 27–30, 32–34 and 37 reanalyse public measurements. Each chapter identifies its inputs.']
    for name,cells in articles:
        line=cells[0].source.split('\n')[0].split('·  ')[-1]
        links.append(f'**{name[:2]}**   [{line}]({name}.ipynb)  \n{cells[0].source.splitlines()[2]}')
    links.append('The Obsidian vault **Object Tracking R&D** contains the study, working log and instrument gallery. Keep experimental changes in a copy.')
    articles.insert(0,('00-Index',[md('\n\n'.join(links)),base()]))
    out=folder('notebooks') if RUN.name!='results' else ROOT/'notebooks'
    out.mkdir(exist_ok=True)
    for name,cells in articles:
        if sys.argv[1:] and name[:2] not in sys.argv[1:]:continue
        book=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3 (ipykernel)','language':'python','name':'python3'}})
        for i,c in enumerate(cells):c['id']=hashlib.sha256(f'{name}-{i}'.encode()).hexdigest()[:12]
        path=out/(name+'.ipynb')
        print('Executing',name,flush=True)
        try:NotebookClient(book,timeout=120,kernel_name='python3',record_timing=False,resources={'metadata':{'path':str(out)}}).execute()
        finally:nb.write(book,path)
        nb.validate(nb.read(path,as_version=4))
        print(name,[c.execution_count for c in cells if c.cell_type=='code'],path.stat().st_size,flush=True)
if __name__=='__main__':make()
