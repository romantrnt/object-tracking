"""Project a reviewed public Git tree into a static reader, without a working-tree scan."""
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit
from html import escape as esc
from collections import Counter, defaultdict
import base64
import hashlib
import io
import json
import posixpath
import re
import subprocess as sp
import sys
import xml.etree.ElementTree as ET

import mistune
from bs4 import BeautifulSoup
from PIL import Image
import numpy as np

# Token classes come from Pygments at build time. The raw source stays text.
from pygments.lexers import get_lexer_by_name
from pygments.token import Keyword, Comment, String, Number, Name

LEXERS={ext:get_lexer_by_name(lang) for ext,lang in {
    ".py":"python",".c":"c",".sh":"bash",".m":"octave",".xml":"xml",
    ".js":"javascript",".cjs":"javascript",".rs":"rust",
}.items()}
STYLES=((Comment,"comment"),(String,"string"),(Number,"number"),(Keyword,"keyword"),
        (Name.Function,"function"),(Name.Class,"function"),(Name.Tag,"keyword"))

def tokens(text, ext):
    # Adjacent runs of the same colour share a span. Some lexers skip empty
    # regions, so copy all gaps, including blank lines, from the source.
    previous=""
    pos=start=0
    result=[]
    for i,tok,value in LEXERS[ext].get_tokens_unprocessed(text):
        if not value:
            continue
        check(i>=pos and text.startswith(value,i), ext, i)
        style=next((s for t,s in STYLES if tok in t),"")
        if style!=previous or i!=pos:
            if pos>start:
                result.append([previous,text[start:pos]] if previous else text[start:pos])
            if i>pos:
                result.append(text[pos:i])
            start=i
            previous=style
        pos=i+len(value)
    if pos>start:
        result.append([previous,text[start:pos]] if previous else text[start:pos])
    if pos<len(text):
        result.append(text[pos:])
    check("".join(s if isinstance(s,str) else s[1] for s in result)==text, ext)
    return result

def code_html(src):
    return "".join(esc(s) if isinstance(s,str) else '<span class="syntax-'+s[0]+'">'+esc(s[1])+'</span>'
                   for s in tokens(src,".py"))

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "dist" / "research"
PIN = (HERE / "research.rev").read_text().strip()
GUIDE = "https://romantrnt.github.io/object-tracking/"
REPO = "https://github.com/romantrnt/object-tracking"
MARK = ROOT / "docs/figures/mark-128.png"

def check(condition, *detail):
    if not condition:
        raise ValueError(detail)

