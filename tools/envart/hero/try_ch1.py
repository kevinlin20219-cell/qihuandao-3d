#!/usr/bin/env python3
"""样品一的摆放：在第一章已经布好点的 place.wasm 上换石头（bake.py 重新布点以后要再跑一次）。先把模型拷进来，再摆。
  python3 try_ch1.py        换上新的      python3 try_ch1.py old   还原成 git 里的旧布点"""
import sys,os,json,struct,subprocess,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import heropack
G=os.path.abspath(HERE+'/../../..'); C='site/models/ch1_env/'; git=lambda f:subprocess.check_output(['git','-C',G,'show','origin/dev:'+f])
DT=np.dtype([('p','<u2',4),('y','u1'),('r','u1')])
def rd(b):
  n=struct.unpack('<I',b[:4])[0]; D=np.frombuffer(b,DT,-1,4+n); P={};o=0
  for k,c in json.loads(b[4:4+n]).items(): P[k]=D[o:o+c].copy(); o+=c
  return P
def wr(f,P):
  P={k:v for k,v in P.items() if len(v)}; h=json.dumps({k:len(v) for k,v in P.items()}).encode(); h+=b' '*(-len(h)%4); open(f,'wb').write(struct.pack('<I',len(h))+h+b''.join(v.tobytes() for v in P.values()))
xyz=lambda v:v['p'][:,:3]/128.-256
def row(x,y,z,yaw=0.,s=1.,r=.0): a=np.zeros(1,DT); a['p'][0]=[round((x+256)*128),round((y+256)*128),round((z+256)*128),round(s*3000)]; a['y']=round((yaw%(2*np.pi))/(2*np.pi)*255); a['r']=int(r*256); return a
ROCK=(-5.7,0.,-14.2)
def unroot(f):
  """拱树原来的根是照旧石头长的，新石头比它高，埋住了还翘出来一根：拿掉主石这一侧的 7 根细根（新的根在 rootA 里），插进新石头里的柳条也拿掉"""
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; M=heropack.read(f); m=M['arch']; p=m['p']+np.array([-ROCK[0],0,-15.296875-ROCK[2]]); i=m['i'].astype(int); _,w=np.unique(p.round(3),axis=0,return_inverse=True); q=w.ravel()[i]; e=np.r_[q[:,[0,1]],q[:,[1,2]]]; lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(w.max()+1,)*2),False)[1][q[:,0]]; k=np.ones(len(i),bool); n=[0,0]
  R=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm')['rockA']; from scipy.spatial import Delaunay; H=Delaunay(R['p'][R['p'][:,1]>.2])
  for c in np.unique(lb):
    t=lb==c; v=p[np.unique(i[t])]; wood=m['c'][i[t][0,0],3]==0; near=(np.abs(v[:,0]).max()<3.2)&(np.abs(v[:,2]).max()<3.)
    if wood and near and t.sum()==60: k[t]=False; n[0]+=1
    elif not wood and near and v[:,1].min()<2.9 and np.ptp(v[:,1])>1.2 and (H.find_simplex(v*[1,1,1]+[-.10,0,0])>=0).any(): k[t]=False; n[1]+=1
  M['arch']=dict(m,i=m['i'][k]); heropack.write(f,M); print('拱树：拿掉旧根',n[0],'根，插进石头的柳条',n[1],'条')
def main(old):
  P=rd(git(C+'place.wasm')); f=os.path.join(G,C)
  for n in('common.wasm','terrain.wasm','models.wasm'): b=git(C+n); open(f+n,'wb').write(b)   # 从旧包开始，重复跑结果一样
  if old: wr(f+'place.wasm',P); return
  got=heropack.take(G+'/site/models/hero_v1/hero.wasm',f+'common.wasm',[k for k in heropack.read(G+'/site/models/hero_v1/hero.wasm') if not k.endswith('_f')]); names=[a[1] for a in got]; print('拷进来',names)
  add=lambda k,*a:P.__setitem__(k,np.concatenate([P[k],row(*a)]) if k in P else row(*a))
  def drop(ks,t):
    for k in list(P):
      if any(k.startswith(q) for q in ks): m=t(*xyz(P[k]).T); m.any() and print('拿掉',k,m.sum()); P[k]=P[k][~m]
  # ---- 藤门左边的主石 ----
  drop(('big0',),lambda x,y,z:np.hypot(x+5.75,z+14.1)<.1); drop(('rock',),lambda x,y,z:(x>-8.)&(x<-3.2)&(z>-12.3)&(z<-11.)); drop(('ivyW',),lambda x,y,z:np.hypot(x+5.75,z+14.1)<.1)
  add('rockA',*ROCK); 'rootA' in names and add('rootA',*ROCK); unroot(f+'models.wasm')
  # 平顶上、树干脚边长几丛真的草和小蕨：草皮不像一块地毯，树干也不是直接插在石头上
  import try_wall as tw; r=np.random.default_rng(5); T=tw.Tops(tw.tris([('rockA',*ROCK,0.,1.)]))
  for k,n,a,b,rr in(('fern',5,.42,.66,(.55,1.15)),('grassT',16,.45,.8,(.5,1.3)),('grass',26,.5,.95,(.5,1.45)),('clov',3,.6,.9,(.7,1.2))):
    for c in((1.02,-.72),(.10,-.30)):
      for w in r.uniform(0,6.28,n//2+1):
        x,z=ROCK[0]+c[0]+np.sin(w)*r.uniform(*rr),ROCK[2]+c[1]+np.cos(w)*r.uniform(*rr); t=T.at(x,z)
        if t and 2.5<t[0][0]<3.6 and t[0][1]>.85: add(k,x,t[0][0]-.04,z,r.uniform(0,6.28),r.uniform(a,b),r.random())
  if 'wallA' in names: import try_wall; try_wall.go(P,add,drop,xyz); try_wall.sink(f+'terrain.wasm')
  wr(f+'place.wasm',P); print({k:len(P[k]) for k in P if k.startswith(('rockA','rootA','talus','wall'))})
if __name__=='__main__': main('old' in sys.argv)
