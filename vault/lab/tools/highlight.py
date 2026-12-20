"""Reconstruct a local highlighted copy of an exact paper, preserving the original."""
import sys,hashlib,json,argparse
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def article_digest(doc):
    # IRIS adds a dated cover. Validate the 24 article page streams, boxes and text
    # independently of PDF object numbering, save date and that first wrapper page.
    h=hashlib.sha256()
    if doc.page_count!=25 or '11583/3006290' not in doc[0].get_text():return ''
    for n in range(1,doc.page_count):
        page=doc[n]
        for v in (str(tuple(page.rect)).encode(),page.read_contents(),page.get_text().encode()):
            h.update(len(v).to_bytes(8,'big'));h.update(v)
    return h.hexdigest()
def main():
    index=json.loads((BASE/'provenance/reading-index.json').read_text('utf8'))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label',nargs='?',choices=list(index))
    parser.add_argument('source',nargs='?',type=Path)
    parser.add_argument('--out',type=Path,default=BASE/'library'/'annotated')
    args=parser.parse_args()
    if not args.label:
        for k,v in index.items():print(k, v['url'])
        return
    row=index[args.label]
    src=args.source or BASE/'library'/'original'/(args.label+'.pdf')
    if not src.is_file():raise SystemExit('Obtain a permitted copy from '+row['url']+' and supply its filename.')
    original=digest(src)
    import fitz
    if original!=row['source_sha256']:
        if args.label!='Tooltip-2026':raise SystemExit('Different source version. No highlights placed.')
        with fitz.open(src) as candidate:
            if article_digest(candidate)!=row['article_digest']:
                raise SystemExit('Different IRIS content. No highlights placed.')
        print('Different PDF wrapper. Verified all 24 article page streams, boxes and text.')
    target=args.out/(args.label+'.pdf')
    if target.exists() or target.is_symlink():raise FileExistsError(str(target))
    args.out.mkdir(exist_ok=True,parents=True)
    with fitz.open(src) as doc:
        assert len(doc)==row['pages']
        before=sum(a.type[0]==8 for page in doc for a in page.annots())
        for mark in row['marks']:
            page=doc[mark['page']-1]
            quads=[fitz.Rect(box).quad for box in mark['rectangles']]
            assert all(page.rect.intersects(q.rect) for q in quads)
            a=page.add_highlight_annot(quads)
            a.set_info(title='Object Tracking',subject=mark['location'],content=mark['interpretation'])
            a.set_colors(stroke=(1,.82,.19));a.set_opacity(.46);a.update()
        with target.open('xb') as f:f.write(doc.tobytes(garbage=3,deflate=True))
    with fitz.open(target) as doc:
        after=sum(a.type[0]==8 for page in doc for a in page.annots())
        assert after-before==len(row['marks'])
    assert digest(src)==original
    print(args.label,len(row['marks']),'verified highlights. Original unchanged.')
if __name__=='__main__':main()
