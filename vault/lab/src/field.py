"""Synthetic dry run of the repository's exact field schema. No hardware inference."""
import numpy as np
import pandas as pd
from pathlib import Path
import re,csv,sys,subprocess,itertools
from scipy.spatial.transform import Rotation
from common import RUN,REPO,folder,TIP,hit,dump
from evaluate import HEADER,read,group,run
STEP=10_000_000
MARGIN=2.0
def make_csv(out):
    gt=np.load(RUN/'raw/chain_truth.npz')
    ref=gt['p']+gt['r']@TIP
    wall=hit(ref,gt['r'][...,1])
    q=Rotation.from_matrix(gt['r']).as_quat()
    cases=[('visible','visible',lambda i:True),('noisy-radio','ranges',lambda i:True),
        ('held','ranges',lambda i:not (157<=i<351)),('biased','biased',lambda i:True),
        ('terminal','visible',lambda i:i<410),('missing-wall','visible',lambda i:True)]
    rows=[]
    for case,source,active in cases:
        d=pd.read_csv(RUN/f'chain/{source}.csv')
        stroke=0;last=False
        for i,(_,r) in enumerate(d.iterrows(),1):
            t=i*STEP;valid=active(i)
            assert int(r.time_ms)*1_000_000==t
            if valid and not last:stroke+=1
            last=valid
            data=dict(run_id='SYN-DRY-01',object_id='wand-1',scenario=case,sample_time_ns=t,valid=int(valid),
                stroke_id=stroke,occluder='clear' if source=='visible' else 'synthetic optical gap',calibration_id='SYN-K0')
            for j,c in enumerate('xyz'):data['reference_'+c+'_m']=ref[i,j]
            for j,c in enumerate('xyzw'):data['reference_q'+c]=q[i,j]
            for j,c in enumerate('uv'):data['reference_hit_'+c+'_m']=wall[i+3,j]
            if valid:
                # These are output/illumination fixtures. The actual sensor times are in MCAP.
                data['arrival_time_ns']=t+2_000_000
                data['light_time_ns']=t+30_000_000
                for c in 'xyz':data['tip_'+c+'_m']=r['tip_m_'+c]
                # Flip sign on alternate rows. Geodesic distance must be unchanged.
                for c in 'xyzw':data['q'+c]=r['q'+c]*(-1 if i%2 else 1)
                if case!='missing-wall' or i%5!=0:
                    for c in 'uv':data['hit_'+c+'_m']=r['forecast_m_'+c]
            rows.append(data)
    path=out/'observations-SYNTHETIC.csv'
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=HEADER)
        writer.writeheader();writer.writerows(rows)
    return path
def matrix(out):
    # Randomized, block-sized schedule for designing a future physical run. Never counted as data.
    rng=np.random.default_rng(33082)
    entries=[]
    for rep in range(1,4):
        for stage in ['development','holdout']:
            motions=['straight','reversal','roll'] if stage=='development' else ['crossing figure eight']
            rows=list(itertools.product(motions,['centre','corner','low'],[20,50,100,250,500,1000,2000],['screen','hand','complete wrap'],['off','clear','body-shadowed']))
            for index in rng.permutation(len(rows)):
                entries.append([len(entries)+1,'PLANNED',stage,rep,*rows[index]])
    pd.DataFrame(entries,columns='order status partition repeat motion zone outage_ms cover radio'.split()).to_csv(out/'planned-matrix.csv',index=False)
def main():
    out=folder('field');p=make_csv(out)
    scores=run(p,STEP,STEP,420,MARGIN)
    dump(out/'scores.json',scores)
    audit=[]
    for e in scores:
        audit.append([e['scenario'],e['valid'],e['invalid'],e['tip_over20'],e['tip_mm']['max'],e['wall_mm']['max'],
            e['unmatched_wall'],e['continuous_tip']])
    tab=pd.DataFrame(audit,columns='scenario valid invalid over20 peak_tip_mm peak_wall_mm unmatched_wall continuity'.split())
    print(tab.round(3).to_string(index=False));tab.to_csv(out/'scores.csv',index=False)
    source=subprocess.run([sys.executable,str(REPO/'docs/analysis.py'),str(p)],capture_output=True,text=True,check=True)
    (out/'source-analysis.txt').write_text(source.stdout)
    groups=source.stdout.strip().split('SYN-DRY-01 wand-1 ')[1:]
    assert len(groups)==len(scores)
    comparisons=[]
    for block,row in zip(groups,scores):
        assert block.startswith(row['scenario']+' SYN-K0')
        assert f"availability {row['valid']}/420" in block
        assert f"tip over 20 mm {row['tip_over20']}/{row['valid']}" in block
        for title,key in [('tip mm','tip_mm'),('rotation deg','rotation_deg'),('wall mm','wall_mm'),
                ('first wall after gap mm','first_wall_mm'),('closed gaps ms','closed_gaps_ms'),
                ('arrival lag ms','receipt_lag_ms'),('sample to light ms','light_lag_ms')]:
            x=row[key]
            if not x:continue
            raw=next(line for line in block.splitlines() if line.startswith(title+' n='))
            tokens=raw[len(title):].split()
            assert tokens[0]=='n='+str(x['n'])
            err=max(abs(float(v)-x[k]) for k,v in zip(['p50','p95','p99','max'],tokens[2::2]))
            comparisons.append([row['scenario'],title,x['n'],err])
            assert err<=.00050001,(key,err)
    pd.DataFrame(comparisons,columns='scenario quantity samples maximum_rounding_difference'.split()).to_csv(out/'source-parity.csv',index=False)
    print(len(comparisons),'groups of quantiles agree with original analysis.')
    cases=read(p);base=next(iter(cases.values()))
    dropped=base[:40]+base[41:]
    prior_score=group(dropped,STEP,STEP,420,MARGIN)
    assert prior_score['continuous_tip']=='fail' and prior_score['missing']==1
    assert group(base,STEP,STEP,420)['continuous_tip']=='unassessed'
    assert group(base,STEP,STEP,420,MARGIN)['continuous_tip']=='pass'
    assert scores[2]['closed_gaps_ms']['max']==1940 and scores[4]['terminal_ms_lower']==100
    assert scores[5]['unmatched_wall']==84
    dump(out/'deleted-slot.json',prior_score)
    matrix(out)
    dump(out/'design.json',dict(provenance='Synthetic rehearsal. No optical, IMU or radio equipment was sampled.',source='chain draw 0, times fixed by fixture',
        sample_start_ns=STEP,step_ns=STEP,count=420,output_latency_ms=2,light_latency_ms=30,
        surface='Prediction scored at light time against true hit at t+30 ms. Position and quaternion scored at sample time.',
        allowance_mm=MARGIN,note='2 mm is strictly an example allowance for exercising the scorer. Supply an independently justified bound in a real test.',
        held='Explicit display suppression over [1570,3510) ms. Terminal suppression from 4100 ms.',
        matrix_seed=33082,matrix='PLANNED only. Random within each stage of each repeat. Keep holdout data sealed until settings are frozen.'))
if __name__=='__main__':main()
