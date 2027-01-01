#!/usr/bin/env python3
"""Verify localized native screenshots and 12 self-hosted browser marks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re,runpy,struct,hashlib,subprocess

ROOT=Path(__file__).resolve().parents[1]
SHOTS=runpy.run_path(str(ROOT/'scripts/website-copy/site-screenshots.py'))
ICONS=runpy.run_path(str(ROOT/'scripts/website-copy/browser-icons.py'))
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.tags=[];self.feed(text)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
def jpeg_size(path):
    data=path.read_bytes()
    assert data[:2]==b'\xff\xd8',path
    i=2
    while i<len(data):
        if data[i]!=0xff: i+=1;continue
        i+=1
        while data[i]==0xff:i+=1
        marker=data[i];i+=1
        if marker in (0xd8,0xd9) or 0xd0<=marker<=0xd7:continue
        n=int.from_bytes(data[i:i+2],'big')
        if marker in (0xc0,0xc1,0xc2,0xc3):
            h,w=struct.unpack('>HH',data[i+3:i+7]);return w,h
        i+=n
    raise AssertionError(path)
def webp_size(path):
    data=path.read_bytes()
    assert data[:4]==b'RIFF' and data[8:12]==b'WEBP',path
    tag=data[12:16]
    if tag==b'VP8X':
        return 1+int.from_bytes(data[24:27],'little'),1+int.from_bytes(data[27:30],'little')
    if tag==b'VP8 ':
        assert data[23:26]==b'\x9d\x01\x2a',path
        return int.from_bytes(data[26:28],'little')&0x3fff,int.from_bytes(data[28:30],'little')&0x3fff
    raise AssertionError(path)
def check_srcset(a,key,lang,widths,stem):
    entries=a[key].split(', ')
    assert len(entries)==len(widths),(lang,stem,key)
    for entry,width in zip(entries,widths):
        url,descriptor=entry.rsplit(' ',1)
        assert url==SHOTS['preview_path'](lang,stem,width) and descriptor==f'{width}w',entry
        p=ROOT/urlsplit(url).path.lstrip('/')
        assert webp_size(p)[0]==width and p.stat().st_size < 160000,p
    return len(entries)
previews=0
locales=SHOTS['SLUGS']
images=[];pages=0
for lang in locales:
    for name in [f'{i:06d}.jpg' for i in range(1,9)]+['laptop-browsers.jpg','laptop-router.jpg','laptop-home.jpg']:
        p=ROOT/'screenshots'/lang/name
        assert jpeg_size(p)==((2600,1800) if name in ('laptop-browsers.jpg','laptop-router.jpg') else (1800,1540)),p
        images.append(p)
# Every localized screenshot differs; no accidentally duplicated English image.
assert len({hashlib.sha256(p.read_bytes()).digest() for p in images})==len(images)
for path in [ROOT/'index.html',*(ROOT/l/'index.html' for l in locales)]:
    lang='zh' if path.name=='index.html' and path.parent==ROOT else path.parent.name
    p=Page(path.read_text())
    assert all(any(a.get('src')==f'/assets/producthunt-{t}.svg' for tag,a in p.tags if tag=='img') and (ROOT/f'assets/producthunt-{t}.svg').is_file() for t in ('light','dark')),path
    assert 'api.producthunt.com/widgets' not in path.read_text(),path
    shots=[a for tag,a in p.tags if tag=='img' and '/screenshots/' in a.get('src',a.get('data-src',''))]
    assert len(shots)==8,path
    assert sum('src' in a for a in shots)==0,path
    assert sum('srcset' in a for a in shots)==0,path
    assert sum('data-src' in a for a in shots)==8,path
    assert sum('data-srcset' in a for a in shots)==8,path
    hrefs=[a['href'] for tag,a in p.tags if tag=='a' and re.search(r'/screenshots/.*/00000[1-8]\.jpg\?',a.get('href',''))]
    assert len(hrefs)==8,path
    for i,a in enumerate(shots):
        prefix='data-'
        url=a[prefix+'src']
        stem=Path(urlsplit(hrefs[i]).path).stem
        assert url==SHOTS['preview_path'](lang,stem,840),url
        assert a['width']=='1500' and a['height']=='1304',a
        previews+=check_srcset(a,prefix+'srcset',lang,SHOTS['HOME_WIDTHS'],stem)
    assert 'await loadSlide(index)' in path.read_text(),path
    assert 'observer.observe(carousel)' in path.read_text(),path
    hero=path.read_text().split('<section class="hero">',1)[1].split('</section>',1)[0]
    assert 'class="sync-illustration browser-scene"' in hero and 'id="carousel"' not in hero and '/screenshots/' not in hero,path
    assert all(hero.count(f'>{name}</span>')==3 for name in ('Apple','GitHub','MDN')),path
    assert all(f'demo-{name}' in hero for name in ('safari','chrome','firefox','route')),path
    assert 'demo-shared-label' not in hero,path
    assert hero.count('class="demo-sync-link ')==2 and hero.count('class="demo-sync-disc"')==2,path
    assert hero.count('<b>Alex</b>')==3 and hero.count('work.example.com')==4,path
    safari=hero.split('class="demo-browser demo-safari"',1)[1].split('class="demo-browser demo-chrome"',1)[0]
    assert 'class="demo-titlebar"' not in safari,path
    assert safari.index('class="demo-safari-toolbar"')<safari.index('class="demo-bookmarks"')<safari.index('class="demo-safari-tabs"'),path
    for kind in ('firefox','chrome'):
        browser=hero.split(f'class="demo-browser demo-{kind}"',1)[1].split('class="demo-browser demo-',1)[0]
        assert browser.index('class="demo-titlebar"')<browser.index('class="demo-toolbar"')<browser.index('class="demo-bookmarks"'),path
        assert f'{kind}-address' in browser,path
    assert path.read_text().index('id="browsers"')<path.read_text().index('id="app-preview"')<path.read_text().index('id="plans"'),path
    assert path.read_text().count('class="macbook-frame"')==1,path
    assert path.read_text().split('class="macbook-frame"',1)[1].index('id="carousel"') < path.read_text().split('class="macbook-frame"',1)[1].index('id="carousel-dots"'),path
    assert 'lightboxImg.src = link.href' in path.read_text()
    chips=[a for tag,a in p.tags if tag=='span' and 'data-browser' in a]
    assert [a['data-browser'] for a in chips]==[row[0] for row in ICONS['BROWSERS']] and len(chips)==12 and chips[-1]['data-browser']=='arc',path
    part=path.read_text().split('<div class="supported-browser-grid">',1)[1].split('</div>',1)[0]
    marks=[a for tag,a in Page(part).tags if tag=='img']
    assert len(marks)==12 and all(a['src'].startswith('/assets/browser-icons/') and (ROOT/urlsplit(a['src']).path.lstrip('/')).is_file() for a in marks),path
    assert re.search(r'data-browser="arc"[^<]*<img[^>]*> Arc</span>',part),path
    pages+=1
for path in [*(ROOT/'guides').rglob('index.html'), ROOT/'en/sync-safari-chrome-bookmarks/index.html']:
    # Determine the guide page language directly from its path.
    rel=path.relative_to(ROOT).parts
    lang=rel[1] if rel[0]=='guides' else rel[0]
    imgs=[a for t,a in Page(path.read_text()).tags if t=='img' and '/screenshots/' in a.get('src','')]
    for a in imgs:
        assert a['src'].startswith(f'/screenshots/{lang}/laptop-') and webp_size(ROOT/urlsplit(a['src']).path.lstrip('/'))[0]==1280,path
        stem=Path(urlsplit(a['src']).path).stem.rsplit('-',1)[0]
        previews+=check_srcset(a,'srcset',lang,SHOTS['GUIDE_WIDTHS'],stem)
        assert a['loading']=='lazy',path
        assert a['alt'] in (SHOTS['BROWSER_CAPTION'][lang],SHOTS['ROUTER_CAPTION'][lang]),path
    pages+=bool(imgs)
print(f'PASS: {len(images)} localized JPEGs; {pages} image pages; 12 brand marks per homepage; {previews} responsive preview references; zero eager home previews; full-resolution zoom.')
