from replay import build_player, with_navigation
from evidence import section, evidence_data
from inside import inside,chain_data
from article import article, research_data
import subprocess,base64,pathlib,json
from pathlib import Path
subprocess.run(['cargo','build','--target','wasm32-unknown-unknown','--release'],check=True)
wasm=Path('target/wasm32-unknown-unknown/release/object_tracking.wasm').read_bytes()
html=with_navigation(Path('web/page.html').read_text()).replace('@@RESEARCH@@',article()).replace('@@EVIDENCE@@',section()).replace('@@INSIDE@@',inside()).replace('@@LAYOUT@@',Path('web/layout.html').read_text()).replace('@@FUSION@@',Path('web/fusion.html').read_text())
for key,value in [('STYLE',Path('web/style.css').read_text()+'\n'+Path('web/inline.css').read_text()),('APP',Path('web/app.js').read_text().replace('@@READER@@',Path('web/header.js').read_text())+'\n'+Path('web/inline.js').read_text()+'\nstartExperiments();'),('LAB',Path('web/measure.mjs').read_text().replace('export ','')+'\n'+Path('web/results.js').read_text()+'\n'+Path('web/optics.js').read_text()+'\n'+Path('web/lab.js').read_text()+'\n'+Path('web/fusion.js').read_text()+'\n'+Path('web/layout.mjs').read_text().replace('export ','')+'\n'+Path('web/layout.js').read_text()+'\n'+Path('web/research.js').read_text().replace('@@STUDIES@@',research_data())+'\n'+Path('web/inside.js').read_text().replace('@@CHAIN@@',chain_data())+'\n'+Path('web/evidence.js').read_text().replace('@@ROOM@@',Path('web/room_trials.js').read_text()).replace('@@WITNESSES@@',evidence_data())),('LINKS',Path('sources.json').read_text()),('WASM',base64.b64encode(wasm).decode())]:
 html=html.replace('@@'+key+'@@',value)
ranks=json.loads(Path('docs/fixture.json').read_text())['ranks']
for key,rank in [('BEST',0),('MEDIAN',len(ranks)//2),('WORST',-1)]:
 html=html.replace('@@'+key+'@@','-'.join(map(str,ranks[rank])))
html=html.replace('@@MARK@@',base64.b64encode(Path('docs/figures/mark-128.png').read_bytes()).decode())
plates=[base64.b64encode(Path('docs/figures/body'+suffix+'.png').read_bytes()).decode() for suffix in ('','-RU','-ZH')]
html=html.replace('@@BODIES@@',json.dumps(plates))
for pic in ('utrack','mobile'):
 html=html.replace('@@'+pic+'@@',base64.b64encode(Path('docs/evidence/'+pic+'.png').read_bytes()).decode())
for font in ('rm','ti'):
 html=html.replace('@@'+font+'@@',base64.b64encode(Path('fonts/'+font+'.woff').read_bytes()).decode())
html=html.replace('</html>','<!--\n'+Path('FONT-LICENSE.txt').read_text().replace('--','–')+'\n--></html>')
Path('dist').mkdir(exist_ok=True)
Path('dist/index.html').write_text(html)
build_player()