def packed(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")

def git(*args, data=None):
    return sp.check_output(["git", "-C", ROOT, *args], input=data)

def inventory():
    check(re.fullmatch(r"[0-9a-f]{40}", PIN), "Expected a full public research revision")
    tree = {}
    for line in git("ls-tree", "-r", "-z", "-l", PIN, "--", "vault/").split(b"\0"):
        if not line:
            continue
        info, fullname = line.decode().split("\t", 1)
        mode, kind, oid, size = info.split()
        name = fullname.removeprefix("vault/")
        check(mode in ("100644", "100755") and kind == "blob", name, mode)
        check(fullname.startswith("vault/") and ".." not in name.split("/") and
              not name.startswith("/") and not re.search(r"[\x00-\x1f\\]", name), name)
        tree[name] = (int(size), oid)
    check("Start Here.md" in tree, "Wrong source")
    return tree

def read_blobs(tree, selected):
    """Never open an untracked, ignored, private or downloaded file in the vault."""
    ids = sorted({tree[p][1] for p in selected})
    buf = io.BytesIO(git("cat-file", "--batch", data=("\n".join(ids)+"\n").encode()))
    blobs = {}
    for key in ids:
        oid, kind, length = buf.readline().decode().strip().split()
        check(oid == key and kind == "blob", key)
        blobs[key] = buf.read(int(length))
        check(buf.read(1) == b"\n", key)
    return {p: blobs[tree[p][1]] for p in selected}

def slug(text):
    s = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return re.sub(r" +", "-", s)

def route(name):
    if name in titles:
        return "note/" + quote(titles[name], safe="")
    if name.endswith(".ipynb"):
        return "book/" + quote(PurePosixPath(name).stem, safe="")
    if name in folders:
        return "files/" + quote(name)
    return "file/" + quote(name)

def group(name):
    if name.startswith("Journal/") and name != "Journal/Upstream chronology.md":
        return "journal"
    if name.startswith("Trials/"):
        return "trials"
    if name.startswith(("Methods/", "Research/")):
        return "methods"
    if name.startswith("Instruments/") or name == "Instrument gallery.md":
        return "instruments"
    if name.startswith("Sensors/"):
        return "sensors"
    if name.startswith("Evidence/") or name in ("Source record.md","Journal/Upstream chronology.md"):
        return "evidence"
    if name.startswith("lab/reading/"):
        return "reading"
    if name.startswith("lab/"):
        return "documents"
    return "overview"

def first_title(s, f):
    m = re.search(r"^#\s+(.+)", s, re.M)
    return m[1].replace("**", "").replace(chr(96), "") if m else PurePosixPath(f).stem

def raster(blob):
    with Image.open(io.BytesIO(blob)) as im:
        check(im.format == "PNG", im.format)
        im.verify()
        return [im.width, im.height]

def vector(blob, path):
    check(not re.search(br"<!ENTITY|@import|url\(\s*['\"]?(?:https?|file|//)", blob, re.I), path)
    doc = ET.fromstring(blob)
    for n in doc.iter():
        check(n.tag.split("}")[-1].lower() not in {"script", "foreignobject", "iframe"}, path)
        for k, value in n.attrib.items():
            key = k.split("}")[-1].lower()
            check(not key.startswith("on"), path)
            if key in ("src","href"):
                check(value.startswith(("#","data:image/png;base64,")), path, value[:40])
    box = doc.get("viewBox")
    if box:
        return [round(float(x)) for x in box.split()[-2:]]
    return [round(float(re.sub(r"[a-z]+$", "", doc.get(k, "1")))) for k in ("width", "height")]

bookmarks = {}

def project_link(raw, source):
    u = urlsplit(raw)
    fragment = unquote(u.fragment)
    if u.scheme or u.netloc:
        check(u.scheme in ("https", "http") and u.netloc and not u.username, source, raw)
        prefix = REPO + "/blob/research/vault/"
        if raw.startswith(prefix):
            p = unquote(u.path.split("/blob/research/vault/", 1)[1])
        elif raw.startswith(GUIDE):
            return raw
        else:
            return raw
    else:
        p = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(u.path))) if u.path else source
    if p in ("../README.md", "../README.ru.md", "../README.zh-CN.md"):
        return REPO + "/blob/" + PIN + "/" + p[3:]
    if p in (".", ".."):
        return "#files"
    if p == "lab/replay/index.html":
        return GUIDE + "lab.html" + ("?" + u.query if u.query else "") + ("#" + u.fragment if u.fragment else "")
    check(p in tree or p in folders, "Unresolved link", source, raw, p)
    if p in tree:
        cited[p].add(source)
    if fragment and p.endswith(".md"):
        checks.append((source, p, slug(fragment)))
    if p=="lab/reference/simulator.html" and fragment:
        check(fragment not in bookmarks or bookmarks[fragment]==u.query, source, raw)
        bookmarks[fragment]=u.query
    return "#" + route(p) + ("@" + quote(slug(fragment)) if fragment else "")

def link_wiki(raw, source):
    name, _, alias = raw.replace("\\|","|").partition("|")
    name, _, heading = name.partition("#")
    target = by_name.get(name)
    check(target, source, raw)
    if heading:
        checks.append((source, target, slug(heading)))
    if target != source and source in titles:
        links[source].add(target)
    label = alias or heading or name
    return '<a href="#'+route(target)+('@'+quote(slug(heading)) if heading else '')+'">'+esc(label)+'</a>'

equations = {}
def math_token(src, block):
    key = (src.strip(), block)
    if key not in equations:
        equations[key] = "EQNTRACKING%04dEND" % len(equations)
    return equations[key]

