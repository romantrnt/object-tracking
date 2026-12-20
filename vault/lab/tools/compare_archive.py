"""Check an independently regenerated full run against OT-002, including withheld raw-archive hashes."""
from pathlib import Path
from collections import Counter
from contextlib import ExitStack
import argparse,csv,json,hashlib,math
from mcap.reader import make_reader
ROOT=Path(__file__).resolve().parents[1]
def digest(f):
    with f.open('rb') as b:return hashlib.file_digest(b,'sha256').hexdigest()
def rows(path):
    with path.open(newline='',encoding='utf-8') as f:
        for record in csv.DictReader(f):
            value=float(record.pop('batch_ms'))
            assert math.isfinite(value) and value>0
            yield record
def compare(root,scores):
    assert __debug__
    exact=Counter()
    clock={}
    decoded={}
    for k,info in sorted(scores.items()):
        kind=Path(k).suffix
        if kind not in {'.npz','.csv','.gz','.svg','.xml','.ply','.mcap','.oscstream','.osc'} or k.startswith('source/'):continue
        a,b=ROOT/'results'/k,root/k
        assert b.is_file(),k
        if kind=='.mcap':
            with ExitStack() as stack:
                streams=[make_reader(stack.enter_context(path.open('rb')),validate_crcs=True).iter_messages() for path in (a,b)]
                count=0
                for before,after in zip(*streams,strict=True):
                    assert before==after,(k,count)
                    count+=1
                assert count>0
                decoded[k]=count
        elif k in {'clusters/bursts.csv','mixture/timing.csv'}:
            count=0
            for before,after in zip(rows(a),rows(b),strict=True):
                assert before==after,(k,count)
                count+=1
            assert count>0
            clock[k]=count
        else:
            assert info['sha256']==digest(b),k
            exact[kind]+=1
    assert decoded and exact and clock
    print('Bit-identical outputs',dict(exact))
    print('CSV rows identical apart from batch_ms',clock)
    print('Identical decoded schema, channel and message records',decoded)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path,help='full run directory, e.g. runs/lab-001')
    a=p.parse_args()
    record=json.loads((ROOT/'provenance/OT-002.json').read_text())
    compare(a.run,{**record['included'],**record['omitted']})
