"""Build one self-contained player. Packet bytes and truth are exported from the research branch."""
from pathlib import Path
from base64 import b64encode,b64decode
import hashlib,gzip,json,os,sys
os.chdir(Path(__file__).resolve().parent)
def with_navigation(template):
    begin,links=template.split('<nav id="chapters">',1)
    links,end=links.split('</nav>',1)
    header=Path('web/header.html').read_text().strip().replace('@@NAVIGATION@@',links)
    return begin+header+end

def build_player():
    data=Path('../results/WB-001/replay.json').read_text().strip()
    assert '</' not in data
    bundle=json.loads(data)
    assert bundle['batch']=='DP-001' and bundle['schema']=='object-tracking/replay-1'
    for key,t in bundle['trials'].items():
        compressed=b64decode(t['packets'],validate=True)
        assert hashlib.sha256(compressed).hexdigest()==t['sha256']
        packets=gzip.decompress(compressed).splitlines()
        assert len(packets)==1600
        seen=set()
        for line in packets:
            x=json.loads(line);k=(x['device_id'],x['pose_us'])
            assert k not in seen and k[0] in bundle['ids'] and k[1] in range(0,8000000,10000)
            seen.add(k)
    def b64(name):return b64encode(Path(name).read_bytes()).decode('ascii')
    script=Path('web/replay.js').read_text().replace('@@READER@@',Path('web/header.js').read_text()).replace('@@PACKETS@@',data)
    fixture=Path("../results/TW-001/fixture.json").read_text().strip()
    bench=json.loads(fixture)
    assert '</' not in fixture and len(bench["target"])==36 and len(bench["ranks"])==4845
    assert set(bench['checks']).isdisjoint(bench['choices']) and len(bench['checks'])==16 and len(bench['choices'])==20
    assert all(len(rows)==60 and all(len(series)==36 for series in rows) for rows in bench['systems'].values())
    script+='\n'+Path('web/geometry.js').read_text()+'\n'+Path('web/fixture.js').read_text().replace('@@FIXTURE@@',fixture)
    assert '</script' not in script.lower()
    html=with_navigation(Path('web/replay.html').read_text()).replace('@@FIXTURE_PANEL@@',Path('web/fixture.html').read_text()).replace('@@STYLES@@',Path('web/style.css').read_text()+'\n'+Path('web/replay.css').read_text()+'\n'+Path('web/fixture.css').read_text()).replace('@@REPLAYAPP@@',script)
    html=html.replace('@@MARK@@',b64('../../../docs/figures/mark.svg'))
    for f in ('rm','ti'):html=html.replace('@@'+f+'@@',b64('../reference/fonts/'+f+'.woff'))
    html=html.replace('</html>','<!--\n'+Path('../reference/FONT-LICENSE.txt').read_text().replace('--','–')+'\n--></html>')
    assert '@@' not in html
    target=Path('index.html')
    if sys.argv[1:]==['--write']:target.write_text(html)
    elif len(sys.argv)==1:assert target.read_bytes()==html.encode(), 'Rebuilt page differs from index.html'
    else:raise SystemExit('Run without arguments to verify or with --write to regenerate.')
    print('Lab player',len(bundle['trials']),'recordings',len(html.encode()),'bytes')
if __name__=='__main__':build_player()
