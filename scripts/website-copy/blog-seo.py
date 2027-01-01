"""SEO for the official bilingual BrowSync blog. No JS dependency or visible UI edits.

Use actual HTML headings, publication dates, official brand and canonical URLs.
Article text and title are never rewritten. The share image remains the genuine
app icon; its logo is used for the publisher rather than inventing article photos.
"""
from pathlib import Path
from datetime import date
from html import escape, unescape
import json
import re
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
HOST='https://browsync.ct106.com'
ICON=HOST+'/assets/browsync-share-icon.jpg'
TAGS={'en':'en','zh':'zh-Hans'}
NAMES={'en':'BrowSync','zh':'同览'}
BLOG_NAMES={'en':'Blog','zh':'博客'}
LOCALES={'en':'en_US','zh':'zh_CN'}
LAST_METADATA_REVISION='2027-01-01'


def meta(s, attr):
    m=re.search(r'<meta\s+'+attr+r'\s+content="([^"]*)"\s*/?>',s)
    return unescape(m[1]) if m else None


def putmeta(s, attr, value):
    tag=f'<meta {attr} content="{escape(value,quote=True)}">'
    pattern=r'<meta\s+'+attr+r'\s+content="[^"]*"\s*/?>'
    s,count=re.subn(pattern,lambda _:tag,s,count=1)
    assert count<=1
    if not count:s=s.replace('</head>',f'  {tag}\n</head>',1)
    return s


def route_for(path):
    rel=path.relative_to(ROOT)
    assert rel.parts[0]=='blog' and rel.name=='index.html'
    lang=rel.parts[1];slug=rel.parts[2] if len(rel.parts)==4 else None
    assert lang in TAGS
    return lang,slug


def blog_url(lang, slug=None):return f'{HOST}/blog/{lang}/'+(slug+'/' if slug else '')


def available(lang, slug):return (ROOT/'blog'/lang/(slug or '')/'index.html').is_file()


def url_set(slug):return {TAGS[l]:blog_url(l,slug) for l in TAGS if available(l,slug)}


def scalar(s, pattern):
    m=re.search(pattern,s,re.S)
    assert m,pattern
    return unescape(re.sub('<[^>]+>','',m[1])).strip()


def schema(s,lang,slug):
    url=blog_url(lang,slug); blog=blog_url(lang); home=f'{HOST}/{lang}/'; name=NAMES[lang]; tag=TAGS[lang]
    # The official product site's brand is the editorial publisher; the posts
    # do not contain an individual byline, so do not infer a personal writer.
    org={'@type':'Organization','@id':HOST+'/#publisher','name':'BrowSync','alternateName':'同览','url':HOST+'/',
         'logo':{'@type':'ImageObject','url':ICON,'width':512,'height':512}}
    heading=scalar(s,r'<h1>(.*?)</h1>'); desc=meta(s,'name="description"')
    breadcrumbs=[{'@type':'ListItem','position':1,'name':name,'item':home},
                 {'@type':'ListItem','position':2,'name':BLOG_NAMES[lang],'item':blog}]
    if slug:
        published=scalar(s,r'<time\s+datetime="([\d-]+)"')
        date.fromisoformat(published)
        breadcrumbs.append({'@type':'ListItem','position':3,'name':heading,'item':url})
        body={'@type':'BlogPosting','@id':url+'#article','url':url,'headline':heading,'description':desc,'inLanguage':tag,
              'datePublished':published,'author':{'@type':'Organization','@id':org['@id'],'name':org['name'],'url':org['url']},'publisher':{'@id':org['@id']},
              'mainEntityOfPage':{'@type':'WebPage','@id':url},'isPartOf':{'@type':'Blog','@id':blog+'#blog','url':blog,'name':name+' '+BLOG_NAMES[lang]}}
        nodes=[org,body]
    else:
        posts=[]
        for href,title in re.findall(r'<h2><a href="(/blog/[^\"]+/[^\"]+/)">([^<]+)</a></h2>',s):
            assert (ROOT/href.lstrip('/')/'index.html').is_file(),href
            posts.append({'@type':'ListItem','position':len(posts)+1,'url':HOST+href,'name':unescape(title)})
        assert posts
        page={'@type':'CollectionPage','@id':url+'#page','url':url,'name':name+' '+BLOG_NAMES[lang],'description':desc,'inLanguage':tag,'mainEntity':{'@id':blog+'#posts'},'about':{'@id':blog+'#blog'},'breadcrumb':{'@id':url+'#breadcrumb'}}
        collection={'@type':'Blog','@id':blog+'#blog','url':blog,'name':name+' '+BLOG_NAMES[lang],'description':desc,'inLanguage':tag,'publisher':{'@id':org['@id']},'blogPost':[{'@id':p['url']+'#article'} for p in posts]}
        listing={'@type':'ItemList','@id':blog+'#posts','itemListElement':posts}
        nodes=[org,page,collection,listing]
    nodes.append({'@type':'BreadcrumbList','@id':url+'#breadcrumb','itemListElement':breadcrumbs})
    return {'@context':'https://schema.org','@graph':nodes}


