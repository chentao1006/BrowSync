"""Normalize public share cards: verified app artwork, localized concise copy.
Page titles, search descriptions, canonical and hreflang remain independent.
"""
from html import escape, unescape
from pathlib import Path
import re

HOST = "https://browsync.ct106.com"
IMAGE = HOST + "/assets/browsync-share-icon.jpg"
LOCALES = {"zh": "zh_CN", "en": "en_US", "de": "de_DE", "es": "es_ES", "fr": "fr_FR", "it": "it_IT", "ja": "ja_JP", "ko": "ko_KR"}
# Homepage product proposition first; explicitly scoped to same-Mac browser sync.
HOME = {
    "zh": ("同览 – 浏览器同步与链接分流", "在同一台 Mac 同步 Safari、Chrome、Firefox 等浏览器的书签与登录状态，共享标签页，按规则分流链接。"),
    "en": ("BrowSync – Browser Sync & Link Routing", "Sync native bookmarks and sessions, share tabs, and route links across Safari, Chrome and Firefox on the same Mac."),
    "de": ("BrowSync – Browser-Sync und Link-Regeln", "Synchronisiere Lesezeichen und Sitzungen, teile Tabs und öffne Links nach Regeln in Safari, Chrome und Firefox auf demselben Mac."),
    "es": ("BrowSync – Sincronización y reglas de enlaces", "Sincroniza marcadores y sesiones, comparte pestañas y dirige enlaces entre Safari, Chrome y Firefox en el mismo Mac."),
    "fr": ("BrowSync – Synchronisation et routage", "Synchronisez favoris et sessions, partagez les onglets et dirigez les liens entre Safari, Chrome et Firefox sur le même Mac."),
    "it": ("BrowSync – Sincronizzazione e regole per link", "Sincronizza segnalibri e sessioni, condividi schede e instrada link tra Safari, Chrome e Firefox sullo stesso Mac."),
    "ja": ("BrowSync – ブラウザ同期とリンク振り分け", "同じMacでSafari・Chrome・Firefoxのブックマークやログイン状態を同期。タブ共有やリンクの振り分けにも対応。"),
    "ko": ("BrowSync – 브라우저 동기화와 링크 분류", "같은 Mac의 Safari·Chrome·Firefox에서 북마크와 로그인 상태를 동기화하고 탭을 공유하며 링크를 규칙으로 분류하세요."),
}
# Page-specific, succinct localized headings and summaries; preserve article SEO.
GUIDES = {
    "zh": [("同览 – 浏览器使用指南", "了解 Mac 上浏览器的书签同步与链接分流：设置、试用和安全操作。"),("同览 – Safari 与 Chrome 书签同步", "在同一台 Mac 连接两款浏览器、免费测试手动同步，保持原生书签一致。"),("同览 – Safari 与 Firefox 书签同步", "无需云书签账户，在同一台 Mac 同步原生书签，先免费手动测试。"),("同览 – 工作链接交给 Chrome", "按规则将工作链接交给 Chrome，其他链接继续用 Safari 打开。"),("同览 – 书签导入还是同步？", "了解一次性迁移与长期跨浏览器同步的区别，选择合适的方式。")],
    "en": [("BrowSync – Browser Setup Guides", "Learn bookmark sync, link routing and safe browser workflows on your Mac."),("BrowSync – Sync Safari & Chrome Bookmarks", "Connect Safari and Chrome, then try a free manual sync of native bookmarks on the same Mac."),("BrowSync – Sync Safari & Firefox Bookmarks", "Sync native bookmark folders on one Mac without a cloud bookmark account; try a free manual sync."),("BrowSync – Open Work Links in Chrome", "Route work links to Chrome by rule, keeping Safari for everything else."),("BrowSync – Bookmark Import or Sync?", "Choose between a one-time bookmark transfer and continuing to use two browsers.")],
    "de": [("BrowSync – Browser-Anleitungen", "Lerne Lesezeichen-Sync, Link-Regeln und sichere Browser-Workflows auf deinem Mac kennen."),("BrowSync – Safari- und Chrome-Lesezeichen", "Verbinde Safari und Chrome und teste den kostenlosen manuellen Abgleich auf demselben Mac."),("BrowSync – Safari- und Firefox-Lesezeichen", "Gleiche native Lesezeichen ohne Cloud-Konto auf demselben Mac ab und teste den manuellen Sync."),("BrowSync – Arbeitslinks in Chrome", "Öffne Arbeitslinks nach einer Regel in Chrome und andere Links weiterhin in Safari."),("BrowSync – Importieren oder synchronisieren?", "Wähle zwischen einer einmaligen Übertragung und dauerhaftem Lesezeichen-Sync.")],
    "es": [("BrowSync – Guías de navegadores", "Aprende a sincronizar marcadores y dirigir enlaces por reglas de forma segura en Mac."),("BrowSync – Marcadores de Safari y Chrome", "Conecta Safari y Chrome y prueba la sincronización manual gratuita en el mismo Mac."),("BrowSync – Marcadores de Safari y Firefox", "Sincroniza marcadores nativos sin cuenta en la nube y prueba el modo manual gratuito."),("BrowSync – Enlaces de trabajo en Chrome", "Abre enlaces de trabajo en Chrome con una regla y el resto en Safari."),("BrowSync – ¿Importar o sincronizar?", "Elige entre una transferencia puntual y la sincronización habitual de marcadores.")],
    "fr": [("BrowSync – Guides des navigateurs", "Apprenez à synchroniser vos favoris et à diriger les liens par règle sur Mac."),("BrowSync – Favoris Safari et Chrome", "Connectez Safari et Chrome, puis testez gratuitement la synchronisation manuelle sur un même Mac."),("BrowSync – Favoris Safari et Firefox", "Synchronisez les favoris natifs sans compte cloud et testez gratuitement le mode manuel."),("BrowSync – Liens professionnels dans Chrome", "Dirigez les liens professionnels vers Chrome et conservez Safari pour le reste."),("BrowSync – Importer ou synchroniser ?", "Choisissez entre un transfert ponctuel et une synchronisation continue de vos favoris.")],
    "it": [("BrowSync – Guide per browser", "Scopri sincronizzazione dei segnalibri e regole per i link, con flussi sicuri su Mac."),("BrowSync – Segnalibri Safari e Chrome", "Collega Safari e Chrome e prova la sincronizzazione manuale gratuita sullo stesso Mac."),("BrowSync – Segnalibri Safari e Firefox", "Sincronizza segnalibri nativi senza un account cloud e prova la modalità manuale gratuita."),("BrowSync – Link di lavoro in Chrome", "Apri i link di lavoro in Chrome con una regola e lascia gli altri a Safari."),("BrowSync – Importare o sincronizzare?", "Scegli tra un trasferimento unico e la sincronizzazione continua dei segnalibri.")],
    "ja": [("BrowSync – ブラウザ使用ガイド", "Macでのブックマーク同期、リンク振り分け、安全な使い方を紹介。"),("BrowSync – SafariとChromeのブックマーク同期", "同じMacでSafariとChromeを接続し、無料の手動同期を試せます。"),("BrowSync – SafariとFirefoxのブックマーク同期", "クラウドのブックマークアカウントを使わず、無料の手動同期から設定。"),("BrowSync – 仕事のリンクはChromeに", "ルールで仕事のリンクをChromeに、それ以外をSafariに振り分ける方法。"),("BrowSync – インポートと同期の違い", "一度だけの移行と日常的なブックマーク同期の違いを確認。")],
    "ko": [("BrowSync – 브라우저 사용 가이드", "Mac에서 북마크 동기화, 링크 분류 및 안전한 사용 방법을 알아보세요."),("BrowSync – Safari와 Chrome 북마크 동기화", "같은 Mac에서 두 브라우저를 연결하고 무료 수동 동기화를 시험하세요."),("BrowSync – Safari와 Firefox 북마크 동기화", "클라우드 북마크 계정 없이 기본 북마크를 동기화하고 무료 수동 방식을 시험하세요."),("BrowSync – 업무 링크는 Chrome으로", "규칙을 사용해 업무 링크는 Chrome에, 나머지는 Safari에 연결하세요."),("BrowSync – 북마크 가져오기와 동기화", "한 번만 옮기는 방법과 북마크를 계속 동기화하는 방법의 차이를 알아보세요.")],
}
BLOG = {
    "zh": [("同览 – 浏览器实用博客", "从日常使用出发，分享 Mac 上的书签同步、安全备份和浏览器链接分流技巧。"),("同览 – 一台 Mac，两款浏览器", "按域名规则把工作链接送到 Chrome，其他链接使用 Safari，减少手动切换。"),("同览 – 书签同步的安全网", "同步前选定文件夹并做好备份，为误删或错误同步留出恢复途径。")],
    "en": [("BrowSync – Browser Tips & Blog", "Practical ideas for bookmark sync, recovery and browser link routing on Mac."),("BrowSync – One Mac, Two Browsers", "Route work links to Chrome and other links to Safari, instead of moving them by hand."),("BrowSync – Bookmark Sync with a Safety Net", "Choose folders and back up bookmarks before syncing so you can recover from mistakes.")],
}
def normalize(page, path):
    lang = re.search(r'<html\s+lang="([^"]+)"', page)[1].split("-")[0]
    route = str(path).replace("\\", "/").strip("/")
    name = "同览 BrowSync" if lang == "zh" else "BrowSync"
    kind = "website"
    if route == "privacy.html":
        title = "BrowSync – Privacy Policy / 隐私政策"
        desc = "How BrowSync handles browser data, local storage and privacy. 了解同览如何处理浏览器数据与隐私。"
        if not re.search(r'<meta\s+name="description"', page):
            page = page.replace("</title>", "</title>\n  <meta name=\"description\" content=\""+escape(desc,quote=True)+"\">", 1)
        if not re.search(r'<link\s+rel="canonical"', page):
            page = page.replace("</title>", "</title>\n  <link rel=\"canonical\" href=\""+HOST+"/privacy.html\">", 1)
    elif route.startswith("blog/"):
        idx = 1 if "one-mac-two-browsers" in route else 2 if "bookmark-sync-with-a-safety-net" in route else 0
        title,desc = BLOG[lang][idx];kind="article" if idx else "website"
        name = '同览' if lang == 'zh' else 'BrowSync'
        if "continue-reading-in-another-browser" in route:
            kind = "article"
            title = unescape(re.search(r'<title>(.*?)</title>',page)[1])
            desc = unescape(re.search(r'<meta name="description" content="([^"]+)"',page)[1])
    elif route.startswith("guides/") or route == "en/sync-safari-chrome-bookmarks/index.html":
        idx = 1 if "sync-safari-chrome-bookmarks" in route else 2 if "sync-safari-firefox-bookmarks" in route else 3 if "open-work-links-in-chrome" in route else 4 if "bookmark-sync-vs-import" in route else 0
        title,desc = GUIDES[lang][idx];kind="article" if idx else "website"
    else:
        title,desc = HOME[lang]
    url=unescape(re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"',page)[1])
    # Update only head metadata; never affect visible markup or actual screenshot content.
    head,body=page.split("</head>",1)
    head=re.sub(r'[ \t]*<meta\s+(?:property="og:[^"]+"|name="twitter:[^"]+")[^>]*>\n?', "", head)
    head=re.sub(r'[ \t]*<link\s+rel="image_src"[^>]*>\n?', "", head)
    # Retain locale alternates based on actual hreflang links, excluding x-default and current.
    langs={v.split("-")[0] for v in re.findall(r'<link\s+rel="alternate"\s+hreflang="([^"]+)"',head)}
    props={"og:type":kind,"og:site_name":name,"og:title":title,"og:description":desc,"og:url":url,"og:locale":LOCALES[lang],"og:image":IMAGE,"og:image:type":"image/jpeg","og:image:width":"512","og:image:height":"512","og:image:alt":name}
    tw={"twitter:card":"summary","twitter:title":title,"twitter:description":desc,"twitter:image":IMAGE,"twitter:image:alt":name}
    tags=[*(f'  <meta property="{k}" content="{escape(v,quote=True)}">' for k,v in props.items()),*(f'  <meta property="og:locale:alternate" content="{v}">' for k,v in LOCALES.items() if k in langs and k!=lang),f'  <link rel="image_src" href="{IMAGE}">',*(f'  <meta name="{k}" content="{escape(v,quote=True)}">' for k,v in tw.items())]
    # Insert metadata before title (or append only if title is absent). Stable on repeated runs.
    if "<title>" in head:
        head=re.sub(r"[ \t]*<title>", lambda _: "\n".join(tags)+"\n<title>", head, count=1)
    else:
        head+="\n"+"\n".join(tags)+"\n"
    return head+"</head>"+body
