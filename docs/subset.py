"""Extend the print font for new translations, preserving the original vocabulary.

Optional maintenance step, outside the normal build. Pass an unmodified file from
https://github.com/notofonts/noto-cjk/blob/985fa52c81c1d6692ccdd82bc3656e8fb932fd89/google-fonts/NotoSerifSC%5Bwght%5D.ttf
Use fonttools 4.69.1. See fonts/NotoSerifSC-OFL.txt.
"""
from pathlib import Path
import hashlib
import sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == '050080d9255a86808f2945bffac582b31ef32bc36411ce29563b4961670c66f9'
target = Path('fonts/SC.ttf')
old = TTFont(Path(sys.argv[2]) if len(sys.argv) > 2 else target)
codes = set(old.getBestCmap())
extra = ''.join(s.split('|')[2] for s in Path('docs/boundaries.txt').read_text().splitlines() if s)
# Include diagram and caption vocabulary, never an arbitrary set of other fonts.
for name in ['docs/locales.txt','docs/plates_room.py','docs/appendix.py','docs/proof_plates.py', 'web/evidence.js', 'evidence.py', 'docs/report.py']:
    if Path(name).exists():
        extra += ''.join(c for c in Path(name).read_text() if '\u3400' <= c <= '\u9fff')
extra += '°±λδθσω²≥≤×−Δ· →'
new = codes | set(map(ord, extra))
font = TTFont(source, recalcTimestamp=False)
missing = new - set(font.getBestCmap())
assert not missing, ''.join(chr(c) for c in sorted(missing))
cut = subset.Subsetter()
cut.populate(unicodes=new)
cut.subset(font)
instantiateVariableFont(font, {'wght': 450}, inplace=True)
assert set(font.getBestCmap()) >= new
def shape(f, code):
    name = f.getBestCmap()[code]
    g = f['glyf']
    points, ends, _ = g[name].getCoordinates(g)
    return [(round(x), round(y)) for x,y in points], list(ends), f['hmtx'][name]
different = [i for i in sorted(codes) if shape(old, i) != shape(font, i)]
print('Original glyphs',len(codes),'expanded',len(new),'changed outlines or metrics',len(different))
assert not different, ''.join(chr(c) for c in different[:12])
font.save(target)
