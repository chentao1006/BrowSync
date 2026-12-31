"""Render the supported browser chips with locally hosted official brand artwork."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
BROWSERS=[
 ('safari','Safari','svg'),('chrome','Google Chrome','svg'),('arc','Arc','png'),
 ('edge','Microsoft Edge','png'),('brave','Brave','png'),('firefox','Firefox','png'),
 ('vivaldi','Vivaldi','png'),('opera','Opera','png'),('yandex','Yandex','svg'),
 ('orion','Orion','png'),('helium','Helium','png'),('browseros','BrowserOS','png'),
]
ARC_STATUS={'en':'Discontinued','zh':'已停运','de':'Eingestellt','es':'Retirado','fr':'Arrêté','it':'Dismesso','ja':'提供終了','ko':'서비스 종료'}
NOTICE='https://resources.arc.net/hc/en-us/articles/44412972248471-Arc-Sunset-Key-Dates-and-What-to-Expect'
def localize(page,locale):
    chips=[]
    for slug,name,ext in BROWSERS:
        url=f'/assets/browser-icons/{slug}.{ext}'
        assert (ROOT/url.lstrip('/')).is_file(),url
        status=f' <a href="{NOTICE}" class="browser-status" rel="noopener noreferrer">{ARC_STATUS[locale]}</a>' if slug=='arc' else ''
        chips.append(f'<span class="browser-chip" data-browser="{slug}"><img src="{url}" alt="" width="20" height="20" aria-hidden="true"> {name}{status}</span>')
    markup='<div class="supported-browser-grid">\n            '+'\n            '.join(chips)+'\n          </div>'
    pattern=r'(<div id="browsers".*?<p data-i18n="browsers.desc"[^>]*>.*?</p>\s*)<div[^>]*>.*?</div>(\s*<h4 data-i18n="browsers.customTitle")'
    page,n=re.subn(pattern,lambda m:m[1]+markup+m[2],page,count=1,flags=re.S)
    assert n==1,locale
    # Existing hero browser art is local too; use the same stable assets.
    return page.replace('src="assets/safari.svg"','src="/assets/browser-icons/safari.svg"').replace('src="assets/chrome.svg"','src="/assets/browser-icons/chrome.svg"').replace('src="ChromiumExtension/icons/firefox.png" alt="Firefox"','src="/assets/browser-icons/firefox.png" alt="Firefox"')
