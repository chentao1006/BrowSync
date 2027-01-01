#!/usr/bin/env python3
"""Update all static blog cards and article download sections; audit them with --check.

New post? Create its localized story and index card, supply its editorial summary
in website-copy/blog-summaries.py, then run this script. It preserves short SEO
metadata and source prose, and reuses the website's own localized badges.
"""
from pathlib import Path
from html import escape, unescape
import re, runpy, sys

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT/'blog'
SUMMARIES = runpy.run_path(str(ROOT/'scripts/website-copy/blog-summaries.py'))['SUMMARIES']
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

def update(path, content, check):
    content = re.sub(r"/blog/site\.css\?v=[^\"\s]+", "/blog/site.css?v=20270101-full-stories", content)
    if check:
        assert path.read_text() == content, f'Blog needs regeneration: {path.relative_to(ROOT)}'
    elif path.read_text() != content:
        path.write_text(content)

if __name__ == '__main__':
    check = '--check' in sys.argv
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
            card = rf'(<section class="story-card"><h2><a href="/blog/{lang}/{slug}/">.*?</a></h2>)<p(?: class="story-summary")?>.*?</p>'
            idx, count = re.subn(card, lambda m: m[1]+f'<p class="story-summary">{escape(summary)}</p>',idx,flags=re.S)
            assert count == 1, (lang,slug,count)
            s = path.read_text()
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
        update(idx_path,idx,check)
