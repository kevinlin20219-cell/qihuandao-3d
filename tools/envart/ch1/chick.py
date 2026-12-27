#!/usr/bin/env python3
"""从窝里掉下来的小小鸟：小鸟哥哥（蓝山雀）的弟弟。一身绒毛、大眼睛、短翅膀、还带黄边的嘴，飞不了。
做法和 animals.py 一样（光滑融合的体块 → 网格 → 骨骼权重），外面再插一层绒毛。结果加进 site/models/ch1_env/animals.wasm 的 chick 一项，不多下载文件。
重跑 animals.py 以后要再跑一次本文件（mk1.sh 里已经接好）。"""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+'/animals.py',encoding='utf-8').read().split('# ================= 松鼠')[0])
R=np.random.default_rng(12); NB=['root','body','head','jaw','eyeL','eyeR','wingL','wingR','legs']
BN=dict(names=NB,parent=[-1,0,1,2,2,2,1,1,0],pos=[[0,0,0],[0,.045,0],[0,.098,.012],[0,.1130,.050],[.0300,.1275,.0590],[-.0300,.1275,.0590],[.060,.086,.006],[-.060,.086,.006],[0,.028,0]])
# ---------- 身子：圆肚子、大脑袋，几乎看不出脖子 ----------
Pt=[(1,ell((0,.064,-.008),(.0690,.0540,.0700)),.02),(1,ell((0,.058,.022),(.0590,.0460,.0540)),.030),(2,ell((0,.1240,.016),(.0600,.0515,.0555)),.026),(1,ell((0,.074,-.078),(.017,.009,.022),.45),.022)]
for s in(1,-1): Pt+=[(2,ell((s*.031,.110,.038),(.0265,.0225,.0260)),.022)]
def lump(p): return .0016*np.sin(p[...,0]*170+p[...,1]*60)*np.sin(p[...,1]*150-p[...,2]*70)
v,n,f,W=build(Pt,(-.09,.0,-.12),(.09,.215,.10),.0042,2600,lump); bi,bw=skin(np.concatenate([W,np.full((len(W),1),9.)],1),.010)
capc,capl,olv,yel,crm,chk,wng,wngl,lin,ros=[hx(c) for c in('#4f97cf','#a9d6f0','#93a860','#ffd24d','#fff0b4','#fff8e4','#4d8ec6','#b9def2','#33567e','#ffb48a')]
def paint(v,n):
  c=mix(np.tile(olv,(len(v),1)),yel,ss(-.30,.42,.80*n[:,2]-.55*n[:,1]+.9*(v[:,2]-.004)/.06)); c=mix(c,crm,ss(.046,.018,v[:,1])*.70)
  hd=ss(.086,.102,v[:,1]+.10*v[:,2]); y=v[:,1]-.10*(v[:,2]-.02); h=mix(np.tile(chk,(len(v),1)),capc,ss(.1405,.1500,y+.10*np.abs(v[:,0])*(v[:,2]>.03))); bk=ss(-.004,-.030,v[:,2]); h=mix(h,mix(np.tile(capc,(len(v),1)),olv,ss(.135,.104,v[:,1])),bk)
  ey=np.abs(v[:,1]-.1290-.05*(.054-v[:,2])); h=mix(h,lin,ss(.0058,.0028,ey)*ss(.016,.030,np.abs(v[:,0]))*ss(-.034,-.012,v[:,2])*.55)
  rc=np.hypot(np.hypot(np.abs(v[:,0])-.0415,v[:,1]-.1080),v[:,2]-.050); h=mix(h,ros,ss(.0165,.0050,rc)*.62); return mix(c,h,hd)
