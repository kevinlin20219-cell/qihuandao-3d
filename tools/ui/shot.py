#!/usr/bin/env python3
"""界面样张截图：python3 tools/ui/shot.py OUTDIR [状态,状态…] [宽 高]
背景图放在 OUTDIR 的上一级 bg/（没有就用纯色）。先 vite 构建样张页，再用无头浏览器逐个截图。"""
import asyncio,os,re,subprocess,sys,http.server,threading,functools
from playwright.async_api import async_playwright
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); OUT=sys.argv[1]; SEL=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='-' else None; W,H=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1280,760)
G='/tmp/gal'; BG=os.environ.get('BG','/home/claude/uiw/bg')
s=open(R+'/index.html').read(); st=re.search(r'<style>.*?</style>',s,re.S).group(0); body=re.search(r'<body>(.*?)<div class="screen" id="title">',s,re.S).group(1)
h=open(R+'/tools/ui/gallery.html').read().replace('<!--STYLE-->',st).replace('<!--BODY-->',body); open(R+'/_gallery.html','w').write(h.replace('./gallery.ts','./tools/ui/gallery.ts'))
if os.environ.get('NOBUILD')!='1':
    cfg="/tmp/gal.config.mjs"; open(R+'/_gal.config.mjs','w').write("export default {base:'./',build:{outDir:'/tmp/gal',emptyOutDir:true,target:'es2022',minify:false,assetsInlineLimit:0,rollupOptions:{input:'_gallery.html'}}}")
    r=subprocess.run(['npx','vite','build','--config','_gal.config.mjs'],cwd=R,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-1500:],r.stderr[-1500:]); sys.exit(1)
for f in ('_gallery.html','_gal.config.mjs'):
    if os.path.exists(f'{R}/{f}'): os.remove(f'{R}/{f}')
if os.path.isdir(BG): subprocess.run(['cp','-r',BG,G+'/bg'])
BGS=dict(shout0='raft',shout1='raft',shout2='raft',ok='raft',raft1='raft',raft2='raft',tracks='camp',gather='camp',rescue='river',window='river',window2='river')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=G)); threading.Thread(target=sv.serve_forever,daemon=True).start()
async def m():
    os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':H}); pg.on('pageerror',lambda e: print('ERR',str(e)[:300]))
        u=f'http://127.0.0.1:{sv.server_port}/_gallery.html'; await pg.goto(u); names=await pg.evaluate('__names')
        for n in names:
            if SEL and n not in SEL: continue
            await pg.goto(u); await pg.evaluate('([n,b])=>__show(n,b)',[n,f'bg/{BGS.get(n,"turtle")}.jpg']); await pg.wait_for_timeout(int(os.environ.get('WAIT','520'))); await pg.screenshot(path=f'{OUT}/{n}.png'); 
        await b.close()
asyncio.run(m()); print('ok')
