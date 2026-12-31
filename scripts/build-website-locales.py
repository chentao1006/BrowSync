#!/usr/bin/env python3
"""Generate and validate BrowSync's static homepage translations without dependencies."""
import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import runpy
from share_metadata import normalize

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://browsync.ct106.com'
BADGES = runpy.run_path(str(ROOT/'scripts/website-copy/store-badges.py'))
LANGS = {'zh': ('zh-CN', 'zh_CN', '简体中文'), 'en': ('en', 'en_US', 'English'),
         'de': ('de', 'de_DE', 'Deutsch'), 'es': ('es', 'es_ES', 'Español'),
         'fr': ('fr', 'fr_FR', 'Français'), 'it': ('it', 'it_IT', 'Italiano'),
         'ja': ('ja', 'ja_JP', '日本語'), 'ko': ('ko', 'ko_KR', '한국어')}
URLS = {lang: '/' if lang == 'zh' else f'/{lang}/' for lang in LANGS}
GROUPS = [
    'nav.features nav.browsers nav.plans nav.download guide lang previous next close screenshot',
    'hero.eyebrow hero.title hero.lead',
    *[f'feat{i}.title feat{i}.desc' for i in (1, 2, 3, 4, 6, 7)],
    'browsers.title browsers.desc browsers.customTitle browsers.customDesc',
    'plans.title plans.desc plans.axis.title plans.axis.desc',
    *[f'plans.row{i}.title plans.row{i}.desc plans.free.f{i} plans.pro.f{i}' for i in range(1, 7)],
    'plans.free.kicker plans.free.title plans.free.summary',
    'plans.pro.badge plans.pro.kicker plans.pro.title plans.pro.summary',
    'install.title footer.copy footer.github footer.readme footer.privacy appStore.alt',
    'workflow.title workflow.bookmarks workflow.routing workflow.firefox',
]
GROUPS = [g.split() for g in GROUPS]
CSS = '''
    /* Localized homepage switcher */
    .controls .website-languages { position: relative; }
    .website-languages summary { display: flex; align-items: center; gap: .35em; list-style: none; white-space: nowrap; cursor: pointer; }
    .website-languages summary::-webkit-details-marker { display: none; }
    .website-languages summary::marker { content: ""; }
    .website-languages summary .language-globe { flex: none; }
    .website-languages [role="navigation"] {
      position: absolute; right: 0; top: calc(100% + 8px); z-index: 10;
      display: grid; min-width: 130px; padding: 4px;
      background: var(--bg); color: var(--text);
      border: 1px solid var(--border); border-radius: 8px;
      box-shadow: 0 8px 22px #0003;
    }
    .website-languages [role="navigation"] a { padding: 6px 10px; border-radius: 4px; }
    .website-languages [role="navigation"] a:hover,
    .website-languages [aria-current="page"] { background: var(--border); }
    main, footer { overflow-wrap: anywhere; }
    @media (max-width: 420px) {
      .controls { gap: 5px; }
      .controls .toggle-btn { padding: 6px 8px; }
    }
'''

def english_or_chinese(lang):
    return dict(guide='使用指南' if lang == 'zh' else 'Guides',
                lang='语言' if lang == 'zh' else 'Language')

def catalog(lang):
    lines = (ROOT/f'scripts/website-copy/{lang}.locale').read_text().splitlines()
    assert len(lines) == len(GROUPS), lang
    copy = {}
    for keys, line in zip(GROUPS, lines):
        values = line.split('|')
        assert len(keys) == len(values) and all(values), (lang, keys, values)
        copy.update(zip(keys, values))
    copy.update(brand='BrowSync', **{'features.title': copy['nav.features'], 'hero.cta': copy['nav.download']})
    return copy

def sub(pattern, result, page, flags=0):
    updated, count = re.subn(pattern, lambda _: result, page, count=1, flags=flags)
    assert count == 1, pattern
    return updated

def clean(page):
    page = re.sub(r'      // Only redirect if.*?\n    \}\)\(\);',
                  '    })();', page, count=1, flags=re.S)
    page = re.sub(r'    var copy = \{.*?(?=    // Auto theme sync)', '', page, count=1, flags=re.S)
    return page

