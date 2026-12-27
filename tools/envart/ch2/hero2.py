#!/usr/bin/env python3
"""第二章换上通用精修的石头、阔叶树、针叶树、灌木、蕨、藤（用户 12-27 18:19 要的）。樱花在 ch2_world.ts 里接（hero_sakura.ts）。
从固定的旧布点 BASE 开始，重复跑结果一样。重新布点（bake.py + pack2.py）以后：把新文件提交一次，BASE 换成那个提交号，再跑本文件。
只换模型和石头的种类、大小，位置不动；没有新模型的（柳树、白桦、芦苇、睡莲、花草、栅栏、道具）留着。"""
import os,sys,subprocess,io,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H+'/../../..'); sys.path[:0]=[G+'/tools/envart/hero',H]; import heropack,try_ch1
BASE='4fd5a0e'; W='site/models/ch2_art_c12/w2/'; D=G+'/'+W; V1=G+'/site/models/hero_v1/'; git=lambda f:subprocess.check_output(['git','-C',G,'show',f'{BASE}:{W}{f}'])
for f in('place.wasm','models.wasm'): open(D+f,'wb').write(git(f))
P=try_ch1.rd(open(D+'place.wasm','rb').read()); xyz=try_ch1.xyz
new={}
def put(k,v,f=1.,dy=0.):
    if not len(v): return
    v=v.copy(); v['p'][:,3]=np.clip(np.round(v['p'][:,3]*f),1,65535); v['p'][:,1]+=np.uint16(round(dy*128)); new.setdefault(k,[]).append(v)
# ---- 石头：大的换主石 B–F，小的换小石头；同一片里种类打散 ----
R=np.concatenate([P.pop(f'rock{k}') for k in range(5)]); s=R['p'][:,3]/3000; q=xyz(R); A=(np.hypot(q[:,0]-24.5,q[:,2]+.6)<.4); R['p'][A,1]-=np.uint16(26); F=(np.abs(q[:,0]-35.34)<.1)&(q[:,2]>72)&(q[:,2]<74.3); assert F.sum()==2; R['p'][F,0]-=np.uint16(115); # 出口栅栏从两块石头里穿出来：石头往外挪
h=(np.sin(q[:,0]*12.9898+q[:,2]*78.233)*43758.5453)%1; h[A]=.3; # 东岸栅栏后那块：原来分到的石头远看像一只站着的白色动物
big=s>=.62
for i,k in enumerate(('rockB','rockC','rockD','rockE','rockF')): put(k,R[big&((h*5).astype(int)==i)],{'rockB':1.02,'rockC':1.05,'rockD':.98,'rockE':.92,'rockF':.96}[k])
for i,k in enumerate(('pebA','pebB','pebC')): put(k,R[~big&((h*3).astype(int)==i)],.82)
v=P['vine']; q=xyz(v); P['vine']=v[np.hypot(q[:,0]-16.3,q[:,2]-33.5)>.3] # 峡谷出口左边那丛藤挂在石台前面没有着落，去掉
# ---- 补种：对岸草地、蘑菇圈两处太空，一小丛一小丛地种花和蕨（x, z, 半径, 种类, 几棵）----
rg=np.random.default_rng(12)
for x,z,r,k,n in[(7.7,-28.9,.62,'flW',12),(6.5,-29.7,.45,'flY',8),(8.7,-30.4,.55,'flP',9),(8.9,-28.3,.35,'fern',2),(6.0,-31.3,.4,'flB',7),(-15.0,-31.6,.6,'flW',12),(-18.9,-32.6,.55,'flY',9),(-14.9,-29.6,.5,'flB',8),(-16.2,-33.6,.5,'flW',8),(-19.4,-30.4,.35,'fern',2),(-15.4,-33.2,.3,'fern',2),(-7.9,-37.2,.45,'flW',8),(-6.2,-37.0,.4,'flB',7),(-8.4,-36.2,.45,'flY',7),(-6.9,-36.0,.4,'flP',6),(-6.2,-38.8,.3,'fern',2),(-7.9,-38.7,.3,'fern',2),(7.9,-37.3,.45,'flW',8),(6.2,-37.1,.4,'flY',6),(36.5,70.0,.35,'flP',7),(36.6,71.7,.45,'flW',8),(37.9,69.3,.3,'flB',5)]:
    A=P[k]; V=A[rg.integers(0,len(A),n)].copy(); ph=rg.uniform(0,6.283,n); d=r*np.sqrt(rg.uniform(0,1,n)); V['p'][:,0]=np.round((x+np.cos(ph)*d)*128)+32768; V['p'][:,1]=32768; V['p'][:,2]=np.round((z+np.sin(ph)*d)*128)+32768; V['y']=rg.integers(0,256,n); P[k]=np.concatenate([A,V])
