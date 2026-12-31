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

# Localized labels for a real-world example: one sample workspace, the same
# tabs, browser bookmarks and account state, and a URL routing rule.
COPY={
'en':('Project notes','Workspace','Signed in','Link rule','Shared tab','Bookmarks','Browser state','Planning','Design review','Release checklist'),
'zh':('项目笔记','工作空间','已登录','链接分流','共享标签页','书签同步','登录状态','项目计划','设计评审','发布清单'),
'de':('Projektnotizen','Arbeitsbereich','Angemeldet','Linkregel','Geteilter Tab','Lesezeichen','Anmeldestatus','Planung','Designprüfung','Release-Liste'),
'es':('Notas del proyecto','Espacio de trabajo','Sesión iniciada','Regla de enlace','Pestaña compartida','Marcadores','Sesión','Planificación','Revisión de diseño','Lista de publicación'),
'fr':('Notes du projet','Espace de travail','Connecté','Règle de lien','Onglet partagé','Favoris','Connexion','Planification','Revue de design','Liste de publication'),
'it':('Note del progetto','Area di lavoro','Accesso effettuato','Regola link','Scheda condivisa','Segnalibri','Sessione','Piano','Revisione design','Elenco pubblicazione'),
'ja':('プロジェクトノート','ワークスペース','ログイン済み','リンク振り分け','共有タブ','ブックマーク','ログイン状態','計画','デザインレビュー','リリースチェック'),
'ko':('프로젝트 노트','작업 공간','로그인됨','링크 규칙','공유 탭','북마크','로그인 상태','계획','디자인 검토','출시 목록'),
}

BOOKMARK='<svg viewBox="0 0 12 14" aria-hidden="true"><path d="M2 1h8v11L6 9l-4 3V1Z" fill="currentColor"/></svg>'
CHAIN='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="m7 5 1.8-1.8a3 3 0 0 1 4.2 4.2L11 9.4M9 11l-1.8 1.8A3 3 0 0 1 3 8.6L5 6.6M6 10l4-4"/></svg>'
LOCK='<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><rect x="3" y="6" width="8" height="6" rx="1.5"/><path d="M5 6V4a2 2 0 0 1 4 0v2"/></svg>'
DOC='<svg viewBox="0 0 14 16" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><rect x="2" y="1" width="10" height="14" rx="2"/><path d="M4.5 5h5M4.5 8h5M4.5 11h3"/></svg>'

def illustrate(locale):
    notes,workspace,signed,route,shared,bookmarks,state,planning,review,release=map(escape,COPY[locale])
    aria=f'{LABELS[locale][0]} {shared}; {bookmarks}; {state}; {route}.'
    def chrome_window(name,icon,kind,full=True):
        bookmarks_bar=''.join(f'<span>{BOOKMARK}{title}</span>' for title in ('Apple','GitHub','MDN'))
        if kind=='chrome':bookmarks_bar+=f'<span class="demo-bookmark-hint">{bookmarks}</span>'
        rows=''.join(f'<div class="demo-doc">{DOC}<span>{title}</span></div>' for title in (planning,review,release))
        titlebar=f'<div class="demo-titlebar"><span class="demo-traffic" aria-hidden="true"><i></i><i></i><i></i></span><span class="demo-browser-brand"><img src="/assets/browser-icons/{icon}" alt="" width="18" height="18">{name}</span><span class="demo-tab">{DOC}<span>{notes}</span>{CHAIN}</span></div>'
        if not full:return f'<div class="demo-browser demo-{kind}">{titlebar}</div>'
        return f'''<div class="demo-browser demo-{kind}">
                  {titlebar}
                  <div class="demo-toolbar"><span class="demo-nav-icons" aria-hidden="true">‹ ›</span><span class="demo-address">{LOCK}<span>work.example.com</span></span><span class="demo-more" aria-hidden="true">•••</span></div>
                  <div class="demo-bookmarks" title="{bookmarks}">{bookmarks_bar}</div>
                  <div class="demo-site">
                    <div class="demo-site-head"><span class="demo-site-brand"><span class="demo-site-logo">W</span><span>{workspace}</span></span><span class="demo-profile" title="{state}"><span class="demo-avatar">A</span><span><b>Alex</b><small>{signed}</small></span></span></div>
                    <div class="demo-site-body"><strong>{notes}</strong><div class="demo-docs">{rows}</div></div>
                  </div>
                </div>'''
    return f'''<figure class="sync-illustration browser-scene" role="img" aria-label="{escape(aria,quote=True)}">
          <div class="browser-scene-stack">
            {chrome_window('Firefox','firefox.png','firefox',False)}
            {chrome_window('Safari','safari.svg','safari')}
            <span class="demo-shared-label">{CHAIN}{shared}</span>
            {chrome_window('Chrome','chrome.svg','chrome')}
          </div>
          <div class="demo-route"><img src="/assets/browsync-icon-96.png" width="32" height="32" alt=""><span class="demo-route-label">{route}</span><code>work.example.com</code><span class="demo-route-arrow" aria-hidden="true">→</span><span class="demo-route-browser"><img src="/assets/browser-icons/chrome.svg" width="20" height="20" alt="">Chrome</span></div>
        </figure>'''

def localize(page,locale):
    markup=illustrate(locale)
    # First-time migration: remove old correlation art and move the existing
    # carousel verbatim to an independent full-width section before plan cards.
    if not re.search(r'class="sync-illustration(?: [^"]*)?"',page):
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
        page,n=re.subn(r'<figure class="sync-illustration[^"]*".*?</figure>',lambda _:markup,page,count=1,flags=re.S)
        assert n==1,locale
        page,n=re.subn(r'(<h2 id="app-preview-title">).*?(</h2>)',lambda m:m[1]+escape(LABELS[locale][1])+m[2],page,count=1,flags=re.S)
        assert n==1,locale
    return page
