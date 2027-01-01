#!/usr/bin/env python3
"""Assert that every website CTA uses the established homepage art."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import re, runpy, subprocess

ROOT=Path(__file__).resolve().parents[1]
BADGES=runpy.run_path(str(ROOT/'scripts/website-copy/store-badges.py'))
store=BADGES['store']; pattern=BADGES['ANCHOR']; href=BADGES['HREF']; classes=BADGES['CLASS']
HOST='https://browsync.ct106.com'
class Read(HTMLParser):
    def __init__(self, markup):
        super().__init__();self.img=[];self.feed(markup)
    def handle_starttag(self, tag, attrs):
        if tag=='img': self.img.append(dict(attrs))
files=[ROOT/f for f in subprocess.check_output(['git','ls-files','*.html'],cwd=ROOT,text=True).splitlines() if not f.startswith(('ChromiumExtension/','FirefoxExtension/','SafariExtension/'))]
count=0; pages=0; blog_pages=0; blog_count=0
for path in files:
    rel=path.relative_to(ROOT).as_posix();data=path.read_text()
    data=re.sub(r'<!--.*?-->', '', data, flags=re.S)
    base_match=re.search(r'<base\s+href="([^"]+)"',data)
    base=urljoin(HOST+'/'+rel,base_match[1]) if base_match else HOST+'/'+rel
    n=0
    for m in pattern.finditer(data):
        h=href.search(m['attrs'])
        if not h: continue
        kind=store(h[1])
        if not kind: continue
        c=classes.search(m['attrs']);cl=set(c[1].split()) if c else set()
        is_button=bool(cl.intersection({'btn-primary','btn-secondary','store-badge','extension-badge'})) or rel.startswith('blog/')
        if not is_button: continue # Leave contextual inline article links as readable text.
        expected={'mac':('store-badge','app-store-badge'),'chrome':('extension-badge','chrome-store'),'firefox':('extension-badge','firefox-store')}[kind]
        assert set(expected)<=cl,(rel,h[1],cl)
        assert not cl.intersection({'btn-primary','btn-secondary'}),(rel,h[1])
        imgs=Read(m['body']).img
        assert len(imgs)==1,(rel,h[1])
        img=imgs[0]
        asset=urlsplit(urljoin(base,img['src'])).path
        assert (ROOT/asset.lstrip('/')).is_file(),(rel,asset)
        if kind=='mac':
            lang='zh' if rel=='index.html' else rel.split('/')[1 if rel.startswith(('guides/','blog/')) else 0]
            assert asset.endswith('download-on-app-store-'+lang+'.svg'),(rel,asset)
            assert img.get('alt'),rel
        elif kind=='chrome':
            assert asset.endswith('chrome-web-store-badge.png') and img.get('alt'),(rel,asset)
            lang='zh' if rel=='index.html' else rel.split('/')[1 if rel.startswith(('guides/','blog/')) else 0]
            assert 'store-local-label' not in m['body'] and 'chrome-store-localized' not in cl,rel
            assert img['alt']==BADGES['CHROME_LABEL'][lang],rel
        else:
            assert asset=='/ChromiumExtension/icons/firefox.png' and 'badge-label' in m['body'] and 'badge-name' in m['body'],rel
            assert 'aria-label=' in m['attrs'],rel
        n+=1
    if n:
        pages+=1;count+=n
        if rel.startswith("blog/"):
            blog_pages+=1;blog_count+=n
            expected=4 if len(rel.split("/"))==4 else 1
            assert n==expected,(rel,n,expected)
        assert 'website-layout.css?v=20270101-sync-direction' in data or 'website-layout.css?v=20261231-white-chrome' in data or '/guides/site.css?v=20261231-white-chrome' in data,rel
assert pages-blog_pages==49,(pages,blog_pages)
assert count-blog_count==142,(count,blog_count)
for css in ['assets/website-layout.css','guides/site.css']:
    assert (ROOT/css).read_text().startswith('@import url("/assets/store-badges.css?v=20261231-white-chrome");'),css
css=(ROOT/'assets/store-badges.css').read_text()
assert re.search(r'\.chrome-store img\s*\{[^}]*background-color:#fff;',css)
assert BADGES['normalize_all']()==0,'conversion should be idempotent'
print(f'PASS: {count} store badges on {pages} public pages; actual homepage assets, localized Mac art, accessible labels, inline links preserved and no text-only download CTAs.')
