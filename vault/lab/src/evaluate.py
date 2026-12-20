"""Strict, independent CSV validation for the field template. No missing time is discarded."""
import argparse,csv,itertools,json,math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from common import REPO
KEYS=['run_id','object_id','scenario','calibration_id']
HEADER=next(csv.reader((REPO/'docs/observations.csv').read_text().splitlines()))
def required(cond,msg):
    if not cond:raise ValueError(msg)
def read(path):
    groups=defaultdict(list)
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:
        r=csv.DictReader(stream)
        required(r.fieldnames is not None and set(HEADER).issubset(r.fieldnames),'Use the full observations.csv header')
        required(len(set(r.fieldnames))==len(r.fieldnames),'Duplicate column name')
        for row in r:
            key=tuple(row[k] for k in KEYS)
            required(all(key),'Incomplete trial key')
            groups[key].append(row)
    required(groups,'No data rows')
    return groups
def vector(row,prefix,axes='xyz',suffix='_m'):
    out=np.array([float(row[prefix+x+suffix]) for x in axes])
    required(np.isfinite(out).all(),'Nonfinite coordinates')
    return out

def group(rows,start,step,count,allowance=None):
    required(step>0 and count>0 and start>=0,'Invalid grid')
    required(allowance is None or (np.isfinite(allowance) and allowance>=0),'Invalid allowance')
    slots={}
    for r in rows:
        t=int(r['sample_time_ns'])
        i,left=divmod(t-start,step)
        required(not left and 0<=i<count,'Off-grid or unexpected time')
        required(i not in slots,'Duplicate time')
        required(r['valid'] in ['0','1'],'Validity is a bit')
        slots[i]=r
    tip=[];wall=[];angles=[];arrival=[];light=[];resume=[];gap=None;gaps=[];missing=0;invalid=0;resumed=0
    last_valid_id=None;stale_strokes=0;absent_light=0;unmatched=0
    for i in range(count):
        r=slots.get(i)
        if not r or r['valid']=='0':
            if r is None:missing+=1
            else:invalid+=1
            if gap is None:gap=i
            continue
        t=start+i*step
        if r['arrival_time_ns']:
            a=int(r['arrival_time_ns']);required(a>=t,'Arrival before capture');arrival.append((a-t)/1e6)
        else:a=t
        if r['light_time_ns']:
            l=int(r['light_time_ns']);required(l>=a,'Illumination before sample or receipt');light.append((l-t)/1e6)
        else:absent_light+=1
        xt=vector(r,'reference_');xe=vector(r,'tip_')
        tip.append(np.linalg.norm(xe-xt)*1000)
        # Both quaternion groups may be absent in the original template.
        qnames=[prefix+x for prefix in ('q','reference_q') for x in 'xyzw']
        if any(r[n] for n in qnames):
            required(all(r[n] for n in qnames),'Incomplete rotation')
            q=np.stack([vector(r,k,'xyzw','') for k in ['reference_q','q']])
            required(np.all(abs(np.linalg.norm(q,axis=1)-1)<.002),'Quaternion should be unit norm')
            a,b=Rotation.from_quat(q)
            angles.append(np.rad2deg((a.inv()*b).magnitude()))
        matched=True;points=[]
        for prefix in ('reference_hit_','hit_'):
            present=[bool(r[prefix+axis+'_m']) for axis in 'uv']
            required(all(present) or not any(present),'Partial surface coordinate')
            if all(present):
                pt=vector(r,prefix,'uv')
                required(np.all((pt>=0)&(pt<=[10.,3.])),'Wall outside the calibrated rectangle')
                points.append(pt)
            else:matched=False
        if matched:
            delta=np.linalg.norm(points[0]-points[1])*1000
            wall.append(delta)
            if gap is not None:resume.append(delta)
        else:unmatched+=1
        if gap is not None:
            gaps.append((i-gap)*step/1e6);resumed+=1;gap=None
            if last_valid_id and r['stroke_id']==last_valid_id:stale_strokes+=1
        last_valid_id=r['stroke_id']
    def metrics(values):
        if not values:return None
        return {'n':len(values),'max':float(max(values)),**{'p'+str(q):float(np.percentile(values,q,method='inverted_cdf')) for q in [50,95,99]}}
    observed_bad=sum(float(e)>20 for e in tip)
    if invalid+missing or not tip or observed_bad:decision='fail'
    elif allowance is None:decision='unassessed'
    elif max(tip)+allowance>20:decision='fail'
    else:decision='pass'
    return dict(expected=count,rows=len(rows),valid=len(tip),missing=missing,invalid=invalid,tip_over20=observed_bad,
        tip_mm=metrics(tip),wall_mm=metrics(wall),first_wall_mm=metrics(resume),rotation_deg=metrics(angles),
        receipt_lag_ms=metrics(arrival),light_lag_ms=metrics(light),closed_gaps_ms=metrics(gaps),closed_gaps=resumed,
        terminal_ms_lower=None if gap is None else (count-1-gap)*step/1e6,absent_light=absent_light,unmatched_wall=unmatched,
        stroke_continued_over_gap=stale_strokes,allowance_mm=allowance,continuous_tip=decision)
def run(path,start,step,count,allowance=None):
    return [dict(**dict(zip(KEYS,k)),**group(rows,start,step,count,allowance)) for k,rows in read(path).items()]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',type=Path)
    p.add_argument('--start-ns',type=int,required=True);p.add_argument('--step-ns',type=int,required=True)
    p.add_argument('--count',type=int,required=True)
    p.add_argument('--allowance-mm',type=float,help='Predeclared conservative reference and timing allowance. Omission prevents a pass.')
    args=p.parse_args()
    print(json.dumps(run(args.csv,args.start_ns,args.step_ns,args.count,args.allowance_mm),allow_nan=False,indent=2))
