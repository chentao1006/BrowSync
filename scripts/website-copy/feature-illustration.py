"""Shared, localized diagram for the bookmark-sync feature (not a fake UI)."""
import re
from html import escape

LABELS={
'en':('The same bookmarks in Safari, Chrome, and Firefox, synchronized with BrowSync on one Mac. Illustration.','See BrowSync in action',''),
'zh':('同一台 Mac 上，Safari、Chrome 和 Firefox 中的相同书签通过同览同步。功能示意图。','应用实拍',''),
'de':('Dieselben Lesezeichen in Safari, Chrome und Firefox, auf einem Mac mit BrowSync synchronisiert. Illustration.','BrowSync in Aktion',''),
'es':('Los mismos marcadores en Safari, Chrome y Firefox, sincronizados con BrowSync en un Mac. Ilustración.','BrowSync en acción',''),
'fr':('Les mêmes favoris dans Safari, Chrome et Firefox, synchronisés avec BrowSync sur un Mac. Illustration.','BrowSync en action',''),
'it':('Gli stessi segnalibri in Safari, Chrome e Firefox, sincronizzati con BrowSync su un Mac. Illustrazione.','BrowSync in azione',''),
'ja':('同じ Mac 上の Safari、Chrome、Firefox のブックマークを BrowSync で同期するイメージ。','BrowSync の実際の画面',''),
'ko':('한 Mac에서 BrowSync로 Safari, Chrome, Firefox의 동일한 북마크를 동기화하는 기능의 예시.','BrowSync 실제 화면',''),
}

def illustrate(locale):
    aria,_,_=LABELS[locale]
    # Each of the three lists intentionally presents the exact same public sample
    # sites. This is a capability diagram: it displays neither a live connection
    # status nor a plan entitlement, and is not presented as an app screenshot.
    cards=[]
    for name,icon in (('Safari','safari.svg'),('Chrome','chrome.svg'),('Firefox','firefox.png')):
        rows=''.join(f'<span class="sync-bookmark"><svg viewBox="0 0 12 14" fill="none" aria-hidden="true"><path d="M2 1h8v11L6 9l-4 3V1Z" fill="currentColor"/></svg>{title}</span>' for title in ('Apple','GitHub','MDN'))
        cards.append(f'<div class="sync-browser"><div class="sync-browser-label"><img src="/assets/browser-icons/{icon}" width="44" height="44" alt="">{name}</div><div class="sync-bookmarks">{rows}</div></div>')
    return f'''<figure class="sync-illustration" role="img" aria-label="{escape(aria,quote=True)}">
          <div class="sync-hub"><img src="/assets/browsync-icon-96.png" alt="" width="70" height="70"></div>
          <svg class="sync-connections" viewBox="0 0 480 104" preserveAspectRatio="none" aria-hidden="true">
            <defs><linearGradient id="sync-link-gradient" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#68a1fc"/><stop offset="1" stop-color="#9a85e9"/></linearGradient><marker id="sync-link-tip" markerWidth="5" markerHeight="5" refX="2.5" refY="2.5" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0.5 0.5 4 2.5 0.5 4.5" fill="none" stroke="#7e9de8" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
            <g fill="none" stroke="url(#sync-link-gradient)" stroke-width="2.4" stroke-linecap="round" marker-start="url(#sync-link-tip)" marker-end="url(#sync-link-tip)">
              <path d="M207 11 C201 54 81 37 81 92"/>
              <path d="M240 17 V92" stroke="#849df0"/>
              <path d="M273 11 C279 54 399 37 399 92"/>
            </g>
          </svg>
          <div class="sync-browser-grid">{"".join(cards)}</div>
        </figure>'''

def localize(page,locale):
    markup=illustrate(locale)
    # First-time migration: remove old correlation art and move the existing
    # carousel verbatim to an independent full-width section before plan cards.
    if 'class="sync-illustration"' not in page:
        pattern=r'(<div class="hero-visuals">)\s*<div class="browser-correlation">.*?</div>\s*(<div class="promo-img">.*?<div class="carousel-dots" id="carousel-dots"></div>\s*</div>)\s*(</div>\s*</section>)'
        match=re.search(pattern,page,re.S)
        assert match,locale
        carousel=match[2]
        page=page[:match.start()]+match[1]+'\n        '+markup+'\n      '+match[3]+page[match.end():]
        _,title,_=LABELS[locale]
        section=f'''<section id="app-preview" class="screenshot-showcase" aria-labelledby="app-preview-title">
          <h2 id="app-preview-title">{escape(title)}</h2>
          {carousel}
        </section>
        '''
        page,n=re.subn(r'(?=<div id="plans" class="bento-card card-full")',lambda _:section,page,count=1)
        assert n==1,locale
    else:
        page,n=re.subn(r'<figure class="sync-illustration".*?</figure>',lambda _:markup,page,count=1,flags=re.S)
        assert n==1,locale
        page,n=re.subn(r'(<h2 id="app-preview-title">).*?(</h2>)',lambda m:m[1]+escape(LABELS[locale][1])+m[2],page,count=1,flags=re.S)
        assert n==1,locale
    return page