def math_markup():
    program = """
    const katex=require('katex'), fs=require('fs');
    const input=JSON.parse(fs.readFileSync(0,'utf8'));
    const rows=input.map(([tex,block])=>{
      try{
        const math=katex.renderToString(tex,{displayMode:block,output:'mathml',trust:false,
          strict:'ignore',throwOnError:true,maxExpand:500,maxSize:20});
        return '<span class="'+(block?'formula':'inlineMath')+'">'+math+'</span>'
      }catch(e){console.error(tex,e.message);throw e}
    });
    process.stdout.write(JSON.stringify(rows))"""
    raw = sp.check_output(["node","-e",program],cwd=HERE,input=json.dumps(list(equations)).encode())
    return dict(zip(equations.values(), json.loads(raw)))

def resolve_math(s, html):
    return re.sub(r"EQNTRACKING[0-9]+END",lambda m: html[m[0]],s)

def md(s, name):
    # Preserve verbatim shell commands and math delimiters inside numerical tables.
    slots = []
    def put(value):
        slots.append(value)
        return "OTLITERAL%05dEND" % (len(slots)-1)
    def handle(m):
        t = m[0]
        if t.startswith(chr(96)):
            return t
        if t.startswith("![["):
            p = "Figures/"+t[3:-2].split("|")[0]
            check(p in pictures, name, p)
            cited[p].add(name)
            w,h = pictures[p]
            # Show the current mark without rewriting the pinned research archive.
            src = ("data:image/png;base64," + base64.b64encode(MARK.read_bytes()).decode()
                   if p == "Figures/mark.svg" else quote(p))
            img = '<img loading="lazy" decoding="async" width="%d" height="%d" src="%s" alt="%s">' % (
                w,h,src,esc(PurePosixPath(p).stem.replace("-"," ")))
            return put('<a class="illustration" href="#'+route(p)+'">'+img+'</a>')
        if t.startswith("[["):
            return put(link_wiki(t[2:-2],name))
        block = t.startswith("$$")
        value = t[2:-2] if block else t[1:-1]
        return put(math_token(value,block))
    src = syntax.sub(handle,s)
    text = markdown(src)
    soup = BeautifulSoup(text,"html.parser")
    for a in soup.find_all("a"):
        a['href'] = project_link(a["href"],name)
    for img in soup.find_all("img"):
        raise ValueError(("Unexpected Markdown image",name,img.get("src")))
    for h in soup.find_all(re.compile("^h[1-6]$")):
        stem = slug(h.get_text())
        aid = stem
        i = 1
        while aid in anchors[name]:
            aid=stem+"-"+str(i)
            i+=1
        anchors[name].add(aid)
        h["id"]="section-"+aid
    for table in soup.find_all("table"):
        table.wrap(soup.new_tag("div",attrs={"class":"scrollTable","tabindex":"0"}))
    text = re.sub(r"OTLITERAL(\d+)END",lambda m: slots[int(m[1])], str(soup))
    check("OTLITERAL" not in text, name)
    return text

def plain(x):
    return "".join(x) if isinstance(x,list) else str(x)

def table_output(html):
    # Notebook output never supplies executable HTML to the reader.
    soup=BeautifulSoup(html,"html.parser")
    table=soup.find("table")
    if not table:
        return None
    out=[]
    for row in table.find_all("tr"):
        cols=[]
        for cell in row.find_all(["td","th"],recursive=False):
            attrs="".join(' '+k+'="'+cell[k]+'"' for k in ["rowspan","colspan"]
                          if cell.get(k,"").isdecimal())
            cols.append("<"+cell.name+attrs+">"+esc(cell.get_text().strip())+"</"+cell.name+">")
        if cols:
            out.append("<tr>"+"".join(cols)+"</tr>")
    return '<div class="scrollTable" tabindex="0"><table>'+"".join(out)+"</table></div>"

