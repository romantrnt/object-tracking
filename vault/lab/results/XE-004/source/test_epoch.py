"""Changing camera delay must keep the original default stream byte for byte."""
from render import *
from tracker import route
from dataclasses import replace
def main():
    pairs={d:samples(d,n=32) for d in IDS}
    c=Experiment('mixed-select',mask='mixed',budget='common',fast_optics=True,on_demand=True)
    old=ROOT/'runs/DX-001/mixed-select/poses.jsonl.gz'
    if not old.exists():old=ROOT/'results/DX-001/mixed-select/poses.jsonl.gz'
    before=gzip.decompress(old.read_bytes())
    z=simulate(c,IDS,{d:pairs[d][0] for d in IDS},{d:pairs[d][1] for d in IDS},export=True)
    assert z['details']['messages']==before
    print('DX-001 unchanged',len(before.splitlines()),hashlib.sha256(before).hexdigest())
    shot=Exposure('camera',6,1,None,None,pattern=SYMBOL[A])
    assert route([shot],c,{A:1})[0][0][0]==7
    assert route([replace(shot,camera_delay_ticks=6)],c,{A:1})[0][0][0]==12
    for d in (-1,0,2.2,False):
        try:route([replace(shot,camera_delay_ticks=d)],c,{A:1})
        except ValueError:continue
        raise AssertionError(d)
    print('Delayed camera epoch checked.')
if __name__=='__main__':main()
