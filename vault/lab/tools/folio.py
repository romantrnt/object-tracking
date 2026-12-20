"""Install only the project-local Obsidian snippet. Fonts retain their OFL terms."""
import base64
from pathlib import Path
from common import REPO,ROOT
v=ROOT.parent
assert (v/'Start Here.md').exists()
css=''
for key,style,weight in [('rm.woff','normal',400),('ti.woff','italic',400),('cmunbx.ttf','normal',700)]:
    fmt='woff' if key.endswith('woff') else 'ttf'
    data=base64.b64encode((REPO/'fonts'/key).read_bytes()).decode('ascii')
    css+=f'@font-face{{font-family:"OT Roman";font-weight:{weight};font-style:{style};src:url("data:font/{fmt};base64,{data}")}}\n'
css+='/*\n'+(REPO/'FONT-LICENSE.txt').read_text().replace('*/','* /')+'\n*/\n'
css+=(ROOT/'tools/folio.css').read_text()
(v/'.obsidian/snippets/object-tracking.css').write_text(css)
