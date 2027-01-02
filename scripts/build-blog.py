#!/usr/bin/env python3
"""Update all static blog cards and article download sections; audit them with --check.

New post? Create its localized story and index card, supply its editorial summary
in website-copy/blog-summaries.py and its publication date in DATES below, then run this script. It preserves short SEO
metadata and source prose, and reuses the website's own localized badges.
"""
from pathlib import Path
from html import escape, unescape
import re, runpy, sys

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT/'blog'
SUMMARIES = runpy.run_path(str(ROOT/'scripts/website-copy/blog-summaries.py'))['SUMMARIES']
SEO = runpy.run_path(str(ROOT/'scripts/website-copy/blog-seo.py'))
NAV = runpy.run_path(str(ROOT/'scripts/website-copy/blog-navigation.py'))
BADGES = runpy.run_path(str(ROOT/'scripts/website-copy/store-badges.py'))
CTA = {
    'zh': ('开始使用同览', '先从 Mac App Store 下载同览。使用 Chrome 或 Firefox 时，请同时安装对应浏览器扩展；Safari 扩展随 Mac 应用提供。', '获取 Firefox 扩展'),
    'en': ('Get BrowSync', 'Download BrowSync from the Mac App Store. If you use Chrome or Firefox, install the corresponding browser extension as well. The Safari extension comes with the Mac app.', 'Get the Add-on for Firefox'),
}

def download_html(lang):
    home = (ROOT/lang/'index.html').read_text()
    links = {}
    for match in BADGES['ANCHOR'].finditer(home):
        href = BADGES['HREF'].search(match['attrs'])
        if href and (kind := BADGES['store'](href[1])) and kind not in links:
            links[kind] = unescape(href[1])
    assert set(links) == {'mac','chrome','firefox'}, (lang, links.keys())
    title, text, firefox_label = CTA[lang]
    labels = (BADGES['MAC_LABEL'][lang], BADGES['CHROME_LABEL'][lang], firefox_label)
    buttons = ''.join(BADGES['badge'](links[k], label, lang) for k, label in zip(('mac','chrome','firefox'),labels))
    return f'<section class="story-download"><h2>{title}</h2><p>{text}</p><div class="story-download-badges">{buttons}</div></section>'

DATES = {'one-mac-two-browsers':'2026-12-21','bookmark-sync-with-a-safety-net':'2026-12-28','continue-reading-in-another-browser':'2027-01-01','sync-selected-websites':'2027-01-02'}

def date_html(slug, lang):
    from datetime import date
    day = date.fromisoformat(DATES[slug])
    display = (f'{day.year} 年 {day.month} 月 {day.day} 日' if lang=='zh' else f'{day:%B} {day.day}, {day.year}')
    return f'<p class="story-date"><time datetime="{day.isoformat()}">{display}</time></p>'

