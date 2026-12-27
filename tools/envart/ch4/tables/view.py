#!/usr/bin/env python3
"""不进游戏快速看两张实验桌： python3 view.py 输出.jpg [all|close]"""
import sys,os,json,subprocess,threading,http.server,base64,urllib.parse; from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(HERE+'/../../../..'); D='/tmp/tview'; os.makedirs(D,exist_ok=True)
subprocess.run([G+'/node_modules/.bin/esbuild',HERE+'/view.ts','--bundle','--format=iife','--outfile='+D+'/v.js','--log-level=error'],check=True,cwd=G); open(D+'/index.html','w').write('<canvas id=c></canvas><script src=v.js></script>')
if not os.path.lexists(D+'/models'): os.symlink(G+'/site/models',D+'/models')
c=lambda t,p,l,**k: dict(t=t,p=p,l=l,**k); SET=dict(all=(2,960,640,[c(0,[.1,1.75,2.6],[0,.92,0]),c(1,[.0,1.75,3.1],[0,.80,0]),c(0,[-1.9,1.7,2.2],[0,.85,0]),c(1,[-2.3,1.7,2.3],[0,.75,0]),c(0,[1.3,2.3,1.6],[.1,.9,0],w=[.4,.4]),c(1,[.7,1.5,1.7],[.45,.92,0]),c(0,[.1,1.9,-2.8],[0,.85,0],w=[.4,.4]),c(1,[.0,1.75,3.1],[0,.80,0],far=1)]),
 close=(2,960,640,[c(0,[-.3,1.25,1.5],[-.15,1.0,0]),c(1,[-.7,1.3,1.25],[-.7,.93,0]),c(0,[.75,1.5,1.4],[.6,.95,.1]),c(1,[.95,1.4,1.3],[.8,.92,.05])]))
class Q(http.server.SimpleHTTPRequestHandler):
  def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
  def log_message(s,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=s.serve_forever,daemon=True).start(); n,W,H,C=SET[sys.argv[2] if len(sys.argv)>2 else 'all']
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); p=b.new_page(); er=[]; p.on('console',lambda m: er.append(m.text) if m.type in('error','warning') else 0); p.on('pageerror',lambda e: er.append(str(e)))
  p.goto(f'http://127.0.0.1:{s.server_port}/?n={n}&w={W}&h={H}&v='+urllib.parse.quote(json.dumps(C))); p.wait_for_function('window.__done!==undefined',timeout=120000); print('程序数',p.evaluate('window.__done'),[e[:900] for e in er if 'ReadPixels' not in e and '404' not in e][:3]); d=p.evaluate("document.getElementById('c').toDataURL('image/jpeg',.92)"); open(sys.argv[1],'wb').write(base64.b64decode(d.split(',')[1])); b.close()
