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

SYNC_LABEL={'en':'Syncing','zh':'同步中','de':'Synchronisieren','es':'Sincronizando','fr':'Synchronisation','it':'Sincronizzazione','ja':'同期中','ko':'동기화 중'}
SYNC_ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.6 10a7.5 7.5 0 0 1 12.7-4.7L20 8M20 3.5V8h-4.5M19.4 14a7.5 7.5 0 0 1-12.7 4.7L4 16M4 20.5V16h4.5"/></svg>'

BOOKMARK='<svg viewBox="0 0 12 14" aria-hidden="true"><path d="M2 1h8v11L6 9l-4 3V1Z" fill="currentColor"/></svg>'
CHAIN='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="m7 5 1.8-1.8a3 3 0 0 1 4.2 4.2L11 9.4M9 11l-1.8 1.8A3 3 0 0 1 3 8.6L5 6.6M6 10l4-4"/></svg>'
LOCK='<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><rect x="3" y="6" width="8" height="6" rx="1.5"/><path d="M5 6V4a2 2 0 0 1 4 0v2"/></svg>'
DOC='<svg viewBox="0 0 14 16" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><rect x="2" y="1" width="10" height="14" rx="2"/><path d="M4.5 5h5M4.5 8h5M4.5 11h3"/></svg>'

def toolbar_icon(path,box='0 0 16 16'):
    return f'<svg viewBox="{box}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'

TRAFFIC='<span class="demo-traffic" aria-hidden="true"><i></i><i></i><i></i></span>'
BACK=toolbar_icon('<path d="m9.5 4-4 4 4 4"/>')
FORWARD=toolbar_icon('<path d="m6.5 4 4 4-4 4"/>')
RELOAD=toolbar_icon('<path d="M12.5 6.5A4.8 4.8 0 1 0 12 11M12.5 3.5v3.6H9"/>')
SIDEBAR=toolbar_icon('<rect x="2" y="3" width="12" height="10" rx="2"/><path d="M6 3v10M3.6 5h1M3.6 7h1"/>')
SHARE=toolbar_icon('<path d="M5 6H3.5v7h9V6H11M8 10V2M5.5 4.5 8 2l2.5 2.5"/>')
PLUS=toolbar_icon('<path d="M8 3v10M3 8h10"/>')
TABS=toolbar_icon('<rect x="3" y="5" width="9" height="9" rx="2"/><path d="M6 5V2h7a1 1 0 0 1 1 1v7h-2"/>')
MORE=toolbar_icon('<circle cx="8" cy="3.8" r=".7" fill="currentColor"/><circle cx="8" cy="8" r=".7" fill="currentColor"/><circle cx="8" cy="12.2" r=".7" fill="currentColor"/>')
MENU=toolbar_icon('<path d="M3 4h10M3 8h10M3 12h10"/>')
SHIELD=toolbar_icon('<path d="M8 2 13 4v4c0 3-2.5 5.5-5 6-2.5-.5-5-3-5-6V4l5-2Z"/>')
SLIDERS=toolbar_icon('<path d="M2 5h12M2 11h12"/><circle cx="6" cy="5" r="2" fill="var(--demo-field)"/><circle cx="10" cy="11" r="2" fill="var(--demo-field)"/>')
STAR=toolbar_icon('<path d="m8 2 1.8 3.9 4.2.5-3.1 3 .9 4.2L8 11.5l-3.8 2.1.9-4.2-3.1-3 4.2-.5L8 2Z"/>')
EXT=toolbar_icon('<path d="M3 3h4a2 2 0 0 1 4 0h2v4a2 2 0 0 0 0 4v2H3V9a2 2 0 0 0 0-4V3Z"/>')

