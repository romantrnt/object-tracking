"""Finish only the postprocessing of an unsealed run. No estimator invocation."""
from evaluate_pair import *
def finish(root):
    assert root.is_dir() and not (root/'manifest.json').exists()
    config=json.loads((root/'assumptions.json').read_text())
    assert config['draws']==32 and len(config['cases'])==len(list(plans()))==66
    scores=pd.read_csv(root/'per-draw.csv')
    joint=pd.read_csv(root/'joint.csv')
    streams=pd.read_csv(root/'streams.csv')
    recovery=pd.read_csv(root/'recovery.csv')
    assert not scores.duplicated(['plan','device_id','draw']).any()
    assert not joint.duplicated(['plan','draw']).any()
    assert set(scores.plan)==set(streams.plan)==set(recovery.plan)==set(c.key for c,_ in plans())
    for c,enabled in plans():
        n=1 if c.key.startswith('identity-') else config['draws']
        assert set(streams[streams.plan==c.key].device_id)==set(enabled)
        assert set(scores[scores.plan==c.key].device_id)==set(enabled)
        assert len(joint[joint.plan==c.key])==(n if len(enabled)==2 else 0)
        for d in enabled:
            sub=scores[(scores.plan==c.key)&(scores.device_id==d)]
            assert set(sub.draw)==set(range(n))
            assert set(recovery[(recovery.plan==c.key)&(recovery.device_id==d)].draw)==set(range(n))
    print('Inspected',len(scores),'rows,',len(joint),'joint scores,',len(streams),'streams,',len(recovery),'recovery rows')
    compare(root)
    for name in ['evaluate_pair.py','complete.py']:
        shutil.copyfile(Path(__file__).with_name(name),root/'source'/('post-'+name))
    dump(root/'manifest.json',{str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()})
    print('Sealed',root.name,sha(root/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('DP-[A-Za-z0-9-]+',key)
    finish(ROOT/'runs'/key)
