"""花冠预览：python3 crown.py 树形字母 [x]。每张花卡片画成一个小圆片，颜色 = 明暗，两个角度；带 x 只看树干。输出 /tmp/crown.jpg，一两秒一张"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import sakura as s, numpy as np, cv2
k=sys.argv[1]; big=k=='big'; Q=38 if big else 105; o=[]; TW,TC=('bigT','bigC') if big else ('skt'+k,'sk'+k)      # big = 回声大树
if big: import sak_big; sak_big.build(vars(s))
else: s.species(k)
for yaw in(.3,1.9):
    c,q=np.cos(yaw),np.sin(yaw); W=900;im=np.full((760,W,3),(200,190,180),np.uint8); T=[]
    m=s.ML[TW]; p=m['p'][:,:3]*s.PQ; n=m['a'][:,:3]/127.; f=m['i'].reshape(-1,3)
    R=lambda v:np.stack([v[:,0]*c-v[:,2]*q,v[:,1],v[:,0]*q+v[:,2]*c],1); p=R(p); n=R(n); sh=np.clip(n[f].mean(1)@np.array([-.4,.7,.6]),0,1)*.7+.3
    for i in range(len(f)): T.append((p[f[i],2].mean(),'w',p[f[i]],sh[i]))
    m=s.ML[TC]; p=R(m['p']*s.PQ); n=R(m['a'][:,:3]/127.); l=np.clip(n@np.array([-.4,.75,.53])*.5+.55,0,1); a=m['c'][:,0]/255.; z=m['c'][:,1]/255.*s.SZ
    for i in range(len(p)): T.append((p[i,2],'c',p[i],l[i]*(.45+.55*a[i]),z[i]))
    T.sort(key=lambda t:t[0])
    for t in T:
        if t[1]=='w': cv2.fillConvexPoly(im,np.stack([t[2][:,0]*Q+W/2,700-t[2][:,1]*Q],1).astype(np.int32),tuple(float(v*t[3]) for v in(95,120,155)),cv2.LINE_AA)
        else: b=t[3]; cv2.circle(im,(int(t[2][0]*Q+W/2),int(700-t[2][1]*Q)),int(t[4]*Q*.38),tuple(float(v) for v in(120+130*b,85+155*b,170+85*b)),-1,cv2.LINE_AA)
    o.append(im[380:] if len(sys.argv)>2 else im)
cv2.imwrite('/tmp/crown.jpg',np.hstack(o),[1,90])
