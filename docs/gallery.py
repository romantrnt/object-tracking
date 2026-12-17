"""Render only our own technical figures. All coordinates are PDF points."""
import fitz
from pathlib import Path
p=Path('docs/figures')
p.mkdir(exist_ok=True)
for code in ('EN','ZH','RU'):
    d=fitz.open(f"dist/Object-Tracking-{code}.pdf")
    assert len(d)==27 and len(d.get_toc())==27
    for page in d:
        assert not any(ch in page.get_text() for ch in ("\x00","�"))
        assert all(0<=x[0]<x[2]<=596 and 0<=x[1]<x[3]<=842 for x in page.get_text('words'))
for n,name,a,b in [(27,'coverage',172,370),(5,'room',159,449),(21,'axis',171,378),(7,'optics',174,360),(8,'depth',173,362),(9,'radio',175,347),(11,'clocks',171,370),(12,'replay',173,391),(13,'fusion',172,350),(14,'curve',170,370),(15,'pipeline',173,342),(17,'error',172,375),(18,'calibration',171,351)]:
    d[n-1].get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=fitz.Rect(40,a,556,b)).save(p/(name+'.png'))