col=paint(v,n); PARTS=[(v,n,f,np.clip(col,0,1),bi,bw)]
bone=lambda b,m:(np.tile([b,0,0,0],(m,1)).astype(np.uint8),np.tile([255,0,0,0],(m,1)).astype(np.uint8))
# ---------- 翅膀：短短一片，带三根刚冒头的羽毛 ----------
for s,b in((1,6),(-1,7)):
  P=[(0,ell((s*.0690,.072,-.010),(.0125,.026,.036),-.30,s*.26),.004)]+[(0,ell((s*(.0745-.002*k),.055+.011*k,-.040-.005*k),(.0068,.0078,.023),-.50+.12*k,s*.20),.005) for k in range(3)]
  lo=np.minimum((s*.040,.02,-.10),(s*.104,.02,-.10)); hi=np.maximum((s*.040,.115,.045),(s*.104,.115,.045)); w,m,g,_=build(P,lo,hi,.0036,420); c=mix(np.tile(wng,(len(w),1)),wngl,ss(.35,.8,.5+.5*np.sin((w[:,2]*.8-w[:,1])*210))*.55); c=mix(c,crm,ss(-.046,-.060,w[:,2])*.8); PARTS.append((w,m,g,c,*bone(b,len(w))))
# ---------- 眼睛、嘴、脚 ----------
for s,b in((1,4),(-1,5)): PARTS+=[solid((s*.0305,.1275,.0605),.0150,14,hx('#1a1210'),b,(.80,1.06,.72)),solid((s*.0345,.1335,.0700),.0046,8,(1,1,1),b),solid((s*.0285,.1228,.0708),.0020,6,(.85,.93,1),b)]
bk,bkd,lip,mou=[hx(c) for c in('#ff9f2e','#e88418','#ffe27a','#d8432f')]
def beak(c,r,col,b,sq,tap):
  """圆头小锥：球往前收尖"""
  q=list(solid((0,0,0),r,14,col,b,sq)); P=q[0]; t=np.clip(P[:,2]/(r*sq[2]),0,1); P[:,0]*=1-tap*t**1.4; P[:,1]*=1-.35*t; q[0]=P+np.array(c); return tuple(q)
PARTS+=[beak((0,.1160,.0690),.0128,bk,2,(1.12,.62,1.55),.74),solid((0,.1098,.0655),.0112,12,mou,2,(1.04,.80,1.24)),beak((0,.1078,.0655),.0126,bkd,3,(1.06,.50,1.52),.70)]
for s in(1,-1): PARTS+=[solid((s*.0142,.1130,.0630),.0052,8,lip,2,(.9,.85,1))]
def rod(a,b,r,c=hx('#f08a4a')):
  a,b=np.array(a,float),np.array(b,float); d=nz(b-a); s_=nz(np.cross(d,[.3,.2,1.])); u=np.cross(d,s_); q=[s_*np.cos(t)+u*np.sin(t) for t in np.arange(5)*1.2566]; P=np.array([a+x*r for x in q]+[b+x*r*.8 for x in q]+[b+d*r*.8]); I=[[i,(i+1)%5,5+i] for i in range(5)]+[[(i+1)%5,5+(i+1)%5,5+i] for i in range(5)]+[[5+i,5+(i+1)%5,10] for i in range(5)]; return P,np.array(q+q+[d]),np.array(I),np.tile(c,(11,1)),*bone(8,11)
for s in(1,-1):
  PARTS.append(rod((s*.024,.026,.004),(s*.026,.006,.012),.0054))
  for a in(-.55,0,.55,3.14): PARTS.append(rod((s*.026,.0055,.012),(s*.026+np.sin(a)*.025,.0040,.012+np.cos(a)*(.028 if a<3 else .015)),.0044))
