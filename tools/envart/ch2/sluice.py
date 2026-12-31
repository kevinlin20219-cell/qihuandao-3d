#!/usr/bin/env python3
"""水闸旁边那 28 块贴绿片的圆石头换成通用石头（通用精修第十五次交活点名，用户 12-31 09:39 让做）。旧的在 sluice.wasm 里（mineral_stone_neutral、moss_neutral），游戏里藏掉，见 chapter2_play.ts。
位置、占地、顶面高度照旧（柱脚、扳手座要坐在上面），这些石头本来就没有碰撞。只往 place.wasm 加布点，hero2.py 接着跑，重复跑结果一样。"""
import os,sys,struct,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H+'/../../..'); sys.path.insert(0,G+'/tools/envart/hero'); import heropack,try_ch1; from scipy.interpolate import LinearNDInterpolator
W=G+'/site/models/ch2_art_c12/w2/'; b=open(W+'terrain.wasm','rb').read(); h=np.frombuffer(b,'<u4',3); V=np.frombuffer(b,'<f4',h[1]//4,12+h[0]).reshape(-1,3); HH=LinearNDInterpolator(V[:,[0,2]],V[:,1])
# 从旧模型量出来的：x0 z0 x1 z1 顶高（世界坐标）。前四块是绞盘棚的柱脚，第五块是东岸扳手座
OLD=[(-8.26,-23.60,-7.66,-22.95,.17),(-8.26,-21.18,-7.65,-20.54,.17),(-6.06,-23.60,-5.45,-22.95,.17),(-6.07,-21.18,-5.46,-20.54,.17),(5.74,-23.00,7.32,-21.51,.37),
 (-8.42,-21.07,-7.77,-20.33,.32),(-6.21,-21.05,-5.30,-19.88,.34),(-6.43,-25.29,-5.29,-24.53,.25),(-5.58,-24.56,-4.81,-23.96,.18),(-5.67,-24.35,-4.84,-23.09,.17),(-9.18,-24.75,-7.88,-23.45,.20),(-7.62,-23.96,-6.86,-23.00,.26),(-7.52,-21.26,-6.32,-20.00,.36),(-6.17,-21.47,-4.98,-20.30,.34),(-8.65,-21.46,-7.80,-20.56,.33),(-8.82,-22.71,-7.94,-22.02,.30),
 (5.70,-22.09,6.69,-20.76,.19),(4.77,-23.49,5.92,-22.64,.39),(7.67,-25.54,8.67,-24.39,.24),(8.23,-23.48,9.05,-22.63,.15),(8.05,-23.71,9.03,-22.79,.09),(7.52,-22.16,8.48,-21.38,.25),(6.15,-24.56,6.91,-23.86,.34),(7.45,-24.67,8.37,-23.95,.27),(6.25,-21.47,7.34,-20.57,.23),(7.83,-25.23,9.14,-24.27,.25),(8.12,-24.89,9.19,-23.65,.37),(6.71,-24.69,8.08,-23.53,.31)]
UP={18:.13,20:.07,22:.10,25:.06,26:.13}   # 东岸草地上几块抬高一点，有高有低；扳手前面站人的那两块不动
TAG=77   # 布点里记随机数的那一格写成固定值，重复跑时先认出来拿掉
M=heropack.read(W+'models.wasm'); P=try_ch1.rd(open(W+'place.wasm','rb').read()); r=np.random.default_rng(1231); KS=('rockG','pebA','pebB','pebC'); inbox=lambda q:((np.abs(q[:,0])>4.2)&(np.abs(q[:,0])<10.)&(q[:,2]>-26.4)&(q[:,2]<-19.))
for k in KS:
    if k in P: P[k]=P[k][~((P[k]['r']==TAG)&inbox(try_ch1.xyz(P[k])))]
L=try_ch1.xyz(P['lamp']); L=L[inbox(L)][0]; FEET=[(6.25,-22.12),(6.25,-22.5),(6.38,-22.3),(6.75,-22.12),(6.75,-22.5),(6.88,-22.3),(L[0],L[2])]   # 扳手座两只铁脚（底在 .21 米）和灯杆：下面的石头要接得住
N={k:[] for k in KS}; last=None
for n,(x0,z0,x1,z1,top) in enumerate(OLD):
    cx,cz,w,d=(x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0; top+=UP.get(n,0); g=float(HH(cx,cz)); sup=n<5; best=None
    for k in(('rockG',) if n==4 or max(w,d)>1.18 else ('pebA','pebC') if sup else ('pebA','pebB','pebC','rockG') if n!=16 else ('rockG',)):
        p=M[k]['p'].astype(float)
        for y in np.linspace(0,2*np.pi,24,endpoint=False)+r.uniform(0,.2):
            c,s=np.cos(y),np.sin(y); X,Z=p[:,0]*c+p[:,2]*s,-p[:,0]*s+p[:,2]*c; sc=min(w,d)/1.6
            for _ in range(6):   # 露在地面上的那截正好占满旧石头的地方
                mid=np.hypot(X,Z)<.22; hi=p[mid,1].max() if sup else p[:,1].max(); vis=p[:,1]*sc+(top-hi*sc)>g-.03; a,b_=X[vis],Z[vis]; f=min(w*1.04/(np.ptp(a)*sc),d*1.04/(np.ptp(b_)*sc)); sc*=np.clip(f,.7,1.4)
            fill=np.ptp(a)*np.ptp(b_)*sc*sc/(w*d); q=fill+r.uniform(0,.10)-(.12 if k==last else 0)-max(0,(p[:,1].max()-hi)*sc-.06)*2
            q-=max(0,-(p[:,1].min()*sc+top-hi*sc-g)-.42)*3+(9 if k!='rockG' and sc>.72 else 0)   # 别拿一块大石头深深埋下去只露个尖
            if n==4:
                m=M[k]; hh=LinearNDInterpolator(np.c_[X,Z][m['n'][:,1]>50]*sc+[cx-(a.max()+a.min())/2*sc,cz-(b_.max()+b_.min())/2*sc],p[m['n'][:,1]>50,1]*sc); f=np.nan_to_num(hh(np.array(FEET)),nan=-1.); top=.245-f.min()+hi*sc; q=-np.ptp(f)-abs(top-.37)
            if best is None or q>best[0]: best=(q,k,y,sc,cx-(a.max()+a.min())/2*sc,top-hi*sc,cz-(b_.max()+b_.min())/2*sc,fill,g)
    q,k,y,sc,x,yy,z,fill,g=best; last=k; e=try_ch1.row(x,yy,z,y,sc); e['r']=TAG; N[k].append(e)
for k in KS: P[k]=np.concatenate([P[k]]+N[k]) if k in P else np.concatenate(N[k])
cut=0   # 根长在石头里的草拿掉，不然从石头顶上戳出来
for k in list(P):
    if not k.startswith(('grass','fl','weed','clov','litt','fern','lup','sedg','mead','reed')): continue
    v=try_ch1.xyz(P[k]); m=np.zeros(len(v),bool)
    for x0,z0,x1,z1,top in OLD: m|=((v[:,0]-(x0+x1)/2)/(x1-x0))**2+((v[:,2]-(z0+z1)/2)/(z1-z0))**2<.44**2
    cut+=int(m.sum()); P[k]=P[k][~m]
r=np.random.default_rng(77); C=P['clov'] if 'clov' in P else None; G_=[]   # 石脚一圈短草，压住底边
P['grass']=P['grass'][~((P['grass']['r']==TAG)&inbox(try_ch1.xyz(P['grass'])))]
for n,(x0,z0,x1,z1,top) in enumerate(OLD):
    for a in np.linspace(0,2*np.pi,7,endpoint=False)+r.uniform(0,.9):
        a+=r.uniform(-.3,.3); x,z=(x0+x1)/2+np.cos(a)*(x1-x0)*r.uniform(.53,.62),(z0+z1)/2+np.sin(a)*(z1-z0)*r.uniform(.53,.62)
        if any(((x-(q[0]+q[2])/2)/(q[2]-q[0]))**2+((z-(q[1]+q[3])/2)/(q[3]-q[1]))**2<.46**2 for q in OLD) or abs(x)<5.35: continue
        e=try_ch1.row(x,float(HH(x,z))-.01,z,r.uniform(0,6.28),r.uniform(.38,.58)); e['r']=TAG; G_.append(e)
P['grass']=np.concatenate([P['grass']]+G_)
try_ch1.wr(W+'place.wasm',P); print('补的短草',len(G_),'水闸旁的石头',{k:len(v) for k,v in N.items()},'大小',np.round([e['p'][0,3]/3000 for v in N.values() for e in v],2).tolist(),'清掉的草',cut)
