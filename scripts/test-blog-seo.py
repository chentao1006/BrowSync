#!/usr/bin/env python3
"""Check every canonical blog page locally or on the deployed site (--live)."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from datetime import date
import json,re,runpy,subprocess,sys,time,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
SEO=runpy.run_path(str(ROOT/'scripts/website-copy/blog-seo.py'))
HOST=SEO['HOST'];ICON=SEO['ICON'];TAGS=SEO['TAGS'];LIVE='--live' in sys.argv
STAMP=str(int(time.time()))
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml'}

def read(url,path):
    if not LIVE:return path.read_text()
    return subprocess.check_output(['curl','-fsSL','-A','Mozilla/5.0','--max-time','20',url+'?blog-seo='+STAMP],text=True)

class Head(HTMLParser):
    def __init__(self,html):
        super().__init__();self.lang=None;self.meta={};self.links=[];self.feed(html.split('</head>',1)[0])
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html':self.lang=a.get('lang')
        if tag=='meta':
            k=a.get('name') or a.get('property')
            if k:
                # OG locale alternates can legitimately occur more than once.
                if k!='og:locale:alternate':assert k not in self.meta,k
                self.meta[k]=a.get('content')
        if tag=='link':self.links.append(a)

if __name__=='__main__':
    sitemap=ET.fromstring(read(HOST+'/sitemap.xml',ROOT/'sitemap.xml'))
    urls={el.find('s:loc',NS).text:el for el in sitemap.findall('s:url',NS)}
    robots=read(HOST+'/robots.txt',ROOT/'robots.txt')
    assert 'Allow: /' in robots and 'Disallow: /blog' not in robots and HOST+'/sitemap.xml' in robots
    pages=sorted((ROOT/'blog').rglob('index.html'));seen_titles=set();seen_desc=set()
    n=0
    for path in pages:
        lang,slug=SEO['route_for'](path);url=SEO['blog_url'](lang,slug);s=read(url,path);h=Head(s)
        assert h.lang==TAGS[lang],url
        assert [l['href'] for l in h.links if l.get('rel')=='canonical']==[url],url
        alternates={l['hreflang']:l['href'] for l in h.links if l.get('rel')=='alternate'}
        assert alternates==SEO['url_set'](slug),url
        title=unescape(re.search(r'<title>(.*?)</title>',s)[1]);assert title not in seen_titles;seen_titles.add(title)
        desc=h.meta['description'];assert desc and desc not in seen_desc and len(desc)<170;seen_desc.add(desc)
        assert h.meta['og:url']==url and h.meta['og:type']==('article' if slug else 'website'),url
        assert h.meta['og:title'] and h.meta['twitter:title'] and h.meta['og:description']==h.meta['twitter:description']==desc,url
        assert h.meta['og:locale']==SEO['LOCALES'][lang] and h.meta['og:site_name']==SEO['NAMES'][lang],url
        assert h.meta['og:image']==h.meta['twitter:image']==ICON and h.meta['og:image:width']==h.meta['og:image:height']=='512',url
        assert h.meta['og:image:alt'] and h.meta['twitter:image:alt'] and h.meta['twitter:card']=='summary',url
        assert 'noindex' not in h.meta.get('robots','').lower(),url
        graph=json.loads(re.search(r'<script type="application/ld\+json" id="blog-schema">(.*?)</script>',s,re.S)[1]);assert graph['@context']=='https://schema.org'
        types={node['@type']:node for node in graph['@graph']};heading=SEO['scalar'](s,r'<h1>(.*?)</h1>')
        crumb=types['BreadcrumbList']['itemListElement'];assert [c['position'] for c in crumb]==list(range(1,len(crumb)+1)) and crumb[-1]['item']==url
        assert types['Organization']['logo']['url']==ICON, url
        if slug:
            article=types['BlogPosting'];published=SEO['scalar'](s,r'<time\s+datetime="([\d-]+)"');date.fromisoformat(published)
            assert article['headline']==heading and article['datePublished']==published==h.meta['article:published_time'],url
            assert article['url']==url and article['inLanguage']==TAGS[lang] and article['description']==desc,url
            assert article['author']['name']==types['Organization']['name'] and article['publisher']['@id']==types['Organization']['@id'],url
            assert article['mainEntityOfPage']['@id']==url and len(crumb)==3,url
        else:
            assert {'Blog','CollectionPage','ItemList'}<=set(types) and 'BlogPosting' not in types and len(crumb)==2,url
            items=types['ItemList']['itemListElement'];visible=re.findall(r'<h2><a href="(/blog/[^\"]+/[^\"]+/)">([^<]+)</a></h2>',s)
            assert [(i['url'],i['name']) for i in items]==[(HOST+href,unescape(name)) for href,name in visible],url
            assert types['Blog']['url']==url and types['CollectionPage']['url']==url and types['Blog']['inLanguage']==TAGS[lang],url
        el=urls[url];assert {x.attrib['hreflang']:x.attrib['href'] for x in el.findall('x:link',NS)}==alternates,url
        date.fromisoformat(el.find('s:lastmod',NS).text)
        n+=1;print(('LIVE' if LIVE else 'LOCAL'),url,'PASS')
    expected_blog_urls={u for u in urls if u.startswith(HOST+'/blog/')};assert len(expected_blog_urls)==n
    if LIVE:
        data=subprocess.check_output(['curl','-fsSL','-A','Mozilla/5.0','--max-time','20',ICON]);assert data.startswith(b'\xff\xd8\xff')
    else: assert (ROOT/'assets/browsync-share-icon.jpg').read_bytes().startswith(b'\xff\xd8\xff')
    print(f'PASS: {n} canonical blog pages, all metadata, reciprocal alternates, genuine app image, structured data, robots and sitemap')