v=P.pop('reef'); put('reef',v,1.,.22) # 河里的礁石：换主石后抬高一点，水线以上才有个头
# ---- 古碑脚下：碑底和垫脚石压着一道亮边，像没埋进土里。贴着石头脚边补一圈矮草和小石子（碑在 (10.5,-33)，朝向 .52）----
rs=np.random.default_rng(33); cs_,sn_=np.cos(.52),np.sin(.52)
def foot(k,L,sc,dy=0.):
    A=P[k] if k in P else np.concatenate(new[k]); V=A[rs.integers(0,len(A),len(L))].copy()
    for i,(a_,b_) in enumerate(L): V['p'][i]=[round((10.5+a_*cs_+b_*sn_)*128)+32768,round(dy*128)+32768,round((-33-a_*sn_+b_*cs_)*128)+32768,round(sc*(.8+.4*rs.random())*3000)]
    V['y']=rs.integers(0,256,len(L)); (P.__setitem__(k,np.concatenate([P[k],V])) if k in P else new[k].append(V))
foot('grass',[(x_+rs.uniform(-.05,.05),.36+.10*rs.random()) for x_ in np.linspace(-.52,.60,9)]+[(-.70+.42*np.cos(t),.30+.40*np.sin(t)) for t in np.linspace(.2,3.0,8)]+[(.72+.38*np.cos(t),.20+.38*np.sin(t)) for t in np.linspace(.1,2.8,8)],.52)
foot('pebA',[(-.10,.47),(.20,.50),(-.38,.62),(.62,.60)],.075,.0); foot('pebC',[(.05,.56),(-.86,.76),(.90,.60)],.06,.0)
# ---- 林边：正挡着两只小鹿的那丛大灌木换成一丛矮蕨（用户 12-27 21:22）----
v=P['bushA']; q=xyz(v); m=np.hypot(q[:,0]-24.41,q[:,2]+5.31)<.1; assert m.sum()==1; w=v[m].copy(); w['p'][:,3]=round(1.0*3000); P['bushA']=v[~m]; P['fern']=np.concatenate([P['fern'],w])
# ---- 出口左边：那几块石头朝镜头的一面背着光，远看像一个灰方块。石头前面补一丛蕨、两丛矮灌木（12-27 夜）----
for k,x_,z_,sz,yw in(('bushB',44.62,68.50,.62,40),('bushB',45.22,68.30,.50,150),('fern',44.95,68.05,.70,90),('fern',44.25,68.72,.75,210)): V=P[k][:1].copy(); V['p'][0]=[round(x_*128)+32768,32768-3,round(z_*128)+32768,round(sz*3000)]; V['y']=yw; P[k]=np.concatenate([P[k],V])
P.update({k:np.concatenate(v) for k,v in new.items()}); try_ch1.wr(D+'place.wasm',P)
# ---- 模型：拷进本章的包，去掉不再用的旧模型 ----
N=[]
for f,n in(('hero',['rockB','rockC','rockD','rockE','rockF','pebA','pebB','pebC','stepD']),('trees',['treeA','treeA_b','treeA_c','treeD','treeD_b']),('pines',['firA','firA_b','firD','pinA']),('shrub',['shrA','shrA_b','shrC']),('low',['shrB','shrBf','fernA','fernA_b','vineA','vineB','vineC'])): N+=heropack.take(V1+f+'.wasm',D+'models.wasm',n)
M=heropack.read(D+'models.wasm'); [M.pop(k,None) for k in('oak','oak_b','oak_c','oak_d','oakF','oakF_b','oakF_c','pine','pine_b','pineF','pineF_b','fern','vine','vine_b','cherry_b')]; # ---- 近看的草 grassN：把原来每片草叶收细，再插进一批更细、朝向不同的；8 米以外还是原来的草 ----
def finegrass(g):
    r=np.random.default_rng(5); p,n,u,c,t=[],[],[],[],[]; nb=len(g['p'])//5; tri=g['i'][:3].astype(int)-g['i'][:3].min()
    for k in range(nb*2):
        j=k%nb; q=g['p'][j*5:j*5+5].astype(float).copy(); e=k>=nb; f=.40 if e else .52
        for a_,b_ in((0,1),(2,3)): m_=(q[a_]+q[b_])/2; q[a_]=m_+(q[a_]-m_)*f; q[b_]=m_+(q[b_]-m_)*f
        if e:
            z=r.uniform(0,6.283); C,S=np.cos(z),np.sin(z); q[:,[0,2]]=q[:,[0,2]]@np.array([[C,S],[-S,C]])*r.uniform(.75,1.1); q[2:,1]*=r.uniform(.70,1.08)
        cc=g['c'][j*5:j*5+5].copy(); cc[:,2]=r.integers(20,236); b=len(p)*5; p.append(q); n.append(g['n'][j*5:j*5+5]); u.append(g['u'][j*5:j*5+5]); c.append(cc); t.append(tri+b)
    return dict(p=np.concatenate(p).astype('<f4'),n=np.concatenate(n),u=np.concatenate(u),c=np.concatenate(c),i=np.concatenate(t).astype('<u2'))
M['grassN'],M['grassN_b']=finegrass(M['grass']),finegrass(M['grass_b']); heropack.write(D+'models.wasm',M)
print('大石头',int(big.sum()),'小石头',int((~big).sum()),'拷进模型',len(N),'包',os.path.getsize(D+'models.wasm')//1024,'KB')