def notebook(name, raw):
    data = json.loads(raw)
    parts=[]
    title=first_title(plain(data["cells"][0]["source"]),name)
    code=results=0
    index=[]
    for cell in data["cells"]:
        src=plain(cell["source"])
        if cell["cell_type"]=="markdown":
            parts.append(md(src,name))
            index.append(src)
            continue
        check(cell["cell_type"]=="code",name)
        code+=1
        index.append(src)
        count=cell.get("execution_count")
        parts.append('<div class="cell" id="section-cell-'+str(code)+'"><span class="exec">['+(str(count) if count else " ")+']</span><pre><code>'+code_html(src)+'</code></pre></div>')
        for output in cell.get("outputs",[]):
            results+=1
            mime=output.get("data",{})
            check(output["output_type"]!="error",name)
            if "image/png" in mime:
                b=base64.b64decode(plain(mime["image/png"]))
                w,h=raster(b)
                out='<img loading="lazy" width="%d" height="%d" alt="%s" src="data:image/png;base64,%s">' % (
                    w,h,esc(title),base64.b64encode(b).decode())
            elif "text/latex" in mime:
                out=math_token(plain(mime["text/latex"]).strip().strip("$"),True)
            else:
                out=table_output(plain(mime["text/html"])) if "text/html" in mime else None
                if out is None:
                    txt=plain(output.get("text",mime.get("text/plain","")))
                    out='<pre>'+esc(txt)+'</pre>'
                index.append(plain(output.get("text",mime.get("text/plain","")))[:1700])
            parts.append('<div class="result">'+out+'</div>')
    return {"file":name,"title":title,"cells":code,"results":results,"text":"\n".join(index)}, "".join(parts)

def study_links():
    # Join on stable section ids. Headings, report pagination and replay labels
    # are supplied by the same code that builds the two experimental views.
    study=BeautifulSoup((ROOT/"dist/index.html").read_text(),"html.parser")
    anchors="""room:WASM bench
infrared:IR cameras
mass:IMU
gyro:IMU
gravity:Frames and units
integrate:IMU
chain:Fixed gain replay
replay:Delayed fusion
display:Display prediction
outcome:Release rule
geometry:Room and rays
body:Pivot fit
grip:Grip coverage
layouts:Sweep observability
compare:Sensor diversity
phases:Synchronous gap
restart:Release rule
survey:Room and rays
ceiling:05 Four rays
rays:05 Four rays
calibration:Sensor calibration
eskf:Square root ESKF
nlos:Positive range mixture
consistency:Square root ESKF
skew:Clock alignment
limits:Field protocol
twins:Two motions
incidence:Axial roll
centroids:Eight image points
returns:Stationary returns
runtime:Runtime pose
dependence:Dependent estimates
masking:Correlated faults
closure:Closure test
budgets:Sensor diversity
availability:When to publish a pose
relative:Moving reference
bridge:One extra block
coast:Two gyroscopes
order:Path order
winding:Phase continuity
reentry:Five consecutive outputs
channel:Local radio calibration
schedule:Presence by the clock
prism:Passive position
quiet:An empty room
visits:Device identity
capacity:Shared radio
assignment:Two independent outputs
deadline:Presentation time
veto:Blackout indicator
registration:Check points
bench:Three touches
clearance:Shaft clearance
symbols:Optical code budget
exposure:Open shutter
defocus:Blur at the wall
square:Square size
stationary-noise:Stationary drift
bearings:Two directions
echoes:Anonymous motion
actions:Room transfer
timing:Packet clocks
forecast:Display prediction
draw:One signal for two tools"""
    items=[]
    for line in anchors.splitlines():
        key,name=line.split(':',1)
        block=study.find("section",id=key)
        check(block and name in by_name, key,name)
        p=block.select_one("[data-page]") if key!="room" else None
        heading=block.h2.get_text()
        check(heading.count('|')==2,key,heading)
        items.append([key,heading,by_name[name],int(p["data-page"]) if p else None])
    records=json.loads((ROOT/"docs/replay.json").read_text())["trials"]
    raw=(ROOT/"web/replay.js").read_text().split('const trials={',1)[-1]
    trials={m[1]:m[2] for m in re.finditer(r"^ '([^']+)':\['([^']+)'",raw,re.M)}
    check(set(trials)==set(records), "Replay labels",set(records)-trials.keys())
    for key in records:
        check("lab/results/DP-001/"+key+"/poses.jsonl.gz" in tree,key)
    return items,trials

