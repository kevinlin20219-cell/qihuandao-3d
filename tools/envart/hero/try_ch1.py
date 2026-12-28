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
ROCK=(-5.7,0.,-14.2); BO=(0.,-30.)   # 主石 A、大圆石的位置
def unroot(f):
  """拱树原来的根是照旧石头长的，新石头比它高，埋住了还翘出来一根：拿掉主石这一侧的 7 根细根（新的根在 rootA 里），插进新石头里的柳条也拿掉"""
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; M=heropack.read(f); m=M['arch']; p=m['p']+np.array([-ROCK[0],0,-15.296875-ROCK[2]]); i=m['i'].astype(int); _,w=np.unique(p.round(3),axis=0,return_inverse=True); q=w.ravel()[i]; e=np.r_[q[:,[0,1]],q[:,[1,2]]]; lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(w.max()+1,)*2),False)[1][q[:,0]]; k=np.ones(len(i),bool); n=[0,0]
  R=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm')['rockA']; from scipy.spatial import Delaunay; H=Delaunay(R['p'][R['p'][:,1]>.2])
  for c in np.unique(lb):
    t=lb==c; v=p[np.unique(i[t])]; wood=m['c'][i[t][0,0],3]==0; near=(np.abs(v[:,0]).max()<3.2)&(np.abs(v[:,2]).max()<3.); east=v[:,0].min()+ROCK[0]>3.   # 右脚那边也有 7 根：大半埋在新石头里，只露出一小截像钩子，一起拿掉，换成一圈草
    if wood and (near or east) and t.sum()==60: k[t]=False; n[0]+=1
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
  R_=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm')['rockA']['p']; drop(('clov','fern','grass','lup','dais','flower','moss','fung','bush','herb','leaf'),lambda x,y,z:(np.abs(x-ROCK[0])<2.9)&(np.abs(z-ROCK[2])<2.6)&(y>.5))   # 旧石头上的小草，会从新石头侧面戳出几片叶子
  # 平顶上、树干脚边长几丛真的草和小蕨：草皮不像一块地毯，树干也不是直接插在石头上
  import try_wall as tw; r=np.random.default_rng(5); T=tw.Tops(tw.tris([('rockA',*ROCK,0.,1.)]))
  for k,n,a,b,rr in(('fern',5,.42,.66,(.55,1.15)),('grassT',16,.45,.8,(.5,1.3)),('grass',26,.5,.95,(.5,1.45)),('clov',3,.6,.9,(.7,1.2))):
    for c in((1.02,-.72),(.10,-.30)):
      for w in r.uniform(0,6.28,n//2+1):
        x,z=ROCK[0]+c[0]+np.sin(w)*r.uniform(*rr),ROCK[2]+c[1]+np.cos(w)*r.uniform(*rr); t=T.at(x,z)
        if t and 2.5<t[0][0]<3.6 and t[0][1]>.85: add(k,x,t[0][0]-.04,z,r.uniform(0,6.28),r.uniform(a,b),r.random())
  if 'wallA' in names: import try_wall; try_wall.go(P,add,drop,xyz); try_wall.sink(f+'terrain.wasm')
  P.pop('ivyE',None)   # 重新垂几条试过，成排挂着像假发，不要了
  # ---- 剩下的旧石头一对一换掉：位置、朝向、大小都不动（外壳是照旧石头量的，碰撞还对得上） ----
  for a,b in(('big0','rockB'),('big1','rockC'),('big2','rockD'),('big3','rockE'),('big4','rockF'),('rock0','pebA'),('rock1','pebB'),('rock3','pebC')):
    if b in names and a in P: P[b]=P.pop(a)
  if 'rockD' in P:   # 斜插的石头不能一排都是：隔一块换成平顶、层叠、叠靠的
    v=P['rockD']; q=xyz(v); o=np.argsort(q[:,2]*1.7+q[:,0]); g=np.zeros(len(v),int); g[o]=np.arange(len(v))%4; P['rockD']=v[g==0]
    for i,k in((1,'rockF'),(2,'rockC'),(3,'rockB')): P[k]=np.concatenate([P[k],v[g==i]])
  # 藤门和坡道边上叠靠的大石头太多，像同一块：一半换成竖裂、平顶
  v=P['rockF']; q=xyz(v); o=np.argsort(q[:,2]+q[:,0]*.37); g=np.zeros(len(v),int); g[o]=np.arange(len(v))%4; P['rockF']=v[(g==0)|(g==2)]
  for i,k in((1,'rockB'),(3,'rockE')): P[k]=np.concatenate([P[k],v[g==i]])
  v=P['rockE']; q=xyz(v); m=np.hypot(q[:,0]-10.2,q[:,2]+48.6)<.3   # 桥头右边那块石台放大了两倍多，贴图撑糊了：换成本来就大的主石 A
  if m.any(): x_,y_,z_=q[m][0]; P['rockE']=v[~m]; add('rockA',x_,y_-.05,z_,4.26,.80,.6)
  # 拱树右脚：树干脚边一圈草、蕨和小石头，不是直接插在石头上
  import try_wall as tw; r=np.random.default_rng(15); B=[(k,*q_,v_['y']/255*2*np.pi,v_['p'][3]/3000.) for k in('rockB','rockC','rockD','rockE','rockF') for q_,v_ in zip(xyz(P[k]),P[k]) if np.hypot(q_[0]-4.9,q_[2]+14.7)<3.5]; T=tw.Tops(tw.tris(B)); n=0
  for k,m_,a,b,rr in(('fern',7,.45,.70,(.55,1.0)),('grassT',14,.45,.8,(.5,1.2)),('grass',26,.5,.95,(.45,1.3)),('clov',8,.6,.9,(.5,1.2)),('pebB',4,.10,.16,(.6,1.0))):
    for w in r.uniform(0,6.28,m_):
      d_=r.uniform(*rr); x,z=4.95+np.sin(w)*d_,-14.75+np.cos(w)*d_; t=T.at(x,z)
      if t and t[0][1]>.70: add(k,x,t[0][0]-.05,z,r.uniform(0,6.28),r.uniform(a,b),r.random()); n+=1
  print('拱树右脚补草',n,'石头',len(B))
  # 人走得到的地方：每块大石头背着路的一侧配一块矮的靠石，大中小成组，不是孤零零一块
  import try_wall as tw; r=np.random.default_rng(77); N=[]
  for k in('rockB','rockC','rockD','rockE','rockF'):
    for (x,y,z),s_ in zip(xyz(P[k]),P[k]['p'][:,3]/3000.):
      if not((abs(x)<17)and(-46<z<20 or -90<z<-73)) or s_<.6: continue
      a=np.arctan2(np.sign(x) or 1.,r.uniform(-1.6,1.6)); t=s_*r.uniform(.42,.62); u,v_=x+np.sin(a)*s_*1.12,z+np.cos(a)*s_*1.12; h=float(tw.hy([u],[v_])[0]); kk=[q_ for q_ in('rockB','rockC','rockD','rockE') if q_!=k][r.integers(3)]
      if abs(h-y)<1.0*s_ and abs(u)>abs(x)+.1: N.append((kk,u,h-.12*t,v_,r.uniform(0,6.28),t,r.random()))
  [add(*n_) for n_ in N]; print('靠石',len(N))
  # 大圆石脚下两侧压一圈碎石（路当中留空）
  for a in np.r_[r.uniform(.75,2.4,9),-r.uniform(.75,2.4,9)]:
    u,v_=np.sin(a)*r.uniform(1.55,2.3),BO[1]+np.cos(a)*r.uniform(1.5,2.1); h=float(tw.hy([u],[v_])[0]); g=r.choice([.09,.14,.22]); add(('pebA','pebB','pebC')[r.integers(3)],u,h-g*.12,v_,r.uniform(0,6.28),g,r.random())
  # 瀑布两边和落水口：垫几块大石头，盖住水后面露出来的旧崖面
  for k,x,y,z,yw,s_ in(('rockF',-17.0,-9.3,-67.7,.5,2.0),('rockB',-17.7,-7.1,-69.3,2.2,1.55),('rockE',-18.0,-11.25,-66.2,1.1,1.5),('rockC',-22.9,-11.2,-66.9,.3,1.35),('rockF',-18.6,-10.6,-68.3,3.6,1.3)): add(k,x,y,z,yw,s_,.4)
  if 'stepA' in names:
    import try_wall as tw; M=heropack.read(f+'common.wasm'); M.update(heropack.read(f+'models.wasm'))
    def seen(k):   # 旧的有七十来块整块埋在土里、本来就看不见，那些不换：不然路上凭空多出石板来
      v=P[k]; q=xyz(v); s_=v['p'][:,3:4]/3000.; w=v['y'][:,None]/255*2*np.pi; c,s1=np.cos(w),np.sin(w); H=[]
      for n in((k,) if k in M else [k+c_ for c_ in'012']): p=M[n]['p']; H.append((q[:,1:2]+p[None,:,1]*s_-tw.hy(q[:,:1]+(p[None,:,0]*c+p[None,:,2]*s1)*s_,q[:,2:3]+(-p[None,:,0]*s1+p[None,:,2]*c)*s_)).max(1))
      m=np.median(H,0)>.004; print('踏脚石',k,len(v),'旧的看得见',int(m.sum())); return v[m]
    v=np.concatenate([seen(k) for k in('tstone','paver0','paver1','paver2') if k in P]); [P.pop(k,None) for k in('tstone','paver0','paver1','paver2')]; q=xyz(v); v=v[tw.hy(q[:,0],q[:,2])-q[:,1]<.03]; q=xyz(v); from scipy.spatial import cKDTree; nb=np.array([len(a)-1 for a in cKDTree(q[:,[0,2]]).query_ball_point(q[:,[0,2]],1.7)]); lone=(np.abs(q[:,0])<3.2)&(((nb<3)&(q[:,2]<-2))|((q[:,2]<-24)&(q[:,2]>-30))); print('光土路上零星的石板拿掉',int(lone.sum())); v=v[~lone]   # 成片铺的留着；土路当中孤零零几块，怎么做都像搁在路上的瓦片
    v['y'][:]=np.random.default_rng(12).integers(0,256,len(v)); j=np.random.default_rng(9).integers(0,6,len(v))
    for i,c in enumerate('ABCDEF'):   # 每块按自己的顶面和脚下的地算高低：只抬到整块刚好露出来（顶面九成四高出地面一厘米多）。半埋的像碎玻璃片，抬太高人走上去鞋会陷进石头
      m=M['step'+c]; p=m['p'].astype(float); t_=p[m['i'].astype(int)]; n=np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0]); a=np.linalg.norm(n,axis=1); k=(n[:,1]/(a+1e-12)>.80)&(t_[:,:,1].mean(1)>p[:,1].max()-.07); t_,a=t_[k].mean(1),a[k]; P['step'+c]=w_=v[j==i]
      for u,(x,y,z),s_,w in zip(range(len(w_)),xyz(w_),w_['p'][:,3]/3000.,w_['y']/255*2*np.pi):
        co,si=np.cos(w),np.sin(w); d=t_[:,1]*s_-tw.hy(x+(t_[:,0]*co+t_[:,2]*si)*s_,z+(-t_[:,0]*si+t_[:,2]*co)*s_); o=np.argsort(d); h=.012-d[o][np.searchsorted(np.cumsum(a[o])/a.sum(),.06)]
        w_['p'][u,1]=np.ceil(((h if abs(h-y)<.09 else y)+256)*128)   # 坡上高低差太大的，照旧石头的高度
  # 人走得到的地方，大石头脚下补一圈草和小蕨：底边不是一刀切平插在地上
  import try_wall as tw; r=np.random.default_rng(31); n=0
  for k in('rockB','rockC','rockD','rockE','rockF'):
    if k not in P: continue
    for (x,y,z),s_ in zip(xyz(P[k]),P[k]['p'][:,3]/3000.):
      if not((abs(x)<17)and(-46<z<20 or -90<z<-73)): continue
      for a in np.arange(0,6.28,.42)+r.uniform(-.15,.15,15):
        R_=s_*r.uniform(.86,1.10); u,v_=x+np.sin(a)*R_,z+np.cos(a)*R_; h=float(tw.hy([u],[v_])[0])
        if abs(h-y)>1.6*s_ or (abs(u)<2.2 and z>-46): continue   # 路中间不种
        for kk,p_,a_,b_ in(('grass',.95,.7,1.3),('grassT',.40,.5,.95),('fern',.16,.45,.75)):
          if r.random()<p_: add(kk,u+r.normal(0,.10),h-.03,v_+r.normal(0,.10),r.uniform(0,6.28),r.uniform(a_,b_),r.random()); n+=1
      for a in r.uniform(0,6.28,9):   # 脚边几块崩下来的小石头：大中小有三档，石脚不是一刀插进草里
        R_=s_*r.uniform(.88,1.22); u,v_=x+np.sin(a)*R_,z+np.cos(a)*R_; h=float(tw.hy([u],[v_])[0]); g=r.choice([.08,.11,.16,.24],p=[.35,.3,.22,.13])*min(1.3,s_)
        if abs(h-y)<1.2*s_ and not(abs(u)<2.6 and z>-46 or abs(u)<1.9): add(('pebA','pebB','pebC')[r.integers(3)],u,h-g*.10,v_,r.uniform(0,6.28),g,r.random()); n+=1
  for k in['step'+c for c in 'ABCDEF']:   # 路外面的踏脚石边上长几根短草，像埋了很久
    if k not in P: continue
    for (x,y,z),s_ in zip(xyz(P[k]),P[k]['p'][:,3]/3000.):
      for a in r.uniform(0,6.28,2):
        u,v_=x+np.sin(a)*.54*s_,z+np.cos(a)*.48*s_; h=float(tw.hy([u],[v_])[0])
        if abs(h-y)<.12 and (abs(u)>3.2 or z>8): add('clov',u,h-.01,v_,r.uniform(0,6.28),r.uniform(.28,.5),r.random())
  print('石头脚下补草和碎石',n)
  wr(f+'place.wasm',P); print({k:len(P[k]) for k in P if k.startswith(('rock','root','talus','wall','peb','step'))})
if __name__=='__main__': main('old' in sys.argv)