def shared(page, lang, copy):
    page = re.sub(r'^  <link rel="alternate" hreflang=.*\n', '', page, flags=re.M)
    alternates = ''.join(f'\n  <link rel="alternate" hreflang="{value[0]}" href="{HOST}{URLS[code]}">'
                         for code, value in LANGS.items())
    alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{HOST}/">'
    page = re.sub(r'(<link rel="canonical"[^>]+>)', lambda m: m[1] + alternates, page, count=1)
    page = re.sub(r'^  <meta property="og:locale:alternate".*\n', '', page, flags=re.M)
    page = re.sub(r'(<meta property="og:locale"[^>]+>)', lambda m: m[1] + ''.join(
        f'\n  <meta property="og:locale:alternate" content="{value[1]}">' for code, value in LANGS.items() if code != lang), page, count=1)
    page = re.sub(r'^  <script defer src="/assets/website-language\.js(?:\?v=[^"]*)?"></script>\n', '', page, flags=re.M)
    page = page.replace('</head>', '  <script defer src="/assets/website-language.js?v=20261231-manual-v2"></script>\n</head>')
    page = re.sub(r'\n    /\* Localized homepage switcher \*/.*?(?=  </style>)', '', page, flags=re.S)
    page = page.replace('  </style>', CSS + '  </style>', 1)
    links = ''.join(f'\n            <a href="{"/zh/" if code == "zh" else URLS[code]}" data-website-language="{code}"'
                    f' lang="{tag}" hreflang="{tag}"' + (' aria-current="page"' if code == lang else '') +
                    f'>{native}</a>' for code, (tag, _, native) in LANGS.items())
    # Retain the nav/brand and expose native names via real links, also without JS.
    story_label = {'en':'Stories','zh':'文章','zh-hans':'文章','zh-hant':'文章','de':'Artikel','es':'Artículos','fr':'Articles','it':'Articoli','ja':'読みもの','ko':'스토리','pt-br':'Artigos'}[lang]
    story_lang = 'zh' if lang == 'zh' else 'en'
    story_tag = 'zh-Hans' if story_lang == 'zh' else 'en'
    controls = f'''      <div class="controls">
        <a class="toggle-btn" href="/guides/{lang}/">{copy['guide']}</a>
        <a class="toggle-btn" href="/blog/{story_lang}/" hreflang="{story_tag}">{story_label}</a>
        <details class="website-languages">
          <summary class="toggle-btn" aria-label="{copy['lang']}"><svg class="language-globe" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>{LANGS[lang][2]}</summary>
          <div role="navigation" aria-label="{copy['lang']}">{links}
          </div>
        </details>
      </div>'''
    original = r'      <div class="controls">.*?</a>\n      </div>'
    generated = r'      <div class="controls">.*?</details>\n      </div>'
    page = sub(generated if 'class="website-languages"' in page else original, controls, page, re.S)
    return page

