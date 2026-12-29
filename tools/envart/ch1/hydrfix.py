#!/usr/bin/env python3
"""绣球花重做：一朵朵四瓣小花攒成球，有花茎。原来是个贴了花纹的圆壳，侧面会被着色器当成「侧对镜头的叶片」删掉，看着破了洞（用户 12-29 20:51）。
叶丛留原来的（顶点颜色第四位 = 255），位置大小不动。由 hero1.py 接着跑；重复跑结果一样。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../hero'); import heropack
from PIL import Image
F=H+'/../../../site/models/ch1_env/models.wasm'; M=heropack.read(F); o=M['hydr']; r=np.random.default_rng(29)
keep=o['c'][:,3]==255; idx=np.cumsum(keep)-1; tri0=o['i'][keep[o['i']].all(1)]
A=np.array(Image.open(H+'/../../../site/models/ch1_env/leaf1.webp').convert('RGBA')).astype(int); uv=lambda x,y:(round((x+.5)/2048*65535),round((y+.5)/2048*65535))
def pick(rgb,x0=1050,x1=1255,y0=1300,y1=1510):   # 贴图上颜色最接近的一点，周围也要是同色
    s=A[y0:y1,x0:x1,:3]; d=np.abs(s-np.array(rgb)).sum(2)+(A[y0:y1,x0:x1,3]<250)*900; d=d+np.roll(d,2,0)+np.roll(d,-2,0)+np.roll(d,2,1)+np.roll(d,-2,1); j,i=np.unravel_index(d.argmin(),d.shape); return uv(x0+i,y0+j)
BLUE,LILA,PINK,DEEP,EYE=pick((120,130,220)),pick((165,130,215)),pick((225,145,220)),pick((120,85,160)),pick((250,245,215)); G1,G2=uv(1648,2030),uv(1712,2030)
P,N,U,C,I=[],[],[],[],[]; nz=lambda v:v/np.linalg.norm(v)
def poly(ps,ns,u,cs,f):
    b=sum(map(len,P)); P.append(np.array(ps)); N.append(np.array(ns)); U.append(np.array(u)); C.append(np.array(cs)); I.append(b+np.array(f))
def fib(n,o_): y=1-2*(np.arange(n)+.5)/n; a=np.arange(n)*2.39996+o_; q=np.sqrt(1-y*y); return np.stack([np.cos(a)*q,y,np.sin(a)*q],1)
from scipy.spatial import ConvexHull
core=fib(26,0.); cf=ConvexHull(core).simplices
for k in range(9):
    a=k*2.4+.4; e=.35+.55*((k*5)%9)/9; d=nz(np.array([np.cos(a)*np.cos(e),np.sin(e)+.15,np.sin(a)*np.cos(e)])); c=np.array([0,.28,0])+d*[.66,.60,.66]; s=r.uniform(.135,.185); rnd=int(255*r.random()); sw=76
    lit=lambda n:np.clip(.70+.30*(n@d)+.12*n[1],.34,1.)
    b0=np.array([0,.10,0])+d*[.16,.1,.16]; mid=(b0+c)/2+[0,-.04,0]                                       # 花茎
    for t in range(3):
        q=t*2.094; ax=nz(np.cross(d,[.2,.3,1.])); ay=np.cross(d,ax); w0=(ax*np.cos(q)+ay*np.sin(q))*.013; w1=(ax*np.cos(q+2.094)+ay*np.sin(q+2.094))*.013; n=nz(w0+w1)
        for p0,p1 in((b0,mid),(mid,c)): poly([p0+w0,p0+w1,p1+w1,p1+w0],[n]*4,[G2,G2,G1,G1],[(120,30,rnd,178)]*2+[(165,sw,rnd,178)]*2,[[0,1,2],[0,2,3]])
    poly(c+core*s*.90,core,[DEEP]*len(core),[(int(58*lit(n)),sw,rnd,178) for n in core],cf)                  # 花球里头是深色的，花瓣之间透出来
    tone=k%3                                                                                              # 三种花球：偏蓝、偏紫、偏粉
    for j,n in enumerate(fib(58,k*.9)):
        n=nz(n+r.normal(0,.07,3)); L=lit(n); t1=nz(np.cross(n,[.31,.9,.2]+r.normal(0,.3,3))); t2=np.cross(n,t1); o_=c+n*s*r.uniform(.93,1.05); R=s*r.uniform(.27,.335); g_=n[0]*.5+n[1]*.4+r.normal(0,.35)
        col=(BLUE,LILA,PINK)[int(np.clip(tone+(1 if g_>.35 else -1 if g_<-.35 else 0),0,2))]; h=int(r.integers(-9,10))
        for m in range(4):                                                                                # 四片圆瓣：瓣根深、瓣尖亮，微微翘
            q=m*1.5708; u=t1*np.cos(q)+t2*np.sin(q); v=np.cross(n,u); z=n*R
            poly([o_,o_+u*R*.55+v*R*.50+z*.10,o_+u*R*1.02+v*R*.16+z*.02,o_+u*R*1.02-v*R*.16+z*.02,o_+u*R*.55-v*R*.50+z*.10],[n,nz(n+v*.35+u*.1),nz(n+u*.4),nz(n+u*.4),nz(n-v*.35+u*.1)],[col]*5,
             [(int(np.clip((B_+h)*L,0,255)),sw,rnd,178) for B_ in(104,162,190,190,152)],[[0,1,2],[0,2,3],[0,3,4]])
        e_=R*.17; poly([o_+n*R*.10+t1*e_,o_+n*R*.10+t2*e_,o_+n*R*.10-t1*e_,o_+n*R*.10-t2*e_],[n]*4,[EYE]*4,[(int(170*L),sw,rnd,178)]*4,[[0,1,2],[0,2,3]])   # 中间一粒奶白的花心
Z=np.concatenate(N); Z=np.concatenate([np.clip(np.round(Z*127),-127,127),np.zeros((len(Z),1))],1); n0=int(keep.sum())
M['hydr']=dict(p=np.concatenate([o['p'][keep],np.concatenate(P)]).astype('<f4'),n=np.concatenate([o['n'][keep],Z]).astype('i1'),u=np.concatenate([o['u'][keep],np.concatenate(U)]).astype('<u2'),c=np.concatenate([o['c'][keep],np.concatenate(C)]).astype('u1'),i=np.concatenate([idx[tri0],n0+np.concatenate(I)]).astype('<u2'))
heropack.write(F,M); print('绣球花',len(M['hydr']['i']),'面',len(M['hydr']['p']),'点')
