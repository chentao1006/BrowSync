"""Static download badges using the website's existing store artwork.

Only CTA anchors are replaced; links inside prose remain ordinary inline links.
Run as a standalone script or call normalize_all() from a page generator.
"""
from html import escape, unescape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
LANGS = ('en', 'zh', 'de', 'es', 'fr', 'it', 'ja', 'ko')
MARKETING = '/BrowSync/Resources/Marketing/'
FIREFOX_ICON = '/ChromiumExtension/icons/firefox.png'
FIREFOX_LABEL = {
    'en': 'Get the Add-on for', 'zh': '获取扩展', 'de': 'Add-on für',
    'es': 'Complemento para', 'fr': 'Extension pour', 'it': 'Componente per',
    'ja': 'アドオンを入手', 'ko': '부가 기능 받기',
}
ANCHOR = re.compile(r'<a\b(?P<attrs>[^>]*)>(?P<body>.*?)</a>', re.S | re.I)
HREF = re.compile(r'\bhref="([^"]+)"')
CLASS = re.compile(r'\bclass="([^"]+)"')

def store(url):
    if 'apps.apple.com/' in url and 'id6784604835' in url:
        return 'mac'
    if ('chromewebstore.google.com/' in url or 'chrome.google.com/webstore/' in url) and 'nahmlhblgjnkkcmaiicngaepeepofpkh' in url:
        return 'chrome'
    if 'addons.mozilla.org/' in url and '/addon/brow-sync/' in url:
        return 'firefox'
    return None

def badge(url, label, lang):
    label = escape(unescape(label), quote=True)
    url = escape(unescape(url), quote=True)
    which = store(url)
    if which == 'mac':
        art = MARKETING + 'download-on-app-store-' + ('zh' if lang == 'zh' else 'en') + '.svg'
        return f'<a href="{url}" class="store-badge app-store-badge" aria-label="{label}"><img src="{art}" alt="{label}"></a>'
    if which == 'chrome':
        localized = ' chrome-store-localized' if lang == 'zh' else ''
        caption = '<span class="store-local-label" aria-hidden="true">安装 Chrome 扩展</span>' if lang == 'zh' else ''
        return f'<a href="{url}" class="extension-badge chrome-store{localized}" aria-label="{label}"><img src="{MARKETING}chrome-web-store-badge.png" alt="{label}" width="206" height="58">{caption}</a>'
    if which == 'firefox':
        return f'<a href="{url}" class="extension-badge firefox-store" aria-label="{label}"><img src="{FIREFOX_ICON}" alt="" width="28" height="28"><span><span class="badge-label">{FIREFOX_LABEL[lang]}</span><span class="badge-name">Firefox</span></span></a>'
    raise ValueError(url)

def normalize_page(path):
    lang = path.relative_to(ROOT).parts[1 if path.relative_to(ROOT).parts[0] in ('guides', 'blog') else 0]
    if lang not in LANGS: return 0
    s = path.read_text()
    blog = path.relative_to(ROOT).parts[0] == 'blog'
    count = 0
    def replace(m):
        nonlocal count
        href = HREF.search(m['attrs'])
        if not href or not store(href[1]): return m[0]
        cls = CLASS.search(m['attrs'])
        classes = set(cls[1].split()) if cls else set()
        if 'store-badge' in classes or 'extension-badge' in classes: return m[0]
        if not blog and not classes.intersection({'btn-primary', 'btn-secondary'}): return m[0]
        label = re.sub('<[^>]+>', '', m['body']).strip()
        if not label: return m[0]
        count += 1
        return badge(href[1], label, lang)
    out = ANCHOR.sub(replace, s)
    if out != s: path.write_text(out)
    return count

def normalize_all():
    files = list((ROOT/'guides').rglob('index.html')) + list((ROOT/'blog').rglob('index.html'))
    files += [p for l in LANGS for p in (ROOT/l).glob('*/index.html')]
    return sum(normalize_page(p) for p in sorted(set(files)))

if __name__ == '__main__':
    print(f'Converted {normalize_all()} store CTAs to existing homepage badges.')
