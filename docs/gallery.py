"""Render only our own technical figures. All coordinates are PDF points."""
import fitz
from pathlib import Path
last = 56 + len(Path('docs/boundaries.txt').read_text().strip().split('\n\n'))
p=Path('docs/figures')
p.mkdir(exist_ok=True)
for code in ('RU','ZH','EN'):
    d=fitz.open(f"dist/Object-Tracking-{code}.pdf")
    assert len(d)==last and len(d.get_toc())==last
    for page in d:
        assert not any(ch in page.get_text() for ch in ("\x00","�"))
        assert all(0<=x[0]<x[2]<=596 and 0<=x[1]<x[3]<=842 for x in page.get_text('words'))
# The README is in English. Select it explicitly, independent of validation order.
d=fitz.open('dist/Object-Tracking-EN.pdf')
for n,name,a,b in [(49,'mass',174,456),(50,'gyro',178,463),(52,'integral',165,471),(53,'queue',175,473),(54,'capture',175,458),(55,'latency',175,458),(56,'combined',160,455),(38,'phase-study',170,330),(40,'survey',170,369),(42,'four-rays',170,350),(43,'bias',170,365),(45,'range-test',171,340),(46,'consistency',171,326),(34,'body',166,408),(35,'grip',166,385),(36,'stations',168,431),(31,"packets",165,382),(32,"radio-effect",165,373),(29,"recovery",166,379),(28,'shielding',166,437),(27,'coverage',172,370),(5,'room',159,449),(21,'axis',171,378),(7,'optics',174,360),(8,'depth',173,362),(9,'radio',175,347),(11,'clocks',171,370),(12,'replay',173,391),(13,'fusion',172,350),(14,'curve',170,370),(15,'pipeline',173,342),(17,'error',172,375),(18,'calibration',171,351)]:
    import re
    assert not re.search('[А-Яа-яЁё一-鿿]',d[n-1].get_text(clip=fitz.Rect(40,a,556,b)))
    d[n-1].get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=fitz.Rect(40,a,556,b)).save(p/(name+'.png'))
for code in ['RU','ZH']:
    d=fitz.open(f'dist/Object-Tracking-{code}.pdf')
    for n,name,a,b in [(49,'mass',174,456),(50,'gyro',178,463),(52,'integral',165,471),(53,'queue',175,473),(54,'capture',175,458),(55,'latency',175,458),(56,'combined',160,455),(38,'phase-study',170,330),(40,'survey',170,369),(42,'four-rays',170,350),(43,'bias',170,365),(45,'range-test',171,340),(46,'consistency',171,326),(34,'body',166,408),(35,'grip',166,385),(36,'stations',168,431),(31,'packets',165,382),(32,'radio-effect',165,373),(29,'recovery',166,379),(5,'room',159,449),(7,'optics',174,360)]:
        d[n-1].get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=fitz.Rect(40,a,556,b)).save(p/(name+'-'+code+'.png'))

# Use exactly the same crops on the three language editions.
plates = [(57,'opposite'),(59,'eight-points'),(60,'stationary'),(62,'dependence'),
          (63,'reject'),(65,'schedules'),(66,'withheld'),(67,'reference'),(68,'one-block'),(69,'two-gyros'),
          (70,'order'),(71,'winding'),(72,'after'),(73,'two-minutes'),(74,'clock-control'),(75,'prism'),(76,'empty')]
plates.extend(enumerate('visits capacity assignment deadline veto registration bench clearance symbols exposure defocus square stationary-noise bearings echoes actions'.split(),77))
for code in ('EN','RU','ZH'):
    with fitz.open(f'dist/Object-Tracking-{code}.pdf') as d:
        for n, name in plates:
            region=fitz.Rect(40,174,556,441)
            suffix='' if code=='EN' else '-'+code
            words=d[n-1].get_text(clip=region)
            if code=='EN':
                assert not re.search('[А-Яа-яЁё一-鿿]',words)
            else:
                assert re.search('[А-Яа-яЁё]' if code=='RU' else '[一-鿿]',words),(name,code)
            d[n-1].get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=region).save(p/(name+suffix+'.png'))

# The site embeds two language-neutral geometry drawings from the report.
with fitz.open('dist/Object-Tracking-EN.pdf') as d:
    for n, key, x,y,w,h in [(25,'utrack',44,164,286,161),(25,'tracking',342,164,208,161),
                           (26,'mobile',44,165,247,183),(26,'nodes',304,165,245,183)]:
        d[n-1].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(x,y,x+w,y+h)).save('docs/evidence/'+key+'.png')
