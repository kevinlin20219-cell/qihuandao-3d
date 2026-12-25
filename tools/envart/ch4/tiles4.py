#!/usr/bin/env python3
"""第四章自己的草木图集：在共用 leaf.png 的底子上换掉这一章用不到的格子（莲花、睡莲叶、白桦皮），再加一批色块。→ $OUT/leaf4.png（2048²，和共用那张同样大，换上去内存不涨）
新格子：(1,2) 龟背竹叶；(2,2) 从左到右 芭蕉叶 192 / 棕榈叶 192 / 四朵小花 128；(3.5,2) 上半砖墙、下半石砖；(3,3) 中间一条斑驳铁漆；色块第 3、4 排 = sw(32..63)"""
import numpy as np, cv2, os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w4')
src=open(HERE+'/../tiles.py').read(); g0=src.index('SH=4; F=1<<SH'); exec(src[src.index('N=2048'):src.index('SH=4; F=1<<SH')].replace('N=2048;','N=2048;',1)); exec(src[g0:src.index('\n',g0)]); a0=src.index('A=2048; im='); exec(src[a0:src.index("cluster(0,0,230")]); b0=src.index('def bloom('); exec(src[b0:src.index('for _ in range(44):')])
base=cv2.imread(OUT+'/leaf.png',-1).astype(np.float32)/255; im[:]=base[...,2::-1]; al[:]=base[...,3]
def tone(x,y,w,h,m):  # 温室里的绿更鲜一点、偏暖；只动绿的像素
  s=np.s_[y*CL:(y+h)*CL,x*CL:(x+w)*CL]; c=im[s]; g=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2])*.96)*9,0,1)[...,None]; im[s]=np.clip(c*(1-g)+c*np.array(m,np.float32)*g,0,1)
for q in((0,0,1,1),(1,0,1,1),(1,1,1,1),(3,1,1,1),(2,1,1,1),(0,1,1,2)): tone(*q,(1.10,1.06,.80))
def clear(x,y,w,h): im[y:y+h,x:x+w]=0; al[y:y+h,x:x+w]=0
clear(CL,2*CL,2*CL,CL); clear(3*CL,3*CL+256,CL,160)
r=np.random.default_rng(41)
# ---- 龟背竹：心形大叶、两侧深裂口、中脉到叶边的侧脉。叶柄在下 ----
ox,oy=CL,2*CL; t=np.linspace(0,1,60); hw=236*np.sin(np.pi*np.clip(t*.86+.10,0,1))**.62*(1-.28*t)
for sg in(-1,1):
  L=[]
  for k,(ti,w) in enumerate(zip(t,hw)):
    y=478-ti*448; f=(ti*6.2+.15)%1; cut=1-.52*np.exp(-((f-.5)/.13)**2)*(1 if .12<ti<.88 else 0); lift=-46*(w/236); L.append((256+sg*w*cut,y+lift*cut+26*(1-ti)*(1 if ti<.1 else 0)))
  mid=[(256,478-ti*448) for ti in t]; P=np.array(L+mid[::-1]); poly(P,hexc('#3f7a35')*(1.0 if sg<0 else .82),ox,oy)
  Q=np.array([(256+(x-256)*.93,y) for x,y in L]+mid[::-1]); poly(Q,hexc('#5c9c40')*(1.10 if sg<0 else .86),ox,oy)
  for k in range(7):
    ti=(k+.92)/6.6; y=478-ti*448
    if ti>.93: continue
    w=np.interp(ti,t,hw)*.9; e=(256+sg*w,y-52*(w/236)-10); d=np.array([e[0]-256,e[1]-y]); n=np.array([-d[1],d[0]])/np.linalg.norm(d); poly([np.array([256,y])+n*3.4,np.array([256,y])-n*3.4,e],hexc('#a4cf62'),ox,oy,.85)
    for j in(.35,.62): h=np.array([256,y])+d*j+np.array([0,-26]); th=np.linspace(0,6.283,14); a=np.arctan2(d[1],d[0]); 
