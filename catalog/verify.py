"""Check the exported reader against its pinned Git objects, without a browser."""
from collections import Counter
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit
import base64
import json
from bs4 import BeautifulSoup
from build import PIN, OUT, ROOT, check, inventory, read_blobs, raster

def verify():
    gen = (OUT / "vault.js").read_text()
    identifier = "const researchVault="
    check(gen.startswith(identifier) and gen.endswith(";\n"), "Unexpected data wrapper")
    d = json.loads(gen[len(identifier):-2])
    tree = inventory()
    check(d["rev"] == PIN and d["files"] == {k:list(v) for k,v in tree.items()}, "Inventory differs")
    files = set(tree)
    folders = {str(p) for f in files for p in PurePosixPath(f).parents}
    info = d["notes"]
    shortcuts = {n["name"]:k for k,n in info.items() if "point" in n}
    notebooks = {PurePosixPath(b["file"]).stem:b["file"] for b in d["books"]}
    check(len(notebooks) == len(d["books"]), "Notebook name collision")
    expected = {"index.html", "vault.js", *d["pictures"]}
    blobs = read_blobs(tree, [*d["preview"], *d["pictures"], *notebooks.values()])
    for name in d["pictures"]:
        check((OUT/name).read_bytes() == blobs[name], "Edited image", name)
    previews = {}
    for name in d["preview"]:
        oid = tree[name][1]
        part = "text/" + oid[:2] + ".json"
        if part not in previews:
            previews[part] = json.loads((OUT/part).read_text())
            expected.add(part)
        source=previews[part][oid]
        if isinstance(source,list):
            source="".join(s if isinstance(s,str) else s[1] for s in source)
        check(source.encode() == blobs[name], "Edited source", name)
    check({key for data in previews.values() for key in data} == {tree[p][1] for p in d["preview"]}, "Extra source blobs")
    html = {k:v["html"] for k,v in info.items()}
    totals = Counter()
    code = {}
    for b in d["books"]:
        name = b["file"]
        part = "notebooks/" + PurePosixPath(name).stem + ".json"
        expected.add(part)
        html[name] = json.loads((OUT/part).read_text())
        doc = json.loads(blobs[name])
        cells = [c for c in doc["cells"] if c["cell_type"]=="code"]
        outputs = [o for c in cells for o in c["outputs"]]
        code[name] = ["".join(c["source"]) for c in cells]
        check(len(cells)==b["cells"]==html[name].count('class="cell"'), name, "cell count")
        check(len(outputs)==b["results"]==html[name].count('class="result"'), name, "output count")
        totals["saved outputs"] += len(outputs)
    actual = {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()}
    check(expected==actual,"Unexpected or missing outputs", sorted(expected^actual)[:10])
    study = BeautifulSoup((ROOT/"dist/index.html").read_text(),"html.parser")
    chapters = {n["id"] for n in study.find_all(id=True)}
    for key,title,target,page in d["study"]:
        check(key in chapters and target in info and len(title.split("|"))==3, key,target,title)
        check(not page or 1<=page<=92, page)
    locators = []
    ids = {}
    for name,body in html.items():
        doc = BeautifulSoup(body,"html.parser")
        if name in code:
            check([c.get_text() for c in doc.select(".cell code")]==code[name], name, "Edited cell input")
        check(not doc.select("script, style, form, iframe, object, embed, base, link, meta, svg"), name, "Active markup")
        check(not any(a.lower().startswith("on") for node in doc.find_all() for a in node.attrs), name, "Event handler")
        elements=[x["id"] for x in doc.find_all(id=True)]
        check(len(set(elements))==len(elements),name,"Duplicate heading")
        ids[name]=set(elements)
        for img in doc.find_all("img"):
            path=img["src"]
            src="data:image/png;base64,"
            if path.startswith(src):
                raster(base64.b64decode(path[len(src):],validate=True))
                totals["inline PNGs"]+=1
            else:
                check(unquote(path) in d["pictures"], name, path)
                totals["figure uses"]+=1
        for a in doc.select("a[href]"):
            link=a["href"]
            u=urlsplit(link)
            if not link.startswith("#"):
                check(u.scheme in ("https","http") and u.hostname and not u.username, name, link)
                totals["web references"]+=1
                continue
            command,_,path=unquote(u.fragment).partition("/")
            path,_,anchor=path.partition("@")
            if command=="note":
                check(path in shortcuts,name,link)
                path=shortcuts[path]
            elif command=="book":
                check(path in notebooks,name,link)
                path=notebooks[path]
            elif command=="file":
                check(path in files,name,link)
            elif command=="files":
                check(not path or path in folders,name,link)
            else:
                raise ValueError((name,link))
            if anchor:
                locators.append((name,path,anchor))
            totals["internal links"]+=1
    archived="lab/reference/simulator.html"
    sim=BeautifulSoup(read_blobs(tree,[archived])[archived].decode(),"html.parser")
    for p,target,anchor in locators:
        if target==archived:
            check(anchor in d["bookmarks"] and anchor in chapters and sim.find(id=anchor), p, target, anchor)
        else:
            check("section-"+anchor in ids.get(target,set()),p,target,anchor)
    totals["heading targets"]=len(locators)
    for path,referrers in d["usedBy"].items():
        check(path in files and all(k in html for k in referrers),path,referrers)
    print(len(expected),"exports,",len(html),"documents,",len(tree),"indexed paths,",dict(totals))

if __name__=="__main__":
    verify()
