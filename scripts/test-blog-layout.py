#!/usr/bin/env python3
"""Actual headless Chrome geometry/interaction checks on every localized blog.

Uses an ephemeral loopback server/profile, not the user's browsing session.
CHROME_PATH may point to the local Chrome/Chromium executable.
"""
import http.server, json, os, re, socketserver, subprocess, tempfile, threading
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from html import escape

ROOT=Path(__file__).resolve().parents[1]
CHROME=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
PAGES=['']+sorted(p.parent.name+'/' for p in (ROOT/'blog/en').glob('*/index.html'))
HARNESS='''<!doctype html><meta charset="utf-8"><pre id="report">WAIT</pre><script>
(async()=>{const report=[];for(const w of [390,1280])for(const lang of ['zh','en'])for(const page of PAGES){const frame=document.createElement('iframe');frame.width=w;frame.height=800;frame.src=`/blog/${lang}/${page}`;const loaded=new Promise(r=>frame.onload=r);document.body.append(frame);await loaded;const d=frame.contentDocument,width=d.documentElement.clientWidth,q=s=>d.querySelector(s),rect=e=>e.getBoundingClientRect(),checks=[];
checks.push(d.documentElement.scrollWidth<=width,!!q('.story-brand'),q('.story-brand').textContent.trim()===(lang==='zh'?'同览':'BrowSync'));
const menu=q('.locale-menu'),summary=menu.querySelector('summary'),links=[...menu.querySelectorAll('a')];
checks.push(links.length===2,links.every(a=>a.getAttribute('href')===`/blog/${a.getAttribute('hreflang').startsWith('zh')?'zh':'en'}/${page}`),!!summary.querySelector('svg.language-globe'));
summary.click();checks.push(menu.open);d.querySelector('h1').click();checks.push(!menu.open);
if(!page){const cards=[...d.querySelectorAll('.story-card')];checks.push(cards.length===PAGES.length-1,q('h1').textContent===(lang==='zh'?'博客':'Blog'),rect(q('.story-content')).width>=Math.min(width-42,880)-2);
for(const c of cards){const [date,title,body]=[...c.children].map(rect),r=rect(c),style=frame.contentWindow.getComputedStyle(c),contentWidth=r.width-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight)-2;checks.push(date.bottom<=title.top+1,title.bottom<=body.top+1,title.width>=contentWidth-2,body.width>=contentWidth-2,body.height>32,date.height<26,style.flexDirection==='column',body.left>=r.left,body.right<=r.right);}}
else {const b=[...q('.story-download').querySelectorAll('a')];checks.push(b.length===3,b.every(a=>{const r=rect(a);return r.width>0&&r.left>=0&&r.right<=width+1}),rect(q('article')).width<=740+1,rect(q('article')).width>=Math.min(width-42,740)-2,rect(q('article > .story-date')).bottom<=rect(q('h1')).top+1);}
report.push({w,lang,page,checks});frame.remove();}document.querySelector('#report').textContent=JSON.stringify(report);})();</script>'''.replace('PAGES',json.dumps(PAGES))
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def do_GET(self):
        if self.path.startswith('/blog-layout-screen?'):
            q=parse_qs(urlparse(self.path).query,keep_blank_values=True)
            w,h=map(int,[q['w'][0],q['h'][0]]);path=q['path'][0]
            assert path.startswith('/blog/') and w in (390,1280)
            html=f'<!doctype html><meta charset="utf-8"><style>body{{margin:0}}iframe{{border:0;display:block}}</style><iframe src="{escape(path,quote=True)}" width="{w}" height="{h}"></iframe>'
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(html.encode());return
        if self.path=='/blog-layout-test':
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(HARNESS.encode());return
        super().do_GET()
    def log_message(self,*args):pass
if __name__=='__main__':
    with socketserver.ThreadingTCPServer(('127.0.0.1',0),Handler) as server,tempfile.TemporaryDirectory(prefix='browsync-blog-chrome-') as profile:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_address[1]}'
        try:
            cmd=[CHROME,'--headless','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--disable-sync',f'--user-data-dir={profile}','--virtual-time-budget=25000','--dump-dom',url+'/blog-layout-test']
            result=subprocess.run(cmd,check=True,text=True,capture_output=True,timeout=75)
            raw=re.search(r'<pre id="report">(.*?)</pre>',result.stdout,re.S)[1];rows=json.loads(raw)
            assert len(rows)==4*len(PAGES),rows
            for row in rows:
                assert all(row['checks']),row
            print(f'PASS: {len(rows)} layouts, {sum(len(r["checks"]) for r in rows)} geometry, branding, language-switch interaction and CTA assertions')
            screenshot_dir=os.environ.get('BLOG_SCREENSHOTS')
            if screenshot_dir:
                out=Path(screenshot_dir);out.mkdir(parents=True,exist_ok=True)
                for width,height,lang,page,name in [(1280,1200,'zh','','zh-desktop'),(390,1000,'zh','','zh-mobile'),(1280,1200,'en','','en-desktop'),(390,1000,'en','','en-mobile'),(390,1000,'zh','continue-reading-in-another-browser/','zh-post-mobile')]:
                    subprocess.run(cmd[:-3]+['--force-device-scale-factor=1',f'--window-size={width},{height}',f'--screenshot={out/name}.png',url+f'/blog-layout-screen?w={width}&h={height}&path=/blog/{lang}/{page}'],check=True,capture_output=True,timeout=45)
                print('Screenshots:',out)
        finally:server.shutdown()