def normalize(s,path):
    lang,slug=route_for(path);url=blog_url(lang,slug)
    original=s.split('</head>',1)[1]
    canonical=re.findall(r'<link rel="canonical" href="([^"]+)">',s)
    assert canonical==[url],(path,canonical,url)
    # Existing Open Graph summaries already contain product-specific search intent.
    # Reuse them as short SEO descriptions instead of generic story subtitles.
    desc=meta(s,'property="og:description"') or meta(s,'name="description"')
    assert desc and len(desc)<170,path
    s=putmeta(s,'name="description"',desc)
    s=putmeta(s,'name="twitter:description"',desc)
    s=putmeta(s,'property="og:description"',desc)
    s=putmeta(s,'property="og:type"','article' if slug else 'website')
    s=putmeta(s,'property="og:site_name"',NAMES[lang])
    s=putmeta(s,'property="og:url"',url)
    s=putmeta(s,'property="og:locale"',LOCALES[lang])
    for attr,value in [('property="og:image"',ICON),('property="og:image:type"','image/jpeg'),('property="og:image:width"','512'),('property="og:image:height"','512'),('property="og:image:alt"',NAMES[lang]),('name="twitter:card"','summary'),('name="twitter:image"',ICON),('name="twitter:image:alt"',NAMES[lang])]:
        s=putmeta(s,attr,value)
    if slug:
        published=scalar(s,r'<time\s+datetime="([\d-]+)"')
        s=putmeta(s,'property="article:published_time"',published)
    # Reciprocal language tags derive from files, not guessed locales.
    s=re.sub(r'<link rel="alternate" hreflang="[^\"]+" href="[^\"]+">\n?','',s)
    alternates=''.join(f'<link rel="alternate" hreflang="{tag}" href="{href}">\n' for tag,href in url_set(slug).items())
    s=s.replace(f'<link rel="canonical" href="{url}">\n',f'<link rel="canonical" href="{url}">\n'+alternates)
    # Managed, idempotent schema only. Preserve any other page data.
    s=re.sub(r'  <script type="application/ld\+json" id="blog-schema">.*?</script>\n','',s,flags=re.S)
    data=json.dumps(schema(s,lang,slug),ensure_ascii=False,indent=2).replace('</','<\\/')
    s=s.replace('</head>',f'  <script type="application/ld+json" id="blog-schema">\n{data}\n  </script>\n</head>',1)
    assert s.split('</head>',1)[1]==original,'SEO must never change visible UI'
    return s


def update_sitemap(check=False):
    path=ROOT/'sitemap.xml';s=path.read_text();old=s
    existing={}
    pattern=r'  <url>\s*<loc>(https://browsync\.ct106\.com/blog/[^<]+)</loc>.*?</url>\n'
    for m in re.finditer(pattern,s,re.S):
        last=re.search(r'<lastmod>([^<]+)</lastmod>',m[0]);existing[m[1]]=last[1] if last else ''
    s=re.sub(pattern,'',s,flags=re.S)
    rows=[]
    for lang in TAGS:
        pages=sorted((ROOT/'blog'/lang).glob('*/index.html'))
        dates={p:scalar(p.read_text(),r'<time\s+datetime="([\d-]+)"') for p in pages}
        for p in [ROOT/'blog'/lang/'index.html']+pages:
            _,slug=route_for(p);url=blog_url(lang,slug)
            actual=max([LAST_METADATA_REVISION,existing.get(url,''),*(dates.values() if not slug else [dates[p]])])
            date.fromisoformat(actual)
            row=f'  <url>\n    <loc>{url}</loc>\n    <lastmod>{actual}</lastmod>\n'
            row+=''.join(f'    <xhtml:link rel="alternate" hreflang="{tag}" href="{href}" />\n' for tag,href in url_set(slug).items())
            rows.append(row+'  </url>\n')
    s=s.replace('</urlset>',''.join(rows)+'</urlset>');tree=ET.fromstring(s)
    locs=[el.text for el in tree.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(set(locs))==len(locs)
    if check:assert s==old,'Regenerate blog sitemap'
    elif s!=old:path.write_text(s)
