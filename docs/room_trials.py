"""Export compact, traceable views of the sealed research runs. No camera or radio access.

Default verifies the checked-in projections, the full packet fixture and logical invariants.
Pass --results ../research/vault/lab/results to recompute them from the separate branch.
Pass --write only after inspecting the changes in a new edition.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse, base64, csv, gzip, hashlib, io, json, math, statistics

HERE = Path(__file__).resolve().parent
IDS = ['OT-17','OT-42']
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False)+'\n'

def number(s):
    if s=='': return None
    if s in ('True','False'):return int(s=='True')
    try: value=float(s)
    except ValueError:return s
    if not math.isfinite(value):return None
    if value.is_integer():return int(value)
    return float(f'{value:.10g}')

def export(root):
    origins={}
    def load(run, name):
        key=run+'/'+name
        src=root/key
        token=digest(src)
        manifest=root/run/'manifest.json'
        items=json.loads(manifest.read_text())
        items=items.get('files',items)
        assert items[name]==token,(run,name)
        origins[key]=token
        return src
    def read(run,stem,zipfile=False):
        f=load(run,stem+('.csv.gz' if zipfile else '.csv'))
        with (gzip.open(f,'rt') if zipfile else f.open()) as fp:
            return [{k:number(v) for k,v in row.items()} for row in csv.DictReader(fp)]
    tables={}
    def project(key,rows,names):
        fields=names.split()
        data=[[row[k] for k in fields] for row in rows]
        assert data,key
        tables[key]={'fields':fields,'rows':data}
    def groups(rows,names,sums):
        total=defaultdict(Counter)
        for row in rows:
            key=tuple(row[k] for k in names.split())
            c=total[key]
            for field in sums.split(): c[field]+=row[field]
        return [dict(zip(names.split(),key),**v) for key,v in sorted(total.items())]

    # 77–79. Emit exactly the rows which can be inspected in the full player.
    packet=load('WB-001','replay.json')
    assert digest(packet)==digest(HERE/'replay.json')
    assert digest(load('WB-001','replay.csv'))==digest(HERE/'replay.csv')
    bundle=json.loads(packet.read_text())
    assert bundle['seal']==digest(root/'DP-001'/'manifest.json')
    plans=bundle['trials']
    streams={(r['plan'],r['device_id']):r for r in read('DP-001','streams')}
    summary=[];steps=[]
    for k,v in plans.items():
        for d in IDS:summary.append(dict(streams[k,d],**v['summary'][d]))
        if not k.startswith('visits-'):continue
        timeline=read('DP-001',k+'/timeline')
        actions={(r['time_ms'],r['device_id']):r for r in read('DP-001',k+'/actions')}
        # The experiment marks an absent body with zero. Its wire carries the last closed visit.
        epochs=Counter()
        for r in timeline:
            d=r['device_id']
            if r['visit']:epochs[d]=r['visit']
            r['packet_visit']=epochs[d]
            if 3750<=r['time_ms']<=4120:
                steps.append(dict(r,plan=k,**{x:actions[r['time_ms'],r['device_id']][x] for x in ['action','segment']}))
    project('step',steps,'plan time_ms device_id visit packet_visit event age action segment tip_mm wall_mm expired')
    project('channels',summary,'plan device_id present current predicted unavailable absent wrong strokes camera sweep radio wrong_input ambiguous')
    project('parity',read('DP-001','parity'),'pair solo device_id exact')
    project('verify',[r for r in read('DC-002','streams') if r['plan'] in ('swap-coded','swap-confirm','both_swapped')],
            'plan device_id camera sweep radio wrong_input conflict')
    project('air',[r for r in read('MT-002','gaps') if r['tag']=='all'],'case robot ranges rate_hz p50_gap_ms p95_gap_ms p99_gap_ms max_gap_ms')
    project('exchange',read('MT-002','transactions'),'case raw transactions peer peer_double anchor passive')

    # 80–82. Keep nominal presentation apart from measured service traces.
    project('cpu',[r for r in read('DT-001','joint') if r['present']>0],'plan present current candidate delivered available')
    project('finish',read('DT-001','latency'),'plan requests late p50_finish_ms p95_finish_ms p99_finish_ms')
    exp=[r for r in read('DX-001','summary') if r['plan'].split('-')[0] in ('mixed','clear')]
    project('display',groups(exp,'plan display_ms forecast_ms','present current used wrong bad_centre bad_tip bad_wall'),
            'plan display_ms forecast_ms present current used wrong bad_centre bad_tip bad_wall')
    veto=[r for r in read('PC-001','summary') if r['plan']=='mixed-select']
    project('alarm',groups(veto,'policy','present used wrong lost_good'),'policy present used wrong lost_good')
    project('hold',read('GR-001','summary'),
            'profile layout rule present issued correct wrong lost_good sessions_bad jointly_present jointly_correct wait_p95_ms censored')
    regs=read('GH-001','registration')
    checks=[]
    for kind in sorted(set(t['layout'] for t in regs)):
        q=[r for r in regs if r['layout']==kind]
        def rms(key):
            if q[0][key] is None:return None
            return round(math.sqrt(statistics.mean(row[key]**2 for row in q)),8)
        checks.append(dict(layout=kind,n=len(q),fit=rms('fit_mm'),check=rms('targets_rms_mm'),peak=max(r['targets_max_mm'] for r in q)))
    project('registration',checks,'layout n fit check peak')

    points=read('GR-001','expected')
    fit=[]
    for layout in ['cluster','spread']:
        q=[r for r in points if r['layout']==layout]
        assert len(q)==27
        def statistic(key):return round(math.sqrt(statistics.mean(r[key]**2 for r in q)),7)
        fit.append(dict(layout=layout,fit=statistic('fit_4096_mm'),check=statistic('target_4096_mm'),expected=statistic('principal_mm')))
    project('target',fit,'layout fit check expected')
    # 83–84. Adapted from F. Salerno, Mendeley Data v2, CC BY 4.0.
    project('bench',read('TG-001','strategies'),'system policy sets fit test change_low change_high above20')
    project('rank',read('TG-001','summary'),'system score rho sets geometry_rank empirical_min empirical_max')
    project('access',read('TR-001','robust'),'extra_mm max_tilt certified possible rank controls expected HoloLens RealSense')

    # 85–88. Codes, pose, arrival, and an external stereo board.
    project('codes', [r for r in read('MC-001','contrast') if r['method'] in ('april-contrast','cv-subpix')],
           'family method device_id code n solo joint loss gain wrong_present phantom')
    optical=[]
    for i in range(1,7):
        run=f'MF-{i:03d}'
        for r in read(run,'scores'):
            if r['solver']=='stereo' and r['rule']=='all':
                optical.append(dict(r,run=run))
    fields='run family scale shutter_ms method'
    sums='n coded pose xyz20 tip20 wall50 joint'
    project('shutter',groups(optical,fields,sums),fields+' '+sums)
    pairs=[];jobs=[]
    for run,camera in [('XE-003','YA-001'),('XE-004','YA-002')]:
        take=[r for r in read(run,'counts') if r['rule'] in ('current','guard') and '-dual-' in r['plan'] and r['plan'].endswith('-both')]
        for r in take:
            case,method,cost,_,mask,_=r['plan'].split('-')
            if method in ('photo','iso','axes','locked'):
                pairs.append(dict(r,run=run,case=case,method=method,cost=cost,mask=mask))
        for r in read(camera,'cost'):
            jobs.append(dict(r,run=run))
    fields='run case method cost mask rule';sums='present issued wrong good withheld bad_centre bad_tip bad_wall'
    project('lens',groups(pairs,fields,sums),fields+' '+sums)
    project('job',jobs,'run case method n ms_p50 ms_p95 ms_p99 by8')
    project('grid',[r for r in read('YG-001','matched') if r['reference']=='photo'],
            'sequence method same frames side_mae_mm_old95 side_mae_mm_new95 side_mae_mm_better side_mae_mm_d')
    project('grid_all',read('YG-001','scores'),'sequence method available available_frames valid frames side_mae_mm_p95')
    project('blocks',read('PL-011','blocks'),'sequence block median_mm p025 p975 frames improved')

    # 89. Overlapping Allan deviations of an external stationary record.
    project('noise',read('AV-001','oadev'),'m tau_s actual_s pairs gx gy gz ax ay az')
    project('fits',read('AV-001','fit'),'sensor term axes clock n_tau first last slope_fixed slope_free estimate reported ratio kalibr')

    project('drift',read('BA-001','stats'),'method end_s n failures beyond_temperature peak_mm_p50 peak_mm_p95 peak_mm_p99 peak_mm_p100 angle_deg_p95')

    # 90–91. Invalid hits count in the upper tail. A missing quantile is not zero.
    project('angles',read('BR-001','bearings'),
            'trial angle_deg fault sd_deg rank n issued good invalid attitude_p95_deg tip_p95_mm wall_p95_mm')
    project('motion',read('BR-001','anonymous'),'layout rx max_pair_delta labelled_range_gap_m labelled_peak_gap_Hz wall_separation_mm')
    project('echo',[r for r in read('BR-001','anonymous-traces',True) if r['rx']==0 and round(r['time_s']*100)%4==0],
            'layout time_s d1_m d2_m f1_Hz f2_Hz')
    project('phase',read('BR-001','phase'),'paths model shape radius_mm design_rank wall_rms_mm')

    # 92. Derived aggregate counts only. No drawings, subject labels or raw Wi-Fi packets.
    project('recognition',read('SQ-001','scores'),'split packets model n correct micro equal_cell low high min_cell max_cell')
    project('paired',read('SQ-001','pairs'),'split packets left right win loss ahead equal_cell low high')
    return dict(schema='object-tracking/room-trials-1',sha256=origins,tables=tables)

def rows(d,key):
    tab=d['tables'][key]
    return [dict(zip(tab['fields'],line,strict=True)) for line in tab['rows']]

def check(d):
    assert d['schema']=='object-tracking/room-trials-1'
    # Recompute counts and match the second-by-second control figure to the actual wire.
    pack=json.loads((HERE/'replay.json').read_text())
    terms={(v['plan'],v['device_id']):v for v in rows(d,'channels')}
    snapshots={(v['plan'],v['device_id'],v['time_ms']):v for v in rows(d,'step')}
    assert len(terms)==28 and len(snapshots)==304
    for label,case in pack['trials'].items():
        payload=base64.b64decode(case['packets'],validate=True)
        assert hashlib.sha256(payload).hexdigest()==case['sha256']
        c=Counter()
        for line in gzip.decompress(payload).splitlines():
            p=json.loads(line);k=p['device_id'];t=p['pose_us']//1000
            c[k,p['status']]+=1
            if p['status']=='unavailable':
                assert all(p[key] is None for key in ('centre_m','tip_m','xyzw','axis','wall_xz_m'))
            if (label,k,t) in snapshots:
                a=snapshots[label,k,t]
                assert a['event']==p['status'] and a['packet_visit']==p['visit'],(p,a)
                assert (a['visit']==0)==(p['reason']=='absent')
        for k in IDS:
            row=terms[label,k]
            assert row['present']+row['absent']==800
            for key in ['current','predicted','unavailable']:
                assert row[key]==c[k,key]
    assert round(snapshots['visits-first','OT-42',3990]['tip_mm'],2)==22.65
    assert snapshots['visits-first','OT-42',4000]['action']=='start'
    assert len(rows(d,'parity'))==18 and all(r['exact'] for r in rows(d,'parity'))
    assert all(r['present']>=r['used']>=r['wrong'] for r in rows(d,'display'))
    assert all(r['issued']==r['wrong']+r['correct']<=r['present'] for r in rows(d,'hold'))
    assert len(rows(d,'access'))==40
    fixture=json.loads((HERE/'fixture.json').read_text())
    for r in rows(d,'access'):
        assert list(map(int,r['controls'].split()))==fixture['ranks'][r['rank']-1]
        assert math.isclose(fixture['predicted'][r['rank']-1],r['expected'],rel_tol=1e-7)
    assert all(r['n']==400 and r['joint']<=r['pose']<=400 for r in rows(d,'shutter'))
    assert all(r['present']==r['good']+r['wrong']+r['withheld']==51136 for r in rows(d,'lens'))
    assert all(r['n']==2236 and abs(r['micro']*r['n']-r['correct'])<1e-5 for r in rows(d,'recognition'))
    assert all(r['pairs']==79964381-2*r['m']+1 for r in rows(d,'noise'))
    drift=rows(d,'drift')
    assert len(drift)==20
    assert all(r['n']==3198 and 0<=r['failures']<=r['n'] and r['peak_mm_p50']<=r['peak_mm_p95']<=r['peak_mm_p100'] for r in drift)
    assert {r['method']:r['failures'] for r in drift if r['end_s']==2}==dict(frozen=3198,mean=3140,thermal=2793,local=0,nominal=0)
    assert all(r['max_pair_delta']==0 for r in rows(d,'motion'))
    print(len(d['sha256']),'source files',len(d['tables']),'tables',sum(len(v['rows']) for v in d['tables'].values()),'rows')

def csv_view(d):
    fp=io.StringIO()
    writer=csv.writer(fp,lineterminator='\n')
    writer.writerow(['table','row','field','value'])
    for key in sorted(d['tables']):
        for n,record in enumerate(rows(d,key)):
            for field,value in record.items():
                writer.writerow([key,n,field,value])
    return fp.getvalue()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.write and not args.results:p.error('--write needs --results')
    fp=HERE/'room_trials.json'
    d=export(args.results) if args.results else json.loads(fp.read_text())
    check(d)
    for path,s in [(fp,canonical(d)),(fp.with_suffix('.csv'),csv_view(d))]:
        if args.write:path.write_text(s)
        else:assert path.read_text()==s,path
        print(path.name,digest(path))

if __name__=='__main__':main()
