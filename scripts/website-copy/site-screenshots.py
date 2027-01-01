"""Pair the actual localized native macOS screenshots with each website locale."""
import re
from pathlib import Path
import runpy
from html import escape

ROOT = Path(__file__).resolve().parents[2]
VERSION='20261231-native-v139'
SLUGS=('en','zh','de','es','fr','it','ja','ko')
LABELS={
 'en':['Link Router','Bookmark sync settings','Routing rule editor','Session and state sync','Cross-browser tab sharing','Installed browsers','General settings','About BrowSync'],
 'zh':['链接分流','书签同步设置','分流规则编辑','登录状态同步','跨浏览器标签页共享','已安装的浏览器','通用设置','关于同览'],
 'de':['Browser-Router','Lesezeichen-Synchronisierung','Routing-Regel bearbeiten','Status-Synchronisierung','Browserübergreifende Tab-Freigabe','Installierte Browser','Allgemeine Einstellungen','Über BrowSync'],
 'es':['Enrutador de enlaces','Sincronización de marcadores','Editor de reglas','Sincronización de sesiones','Compartir pestañas entre navegadores','Navegadores instalados','Ajustes generales','Acerca de BrowSync'],
 'fr':['Routeur de liens','Synchronisation des favoris','Éditeur de règles','Synchronisation des sessions','Partage d’onglets entre navigateurs','Navigateurs installés','Réglages généraux','À propos de BrowSync'],
 'it':['Instradamento dei link','Sincronizzazione dei segnalibri','Editor delle regole','Sincronizzazione delle sessioni','Condivisione delle schede','Browser installati','Impostazioni generali','Informazioni su BrowSync'],
 'ja':['ブラウザルーター','ブックマーク同期設定','振り分けルールの編集','ログイン状態の同期','ブラウザ間のタブ共有','インストール済みブラウザ','一般設定','BrowSync について'],
 'ko':['링크 라우터','북마크 동기화 설정','라우팅 규칙 편집','로그인 상태 동기화','브라우저 간 탭 공유','설치된 브라우저','일반 설정','BrowSync 정보'],
}
BROWSER_CAPTION={
 'en':'BrowSync’s native browser list, showing Safari, Chrome, Firefox and Edge connected in an example configuration.',
 'zh':'同览的真实浏览器管理界面（示例配置）：Safari、Chrome、Firefox 和 Edge 均已连接。',
 'de':'Die native Browserübersicht von BrowSync mit Safari, Chrome, Firefox und Edge in einer Beispielkonfiguration.',
 'es':'Vista nativa de navegadores de BrowSync con Safari, Chrome, Firefox y Edge conectados en una configuración de ejemplo.',
 'fr':'Écran natif de BrowSync présentant Safari, Chrome, Firefox et Edge connectés dans une configuration d’exemple.',
 'it':'Schermata nativa dei browser in BrowSync, con Safari, Chrome, Firefox ed Edge collegati in una configurazione di esempio.',
 'ja':'BrowSync の実際のブラウザ管理画面。例として Safari、Chrome、Firefox、Edge が接続されています。',
 'ko':'BrowSync의 실제 브라우저 관리 화면입니다. 예시 구성에서 Safari, Chrome, Firefox와 Edge가 연결되어 있습니다.',
}
ROUTER_CAPTION={
 'en':'BrowSync’s real Link Router. The fallback browser is at the top, followed by example rules and their target browsers.',
 'zh':'同览的真实链接分流界面：上方为兜底浏览器，下方是示例规则及其目标浏览器。',
 'de':'Der echte Browser-Router von BrowSync: oben der Standardbrowser, darunter Beispielregeln und Zielbrowser.',
 'es':'Enrutador real de BrowSync: arriba aparece el navegador predeterminado, debajo las reglas de ejemplo y sus destinos.',
 'fr':'Écran réel du routeur BrowSync : navigateur par défaut en haut, puis des exemples de règles et leurs destinations.',
 'it':'Schermata reale del router BrowSync: in alto il browser predefinito, sotto le regole di esempio e le destinazioni.',
 'ja':'BrowSync の実際のブラウザルーター画面。上に既定のブラウザ、その下に振り分けルールの例があります。',
 'ko':'실제 BrowSync 링크 라우팅 화면입니다. 위쪽은 기본 브라우저, 아래쪽은 예시 규칙과 대상 브라우저입니다.',
}

def shot_path(locale,file):
 return f'/screenshots/{locale}/{file}?v={VERSION}'