def layout(keys, edges):
    """Deterministic spring placement with weak attraction to topical centres."""
    groups=["overview","sensors","methods","trials","journal","evidence","instruments"]
    centres=np.array([[-.01,-.02],[-.51,.34],[-.29,-.53],[.44,-.34],[.65,.35],[-.58,-.07],[-.09,.58]])
    index={p:i for i,p in enumerate(keys)}
    springs=np.array([(index[a],index[b]) for a,b in sorted(edges)])
    aim=centres[[groups.index(group(x)) for x in keys]].copy()
    rng=np.random.default_rng(142)
    for i,k in enumerate(keys):
        if group(k)=="journal":
            t=2*np.pi*(int(titles[k].split()[0])/102+.47)
            aim[i,:]=[np.cos(t)*.87,np.sin(t)*.77]
    pos=aim+rng.normal(0,.14,aim.shape)
    hubs=np.maximum(1,np.bincount(springs.ravel(),minlength=len(keys)))
    weights=1/np.sqrt(np.maximum(hubs[springs[:,0]],hubs[springs[:,1]]))
    mat=np.eye(len(keys))
    for t in range(400):
        diff=pos[:,None]-pos[None,:]
        d2=(diff*diff).sum(2)+mat+1e-5
        force=(diff*(.00034/d2)[:,:,None]).sum(1)
        d=pos[springs[:,1]]-pos[springs[:,0]]
        f=d*weights[:,None]*.18
        np.add.at(force,springs[:,0],f)
        np.add.at(force,springs[:,1],-f)
        force+=.29*(aim-pos)
        step=.052*(1-t/401)
        pos+=force*np.minimum(1,step/np.maximum(1e-6,np.linalg.norm(force,axis=1)))[:,None]
    return dict(zip(keys,np.round((pos-pos.min(0))/(pos.max(0)-pos.min(0)),6).tolist()))

def write_bytes(path,data):
    check(not path.is_symlink(),path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)
    published.add(str(path.relative_to(OUT)))

def write(path,text):
    write_bytes(path,text.encode())

def public_page():
    # The template imports the same masthead, local fonts and controls as the study.
    content=(HERE/"index.html").read_text()
    header=(ROOT/"web/header.html").read_text().replace('href="#room"','href="#home"')
    parts=content.split("@@NAV@@")
    check(len(parts)==3,"Catalog navigation")
    content=parts[0]+header.replace("@@NAVIGATION@@",parts[1])+parts[2]
    css=(ROOT/"web/style.css").read_text()+"\n"+(HERE/"reader.css").read_text()
    for font in ("rm","ti"):
        css=css.replace("@@"+font+"@@",base64.b64encode((ROOT/"fonts"/(font+".woff")).read_bytes()).decode())
    sources=[ROOT/"web/header.js",HERE/"graph.js",HERE/"reader.js"]
    script="\n".join(p.read_text() for p in sources)
    thumb=base64.b64encode(MARK.read_bytes()).decode()
    footer="<!--\n"+(ROOT/"FONT-LICENSE.txt").read_text().replace("--","–")+"\n-->"
    content=content.replace("@@STYLE@@",css).replace("@@SCRIPT@@",script).replace("@@MARK@@",thumb)
    fixture=json.loads((ROOT/"docs/fixture.json").read_text())
    content=content.replace("@@RANK@@","-".join(map(str,fixture["ranks"][0])))
    content=content.replace("@@PIN@@",PIN).replace("</html>",footer+"</html>")
    check("@@" not in content and "</script" not in script.lower(),"Incomplete assembly")
    write(OUT/"index.html",content)

