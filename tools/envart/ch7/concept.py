"""第七章 3D 概念图：python3 concept.py 输出目录 [night dawn play] [--s=缩放]。用游戏的渲染方式拍，2 倍大小拍完再缩小，最后加一点和游戏一样的泛光。"""
import sys,os,base64,subprocess,threading,http.server,socketserver,functools,time
import numpy as np,cv2
from playwright.sync_api import sync_playwright
G=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..')); D='/tmp/c7'; os.makedirs(D,exist_ok=True)
out=sys.argv[1]; want=[a for a in sys.argv[2:] if a[0]!='-'] or ['night','dawn']; S=float(next((a[4:] for a in sys.argv if a.startswith('--s=')),'1')); SS=2 if S>=.99 else 1
subprocess.check_call([G+'/node_modules/.bin/esbuild',G+'/tools/envart/ch7/concept.ts','--bundle','--format=esm','--outfile='+D+'/c.js','--log-level=error'])
open(D+'/index.html','w').write('<!doctype html><meta charset=utf8><body><script type=module src=c.js></script>')
for a,b in((G+'/public/basis',D+'/basis'),(G+'/site/models',D+'/models')):
    if not os.path.lexists(b): os.symlink(a,b)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True; H=socketserver.ThreadingTCPServer(('127.0.0.1',8877),functools.partial(Q,directory=D)); threading.Thread(target=H.serve_forever,daemon=True).start()
PAIRS=[('youyou',-19.0,-5.9,2.6),('oudi',-17.4,-7.3,2.9),('paipai',18.6,-6.6,3.5),('beibei',16.7,-7.4,3.1),('tangtuan',-21.6,-46.6,2.4),('jiaxun',-19.6,-45.4,2.6),('jiashuo',19.3,-46.9,-2.5),('hanhan',17.6,-44.6,-2.6)]
ROW=['jiashuo','jiaxun','tangtuan','paipai','youyou','hanhan','beibei','oudi']
def people(g,k):
    if k in('dawn','group'):
        for i,n in enumerate(ROW): x=(i-3.5)*1.32; g.evaluate('a=>pose(...a)',[n,x,-20.6+abs(i-3.5)*.12,-x*.05,'cheer' if i in(3,5) else 'idle',.45 if i==3 else .16 if i==5 else .1+i*.11])
    else:
        for i,(n,x,z,y) in enumerate(PAIRS): g.evaluate('a=>pose(...a)',[n,x,z,y,'walk' if n=='hanhan' else 'idle',.5 if n=='hanhan' else .1+i*.11])
VIEW=dict(night=([0,10.2,18.5],[0,6.6,-30],57),dawn=([0,10.2,18.5],[0,6.6,-30],57),group=([.8,2.15,-13.1],[0,2.75,-30],50),play=([-21.4,2.5,-1.0],[-8.5,6.2,-24],60))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(900000); g.on('console',lambda m:print('[page]',m.text[:600]) if m.type in('error','warning') else None); g.on('pageerror',lambda e:print('[err]',str(e)[:600]))
    t=time.time(); g.goto('http://127.0.0.1:8877/index.html'); g.wait_for_function('window.ready||window.fail'); print('动作',{a:[c for c in v if 'idle' in c or 'cheer' in c] for a,v in (g.evaluate('window.clips') or {}).items()}); print('搭好',round(time.time()-t),'秒',g.evaluate('[window.crown,window.oakInfo,window.fail,Object.values(window.clips||{})[0]]'))
    for k in want:
        t=time.time(); g.evaluate('a=>mood(...a)',[0 if k not in('dawn','group') else 1,1 if k=='group' else 0]); people(g,k); w,h=int(1920*S)*SS,int(1080*S)*SS; pos,look,fov=VIEW[k]
        d=g.evaluate('a=>shot(...a)',[w,h,pos,look,fov]); im=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),1)
        if SS>1: im=cv2.resize(im,None,fx=1/SS,fy=1/SS,interpolation=cv2.INTER_AREA)
        q=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); br=np.clip(q.astype(np.int16)-(235 if k=='group' else 205 if k=='dawn' else 170),0,255).astype(np.uint8); gl=cv2.addWeighted(cv2.GaussianBlur(br,(0,0),5*S+.5),1.,cv2.GaussianBlur(br,(0,0),18*S+.5),1.,0); im=cv2.add(im,cv2.resize(cv2.convertScaleAbs(gl,alpha=.55),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR))
        cv2.imwrite(f'{out}/{k}.png',im); print(k,im.shape,round(time.time()-t),'秒',g.evaluate('window.info'))
    b.close()
