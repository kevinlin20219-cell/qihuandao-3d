"""检查图：python3 shot.py <脚本.json|-> 。常驻一个浏览器太占内存，每次开关一次。用法见 sheet() / 各命令。"""
import sys,os,json,base64,subprocess,time,threading,http.server,socketserver,functools
from playwright.sync_api import sync_playwright
G='/home/claude/qihuandao-3d'
IDS=['tangtuan','hanhan','jiaxun','paipai','beibei','youyou','oudi','jiashuo']
OLD=dict(tangtuan='tangtuan_i1',hanhan='hanhan_i1',paipai='paipai_t2',youyou='youyou_c12',beibei='beibei_c13',oudi='oudi_d1',jiaxun='jiaxun_d1',jiashuo='jiashuo_d1')
H=dict(tangtuan=1.5,hanhan=1.5,paipai=1.32,youyou=1.22,beibei=1.26,oudi=1.2,jiaxun=1.35,jiashuo=1.08)
class V:
    def __init__(s,port=8899):
        subprocess.check_call([G+'/node_modules/.bin/esbuild',G+'/tools/chars/view.ts','--bundle','--format=esm','--outfile=/tmp/cv/view.js','--log-level=error'])
        open('/tmp/cv/index.html','w').write('<!doctype html><meta charset=utf8><body><script type=module src=view.js></script>')
        for a,b in((G+'/public/basis','/tmp/cv/basis'),(G+'/site/models','/tmp/cv/old'),('/home/claude/chars_out','/tmp/cv/new')):
            if not os.path.lexists(b): os.symlink(a,b)
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(s,*a): pass
        socketserver.TCPServer.allow_reuse_address=True
        s.h=socketserver.ThreadingTCPServer(('127.0.0.1',port),functools.partial(Q,directory='/tmp/cv')); threading.Thread(target=s.h.serve_forever,daemon=True).start()
        s.p=sync_playwright().start(); s.b=s.p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        s.g=s.b.new_page(); s.g.set_default_timeout(300000); s.g.on('console',lambda m:print('[page]',m.text) if m.type=='error' else None); s.g.on('pageerror',lambda e:print('[err]',e))
        s.g.goto(f'http://127.0.0.1:{port}/index.html'); s.g.wait_for_function('window.ready')
    def ev(s,c,*a): return s.g.evaluate(c,list(a))
    def load(s,i,u,x=0,z=0): return s.ev('a=>load(...a)',i,u,x,z)
    def pose(s,i,c,t=0,f=None): return s.ev('a=>pose(...a)',i,c,t,f)
    def shot(s,o,w,h,pos,look,fov=24):
        d=s.ev('a=>shot(...a)',w,h,pos,look,fov); b=base64.b64decode(d.split(',')[1])
        if o: open(o,'wb').write(b)
        return b
    def close(s): s.b.close(); s.p.stop(); s.h.shutdown()
