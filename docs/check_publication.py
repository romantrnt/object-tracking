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

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if 'id' in info:
            self.ids[info['id']] += 1
        if tag == 'a' and 'href' in info:
            self.links.append(info['href'])
        if 'data-page' in info:
            self.pages.add(int(info['data-page']))


site = Publication()
html = Path('dist/index.html').read_text()
site.feed(html)
assert not re.search(r'@@[A-Z]+@@', html)
assert all(n == 1 for n in site.ids.values()), site.ids.most_common(5)
assert set(range(37, 49)) <= site.pages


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
    if target:
        assert (base / target).exists(), (url, base)
    if u.fragment.startswith('page='):
        assert 1 <= int(u.fragment[5:]) <= 48, url
    elif u.fragment and not target and base == Path('dist'):
        assert u.fragment in site.ids, url


for href in site.links:
    check(href, Path('dist'))
for md in [*Path('.').glob('README*.md'), *Path('docs').rglob('*.md')]:
    for href in re.findall(r'\]\(([^ )]+)\)', md.read_text()):
        check(href, md.parent)
for lang in ('en', 'ru', 'zh'):
    with fitz.open(f'dist/Object-Tracking-{lang.upper()}.pdf') as doc:
        assert len(doc) == 48
        assert [x[2] for x in doc.get_toc()] == list(range(1, 49))
        assert set(range(1, 49)) >= site.pages
        assert len(doc[0].get_links()) >= 4
        for page in doc:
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
