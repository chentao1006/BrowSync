#!/usr/bin/env python3
"""Regression checks for localized BrowSync growth pages (optionally against HTTP)."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit,unquote
from urllib.request import urlopen
import xml.etree.ElementTree as ET
import json, re, subprocess, sys, runpy

ROOT=Path(__file__).resolve().parents[1]
HOST='https://browsync.ct106.com'
LANG={'en':'en','zh':'zh-Hans','de':'de','es':'es','fr':'fr','it':'it','ja':'ja','ko':'ko'}
G=runpy.run_path(str(ROOT/'scripts/website-copy/growth-guides.py'))['GROWTH']
CHROME_LABEL=runpy.run_path(str(ROOT/'scripts/website-copy/store-badges.py'))['CHROME_LABEL']
SHOTS=runpy.run_path(str(ROOT/'scripts/website-copy/site-screenshots.py'))
def chrome(l):return '/en/sync-safari-chrome-bookmarks/' if l=='en' else f'/guides/{l}/sync-safari-chrome-bookmarks/'
def fx(l):return f'/guides/{l}/sync-safari-firefox-bookmarks/'
def file(route):
 p=ROOT/route.lstrip('/')
 return p/'index.html' if p.is_dir() else p
class Parser(HTMLParser):
 def __init__(self,text):
  super().__init__();self.links=[];self.refs=[];self.meta={};self.img=[];self.h1=0;self.base='';self.lang='';self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if tag=='base':self.base=a.get('href','')
  if tag=='h1':self.h1+=1
  if tag=='link':self.links.append(a)
  if tag=='meta':self.meta[a.get('name') or a.get('property')]=a.get('content')
  if tag=='img':self.img.append(a)
  for k in ('src','href'):
   if k in a:self.refs.append(a[k])
pages=['/','/zh/']+['/'+l+'/' for l in LANG if l!='zh']+[r for l in LANG for r in (chrome(l),fx(l),f'/guides/{l}/bookmark-sync-vs-import/',f'/guides/{l}/')]
assert len(pages)==41 and len(set(pages))==41
expected={tag:HOST+fx(l) for l,tag in LANG.items()}
expected['x-default']=HOST+fx('en')
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml'}
sitemap=ET.parse(ROOT/'sitemap.xml').findall('s:url',NS)
urls=[u.find('s:loc',NS).text for u in sitemap]
assert len(urls)==len(set(urls)), 'duplicate sitemap URL'
# Use the pre-growth revision so this regression check works after publication.
old_xml=subprocess.check_output(['git','show','385373a396ed440fdaddb631305b5e3344980232:sitemap.xml'])
old_urls={u.find('s:loc',NS).text for u in ET.fromstring(old_xml).findall('s:url',NS)}
assert {HOST+fx(l) for l in LANG}<=set(urls)-old_urls and old_urls<=set(urls)
for u in sitemap:
 loc=u.find('s:loc',NS).text
 assert file(urlsplit(loc).path).is_file(),loc
 if loc in {HOST+fx(l) for l in LANG}:
  assert {x.get('hreflang'):x.get('href') for x in u.findall('x:link',NS)}==expected,loc
for route in pages:
 p=file(route);s=p.read_text();a=Parser(s)
 assert a.h1==1,route
 can=[x['href'] for x in a.links if x.get('rel')=='canonical']
 assert can==[HOST+('/' if route=='/zh/' else route)],(route,can)
 # The static markup contains the content, not JS-rendered fragments.
 assert s.count('static.cloudflareinsights.com/beacon.min.js')==1,route
 for ref in a.refs:
  if ref.startswith(('#','mailto:','javascript:','data:')):continue
  u=urlsplit(urljoin(urljoin(HOST+route,a.base or route),ref))
  if u.netloc!=urlsplit(HOST).netloc:continue
  local=file(unquote(u.path))
  assert local.is_file(),(route,ref,local)
 l=next((x for x in LANG if fx(x)==route),None)
 if l:
  assert {x.get('hreflang'):x.get('href') for x in a.links if x.get('rel')=='alternate'}==expected,route
  assert G[l]['title'] in unescape(s) and G[l]['intro'] in unescape(s)
  assert len(re.findall('<section class="source-checked">',s))==6
  assert ('https://addons.mozilla.org/'+('zh-CN' if l=='zh' else 'en-US')+'/firefox/addon/brow-sync/') in s
  assert f'/screenshots/{l}/laptop-browsers-1280.webp' in s and SHOTS['BROWSER_CAPTION'][l] in unescape(s)
  assert 'https://floccus.org/faq/' in s and 'https://support.mozilla.org/en-US/kb/importing-safari-data-firefox' in s
  assert '{{' not in s
  assert a.meta['og:image']==HOST+'/assets/browsync-share-icon.jpg'
  assert a.meta['twitter:card']=='summary'
  assert a.meta['og:image:width']=='512' and a.meta['og:image:height']=='512'
  assert a.meta['description']==G[l]['description']
 else:
  l=next((x for x in LANG if chrome(x)==route),None)
  if l:
   assert G[l]['chrome_boost'] in unescape(s),route
   assert s.count('<!-- growth:chrome-intro:start -->')==1
   assert G[l]['mac_button'] in unescape(s) and CHROME_LABEL[l] in unescape(s)
   assert fx(l) in s
  elif 'bookmark-sync-vs-import' in route:
   l=route.split('/')[2]
   assert all(link in s for link in ['https://floccus.org/faq/','https://sheepsystems.com/products/bookmacster.html','https://neatlink.app/blog/sync-bookmarks-safari-chrome','https://sindresorhus.com/velja.html'])
   assert G[l]['compare_title'] in unescape(s) and G[l]['compare_close'] in unescape(s)
   assert s.count('<!-- growth:comparison:start -->')==1
  elif route.startswith('/guides/'):
   l=route.split('/')[2];assert fx(l) in s
  else:
   l='zh' if route in ('/','/zh/') else route.strip('/')
   assert fx(l) in s and chrome(l) in s
   assert 'Safari' in re.search(r'<title>(.*?)</title>',s).group(1) and 'Firefox' in re.search(r'<title>(.*?)</title>',s).group(1)
 if len(sys.argv)>1:
  with urlopen(sys.argv[1].rstrip('/')+route,timeout=8) as response:
   assert response.status==200 and response.read()==p.read_bytes(),route
# Every existing homepage and guide language disclosure preserves native names and
# direct localized links; dismiss via pointer/click without breaking link navigation.
language_pages = [ROOT/'index.html', *(ROOT/l/'index.html' for l in LANG),
                  *(ROOT/'guides').rglob('index.html'), ROOT/'en/sync-safari-chrome-bookmarks/index.html']
for page in language_pages:
    text = page.read_text()
    menu = re.search(r'<details class="(?:website-languages|locale-menu)">(.*?)</details>', text, re.S)
    assert menu, page
    summary = re.search(r'<summary[^>]*>(.*?)</summary>', menu[1], re.S)[1]
    assert 'class="language-globe"' in summary and '▾' not in summary and '▼' not in summary, page
    assert len(re.findall(r'<a\s', menu[1])) == 8, page
    assert '/assets/website-language.js' in text, page
js = (ROOT/'assets/website-language.js').read_text()
assert 'pointerdown' in js and 'dismissLanguageMenu' in js and 'Escape' in js
assert 'browsync-language-manual-v2' in js and 'browsync-lang"' not in js
assert all('github.com/chentao1006/browsync/releases/' not in p.read_text().lower() for p in language_pages)
assert 'alt="安装 Chrome 扩展"' in (ROOT/'index.html').read_text()
assert all('store-local-label' not in p.read_text() for p in language_pages)
print(f'PASS: {len(pages)} static pages; all internal links/assets resolve, eight reciprocal new guide alternates, prior sitemap URLs preserved, authentic screenshots, store links, source comparisons and localized native UI instructions.')