def compute():
    global tree, titles, by_name, folders, syntax, markdown, anchors, checks, links, cited, pictures
    tree=inventory()
    folders={str(x) for name in tree for x in PurePosixPath(name).parents}
    core=sorted(k for k in tree if k.endswith(".md") and not k.startswith("lab/"))
    titles={p:PurePosixPath(p).stem for p in core}
    by_name={v:k for k,v in titles.items()}
    check(len(titles)==len(by_name), "Disambiguate note names")
    markdown=mistune.create_markdown(escape=True,plugins=["table","strikethrough"])
    syntax=re.compile(r"\x60\x60\x60[\s\S]*?\x60\x60\x60|\x60[^\n\x60]*\x60|!?\[\[[^\]\n]+\]\]|\$\$[\s\S]*?\$\$|(?<!\\)\$(?=\S)[^\n$]*?\$")
    anchors=defaultdict(set)
    checks=[]
    links=defaultdict(set)
    cited=defaultdict(set)
    # Figures and executed chapters are the visual evidence. Larger recordings
    # and external data are fetched only at the reader's explicit request.
    art=[k for k in tree if k.startswith("Figures/")]
    briefs=[k for k in tree if k.endswith(".md")]
    books=[k for k in tree if k.endswith(".ipynb")]
    literals=[k for k in tree if k.endswith((".py",".js",".xml",".c",".cjs",".sh",".m",".rs",".tsv",".csv",".json",".txt",".yaml",".toml"))
              and (tree[k][0]<=60000 or (k.startswith(("lab/experiments/","lab/src/")) and tree[k][0]<250000))]
    raw=read_blobs(tree,art+briefs+books+literals+["lab/provenance/files.json"])
    inventory_digest=json.loads(raw["lab/provenance/files.json"])["files"]
    for p,b in raw.items():
        if p!="lab/provenance/files.json" and not p.startswith(".obsidian/"):
            check(hashlib.sha256(b).hexdigest()==inventory_digest[p],p,"Digest mismatch")
    pictures={}
    for p in art:
        b=raw[p]
        check(p.endswith((".png",".svg")),p)
        pictures[p]=vector(b,p) if p.endswith(".svg") else raster(b)
    notes={}
    for p in briefs:
        s=raw[p].decode()
        body=md(s,p)
        notes[p]=dict(name=titles.get(p,PurePosixPath(p).stem),title=first_title(s,p),
                      html=body,group=group(p),refs=sorted(links[p]))
    book_index=[]
    bodies={}
    for p in books:
        info,bodies[p]=notebook(p,raw[p])
        book_index.append(info)
    for orig,k,section in checks:
        check(section in anchors[k], "Broken heading", orig,k,section,sorted(anchors[k])[:12])
    equations_html=math_markup()
    for p,v in notes.items():
        v["html"]=resolve_math(v["html"],equations_html)
    pairs={tuple(sorted((k,end))) for k in core for end in links[k]}
    # Compare every directed relation, including pipe-escaped table labels,
    # against the unrendered vault before computing backlinks.
    for p in core:
        refs=re.findall(r'\[\[([^\[\]\n]+)\]\]',raw[p].decode())
        keys=[ref.replace("\\|","|").split("|")[0].split("#")[0] for ref in refs]
        related={by_name[key] for key in keys if key in by_name and by_name[key]!=p}
        check(links[p]==related,p,sorted(links[p]^related))
    positions=layout(core,pairs)
    for p,point in positions.items():
        notes[p]["point"]=point
    studies,trials=study_links()
    data=dict(rev=PIN,bookmarks=bookmarks,notes=notes,books=book_index,pictures=pictures,edges=len(pairs),study=studies,trials=trials,
              files=tree,usedBy={p:sorted(c) for p,c in cited.items()})
    check(not OUT.is_symlink(), OUT)
    for p in art:
        write_bytes(OUT/p,raw[p])
    # A local preview of compact scripts and tables also works when GitHub
    # throttles raw downloads. Identical blobs are only stored once.
    preview=defaultdict(dict)
    for p in literals:
        _,oid=tree[p]
        ext=PurePosixPath(p).suffix
        if oid not in preview[oid[:2]]:
            text=raw[p].decode()
            preview[oid[:2]][oid]=tokens(text,ext) if ext in LEXERS else text
    for prefix,batch in preview.items():
        write(OUT/"text"/(prefix+".json"),packed(batch))
    data["preview"]=[k for k in literals]
    for p,body in bodies.items():
        write(OUT/"notebooks"/(PurePosixPath(p).stem+".json"),packed(resolve_math(body,equations_html)))
    write(OUT/"vault.js","const researchVault="+packed(data)+";\n")
    print(PIN, len(tree),"published vault files,",len(titles),"notes,",len(briefs)-len(core),"related documents")
    print(len(pairs),"undirected pairs,",sum(len(x)for x in links.values()),"directed links,",len(checks),"anchors,",len(equations),"formulas")
    print(len(art),"figures,",len(literals),"compact sources and tables,",len(books),"notebooks,",sum(b["results"] for b in book_index),"outputs")
    if "--data-only" not in sys.argv:
        public_page()
        extra=[str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file() and str(p.relative_to(OUT)) not in published]
        check(not extra, "Stale files in the output directory. Build into an empty destination.",extra[:8])
        print(len(published),"files for Pages,",sum((OUT/p).stat().st_size for p in published),"bytes")

published=set()
if __name__=="__main__":
    compute()
