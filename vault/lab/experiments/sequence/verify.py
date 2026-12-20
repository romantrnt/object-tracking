"""Independent standard-library check of the recorded out-of-sample decisions. No training or array library."""
import csv,json,hashlib,sys,math
from collections import defaultdict,Counter
from pathlib import Path
root=Path(__file__).resolve().parents[2]
def rows(d,n):
    with (d/n).open() as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(dst):
    assert __debug__
    manifest=json.loads((dst/'manifest.json').read_bytes())
    for k,h in manifest.items():assert sha((dst/k).read_bytes())==h
    sub=dst/'continuation.json'
    if sub.exists():
        r=json.loads(sub.read_bytes());raw=(dst/'decisions.csv').read_bytes()
        assert sha(raw[:r['length']])==r['before_sha256'] and raw[r['length']-1]==10
    d=rows(dst,'decisions.csv')
    origin=(root/'results' if (root/'results/wifi').exists() else root/'runs/OT-002')/'wifi'
    check={z['case']:int(z['pred']) for z in rows(origin,'c3-sensitivity.csv') if z['condition']=='fixed'}
    ids={r['case']:(int(r['site']),int(r['person']),int(r['trial']),int(r['code'])) for r in rows(origin,'c3-fixed.csv')}
    assert set(check)==set(ids) and len(check)==2236
    games=defaultdict(dict);counts=Counter()
    for q in d:
        k=q['case'];s,p,t,y=ids[k]
        method=q['model'];n=int(q['packets']);kind=q['split'];fold=int(q['fold'])
        assert (s,p,t,y)==tuple(int(q[c]) for c in ('site','person','trial','code'))
        assert (fold==10*s+p if kind=='joint' else fold==1+(t-1)%5)
        g=games[kind,n,method]
        assert k not in g
        g[k]=(int(q['pred'])==y,int(q['permuted_labels'])==y)
        assert [str(z) for z in g[k]]==[q['correct'],q['null_correct']]
        if (kind,n,method)==('joint',741,'tree'):assert int(q['pred'])==check[k]
        counts[kind,n,method,fold]+=1
    assert len(d)==20124 and len(counts)==180 and len(games)==9
    for r in rows(dst,'cost.csv'):
        key=r['scope'],int(r['packets']),r['method'],int(r['fold'])
        assert counts.pop(key)==int(r['test'])
        if key[0]=='joint':expected=sum(s!=key[-1]//10 and p!=key[-1]%10 for s,p,t,y in ids.values())
        else:expected=sum(1+(t-1)%5!=key[-1] for s,p,t,y in ids.values())
        assert expected==int(r['train'])
    assert not counts
    for r in rows(dst,'scores.csv'):
        g=games[r['split'],int(r['packets']),r['model']]
        assert set(g)==set(ids)
        assert sum(x for x,y in g.values())==int(r['correct'])
        for j,h in enumerate(['micro','null']):
            assert abs(sum(d[j] for d in g.values())/len(g)-float(r[h]))<1e-10
    for r in rows(dst,'pairs.csv'):
        a,b=(games[r['split'],int(r['packets']),r[z]] for z in ['left','right'])
        pts=defaultdict(list)
        for k in ids:pts[ids[k][:2]].append(int(a[k][0])-int(b[k][0]))
        assert len(pts)==32
        delta=[sum(v)/len(v) for v in pts.values()]
        assert int(r['ahead'])==sum(x>0 for x in delta)
        assert abs(sum(delta)/32-float(r['equal_cell']))<1e-10
        if r['split']=='joint' and r['packets']=='741':
            for j,axis in enumerate(['site','person']):
                v=[sum(d for pair,d in zip(pts,delta) if pair[j]!=u)/sum(pair[j]!=u for pair in pts) for u in set(k[j] for k in pts)]
                print(r['right'],'leave one',axis,'out of aggregation',round(min(v),4),round(max(v),4))
    print('OK',len(d),'decisions, 9 policies, 180 train/test counts, 2236 matched baseline, checksum',sha((dst/'manifest.json').read_bytes()))
if __name__=='__main__':verify(Path(sys.argv[1]))