def illustrate(locale):
    notes,workspace,signed,route,shared,bookmarks,state,planning,review,release=map(escape,COPY[locale])
    syncing=escape(SYNC_LABEL[locale])
    aria=f'{LABELS[locale][0]} {shared}; {bookmarks}; {state}; {route}.'
    def browser_window(name,icon,kind):
        bookmarks_bar=''.join(f'<span>{BOOKMARK}{title}</span>' for title in ('Apple','GitHub','MDN'))
        if kind=='chrome':bookmarks_bar+=f'<span class="demo-bookmark-hint">{bookmarks}</span>'
        bar=f'<div class="demo-bookmarks" title="{bookmarks}">{bookmarks_bar}</div>'
        rows=''.join(f'<div class="demo-doc">{DOC}<span>{title}</span></div>' for title in (planning,review,release))
        if kind=='safari':
            # Safari's separate tab layout: traffic lights, sidebar/navigation,
            # Smart Search field and window actions in ONE native toolbar.
            # Favorites bar precedes the independent rounded tab strip.
            toolbar=f'''<div class="demo-safari-toolbar">
                        {TRAFFIC}<span class="demo-native-controls">{SIDEBAR}{BACK}{FORWARD}</span>
                        <span class="demo-address safari-address"><span>{LOCK}work.example.com</span>{RELOAD}</span>
                        <span class="demo-native-controls safari-actions">{SHARE}{PLUS}{TABS}</span></div>'''
            tabs=f'''<div class="demo-safari-tabs"><span class="demo-safari-tab active">{DOC}<span>{notes}</span></span><span class="demo-safari-tab">{DOC}<span>{workspace}</span></span></div>'''
            native=toolbar+bar+tabs
        else:
            # Chrome and Firefox have independent tab/title bars above their
            # navigation toolbars. Their address fields and menus differ.
            tab=f'<span class="demo-tab">{DOC}<span>{notes}</span><i aria-hidden="true">×</i></span>'
            secondary=f'<span class="demo-secondary-tab">{DOC}<span>{workspace}</span><i aria-hidden="true">×</i></span>'
            titlebar=f'<div class="demo-titlebar">{TRAFFIC}{tab}{secondary}<span class="demo-native-controls">{PLUS}</span></div>'
            if kind=='chrome':
                address=f'<span class="demo-address chrome-address">{SLIDERS}<span>work.example.com</span>{STAR}</span>'
                actions=f'<span class="demo-native-controls">{EXT}{MORE}</span>'
            else:
                address=f'<span class="demo-address firefox-address">{SHIELD}{LOCK}<span>work.example.com</span>{STAR}</span>'
                actions=f'<span class="demo-native-controls">{EXT}{MENU}</span>'
            toolbar=f'<div class="demo-toolbar"><span class="demo-native-controls">{BACK}{FORWARD}{RELOAD}</span>{address}{actions}</div>'
            native=titlebar+toolbar+bar
        return f'''<div class="demo-browser demo-{kind}">
                  <img class="demo-browser-emblem" src="/assets/browser-icons/{icon}" alt="{name}" title="{name}" width="34" height="34">
                  <div class="demo-browser-frame">{native}
                  <div class="demo-site">
                    <div class="demo-site-head"><span class="demo-site-brand"><span class="demo-site-logo">W</span><span>{workspace}</span></span><span class="demo-profile" title="{state}"><span class="demo-avatar">A</span><span><b>Alex</b><small>{signed}</small></span></span></div>
                    <div class="demo-site-body"><strong>{notes}</strong><div class="demo-docs">{rows}</div></div>
                  </div></div>
                </div>'''
    return f'''<figure class="sync-illustration browser-scene" role="img" aria-label="{escape(aria,quote=True)}">
          <div class="browser-scene-stack">
            {browser_window('Firefox','firefox.png','firefox')}
            <span class="demo-sync-link demo-sync-upper" aria-hidden="true"><span class="demo-sync-disc">{SYNC_ICON}</span><span class="demo-sync-caption">{syncing}</span></span>
            {browser_window('Safari','safari.svg','safari')}
            <span class="demo-sync-link demo-sync-lower" aria-hidden="true"><span class="demo-sync-disc">{SYNC_ICON}</span></span>
            <span class="demo-shared-label">{CHAIN}{shared}</span>
            {browser_window('Chrome','chrome.svg','chrome')}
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