poly([(249,512),(263,512),(259,36),(255,36)],hexc('#b4d873'),ox,oy)
# ---- 芭蕉叶（192×512）：长椭圆、边上有风撕的小口、密密的横脉 ----
ox,oy=2*CL,2*CL; t=np.linspace(0,1,80); hw=84*np.sin(np.pi*np.clip(t*.93+.05,0,1))**.55
for sg in(-1,1):
  cut=np.ones(80); [cut.__setitem__(slice(q,q+2),.45) for q in r.choice(np.arange(8,72),6,replace=False)]
  y=500-t*486; P=np.concatenate([np.stack([96+sg*hw*cut,y-14*hw/84],1),np.stack([np.full(80,96.),y],1)[::-1]]); poly(P,hexc('#6fae45')*(1.12 if sg<0 else .84),ox,oy)
  for k in range(26): yy=492-k*18.2; w=np.interp((500-yy)/486,t,hw)*.95; poly([(96,yy-1.6),(96,yy+1.6),(96+sg*w,yy-15)],hexc('#4f8a35' if k%2 else '#9ccb5e'),ox,oy,.55)
poly([(91,510),(101,510),(97.5,14),(94.5,14)],hexc('#c5dd80'),ox,oy)
# ---- 棕榈叶（192×512）：羽状 ----
ox=2*CL+192
for k in range(34):
  t_=k/34; y=496-t_*470; L_=92*np.sin(np.pi*min(1,t_*.86+.14))**.7
  for sg in(-1,1): leaf(96,y,-np.pi/2+sg*(1.12-.55*t_),L_+16,13*(1-.4*t_)+3,hexc(['#5f9a3e','#78b04a','#4f8636'][k%3])*(.85+.3*t_)*(1.06 if sg<0 else .92),ox,oy,bend=sg*.45,rib=False,tip=1.2)
poly([(92.5,512),(99.5,512),(97,16),(95,16)],hexc('#b1b968'),ox,oy)
# ---- 四朵小花（128×128）：朱槿红、天堂鸟橙、紫蝴蝶兰、白栀子 ----
ox=2*CL+384
for k,(a,c,d,n,w) in enumerate((('#e2453a','#ffd860','#b02a2a',5,.95),('#ff9a2e','#5a48a8','#e06a1a',6,.5),('#c06ae0','#fff0a0','#8a3ab8',5,.85),('#fff8ea','#f2c84a','#e8dcc0',6,.7))):
  bloom(64,64+128*k,60,n,a,c,ox,oy,w=w,ph=k,dark=.84); [poly([(64+np.cos(q)*8,64+128*k+np.sin(q)*8),(64+np.cos(q+.12)*34,64+128*k+np.sin(q+.12)*34),(64+np.cos(q-.12)*34,64+128*k+np.sin(q-.12)*34)],hexc(d),ox,oy,.5) for q in np.arange(n)*6.283/n+k]
# ---- 砖墙（256×256 = 1 米见方，左右接得上）、石砖（一块 256×256）----
def pat(n,seed): return cv2.resize(pn(6,seed,4,.55,256),(n,n))
ox,oy=3*CL+256,2*CL; al[oy:oy+512,ox:ox+256]=1; im[oy:oy+256,ox:ox+256]=hexc('#8f8168')*(1+.10*pat(256,401))[...,None]
for row in range(12):
  for c in range(-1,5):
    x0=c*64+(32 if row%2 else 0); y0=row*21.33; k=((c+(row%2))%4)*7+row*13; q=np.random.default_rng(k); col=hexc(['#a8583e','#b5694a','#98492f','#bd7a56','#8c4a38'][q.integers(5)])*q.uniform(.88,1.12)
    for dx in(0,): 
      a,b=max(x0+2,0),min(x0+62,256)
      if b<=a: continue
      Y0,Y1=int(oy+y0+2),int(oy+y0+19); im[Y0:Y1,int(ox+a):int(ox+b)]=col*(1+.14*pat(256,411)[Y0-oy:Y1-oy,int(a):int(b)])[...,None]; im[Y0:Y0+2,int(ox+a):int(ox+b)]*=1.16; im[Y1-2:Y1,int(ox+a):int(ox+b)]*=.78