def style_page(s,lang,slug=None):
    brand, blog, home, guides, langlabel, language = ('同览','博客','首页','指南','语言','简体中文') if lang=='zh' else ('BrowSync','Blog','Home','Guides','Language','English')
    route = f'/blog/{{code}}/{slug+"/" if slug else ""}'
    # The language menu contains only real translations of the current page.
    globe='<svg class="language-globe" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>'
    links=''.join(f'<a href="{route.format(code=code)}" hreflang="{tag}" lang="{tag}"'+(' aria-current="page"' if code==lang else '')+f'>{label}</a>' for code,tag,label in [('zh','zh-Hans','简体中文'),('en','en','English')])
    menu=f'<details class="locale-menu"><summary class="toggle-btn" aria-label="{langlabel}">{globe}{language}</summary><div class="locale-panel" role="navigation" aria-label="{langlabel}">{links}</div></details>'
    # Retain the exact localized homepage store artwork.
    mac = BADGES['badge']('https://apps.apple.com/cn/app/id6784604835?mt=12' if lang=='zh' else 'https://apps.apple.com/app/id6784604835?mt=12', BADGES['MAC_LABEL'][lang],lang)
    nav=f'<header class="story-nav"><div class="story-shell"><a class="story-brand" href="/{lang}/"><img src="/assets/browsync-icon-96.png" alt="" width="32" height="32">{brand}</a><nav class="story-links" aria-label="{home}"><a href="/{lang}/">{home}</a><a href="/guides/{lang}/">{guides}</a><a aria-current="page" href="/blog/{lang}/">{blog}</a>{mac}</nav><div class="story-controls">{menu}</div></div></header>'
    s = re.sub(r'<header class="story-nav">.*?</header>',lambda _:nav,s,flags=re.S)
    s = re.sub(r'<p class="story-language">.*?</p>\s*','',s,flags=re.S)
    s = re.sub(r'<p class="story-kicker"><a class="story-eyebrow"[^>]*>.*?</a></p>\s*','',s,flags=re.S)
    s = re.sub(r'<p class="story-kicker"><time[^>]*>.*?</time></p>\s*','',s,flags=re.S)
    s = re.sub(r'<p class="story-date"><time[^>]*>.*?</time></p>\s*','',s,flags=re.S) if slug else s
    if lang=='zh':
        s=s.replace('BrowSync · 首页','同览 · 首页').replace('同览 BrowSync','同览')
        s=re.sub(r'(<title>.*?)BrowSync(.*?</title>)',r'\1同览\2',s)
        s=s.replace('浏览器实用文章','浏览器实用博客')
        s=re.sub(r'(?<=content=")BrowSync(?=[ |–])','同览',s)
    if slug:
        s = re.sub(r'<title>(.*?) \| (?:BrowSync|同览)</title>', lambda m:f'<title>{brand} | {m[1]}</title>',s,count=1)
        s = re.sub(r'<main class="story-content(?: story-article)?"><article>', '<main class="story-content story-article"><article>',s)
        s = re.sub(r'(<article>)\s*(<h1>)',lambda m:m[1]+date_html(slug,lang)+m[2],s,count=1)
    else:
        s = re.sub(r'<main class="story-content(?: story-index)?">','<main class="story-content story-index">',s)
        s = re.sub(r'<h1>[^<]*</h1>',f'<h1>{blog}</h1>',s,count=1)
        s = re.sub(r'<title>[^<]*</title>',f'<title>{brand} | {blog}</title>',s,count=1)
        s=s.replace('Browser Tips &amp; Stories','Browser Tips &amp; Blog')
    return s

def update(path, content, check):
    content = re.sub(r"/blog/site\.css\?v=[^\"\s]+", "/blog/site.css?v=20270101-blog-unified-v2", content)
    content = SEO['normalize'](content,path)
    if check:
        assert path.read_text() == content, f'Blog needs regeneration: {path.relative_to(ROOT)}'
    elif path.read_text() != content:
        path.write_text(content)

if __name__ == '__main__':
    check = '--check' in sys.argv
    assert NAV['update_navigation'](check)>0
    languages = {p.name for p in BLOG.iterdir() if p.is_dir()}
    assert languages == set(SUMMARIES) == set(CTA), 'Add localized summaries and download copy for every blog language'
    for lang in sorted(languages):
        base = BLOG/lang
        posts = {p.parent.name: p for p in base.glob('*/index.html')}
        assert posts.keys() == SUMMARIES[lang].keys(), f'Every post needs an editorial summary: {lang}'
        idx_path = base/'index.html'; idx = idx_path.read_text()
        for slug, path in posts.items():
            summary = SUMMARIES[lang][slug]
            n = len(re.findall(r'[\u3400-\u9fff]',summary)) if lang == 'zh' else len(summary.split())
            assert n >= (200 if lang == 'zh' else 150), (lang,slug,n)
            card = rf'<section class="story-card">(?:(?!</section>).)*?(<h2><a href="/blog/{lang}/{slug}/">.*?</a></h2>).*?</section>'
            idx, count = re.subn(card, lambda m: '<section class="story-card">'+date_html(slug,lang)+m[1]+f'<p class="story-summary">{escape(summary)}</p></section>',idx,flags=re.S)
            assert count == 1, (lang,slug,count)
            s = style_page(path.read_text(),lang,slug)
            s = re.sub(r'<section class="story-download">.*?</section>', '', s, flags=re.S)
            # Old post-related rows mixed a single store badge with ordinary links.
            # Keep the links but remove their download anchors before the dedicated final CTA.
            def clean_more(m):
                def clean(a):
                    href = BADGES['HREF'].search(a['attrs'])
                    return '' if href and BADGES['store'](href[1]) else a[0]
                return BADGES['ANCHOR'].sub(clean,m[0])
            s = re.sub(r'<div class="story-more">.*?</div>',clean_more,s,flags=re.S)
            assert s.count('</article></main>') == 1
            s = s.replace('</article></main>',download_html(lang)+'</article></main>')
            update(path,s,check)
            print(f'{lang}/{slug}: {n} '+('汉字' if lang=='zh' else 'words')+', 3 store badges')
        update(idx_path,style_page(idx,lang),check)

    SEO['update_sitemap'](check)