PREVIEW_VERSION='20261231-webp-v1'
FEATURE_ART=runpy.run_path(str(ROOT/'scripts/website-copy/feature-illustration.py'))
HOME_WIDTHS=(480,840,1200)
GUIDE_WIDTHS=(640,1280,1600)

def preview_path(locale,stem,width):
 return f'/screenshots/{locale}/{stem}-{width}.webp?v={PREVIEW_VERSION}'

def preview_srcset(locale,stem,widths):
 return ', '.join(f'{preview_path(locale,stem,width)} {width}w' for width in widths)

def localize_home(page,locale):
 # The feature illustration is in the hero. Real screenshots below the fold
 # have no src/srcset until the device screen is visible or user navigation.
 pattern=re.compile(r'(<div class="carousel-slide"><a href=")[^"]*?/((?:00000[1-8])\.jpg)(?:\?[^"]*)?(">)<img\b[^>]*>(</a></div>)')
 seen=0
 def replace(m):
  nonlocal seen
  i=int(m[2][5])
  stem=m[2][:-4]
  prefix='data-'
  priority=''
  title=escape(f'BrowSync · {LABELS[locale][i-1]}',quote=True)
  seen+=1
  img=f'<img {prefix}src="{preview_path(locale,stem,840)}" {prefix}srcset="{preview_srcset(locale,stem,HOME_WIDTHS)}" sizes="(max-width: 800px) 55vw, 490px" alt="{title}" width="1500" height="1304" decoding="async"{priority}>'
  return f'{m[1]}{shot_path(locale,m[2])}{m[3]}{img}{m[4]}'
 page,n=pattern.subn(replace,page)
 assert n==8,(locale,n)
 if 'class="macbook-frame"' not in page:
  page=page.replace('<div class="carousel-slides" id="carousel">','<div class="macbook-frame">\n          <div class="carousel-slides" id="carousel">',1)
  page=re.sub(r'(\n          </div>)(\s*<div class="carousel-dots")',r'\1\n          </div>\2',page,count=1)
 page=re.sub(r'website-layout\.css\?v=[^"]+','website-layout.css?v=20270101-sync-direction',page)
 page=page.replace('lightboxImg.src = img.src;', 'lightboxImg.src = link.href;')
 controls=(ROOT/'scripts/website-copy/carousel-on-demand.js').read_text().rstrip()
 page,n=re.subn(r'    (?:// On-demand screenshots\.|function goToSlide\().*?(?=    // Lightbox Logic)',lambda _: '    '+controls+'\n\n',page,count=1,flags=re.S)
 assert n==1,locale
 return FEATURE_ART['localize'](page,locale)

def localize_guides(page,locale):
 def replace(m):
  figure=m[0]
  figure=re.sub(r'<a class="guide-screenshot-link"[^>]*>(.*?)</a>',r'\1',figure,flags=re.S)
  kind='router' if re.search(r'(?:000001\.jpg|laptop-router[-.])',figure) else 'browsers'
  caption=ROUTER_CAPTION[locale] if kind=='router' else BROWSER_CAPTION[locale]
  stem=f'laptop-{kind}'
  closeup=shot_path(locale,'000001.jpg' if kind=='router' else '000006.jpg')
  img=f'<img src="{preview_path(locale,stem,1280)}" srcset="{preview_srcset(locale,stem,GUIDE_WIDTHS)}" sizes="(max-width: 800px) calc(100vw - 48px), 736px" width="2600" height="1800" alt="{escape(caption,quote=True)}" loading="lazy" decoding="async">'
  figure=re.sub(r'<img\b[^>]*src="/screenshots/[^"]+"[^>]*>',lambda _:f'<a class="guide-screenshot-link" href="{closeup}" target="_blank" rel="noopener">{img}</a>',figure,count=1)
  figure=re.sub(r'<figcaption>.*?</figcaption>',f'<figcaption>{escape(caption)}</figcaption>',figure,count=1,flags=re.S)
  return figure
 return re.sub(r'<figure\b[^>]*>[^<]*<div[^>]*>\s*(?:<a class="guide-screenshot-link"[^>]*>)?<img\b[^>]*src="/screenshots/[^"]+"[^>]*>.*?</figure>',replace,page,flags=re.S)

def localize_all_guides():
 for p in [*(ROOT/'guides').rglob('index.html'), ROOT/'en/sync-safari-chrome-bookmarks/index.html']:
  rel=p.relative_to(ROOT).parts
  locale=rel[1] if rel[0]=='guides' else rel[0]
  if locale not in SLUGS: continue
  old=p.read_text();new=localize_guides(old,locale)
  if new!=old:p.write_text(new)

if __name__=='__main__':localize_all_guides()
