"""Localized blog labels and links, shared by homepage and static guide generation."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
LABELS={'zh':'博客','en':'Blog','de':'Blog','es':'Blog','fr':'Blog','it':'Blog','ja':'ブログ','ko':'블로그'}

def blog_link(lang):
    dest='zh' if lang=='zh' else 'en'
    tag='zh-Hans' if dest=='zh' else 'en'
    return f'<a href="/blog/{dest}/" hreflang="{tag}">{LABELS[lang]}</a>'

def update_navigation(check=False):
    pages=[(ROOT/'index.html','zh')]+[(ROOT/lang/'index.html',lang) for lang in LABELS]
    guides=[(p,p.relative_to(ROOT).parts[1]) for p in (ROOT/'guides').rglob('index.html')]+[(ROOT/'en/sync-safari-chrome-bookmarks/index.html','en')]
    for path,lang in pages+guides:
        s=path.read_text(); link=blog_link(lang)
        if path.parent==ROOT or path.parent.parent==ROOT:
            old=r'<a class="toggle-btn" href="/blog/[^\"]+/" hreflang="[^\"]+">[^<]+</a>'
            new,n=re.subn(old,link.replace('<a ','<a class="toggle-btn" ',1),s);assert n==1,path
        else:
            def nav(m):
                body=re.sub(r'<a href="/blog/[^\"]+/"[^>]*>[^<]*</a>','',m[1]);return m[0].replace(m[1],body+link)
            new,n=re.subn(r'<nav class="nav-links site-links">(.*?)</nav>',nav,s,count=1,flags=re.S);assert n==1,path
        if check: assert s==new,path
        elif s!=new: path.write_text(new)
    return len(pages+guides)
