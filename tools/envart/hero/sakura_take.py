#!/usr/bin/env python3
"""把第五章做好的八种樱花树（sak5.wasm / sak5.webp）转成各章通用的：只留盛开的样子，花和树干读进来以后并成一个模型。
第五章的文件只读不改；第五章改了树形或花图，重跑本文件就行。
→ site/models/hero_v1/sakura.wasm（heropack 格式，sakA…sakH 近、sakAM 中、sakAF 远；名字后面带 _t 的是树干）、hero_sakura.webp（1024×896，只有樱花）
花：一张卡只存一个点，hero_sakura.ts 读进来展开成四个，着色器里撑开、正对镜头（src/level/hero_sakura.ts）。每个点这样存：
  vcol = 明暗、大小、随机、128–255（=花，减 128 是软硬）；uv.x = 格子 6 位 | 垂枝 1 位 | 枝向 x 9 位；uv.y = 顺枝 1 位 | 翻转 1 位 | 枝向 y 9 位 | 空 5 位
木头：vcol = 明暗、粗细、绕枝角度的 cos、0；uv.x = 沿枝长度 ÷30 米；uv.y = sin 8 位 | 软硬 8 位"""
import os,sys,json,struct,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack
S=H+'/../../../site/models/'; KIND='ABCDEFGH'
def main():
  b=open(S+'ch5_env/sak5.wasm','rb').read(); n0=struct.unpack('<I',b[:4])[0]; J=json.loads(b[4:4+n0]); base=4+n0; cell=J['cell']; pq=J['pq']; pad=lambda x:(x+3)&~3; W,HH=J['wh']
  def rd(k):
    t,off,n,*r=J[k]; p=base+off; w=3 if t=='c' else 4; g=lambda dt,c,m:np.frombuffer(b,dt,m*c,p).reshape(m,c)
    P=g('<i2',w,n); p+=pad(n*w*2); A=g('i1',4,n); p+=n*4; X=g('i1',4,n); p+=n*4; C=g('u1',4,n); p+=n*4
    return (P,A,X,C,g('u1',2,n)) if t=='c' else (P,A,X,C,g('<u2',1,r[0])[:,0].reshape(-1,3))
  used=sorted({int(i)&63 for k in KIND for s in('','M','F') for i in np.unique(rd(f'sk{k}{s}')[4][:,0])}); small=[i for i in used if cell[i][2]==256]; big=[i for i in used if cell[i][2]==512]
  # 花图：小格一排八个，大格一排四个；缩到一半
  im=Image.open(S+'ch5_env/sak5.webp').convert('RGBA'); rows=(len(small)+7)//8; hh=128*(rows+(len(big)+3)//4); O=Image.new('RGBA',(1024,hh)); new={}
  for q,i in enumerate(small): new[i]=q; x,y,w,h=cell[i]; O.paste(im.crop((x,y,x+w,y+h)).resize((128,128),Image.LANCZOS),(q%8*128,q//8*128))
  for q,i in enumerate(big): new[i]=32+q; x,y,w,h=cell[i]; O.paste(im.crop((x,y,x+w,y+h)).resize((256,128),Image.LANCZOS),(q%4*256,(rows+q//4)*128))
  f=S+'hero_v1/hero_sakura.webp'; O.save(f,quality=88,method=6,exact=True,alpha_quality=92); print('花图',O.size,'小格',len(small),'排',rows,'大格',len(big),os.path.getsize(f)//1024,'KB')
  def octa(v):
    v=v/np.maximum(np.abs(v).sum(1,keepdims=True),1e-6); x,z=v[:,0].copy(),v[:,2].copy(); m=v[:,1]<0; x2=(1-np.abs(z))*np.where(x<0,-1,1); z2=(1-np.abs(x))*np.where(z<0,-1,1); x=np.where(m,x2,x); z=np.where(m,z2,z); return [np.round((q*.5+.5)*511).astype(int) for q in(x,z)]
  R={}
  for k in KIND:
    for s in('','M','F'):
      P,A,X,C,T=rd(f'sk{k}{s}'); n=len(P); ax=X[:,:3].astype(float); al=(np.abs(ax).sum(1)>20); ox,oy=octa(np.where(al[:,None],ax,[0,127.,0])); ci=np.array([new[int(i)&63] for i in T[:,0]]); fl=(T[:,0]&64)>0; u=(ci<<10)|((A[:,3]<0).astype(int)<<9)|ox; v=(al.astype(int)<<15)|(fl.astype(int)<<14)|(oy<<5)
      col=np.stack([C[:,0],C[:,1],np.round(((C[:,2]/255*17.3+C[:,3]/255*5.1)%1)*255).astype(int),128+np.abs(A[:,3].astype(int))],1)
      Pw,Aw,Xw,Cw,Iw=rd(f'skt{k}{s}'); arc=Pw[:,3]/1000; sn=Cw[:,3].astype(int); cs=np.round((Xw[:,3]/127*.5+.5)*255).astype(int); wu=np.round(np.clip(arc/30,0,1)*65535).astype(int); wv=(sn<<8)|np.clip(np.abs(Aw[:,3].astype(int))*2,0,255); wc=np.stack([Cw[:,0],Cw[:,1],cs,np.zeros(len(Pw),int)],1); z=lambda m:np.zeros((m,1),'i1')
      R[f'sak{k}{s}']=dict(p=(P*pq).astype('f4'),n=np.c_[A[:,:3],z(n)].astype('i1'),u=np.c_[u,v].astype('u2'),c=col.astype('u1'),i=np.zeros((0,3),'u2')); R[f'sak{k}{s}_t']=dict(p=(Pw[:,:3]*pq).astype('f4'),n=np.c_[Aw[:,:3],z(len(Pw))].astype('i1'),u=np.c_[wu,wv].astype('u2'),c=wc.astype('u1'),i=Iw.astype('u2'))
    q=R[f'sak{k}']['p']; print(k,[len(R[f'sak{k}{s}']['p'])*2+len(R[f'sak{k}{s}_t']['i']) for s in('','M','F')],'面','高',round(float(q[:,1].max()),1),'冠半径',round(float(np.percentile(np.hypot(q[:,0],q[:,2]),97)),1))
  f=S+'hero_v1/sakura.wasm'; heropack.write(f,R); import gzip; d=open(f,'rb').read(); print('sakura.wasm',len(d)//1024,'KB，传输压缩后约',len(gzip.compress(d,6))//1024,'KB')
if __name__=='__main__': main()
