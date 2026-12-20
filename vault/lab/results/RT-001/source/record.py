"""Incremental changes in the bounded history experiment."""
from pathlib import Path
from datetime import datetime,timezone
from difflib import unified_diff
import json,hashlib,sys,re
tree=Path(__file__).resolve().parent
label=sys.argv[1]
assert re.fullmatch('[a-z0-9-]+',label)
origin=tree.parent/'retention-sources.json'
old=json.loads(origin.read_text()) if origin.is_file() else {}
snapshot={p.name:p.read_text() for p in sorted(tree.iterdir()) if p.is_file() and p.suffix in ('.py','.sh','.json','.md','.cjs','.mjs','.txt')}
d=''.join(''.join(unified_diff(old.get(k,'').splitlines(True),snapshot.get(k,'').splitlines(True),fromfile='a/'+k if k in old else '/dev/null',tofile='b/'+k if k in snapshot else '/dev/null')) for k in sorted(set(old)|set(snapshot)))
assert d
patch=tree.parent/(label+'.patch')
with patch.open('x') as f:f.write(d)
with (tree.parent/'retention.tsv').open('a') as f:
    print(datetime.now(timezone.utc).isoformat(timespec='seconds'),patch.name,hashlib.sha256(d.encode()).hexdigest(),sep='\t',file=f)
origin.write_text(json.dumps(snapshot,ensure_ascii=False))
print(patch,len(d))