# ---------- 绒毛：一根根小尖片插在身上，根部颜色跟身子，尖上浅一点；法线用身子的，光照是软的 ----------
A=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); cum=np.cumsum(A)/A.sum()
def tufts(m,sel,L,wd,out,tipc,k=.30,flow=None):
  P=[];N=[];C=[];B=[];Wt=[];I=[]; tr=0
  while len(P)<m*5 and tr<m*40:
    tr+=1; t=f[np.searchsorted(cum,R.random())]; r1,r2=R.random(2); r1=np.sqrt(r1); q=np.array([1-r1,r1*(1-r2),r1*r2]); p=q@v[t]; nn=nz(q@n[t])
    if not sel(p,nn): continue
    fl=np.array([0,-.70,-.60]) if p[1]<.100 else np.array([0,.10,-1.]); fl=fl if flow is None else np.array(flow(p,nn),float); fl=nz(fl-nn*(fl@nn)); d=nz(nn*out+fl+R.normal(0,.16,3)); sd=nz(np.cross(d,nn)); l=L*R.uniform(.75,1.25); w=wd*R.uniform(.85,1.2); c=paint(p[None],nn[None])[0]; o=len(P); b0=p-nn*.0025
    P+=[b0-sd*w*.7,b0+sd*w*.7,p+d*l*.55-sd*w,p+d*l*.55+sd*w,p+d*l-nn*l*.10]; N+=[nn]*4+[nz(nn+[0,.15,0])]; C+=[c*.965,c*.965,c,c,c+(tipc-c)*k]; i=t[np.argmax(q)]; B+=[bi[i]]*5; Wt+=[bw[i]]*5; I+=[[o,o+1,o+2],[o+1,o+3,o+2],[o+2,o+3,o+4]]
  return np.array(P),np.array(N),np.array(I),np.clip(np.array(C),0,1),np.array(B),np.array(Wt)
face=lambda p:p[2]>.044 and .094<p[1]<.144 and abs(p[0])<.050   # 脸上不插，眼睛和嘴要干净
wh=np.array([1.,1.,.94])
PARTS+=[tufts(1250,lambda p,q:not face(p) and p[1]>.014,.0175,.0043,.44,wh,.17),
  tufts(26,lambda p,q:p[1]>.166 and -.012<p[2]<.034 and abs(p[0])<.016,.0300,.0040,1.5,capl,.45,lambda p,q:(p[0]*14,.6,-.9)),        # 头顶一小撮呆毛
  tufts(70,lambda p,q:abs(p[0])>.050 and .092<p[1]<.122 and p[2]>-.005,.0195,.0044,.55,wh,.20,lambda p,q:(np.sign(p[0])*.6,-.8,-.5)),  # 腮帮子
  tufts(60,lambda p,q:p[2]<-.056 and p[1]<.095,.0215,.0045,.50,wh,.18,lambda p,q:(0,.10,-1.))]                                          # 屁股
Q=join(PARTS); print('小小鸟',len(Q[0]),'点',len(Q[2]),'面，高',round(float(Q[0][:,1].max()),3))
# ---------- 加进 animals.wasm ----------
F=D+'/animals.wasm'; raw=open(F,'rb').read(); jl=struct.unpack('<I',raw[:4])[0]; hd=json.loads(raw[4:4+jl]); blob=raw[4+jl:]
if 'chick' in hd: blob=blob[:hd['chick']['geo'][0]]
a,b,t,c,bi,bw=Q; o=len(blob); blob+=np.round(np.array(a)*20000).astype('<i2').tobytes()+(b'\0\0' if len(a)%2 else b'')+np.concatenate([np.round(nz(np.array(b))*127),np.zeros((len(a),1))],1).astype('i1').tobytes()+np.concatenate([np.round(np.clip(c,0,1)*255),np.zeros((len(a),1))],1).astype('u1').tobytes()+np.array(bi,np.uint8).tobytes()+np.array(bw,np.uint8).tobytes()+np.array(t).astype('<u2').tobytes(); blob+=b'\0'*(-len(blob)%4)
hd['chick']=dict(bones=BN,geo=[o,len(a),len(t)*3]); j=json.dumps(hd,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(F,'wb').write(struct.pack('<I',len(j))+j+blob); print('animals.wasm',(len(j)+len(blob))//1024,'KB')
