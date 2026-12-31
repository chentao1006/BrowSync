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
# Use the exact official Apple artwork for the page locale. Chrome's official
# graphic is only available in English, so its localized name is outside the art.
MAC_LABEL = {
    'en': 'Download on the App Store', 'zh': '从 App Store 下载',
    'de': 'Im App Store laden', 'es': 'Descargar en el App Store',
    'fr': 'Télécharger dans l’App Store', 'it': 'Scarica su App Store',
    'ja': 'App Store からダウンロード', 'ko': 'App Store에서 다운로드',
}
CHROME_LABEL = {
    'en': 'Available in the Chrome Web Store', 'zh': '安装 Chrome 扩展',
    'de': 'Chrome-Erweiterung installieren', 'es': 'Instalar extensión de Chrome',
    'fr': 'Installer l’extension Chrome', 'it': 'Installa l’estensione Chrome',
    'ja': 'Chrome 拡張機能をインストール', 'ko': 'Chrome 확장 프로그램 설치',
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
        art = MARKETING + 'download-on-app-store-' + lang + '.svg'
        return f'<a href="{url}" class="store-badge app-store-badge" aria-label="{label}"><img src="{art}" alt="{label}"></a>'
    if which == 'chrome':
        localized = ' chrome-store-localized' if lang != 'en' else ''
        caption = f'<span class="store-local-label" aria-hidden="true">{escape(CHROME_LABEL[lang])}</span>' if lang != 'en' else ''
        return f'<a href="{url}" class="extension-badge chrome-store{localized}" aria-label="{label}"><img src="{MARKETING}chrome-web-store-badge.png" alt="{label}" width="206" height="58">{caption}</a>'
    if which == 'firefox':
        return f'<a href="{url}" class="extension-badge firefox-store" aria-label="{label}"><img src="{FIREFOX_ICON}" alt="" width="28" height="28"><span><span class="badge-label">{FIREFOX_LABEL[lang]}</span><span class="badge-name">Firefox</span></span></a>'
    raise ValueError(url)

def localize_badges(page, lang):
    """Localize existing badges as well as generated CTA anchors; keep link attributes."""
    def replace(m):
        h = HREF.search(m['attrs'])
        c = CLASS.search(m['attrs'])
        if not h or not c: return m[0]
        kind = store(h[1])
        if not kind: return m[0]
        classes = c[1].split()
        if kind == 'mac' and 'app-store-badge' in classes:
            return re.sub(r'download-on-app-store-[a-z]+\.svg',
                          f'download-on-app-store-{lang}.svg', m[0])
        if kind != 'chrome' or 'chrome-store' not in classes: return m[0]
        attrs = m['attrs']
        body = m['body']
        classes = [x for x in classes if x != 'chrome-store-localized']
        if lang != 'en': classes.append('chrome-store-localized')
        attrs = CLASS.sub('class="' + ' '.join(classes) + '"', attrs, count=1)
        label = escape(CHROME_LABEL[lang], quote=True)
        if 'aria-label=' in attrs:
            attrs = re.sub(r'aria-label="[^"]*"', lambda _: f'aria-label="{label}"', attrs, count=1)
        else:
            attrs += f' aria-label="{label}"'
        body = re.sub(r'\s*<span class="store-local-label"[^>]*>.*?</span>', '', body, flags=re.S)
        body = re.sub(r'(<img\b[^>]*?\balt=")[^"]*(")', lambda x:x[1]+label+x[2], body, count=1)
        if lang != 'en':
            body += f'<span class="store-local-label" aria-hidden="true">{label}</span>'
        return f'<a{attrs}>{body}</a>'
    return ANCHOR.sub(replace,page)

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
    out = localize_badges(ANCHOR.sub(replace, s), lang)
    if out != s: path.write_text(out)
    return count

def normalize_all():
    files = list((ROOT/'guides').rglob('index.html')) + list((ROOT/'blog').rglob('index.html'))
    files += [p for l in LANGS for p in (ROOT/l).glob('*/index.html')]
    return sum(normalize_page(p) for p in sorted(set(files)))

if __name__ == '__main__':
    print(f'Converted {normalize_all()} store CTAs to existing homepage badges.')