m_=np.clip((pat(256,421)+.10+.9*(np.arange(256)[:,None]/256-.62))*3,0,1)[...,None]; im[oy:oy+256,ox:ox+256]=im[oy:oy+256,ox:ox+256]*(1-m_*.75)+hexc('#66803a')*(.8+.4*pat(256,431))[...,None]*m_*.75   # 砖根部长苔
oy+=256; yy,xx=np.mgrid[0:256,0:256].astype(np.float32); e=np.minimum(np.minimum(xx,255-xx),np.minimum(yy,255-yy)); ed=np.clip(e/9,0,1); st=(1+.12*pat(256,441)+.07*pn(40,442,2,.5,256))*(.62+.38*ed); im[oy:oy+256,ox:ox+256]=np.clip(hexc('#d2c7ac')*st[...,None],0,1); g_=np.clip((pat(256,451)+.05+(1-ed)*.9)*2.2,0,1)[...,None]*.55; im[oy:oy+256,ox:ox+256]=im[oy:oy+256,ox:ox+256]*(1-g_)+hexc('#8a9a58')*g_
# ---- 斑驳铁漆（512×96）----
ox,oy=3*CL,3*CL+264; al[oy:oy+104,ox:ox+512]=1; q=cv2.resize(pn(4,461,5,.6,512),(512,512))[:104]; q2=cv2.resize(pn(18,462,3,.6,512),(512,512))[:104]; f=np.clip((q+.35*q2-.30)*3.2,0,1)[...,None]; im[oy:oy+104,ox:ox+512]=np.clip(hexc('#dbe3cf')*(1+.07*q2)[...,None]*(1-f)+hexc('#86ab98')*(1+.12*q2)[...,None]*f,0,1)
# ---- 色块 32..63 ----
SW4=['#dfe6d3','#7fa998','#4f7a6e','#a9573c','#c56a42','#dd8a5c','#d9a441','#8f6424','#c77f4f','#5fa3a0','#8cc4b8','#38706f','#d3402f','#d63f7e','#f07aa6','#ffd0de','#ffd452','#f39a2c','#cfc8b4','#a9a391','#4a3524','#6f8f3c','#9aa8ab','#56646a','#8b7a58','#b9a57c','#4f9fd0','#9cc653','#6ea33c','#1c1a18','#ffe2a0','#fff6e0']
for k,c in enumerate(SW4): r_=2+k//16; k=k%16; im[A-32-32*r_:A-32*r_,1536+k*32:1536+(k+1)*32]=hexc(c); al[A-32-32*r_:A-32*r_,1536+k*32:1536+(k+1)*32]=1
so_=(al>.93).astype(np.float32); f=im.copy(); a=so_.copy()[...,None]
for s in(1,2,4,8,16,40): w=cv2.GaussianBlur(so_,(0,0),s)[...,None]+1e-5; b=cv2.GaussianBlur(im*so_[...,None],(0,0),s)/w; f=np.where(a>.5,f,b); a=np.maximum(a,(w>.02)*1.)
cv2.imwrite(OUT+'/leaf4.png',(np.concatenate([np.clip(f,0,1)[...,::-1],al[...,None]],-1)*255+.5).astype(np.uint8))
prev=np.clip(f*al[...,None]+(1-al[...,None])*np.array([.55,.35,.55]),0,1); cv2.imwrite(OUT+'/leaf4_prev.jpg',cv2.resize((prev[1024:,:,::-1]*255).astype(np.uint8),(1400,700),interpolation=cv2.INTER_AREA))
