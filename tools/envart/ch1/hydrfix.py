#!/usr/bin/env python3
"""绣球花重做（第三版，用户 12-29 21:30「不好看」）：扁圆的花团，小花一朵压一朵、高低不齐，花团坐在一圈大叶子上。
第一版是贴花纹的圆壳，会看着破洞；第二版小花太稀、球太圆，像足球。整个模型从头生成，位置大小不动。由 hero1.py 接着跑；重复跑结果一样。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../hero'); import heropack
from PIL import Image
F=H+'/../../../site/models/ch1_env/models.wasm'; M=heropack.read(F); r=np.random.default_rng(31)
A=np.array(Image.open(H+'/../../../site/models/ch1_env/leaf1.webp').convert('RGBA')).astype(int); uv=lambda x,y:(round((x+.5)/2048*65535),round((y+.5)/2048*65535))
def pick(rgb,x0=1050,x1=1255,y0=1300,y1=1510):   # 贴图上颜色最接近的一点，周围也要是同色
    s=A[y0:y1,x0:x1,:3]; d=np.abs(s-np.array(rgb)).sum(2)+(A[y0:y1,x0:x1,3]<250)*900; d=d+np.roll(d,2,0)+np.roll(d,-2,0)+np.roll(d,2,1)+np.roll(d,-2,1); j,i=np.unravel_index(d.argmin(),d.shape); return uv(x0+i,y0+j)
PK=(1080,1480,1600,1970); BLUE,PERI,LILA,PINK,PALE,EYE=pick((120,135,225)),pick((150,150,235)),pick((180,145,225)),pick((225,150,220)),pick((250,195,220),*PK),pick((250,245,215)); LIME=pick((196,212,150),1040,1260,1030,1280); G1,G2=uv(1648,2030),uv(1712,2030)
P,N,U,C,I=[],[],[],[],[]; nz=lambda v:v/np.linalg.norm(v)
def poly(ps,ns,u,cs,f):
    b=sum(map(len,P)); P.append(np.array(ps)); N.append(np.array(ns)); U.append(np.array(u)); C.append(np.array(cs)); I.append(b+np.array(f))
def fib(n,o_): y=1-2*(np.arange(n)+.5)/n; a=np.arange(n)*2.39996+o_; q=np.sqrt(1-y*y); return np.stack([np.cos(a)*q,y,np.sin(a)*q],1)
from scipy.spatial import ConvexHull
core=fib(30,0.); cf=ConvexHull(core).simplices; Y=np.array([0,1.,0])
FAM=[(BLUE,PERI,PERI),(PERI,LILA,PERI),(LILA,LILA,PINK),(LIME,LIME,LIME)]
# 花团：三个高的、五个矮的，大小差一倍，互相挨着不穿过去
HD=[(.10,.03,.76,.205,1),(2.2,.31,.66,.165,0),(4.2,.31,.68,.15,1),(.95,.50,.52,.19,2),(3.25,.50,.53,.185,1),(5.6,.48,.54,.165,2),(2.1,.55,.50,.085,3),(4.65,.52,.55,.090,3)]
for k,(a,rd,y,s,fam) in enumerate(HD):
    out=np.array([np.cos(a),0,np.sin(a)]); c=out*rd+Y*y; d=nz(Y+out*(.25+1.1*rd)); rnd=int(255*r.random()); sw=76
    e1=nz(np.cross(d,[.3,.1,1.])); e2=np.cross(d,e1); B=np.stack([e1,d,e2]); sq=np.array([1.,.74,1.])   # 花团自己的朝向：顶朝外上方，压扁
    lit=lambda n:float(np.clip(.66+.24*(n@d)+.18*n[1],.40,1.))
    b0=out*.05+Y*.02; mid=(b0+c)/2+out*.03
    for t in range(3):                                                                                    # 花茎
        q=t*2.094; ax=nz(np.cross(d,[.2,.3,1.])); ay=np.cross(d,ax); w0=(ax*np.cos(q)+ay*np.sin(q))*.011; w1=(ax*np.cos(q+2.094)+ay*np.sin(q+2.094))*.011; n=nz(w0+w1)
        for p0,p1 in((b0,mid),(mid,c)): poly([p0+w0,p0+w1,p1+w1,p1+w0],[n]*4,[G2,G2,G1,G1],[(100,20,rnd,178)]*2+[(140,sw,rnd,178)]*2,[[0,1,2],[0,2,3]])
    fm=FAM[fam]; poly(c+(core*sq*s*.86)@B,core@B,[fm[0]]*len(core),[(int(175*max(lit(n),.62)),sw,rnd,178) for n in core@B],cf)   # 里头同一个颜色、暗一些
    for j,m0 in enumerate(fib(100 if s>.12 else 72,k*.9)):
        if m0[1]<-.50: continue                                                                           # 底下没有花，坐在叶子上
        m0=nz(m0+r.normal(0,.06,3)); dp=r.uniform(.90,1.08); o_=c+(m0*sq*s*dp)@B; n=nz((m0/sq)@B+r.normal(0,.16,3)); L=lit(n)*(.80+1.1*(dp-.90)); R=s*r.uniform(.26,.35)*(1 if s>.12 else 1.25); t1=nz(np.cross(n,r.normal(0,1,3))); t2=np.cross(n,t1)
        g_=.5+.5*m0[1]+r.normal(0,.22); col=fm[int(np.clip(g_*3,0,2))] if fam<3 or m0[1]<.62 else EYE; h=r.uniform(-12,12); cup=r.uniform(.10,.30)
        for m in range(4):                                                                                # 四片宽圆瓣，挨着、微微凹：瓣根深，边上亮
            q=m*1.5708+r.normal(0,.06); u=t1*np.cos(q)+t2*np.sin(q); v=np.cross(n,u); z=n*R*cup; f_=1+r.normal(0,.06)
            poly([o_+n*R*.02,o_+(u*.50+v*.47)*R*f_+z*.8,o_+(u*.93+v*.34)*R*f_+z,o_+u*1.05*R*f_+z*.8,o_+(u*.93-v*.34)*R*f_+z,o_+(u*.50-v*.47)*R*f_+z*.8],[n,nz(n+v*.3-u*.1),nz(n+v*.3+u*.35),nz(n+u*.4),nz(n-v*.3+u*.35),nz(n-v*.3-u*.1)],[col]*6,
             [(int(np.clip((B_+h)*L,0,255)),sw,rnd,178) for B_ in(128,196,238,246,238,186)],[[0,1,2],[0,2,3],[0,3,4],[0,4,5]])
        e_=R*.10; poly([o_+n*R*.12+t1*e_,o_+n*R*.12+t2*e_,o_+n*R*.12-t1*e_,o_+n*R*.12-t2*e_],[n]*4,[EYE]*4,[(int(190*L),sw,rnd,178)]*4,[[0,1,2],[0,2,3]])
# 叶子：宽卵形、当中有折、往下垂；一层在花团底下，一层贴地
LB,LT=np.array([773.,736.]),np.array([780.,664.]); LN=-nz(np.array([LT[1]-LB[1],LB[0]-LT[0]]))   # 贴图里现成的一片卵形叶（带主脉和细脉）
def leaf(o,a,L,W,up,dr,b):
    d=np.array([np.cos(a),0,np.sin(a)]); e=np.array([-np.sin(a),0,np.cos(a)]); tw=r.normal(0,.12); e=nz(e+Y*tw); ps,ns,us,cs,f=[],[],[],[],[]; p=np.array(o,float); rnd=int(255*r.random()); n_=9
    for j in range(n_+1):
        t=j/n_; an=up-dr*t; dd=d*np.cos(an)+Y*np.sin(an); nn=nz(np.cross(e,dd)); nn=nn if nn[1]>0 else -nn; w=W*np.sin(np.pi*(.04+.958*t**.80))**.70*(1+.075*(-1)**j)
        for q in(-1,-.5,0,.5,1): ps.append(p+e*w*q+nn*w*((0,.13,-.16)[int(abs(q)*2)]+(.05 if j%2 else -.03)*(abs(q)==.5))); ns.append(nz(nn+e*(q*.9 if abs(q)==1 else -q*.5)+Y*.2)); us.append(uv(*(LB+(LT-LB)*(.05+.87*t)+LN*(2.6+abs(q)*16*np.sin(np.pi*(.09+.83*t**.8))**.8)))); cs.append((int(np.clip(b*(.62+.38*t)*(1.18 if q==0 else 1.06 if (j+(abs(q)==1))%2 else .76),0,255)),int(60*t),rnd,178))
        p=p+dd*L/n_
    for j in range(n_):
        for q in range(4): x=j*5+q; f+=[[x,x+5,x+1],[x+1,x+5,x+6]]
    poly(ps,ns,us,cs,f)
for i in range(58): a=i*2.39996; leaf((np.cos(a)*(.12+.18*(i%3)/2),.08+.0052*i,np.sin(a)*(.12+.18*(i%3)/2)),a+r.normal(0,.2),r.uniform(.21,.31),r.uniform(.095,.125),r.uniform(.25,.95),r.uniform(1.0,1.5),r.uniform(70,112))
for k,(a,rd,y,s,_) in enumerate(HD):                                                                      # 每个花团底下托三片
    for t in range(7): q=a+(t-3)*.90+r.normal(0,.2); leaf((np.cos(a)*rd*.92+np.cos(q)*s*.25,y-s*(.74 if t%2 else .90),np.sin(a)*rd*.92+np.sin(q)*s*.25),q,max(s,.14)*r.uniform(.92,1.18),max(s,.14)*r.uniform(.50,.60),r.uniform(-.20,.06),r.uniform(.4,.9),r.uniform(88,130))
Z=np.concatenate(N); Z=np.concatenate([np.clip(np.round(Z*127),-127,127),np.zeros((len(Z),1))],1)
M['hydr']=dict(p=np.concatenate(P).astype('<f4'),n=Z.astype('i1'),u=np.concatenate(U).astype('<u2'),c=np.concatenate(C).astype('u1'),i=np.concatenate(I).astype('<u2'))
heropack.write(F,M); print('绣球花',len(M['hydr']['i']),'面',len(M['hydr']['p']),'点')
