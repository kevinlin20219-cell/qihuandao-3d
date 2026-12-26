#!/usr/bin/env python3
"""不进游戏快速看喷嚏花： python3 view.py 输出.jpg [main|face|open|all]"""
import sys,os,json,subprocess,threading,http.server,functools,base64,urllib.parse; from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(HERE+'/../../../..'); D='/tmp/fview'; os.makedirs(D,exist_ok=True)
subprocess.run([G+'/node_modules/.bin/esbuild',HERE+'/view.ts','--bundle','--format=iife','--outfile='+D+'/v.js','--log-level=error'],check=True,cwd=G); open(D+'/index.html','w').write('<canvas id=c></canvas><script src=v.js></script>')
if not os.path.lexists(D+'/models'): os.symlink(G+'/site/models',D+'/models')
F=[2.3,1.95,4.2]; L=[0,.62,0]; f=lambda v,sx=1.,p=(0.,1.75,4.6),l=L,**k: dict(v=v,sx=sx,p=list(p),l=list(l),**k)
SET=dict(main=[f(0),f(1),f(2),f(1,1.28),f(2,.75),f(0,1.,kid=1),f(1,1.,(0,1.1,2.6),(0,.62,0)),f(2,1.,(1.9,1.5,2.4)),f(0,1.,(0,2.6,8.5),far=1)],
 face=[f(1,1.,(0,1.15,2.25),(0,.66,0)),f(2,1.,(0,1.15,2.25),(0,.66,0)),f(0,1.28,(0,1.35,2.9),(0,.80,0)),f(1,1.10,(0,1.15,2.25),(0,.66,0)),f(2,.75,(0,1.25,2.6),(0,.75,0)),f(0,1.,(.95,1.0,1.95),(0,.66,0))],
 leaf=[f(0,1.,(0,5.5,1.2),(0,.2,0)),f(1,1.,(1.6,1.6,3.0),(.3,.1,1.2)),f(2,1.,(-1.7,1.3,3.0),(-.4,.1,1.2))],one=[f(0,1.,(0,1.45,3.1),(0,.55,0))],two=[f(0,1.,(0,1.45,3.1),(0,.55,0)),f(1,1.28,(0,1.6,3.6),(0,.65,0))])
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=D); H.log_message=lambda *a: None
class Q(http.server.SimpleHTTPRequestHandler):
  def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
  def log_message(s,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=s.serve_forever,daemon=True).start(); w=sys.argv[2] if len(sys.argv)>2 else 'main'; C=SET[w]; n=1 if w=='one' else 2 if w=='two' else 3; W,Hh=(1440,900) if w=='one' else (960,720) if w=='two' else (640,480)
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); p=b.new_page(); er=[]; p.on('console',lambda m: er.append(m.text) if m.type in('error','warning') else 0); p.on('pageerror',lambda e: er.append(str(e)))
  p.goto(f'http://127.0.0.1:{s.server_port}/?n={n}&w={W}&h={Hh}&v='+urllib.parse.quote(json.dumps(C))); p.wait_for_function('window.__done!==undefined',timeout=120000); print('程序数',p.evaluate('window.__done'),[e[:900] for e in er if 'ReadPixels' not in e and 'favicon' not in e and '404' not in e][:3]); d=p.evaluate("document.getElementById('c').toDataURL('image/jpeg',.92)"); open(sys.argv[1],'wb').write(base64.b64decode(d.split(',')[1])); b.close()