def translate(page, lang, copy):
    tag, locale, _ = LANGS[lang]
    url = HOST + URLS[lang]
    title = f"{copy['hero.title']} - BrowSync"
    lead = copy['hero.lead']
    page = page.replace('<html lang="en"', f'<html lang="{tag}"', 1)
    page = page.replace(HOST + '/en/','__BROWSYNC_CANONICAL__')
    page = page.replace('href="/en/', f'href="{URLS[lang]}')
    page = page.replace('__BROWSYNC_CANONICAL__', url)
    page = page.replace(f'href="/{lang}/sync-safari-chrome-bookmarks/"', f'href="/guides/{lang}/sync-safari-chrome-bookmarks/"')
    page = page.replace('/guides/en/', f'/guides/{lang}/')
    for selector in ('name="description"', 'property="og:description"', 'name="twitter:description"',
                     'property="og:title"', 'name="twitter:title"', 'property="og:locale"'):
        value = locale if selector.endswith('og:locale"') else title if 'title' in selector else lead
        page = sub(fr'<meta {selector} content="[^"]*">', f'<meta {selector} content="{html.escape(value)}">', page)
    page = sub(r'<title>[^<]+</title>', f'<title>{html.escape(title)}</title>', page)
    def schema(match):
        obj = json.loads(match[2])
        obj.update(inLanguage=tag, description=lead, url=url,
                   alternateName=[copy['hero.title']],
                   featureList='; '.join(copy[f'feat{i}.title'] for i in (1, 2, 3, 4, 6, 7)))
        return f'{match[1]}\n{json.dumps(obj, ensure_ascii=False, indent=2)}\n  </script>'
    page = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', schema, page, flags=re.S)
    seen = set()
    def translate_node(match):
        key = match[2]
        assert key in copy, (lang, key)
        seen.add(key)
        return match[1] + html.escape(copy[key], quote=False)
    page = re.sub(r'(?m)^[ \t]+$', '', re.sub(r'(<!--.*?-->)', '', page, flags=re.S)) # No untranslated commented install UI.
    page = re.sub(r'(<[^>]+data-i18n="([^"]+)"[^>]*>)\s*[^<]*', translate_node, page)
    assert seen == set(copy) - {'guide','lang','previous','next','close','screenshot','appStore.alt','hero.cta'}, (lang, set(copy) - seen)
    for english, token in (('Previous','previous'), ('Next','next'), ('Close','close')):
        page = page.replace(f'aria-label="{english}"', f'aria-label="{copy[token]}"')
    page = re.sub(r'(<img[^>]+data-app-store-badge[^>]+alt=")[^"]*(")',
                  lambda m: m[1] + html.escape(copy['appStore.alt']) + m[2], page)
    shot_labels = ['feat1.title','feat2.title','feat1.title','feat3.title','feat7.title','browsers.title','feat4.title','hero.eyebrow']
    page = re.sub(r'(src="screenshots/en/00000([1-8]).jpg" alt=")[^"]+(")',
                  lambda m: m[1] + html.escape(f"BrowSync · {copy['screenshot']} · {copy[shot_labels[int(m[2])-1]][2:].strip() if int(m[2]) < 8 else copy['hero.eyebrow']}") + m[3], page)
    page = page.replace('alt="Large Screenshot"', f'alt="{copy["screenshot"]}"').replace('alt="Logo"', 'alt="BrowSync"')
    page = page.replace('BrowSync - Cross-Browser Routing &amp; Sync Hub | Product Hunt', 'BrowSync | Product Hunt').replace('Featured on HiCyou', 'BrowSync | HiCyou').replace('title="Firefox Add-on"', 'title="Firefox Add-ons"')
    page = re.sub(r'(<a id="footer-readme-link" href=")README.md(")', rf'\g<1>/guides/{lang}/\2', page)
    firefox_labels = {'de':'Add-on für','es':'Complemento para','fr':'Extension pour','it':'Componente per','ja':'アドオンを入手','ko':'부가 기능 받기'}
    page = re.sub(r'(<span class="badge-label" data-firefox-label>)[^<]+', lambda m:m[1]+firefox_labels[lang], page)
    return page

def main():
    sources = {lang: clean((ROOT / ('index.html' if lang == 'zh' else 'en/index.html')).read_text())
               for lang in ('zh','en')}
    for lang in LANGS:
        if lang in sources:
            page = shared(sources[lang], lang, english_or_chinese(lang))
        else:
            copy = catalog(lang)
            page = shared(translate(sources['en'], lang, copy), lang, copy)
        out = ROOT / (URLS[lang].lstrip('/')+'index.html')
        out.parent.mkdir(exist_ok=True)
        page = BADGES['localize_badges'](page, lang)
        page = normalize(page, out.relative_to(ROOT))
        out.write_text(page)
        if lang == 'zh':
            # The fixed Chinese URL bypasses browser negotiation; root stays canonical.
            fixed = re.sub(r'href="(#.*?)"', r'href="/zh/\1"', page)
            fixed = fixed.replace('</title>', '</title>\n  <base href="/">', 1)
            alias = ROOT/'zh/index.html'
            alias.parent.mkdir(exist_ok=True)
            alias.write_text(fixed)
    sitemap = ROOT/'sitemap.xml'
    body = sitemap.read_text()
    pattern = r'  <url>\s*<loc>'+re.escape(HOST)+r'/(?:en/|de/|es/|fr/|it/|ja/|ko/)?</loc>.*?</url>\n'
    body = re.sub(pattern, '', body, flags=re.S)
    rows = ''
    for lang in LANGS:
        rows += f'  <url>\n    <loc>{HOST}{URLS[lang]}</loc>\n'
        for code,(tag,*_) in LANGS.items():
            rows += f'    <xhtml:link rel="alternate" hreflang="{tag}" href="{HOST}{URLS[code]}" />\n'
        rows += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{HOST}/" />\n  </url>\n'
    body = body.replace('xmlns:xhtml="http://www.w3.org/1999/xhtml">\n',
                        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+rows,1)
    ET.fromstring(body)
    sitemap.write_text(body)

if __name__ == '__main__':
    main()
