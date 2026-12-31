#!/usr/bin/env python3
"""Draft/refresh the high-intent browser-bookmark guides from existing static templates.

All UI control names come from the app's committed localized strings. No external
network accesses or publication. Public screenshots are the captured, localized UI assets.
"""
from pathlib import Path
from html import escape, unescape
import json, re, runpy, xml.etree.ElementTree as ET
from share_metadata import normalize

ROOT=Path(__file__).resolve().parents[1]
HOST='https://browsync.ct106.com'
G=runpy.run_path(str(ROOT/'scripts/website-copy/growth-guides.py'))['GROWTH']
BADGES=runpy.run_path(str(ROOT/'scripts/website-copy/store-badges.py'))
SHOTS=runpy.run_path(str(ROOT/'scripts/website-copy/site-screenshots.py'))

LANG={'en':'en','zh':'zh-Hans','de':'de','es':'es','fr':'fr','it':'it','ja':'ja','ko':'ko'}
KEYS={'bookmark':'Bookmark Sync Title','participating':'Participating Browsers','grant':'Grant Access',
 'browsers':'Browsers','reauthorize':'Reauthorize','strategy':'Sync Strategy','folders':'Manage Folders',
 'two_way':'Two-way Merge','safe':'Safe Mode','backup':'Back Up Now','enable':'Enable Bookmark Sync',
 'sync':'Sync Now','apply':'Apply Selected Changes','auto':'Real-time Auto Sync',
 'one_way':'Primary Only (One-way Sync)','source':'Bookmark Source Browser'}
LINKS={'floccus':('Floccus','https://floccus.org/faq/'),
 'bookmacster':('BookMacster','https://sheepsystems.com/products/bookmacster.html'),
 'neatlink':('Neatlink','https://neatlink.app/blog/sync-bookmarks-safari-chrome'),
 'velja':('Velja','https://sindresorhus.com/velja.html')}
MAC='https://apps.apple.com/app/id6784604835?mt=12'
FIREFOX='https://addons.mozilla.org/en-US/firefox/addon/brow-sync/'
CHROME='https://chromewebstore.google.com/detail/browsync/nahmlhblgjnkkcmaiicngaepeepofpkh'
IMPORT='https://support.mozilla.org/en-US/kb/importing-safari-data-firefox'
IMPORT_NAMES={'en':'Firefox’s built-in Safari import','zh':'Firefox 内置 Safari 导入','de':'Firefox-Import aus Safari',
 'es':'la importación nativa de Safari en Firefox','fr':'l’import Safari intégré à Firefox',
 'it':'l’importazione Safari integrata in Firefox','ja':'FirefoxのSafariインポート機能','ko':'Firefox의 Safari 가져오기 기능'}

def firefox_store(lang):return FIREFOX.replace('/en-US/','/zh-CN/') if lang=='zh' else FIREFOX
def chrome(lang):return '/en/sync-safari-chrome-bookmarks/' if lang=='en' else f'/guides/{lang}/sync-safari-chrome-bookmarks/'
def firefox(lang):return f'/guides/{lang}/sync-safari-firefox-bookmarks/'
def compare(lang):return f'/guides/{lang}/bookmark-sync-vs-import/'
def index(lang):return f'/guides/{lang}/'
def file(route):return ROOT/(route.strip('/')+'/index.html')
def anchor(url,text,cls=''):return f'<a'+(f' class="{cls}"' if cls else '')+f' href="{escape(url,quote=True)}">{escape(text)}</a>'
def heading(route):return unescape(re.search(r'<h1>(.*?)</h1>',file(route).read_text(),re.S).group(1))
def remove_marker(text,name):return re.sub(r'\s*<!-- growth:'+name+r':start -->.*?<!-- growth:'+name+r':end -->\s*', '',text,flags=re.S)
def mark(name,text):return f'\n<!-- growth:{name}:start -->{text}<!-- growth:{name}:end -->\n'
def first_replace(text,pattern,result):
 text,n=re.subn(pattern,lambda _: result,text,count=1,flags=re.S);assert n,pattern;return text

def localized_names(lang):
 text=(ROOT/f'BrowSync/Resources/{LANG[lang]}.lproj/Localizable.strings').read_text()
 result={}
 for token,key in KEYS.items():
  m=re.search(r'"'+re.escape(key)+r'"\s*=\s*"((?:\\.|[^"\\])*)"\s*;',text)
  assert m,(lang,key)
  result[token]=json.loads('"'+m.group(1)+'"')
 return result

def inline(text,lang):
 g=G[lang]; names=localized_names(lang)
 links=dict(LINKS,addon=(g['addon'],firefox_store(lang)),mozilla_import=(IMPORT_NAMES[lang],IMPORT))
 def token(m):
  key=m.group(1)
  if key in names:return '<strong>'+escape(names[key])+'</strong>'
  if key in links:
   label,url=links[key];return anchor(url,label)
  raise ValueError(key)
 return re.sub(r'\{\{([a-z_]+)\}\}',token,escape(text))

def actions(lang,extension):
 g=G[lang]
 return '<div class="actions">'+BADGES['badge'](MAC,g['mac_button'],lang)+' '+BADGES['badge'](firefox_store(lang) if extension=='firefox' else CHROME,g['addon'] if extension=='firefox' else g['chrome_button'],lang)+'</div>'

