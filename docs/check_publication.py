"""Cross-check local links, translations and report navigation after each build."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit, parse_qs

import fitz


class Publication(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()
        self.links = []
        self.pages = set()
        self.proofs = []

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == 'section' and 'proofQ' in info.get('class', '').split():
            self.proofs.append(info['id'])
        if 'id' in info:
            self.ids[info['id']] += 1
        if tag == 'a' and 'href' in info:
            self.links.append(info['href'])
        if 'data-page' in info:
            self.pages.add(int(info['data-page']))


last = 56 + len(Path('docs/boundaries.txt').read_text().strip().split('\n\n'))
site = Publication()
html = Path('dist/index.html').read_text()
site.feed(html)
assert not re.search(r'@@[A-Z]+@@', html)
assert all(n == 1 for n in site.ids.values()), site.ids.most_common(5)
assert set(range(37, last+1)) <= site.pages


def check(url, base, lang=None):
    u = urlsplit(url)
    if u.netloc == 'romantrnt.github.io':
        assert u.path.startswith('/object-tracking/'), url
        if lang:
            assert parse_qs(u.query).get('lang') == [lang], url
        base = Path('dist')
        target = u.path.removeprefix('/object-tracking/')
    elif u.netloc == 'github.com' and u.path.startswith('/romantrnt/object-tracking/blob/main/'):
        target = u.path.split('/blob/main/', 1)[1]
        base = Path('.')
    elif u.scheme:
        return
    else:
        target = u.path
    if base == Path('dist') and target == 'research/':
        # The study can be built on its own. Check the reader's entry point
        # and revision even without downloading the separate archive.
        assert Path('catalog/index.html').is_file()
        assert re.fullmatch('[a-f0-9]{40}', Path('catalog/research.rev').read_text().strip())
        if (base / target).exists():
            assert (base / target / 'index.html').is_file()
            assert (base / target / 'vault.js').is_file()
    elif target:
        assert (base / target).exists(), (url, base)
    if target and target.endswith('.md') and Path(target).stem.startswith('bounds') and u.fragment:
        assert f'id="{u.fragment}"' in (base/target).read_text(), url
    if u.fragment.startswith('page='):
        assert 1 <= int(u.fragment[5:]) <= last, url
    elif u.fragment and not target and base == Path('dist'):
        assert u.fragment in site.ids, url


for href in site.links:
    check(href, Path('dist'))
for md in [*Path('.').glob('README*.md'), *Path('docs').rglob('*.md')]:
    for href in re.findall(r'\]\(([^ )]+)\)', md.read_text()):
        check(href, md.parent)
index = site.proofs
assert len(index) == last-56
for lang, suffix in [('en', ''), ('ru', '.ru'), ('zh', '.zh-CN')]:
    methods = f'bounds{suffix}.md'
    article = (Path('docs') / methods).read_text()
    assert re.findall(r'<a id="([^"]+)"></a>', article) == index
    assert all(f'?lang={lang}#{section})' in article for section in index)
    readme = Path(f'README{suffix}.md').read_text()
    assert f'docs/{methods}' in readme
    assert str(last) in readme and 'CC BY 4.0' in readme
    with fitz.open(f'dist/Object-Tracking-{lang.upper()}.pdf') as doc:
        assert len(doc) == last
        assert [x[2] for x in doc.get_toc()] == list(range(1, last+1))
        assert set(range(1, last+1)) >= site.pages
        assert len(doc[0].get_links()) >= 4
        for page in doc:
            if page.number >= 56:
                key = index[page.number-56]
                urls = [r.get('uri','') for r in page.get_links()]
                assert any(u.endswith(f'docs/{methods}#{key}') for u in urls)
                assert any(u.endswith(f'?lang={lang}#{key}') for u in urls)
                assert '\ufffd' not in page.get_text()
            for item in page.get_links():
                assert page.rect.contains(item['from'])
                if 'uri' in item:
                    check(item['uri'], Path('dist'), lang)
                elif item['kind'] == fitz.LINK_GOTO:
                    assert 0 <= item['page'] < len(doc)
                else:
                    assert 1 <= int(item['page']) <= len(doc)
        print(lang, 'pages', len(doc), 'links', sum(len(p.get_links()) for p in doc))
print('Checked local targets and', len(site.ids), 'unique HTML anchors')
