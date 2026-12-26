#!/usr/bin/env python3
"""不进游戏快速看机器人： python3 view.py 输出.jpg [all|front|near|side]"""
import sys,os,json,subprocess,threading,http.server,base64,urllib.parse; from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(HERE+'/../../../..'); D='/tmp/rview'; os.makedirs(D,exist_ok=True)
subprocess.run([G+'/node_modules/.bin/esbuild',HERE+'/view.ts','--bundle','--format=iife','--outfile='+D+'/v.js','--log-level=error'],check=True,cwd=G); open(D+'/index.html','w').write('<canvas id=c></canvas><script src=v.js></script>')
if not os.path.lexists(D+'/models'): os.symlink(G+'/site/models',D+'/models')
c=lambda p,l,**k: dict(p=p,l=l,**k); SET=dict(front=(1,1600,1050,[c([1.2,2.7,9.6],[.6,2.7,0])]),
 all=(2,960,640,[c([1.2,2.7,9.8],[.6,2.7,0]),c([7.6,2.4,8.0],[1.4,2.4,0]),c([-7.6,2.6,7.4],[-1.4,2.5,0]),c([.6,4.2,5.2],[0,4.3,1.2]),c([-.6,2.0,5.6],[-.6,1.9,1.8]),c([2.8,1.5,5.0],[1.6,1.2,1.8]),c([6.0,2.2,5.4],[3.9,1.9,.8]),c([1.2,2.7,9.8],[.6,2.7,0],far=1)]),
 near=(2,960,640,[c([-1.5,2.4,3.9],[-1.2,2.2,1.8]),c([1.9,1.3,4.0],[1.6,1.0,1.8],open=1),c([-3.6,1.9,4.6],[-3.0,1.6,1.8]),c([0,4.4,3.6],[0,4.4,1.2])]),
 ball=(2,960,640,[c([-5.2,4.6,-.6],[-3.4,3.1,.5]),c([-4.6,3.4,3.6],[-3.6,3.0,1.2]),c([-4.6,1.8,2.2],[-3.0,1.6,1.9]),c([-2.2,2.2,4.0],[-3.0,1.6,1.9])]),
 side=(2,960,640,[c([-8.2,2.4,.6],[-3,2.1,0]),c([-5.4,2.4,2.6],[-3.1,1.9,-.2]),c([-6.5,4.6,-7.5],[0,2,0]),c([.4,8.5,5.0],[.4,3,0])]))
class Q(http.server.SimpleHTTPRequestHandler):
  def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
  def log_message(s,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=s.serve_forever,daemon=True).start(); n,W,H,C=SET[sys.argv[2] if len(sys.argv)>2 else 'all']
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); p=b.new_page(); er=[]; p.on('console',lambda m: er.append(m.text) if m.type in('error','warning') else 0); p.on('pageerror',lambda e: er.append(str(e)))
  p.goto(f'http://127.0.0.1:{s.server_port}/?n={n}&w={W}&h={H}&v='+urllib.parse.quote(json.dumps(C))); p.wait_for_function('window.__done!==undefined',timeout=120000); print('程序数',p.evaluate('window.__done'),[e[:900] for e in er if 'ReadPixels' not in e and '404' not in e][:3]); d=p.evaluate("document.getElementById('c').toDataURL('image/jpeg',.92)"); open(sys.argv[1],'wb').write(base64.b64decode(d.split(',')[1])); b.close()