def guide(lang):
 g=G[lang]; template=file(chrome(lang)).read_text()
 # Keep the established localized header, navigation, layout, footer and
 # Cloudflare analytics. Only replace the article, canonical metadata and locale routes.
 for l in LANG:template=template.replace(chrome(l),firefox(l))
 title=g['title']+' | BrowSync'; desc=g['description']
 template=first_replace(template,r'<title>[^<]+</title>', '<title>'+escape(title)+'</title>')
 for attr,value in [('name="description"',desc),('property="og:title"',title),('property="og:description"',desc)]:
  template=first_replace(template,r'<meta\s+'+attr+r'\s+content="[^"]*"\s*/?>', f'<meta {attr} content="{escape(value,quote=True)}">')
 # The localized Chrome guide already has reciprocal hreflang; add the
 # x-default to the new cluster; share metadata uses the official app icon.
 template=re.sub(r'<link rel="alternate" hreflang="x-default"[^>]*>','',template)
 template=template.replace('</head>',f'<link rel="alternate" hreflang="x-default" href="{HOST}{firefox("en")}">\n</head>')
 fig=f'<figure class="guide-figure"><div class="screen"><img src="{SHOTS["shot_path"](lang,"laptop-browsers.jpg")}" width="2600" height="1800" alt="{escape(SHOTS["BROWSER_CAPTION"][lang],quote=True)}" loading="lazy" decoding="async"></div><figcaption>{escape(SHOTS["BROWSER_CAPTION"][lang])}</figcaption></figure>'
 sections=''.join(f'<section class="source-checked"><h2>{escape(h)}</h2><p>{inline(p,lang)}</p></section>' for h,p in g['steps'])
 related='<nav class="related"><h2>'+escape(g['guides'])+'</h2><ul>'+''.join('<li>'+anchor(route,heading(route))+'</li>' for route in (chrome(lang),compare(lang),index(lang)))+'</ul></nav>'
 article='<article><h1>'+escape(g['title'])+'</h1><p class="lead">'+escape(g['intro'])+'</p>'+actions(lang,'firefox')+fig+sections+actions(lang,'firefox')+related+'</article>'
 template=first_replace(template,r'<article>.*?</article>',article)
 dest=file(firefox(lang));dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(template)

def update_chrome(lang):
 g=G[lang];p=file(chrome(lang));s=remove_marker(remove_marker(p.read_text(),'chrome-intro'),'firefox-related')
 # Retain the existing full setup steps. Add intent/scope before the screenshot,
 # clear above-the-fold installer choices, and a single related Firefox guide.
 s=first_replace(s,r'<p class="app-intro">[^<]*</p>', '<p class="app-intro">'+escape(g['chrome_boost'])+'</p>')
 s=first_replace(s,r'</p>(?=\s*<figure class="guide-figure">)', '</p>'+mark('chrome-intro',actions(lang,'chrome')))
 # Rewrite only installer action labels at the existing bottom CTA, never URLs.
 s=re.sub(r'(<a class="btn-primary" href="https://apps\.apple\.com/app/id6784604835\?mt=12">)[^<]*(</a>)',lambda m:m[1]+escape(g['mac_button'])+m[2],s)
 s=re.sub(r'(<a class="btn-secondary" href="https://chromewebstore\.google\.com/detail/browsync/nahmlhblgjnkkcmaiicngaepeepofpkh">)[^<]*(</a>)',lambda m:m[1]+escape(g['chrome_button'])+m[2],s)
 s=first_replace(s,r'</ul></nav>',mark('firefox-related','<li>'+anchor(firefox(lang),g['title'])+'</li>')+'</ul></nav>')
 p.write_text(s)

def update_comparison(lang):
 g=G[lang];p=file(compare(lang));s=remove_marker(remove_marker(p.read_text(),'comparison'),'firefox-related')
 block='<section class="source-checked"><h2>'+escape(g['compare_title'])+'</h2><ul>'+''.join('<li><strong>'+inline(h,lang)+'</strong>: '+inline(t,lang)+'</li>' for h,t in g['comparison'])+'</ul><p>'+escape(g['compare_close'])+'</p></section>'
 s=first_replace(s,r'<div class="actions">',mark('comparison',block)+'<div class="actions">')
 s=first_replace(s,r'</ul></nav>',mark('firefox-related','<li>'+anchor(firefox(lang),g['title'])+'</li>')+'</ul></nav>')
 p.write_text(s)

def update_index(lang):
 p=file(index(lang));s=remove_marker(p.read_text(),'firefox-related')
 s=first_replace(s,r'</ul></nav>',mark('firefox-related','<li>'+anchor(firefox(lang),G[lang]['title'])+'</li>')+'</ul></nav>')
 p.write_text(s)

def sitemap():
 p=ROOT/'sitemap.xml';s=p.read_text()
 s=re.sub(r'  <url>\s*<loc>'+re.escape(HOST)+r'/guides/(?:en|zh|de|es|fr|it|ja|ko)/sync-safari-firefox-bookmarks/</loc>.*?</url>\n','',s,flags=re.S)
 rows=''
 for l in LANG:
  rows+=f'  <url>\n    <loc>{HOST}{firefox(l)}</loc>\n'
  for x,tag in LANG.items():rows+=f'    <xhtml:link rel="alternate" hreflang="{tag}" href="{HOST}{firefox(x)}" />\n'
  rows+=f'    <xhtml:link rel="alternate" hreflang="x-default" href="{HOST}{firefox("en")}" />\n  </url>\n'
 s=s.replace('</urlset>',rows+'</urlset>');ET.fromstring(s);p.write_text(s)

if __name__=='__main__':
 for lang in LANG: guide(lang);update_chrome(lang);update_comparison(lang);update_index(lang)
 sitemap()
 BADGES['normalize_all']()
 SHOTS['localize_all_guides']()
 for lang in LANG:
  for route in (firefox(lang),chrome(lang),compare(lang),index(lang)):
   p=file(route); p.write_text(normalize(p.read_text(), p.relative_to(ROOT)))
 print('8 new localized Safari/Firefox guides, improved 8 existing Safari/Chrome guides, comparison guides and guide indexes.')
