"""布点 + 烘焙的共用工具（三章通用）。各章 bake.py：E=Bake(OUT,KEEP) → 摆东西（add / scatter / fence / tuft / 直接写 E.P）→ E.ground_rocks() → E.flow() → E.shade() → E.maps() → E.mesh() → E.write()
terrain.npz 至少要有：H 高度、sd 岸线有符号距离（>0 岸上；没有水就填 99）、dw 到可走区的距离、inw 可走区、wp/wr/ws 路/岩/滩权重、slope 坡度、col 色调；可选 rap 急流、pd 静水池距离、cl 崖"""
import numpy as np, cv2, json, os, struct, subprocess
from scipy.ndimage import gaussian_filter as gf, map_coordinates
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
u8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
TREES=('pine','oak','birch','cherry','willow')
class Bake:
  def __init__(s,out,keep=(),seed=5,common=None,ban=None):
    """keep：[(x,z,半径)] 不种东西的圆；ban(x,z)→True 的地方不撒石头（例如木筏航线）；common：共用模型输出目录（要里面的 rocks.npz）"""
    s.OUT=out; s.COMMON=common or out; s.T=np.load(out+'/terrain.npz'); s.M=json.load(open(out+'/meta.json')); s.X0,s.Z0,s.S=s.M['X0'],s.M['Z0'],s.M['S']; s.H=s.T['H']; s.N=s.H.shape[0]; s.C=s.S/s.N
    s.R=np.random.default_rng(seed); s.K=np.array(keep,float).reshape(-1,3); s.P={}; s.ban=ban; s.inw=s.T['inw']; s.slope=s.T['slope']
    s.XX,s.ZZ=np.meshgrid(s.X0+(np.arange(s.N)+.5)*s.C,s.Z0+(np.arange(s.N)+.5)*s.C)
  def at(s,A,x,z):
    i=np.clip(((np.asarray(x)-s.X0)/s.C).astype(int),0,s.N-1); j=np.clip(((np.asarray(z)-s.Z0)/s.C).astype(int),0,s.N-1); return A[j,i]
  def hy(s,x,z): return map_coordinates(s.H,[(np.atleast_1d(z)-s.Z0)/s.C-.5,(np.atleast_1d(x)-s.X0)/s.C-.5],order=1,mode='nearest')
  def ok(s,x,z,r=0,scale=1.): return np.all(np.hypot(x-s.K[:,0],z-s.K[:,1])>s.K[:,2]*scale+r)
  def add(s,t,x,z,sz,yaw=None,dy=0.):
    if t[:4]=='rock':  # 石头底（模型 -0.12 处）要低于四周 8 个方向的地面，坡上、岸边都不露圆底
      a_=np.arange(8)*.785; lo=float(np.min(s.hy(x+np.cos(a_)*sz*.72,z+np.sin(a_)*sz*.72))); h0=float(s.hy(x,z)[0]); dy=max(min(dy,lo-h0+.06*sz),-.62*sz)
    if t in TREES: dy-=min(float(s.at(s.slope,x,z)),1.)*.32*sz
    s.P.setdefault(t,[]).append([x,float(s.hy(x,z)[0])+dy,z,s.R.random()*6.283 if yaw is None else yaw,sz,s.R.random()])
  def scatter(s,t,n,w,smin,smax,mind,r=0,dy=0.,kscale=1.,against=(),sfun=None,free=False):
    """按权重图 w 泊松撒点；mind 同类最小间距；against=[(类型,距离)]；free=True 石头可以进可走区"""
    R,N,C,P=s.R,s.N,s.C,s.P; w=np.clip(w,0,None).astype(np.float64); p=w.ravel().cumsum(); pts=[];tries=0
    if p[-1]<=0: return
    grid={}; cs=max(mind,.05)
    oth=[(np.array([q[:3] for q in P[a]])[:,[0,2]],d) for a,d in against if P.get(a)]
    while len(pts)<n and tries<n*12:
      B=4096; k=np.searchsorted(p,R.random(B)*p[-1]); jx=R.random((B,2))
      for q in range(B):
        tries+=1; j,i=divmod(int(k[q]),N); x=s.X0+(i+jx[q,0])*C; z=s.Z0+(j+jx[q,1])*C; c=(int(x//cs),int(z//cs)); bad=False
        for a in(-1,0,1):
          for b in(-1,0,1):
            for (u,v) in grid.get((c[0]+a,c[1]+b),()):
              if (u-x)**2+(v-z)**2<mind*mind: bad=True
        if bad or not s.ok(x,z,r,kscale): continue
        if t[:4]=='rock' and ((s.ban and s.ban(x,z)) or (not free and s.at(s.inw,x,z))): continue  # 可走区里、禁区里一律不撒石头
        if any((np.hypot(A[:,0]-x,A[:,1]-z)<d).any() for A,d in oth): continue
        grid.setdefault(c,[]).append((x,z)); pts.append((x,z)); sz=smin+(smax-smin)*R.random()**1.4
        s.add(t,x,z,sz if sfun is None else sz*sfun(x,z),dy=dy)
        if len(pts)>=n or tries>=n*12: break
  def fence(s,x0,z0,x1,z1):
    L=np.hypot(x1-x0,z1-z0); n=max(1,int(round(L/3.0))); yaw=np.arctan2(-(z1-z0),(x1-x0))
    for i in range(n): t=(i+.5)/n; s.add('fence',x0+(x1-x0)*t,z0+(z1-z0)*t,L/n/3.0,yaw,dy=-.02)
  def segd(s,ax,az,bx,bz): t=np.clip(((s.XX-ax)*(bx-ax)+(s.ZZ-az)*(bz-az))/((bx-ax)**2+(bz-az)**2),0,1); return np.hypot(s.XX-ax-t*(bx-ax),s.ZZ-az-t*(bz-az))
  def tuft(s,x0,z0,x1,z1,step=.42,p=.75,big=.9):
    """道具脚边长一圈草"""
    R=s.R
    for ax,az,bx,bz in((x0,z0,x1,z0),(x1,z0,x1,z1),(x1,z1,x0,z1),(x0,z1,x0,z0)):
      L=np.hypot(bx-ax,bz-az); n=max(1,int(L/step))
      for i in range(n):
        if R.random()>p: continue
        t=(i+R.random())/n; x=ax+(bx-ax)*t+R.normal(0,.06); z=az+(bz-az)*t+R.normal(0,.06)
        if s.at(s.T['wp'],x,z)<.55: s.add('grassT',x,z,R.uniform(.45,.8)*big)
  def patches(s,n,rad,mask):
    """n 团软边圆斑，花丛用"""
    N,C=s.N,s.C; w=np.zeros((N,N),np.float32); pr=np.where(mask.ravel())[0]
    for q in s.R.choice(pr,n,replace=False): j,i=divmod(int(q),N); r=rad*(.6+.8*s.R.random()); d=np.hypot(s.XX-(s.X0+i*C),s.ZZ-(s.Z0+j*C)); w=np.maximum(w,np.exp(-(d/r)**2*1.5))
    return w
  def far(s,t,x,y,z,sz,yaw): s.P.setdefault(t,[]).append([x,y,z,yaw,sz,s.R.random()])
  def ground_rocks(s,wet=-.12,flat=-.16):
    """石头逐块检查：转好角度后，朝下的面离地（含水底）超了就往下沉；沉到快看不见的删掉"""
    rk=np.load(s.COMMON+'/rocks.npz'); nd=0
    for k in range(5):
      p_,n_=rk[f'{k}_p'],rk[f'{k}_n']; dn=p_[(n_[:,1]<-.12)&(p_[:,1]<.45*p_[:,1].max())]; keep=[]
      for q in s.P.get(f'rock{k}',[]):
        c_,s_=np.cos(q[3]),np.sin(q[3]); x=q[0]+(dn[:,0]*c_+dn[:,2]*s_)*q[4]; z=q[2]+(-dn[:,0]*s_+dn[:,2]*c_)*q[4]; gap=float(np.max(q[1]+dn[:,1]*q[4]-s.hy(x,z)))
        lm=.02 if q[4]>.85 else .08 # 大石头底边一条缝都看得见，压得更实
        if gap>lm: q[1]-=min(gap-lm,.80*q[4]); nd+=1
        top=q[1]+p_[:,1].max()*q[4]; g0=float(s.hy(q[0],q[2])[0])
        if top<g0+.10*q[4]+.02 or (g0<wet and top<flat): continue  # 只露一个平顶在水面上的也不要
        keep.append(q)
      s.P[f'rock{k}']=keep
    print('下沉的石头',nd)
  def flow(s,river,level=-.35,still_level=-.12):
    """流向图 flow.bin：RG 流速、B 水深、A 急流。river = 河面遮罩；meta.json 里要有 river 中心线"""
    from scipy.spatial import cKDTree
    T,N,S,H=s.T,s.N,s.S,s.H; sd,pd,rap=T['sd'],T['pd'],T['rap']; X0,Z0=s.X0,s.Z0
    n=512; ds=lambda A:cv2.resize(A.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); c5=S/n; Rv=np.array(s.M['river'])
    gx,gz=np.meshgrid(X0+(np.arange(n)+.5)*c5,Z0+(np.arange(n)+.5)*c5); kd=cKDTree(Rv[:,:2]); _,ii=kd.query(np.stack([gx.ravel(),gz.ravel()],1)); ii=np.clip(ii,1,len(Rv)-2)
    tg=Rv[ii+1,:2]-Rv[ii-1,:2]; tg/=np.linalg.norm(tg,axis=1,keepdims=True); side=((gx.ravel()-Rv[ii,0])*tg[:,1]-(gz.ravel()-Rv[ii,1])*tg[:,0]).reshape(n,n)
    wat=ds(river)>.5; psi=np.where(side>0,1.,0.); ps=np.clip(.5+side/10,0,1); ps=np.where(wat,ps,psi)
    for it in range(2500):
      q=.25*(np.roll(ps,1,0)+np.roll(ps,-1,0)+np.roll(ps,1,1)+np.roll(ps,-1,1)); ps=np.where(wat,q,psi)
    ps=gf(ps,1.); vz,vx=-np.gradient(ps,axis=1),np.gradient(ps,axis=0); sp=np.hypot(vx,vz)+1e-6
    al=(vx*tg[:,0].reshape(n,n)+vz*tg[:,1].reshape(n,n)).sum(); vx,vz=(vx,vz) if al>0 else(-vx,-vz)
    spd=np.clip(sp/np.percentile(sp[wat],97),.12,1); fx,fz=vx/sp*spd,vz/sp*spd
    dep=ds(np.clip(np.where(pd<1,still_level,level)-H,0,3)); # 水里的石头四周也算「浅」：着色器就会在石头边上画一圈细水沫
    for k_ in s.P:
      if k_[:4]!='rock' and k_!='reef': continue
      for q in s.P[k_]:
        if q[4]<.38 or s.at(sd,q[0],q[2])>.5 or q[1]+q[4]<level-.05: continue
        ci,cj=(q[0]-X0)/c5,(q[2]-Z0)/c5; a_=int(q[4]*2/c5)+3; i0,i1,j0,j1=max(0,int(ci)-a_),min(n,int(ci)+a_),max(0,int(cj)-a_),min(n,int(cj)+a_)
        v_,u_=np.mgrid[j0:j1,i0:i1]; dd=np.hypot(u_+.5-ci,v_+.5-cj)*c5; dep[j0:j1,i0:i1]=np.minimum(dep[j0:j1,i0:i1],np.clip(dd-q[4]*.78,0,None)*.42+.015)
    fl=np.stack([fx*127+128,fz*127+128,np.sqrt(dep/3)*255,ds(rap)*255],-1).clip(0,255).astype(np.uint8); open(s.OUT+'/flow.bin','wb').write(fl.tobytes())
  def shade(s,blobs,spots=(),rects=()):
    """天光遮蔽 + 东西脚下的一团暗：blobs=[(类型,半径,强度)]，spots=[(x,z,半径,强度)]"""
    import ctypes
    src=r'''
#include <math.h>
#include <stdlib.h>
void ao(const float*h,int n,float c,float*o){int D=16;for(int j=0;j<n;j++)for(int i=0;i<n;i++){float s=0;for(int d=0;d<D;d++){float a=6.2831853f*(d+.5f*((i*7+j*13)%16)/16.f)/D,dx=cosf(a),dz=sinf(a),m=0;float r=1;for(int k=0;k<14;k++){int x=i+(int)(dx*r),z=j+(int)(dz*r);if(x<0||z<0||x>=n||z>=n)break;float t=(h[z*n+x]-h[j*n+i])/(r*c);if(t>m)m=t;r*=1.42f;}s+=1.f-m/sqrtf(1+m*m);}o[j*n+i]=s/D;}}
'''
    open('/tmp/ao.c','w').write(src); subprocess.check_call('gcc -O3 -march=native -ffast-math -shared -fPIC -o /tmp/ao.so /tmp/ao.c -lm',shell=True)
    L=ctypes.CDLL('/tmp/ao.so'); m=1024; h1=cv2.resize(s.H,(m,m),interpolation=cv2.INTER_AREA).astype(np.float32).copy(); ao=np.zeros((m,m),np.float32)
    L.ao(h1.ctypes.data_as(ctypes.c_void_p),m,ctypes.c_float(s.S/m),ao.ctypes.data_as(ctypes.c_void_p)); ao=gf(ao,1.0); blob=np.zeros((m,m),np.float32); c1=s.S/m
    def bl(rows,r,k):
      for x,y,z,yw,sz,_ in rows:
        rr=r*sz/c1; i,j=(x-s.X0)/c1,(z-s.Z0)/c1; a=int(rr*2.2)+2; i0,i1,j0,j1=max(0,int(i)-a),min(m,int(i)+a),max(0,int(j)-a),min(m,int(j)+a)
        if i1<=i0 or j1<=j0: continue
        v,u=np.mgrid[j0:j1,i0:i1]; b=k*np.exp(-((u+.5-i)**2+(v+.5-j)**2)/(rr*rr)); blob[j0:j1,i0:i1]=1-(1-blob[j0:j1,i0:i1])*(1-b)
    for t,r,k in blobs: bl(s.P.get(t,[]),r,k)
    for x,z,r,k in spots: bl([[x,0,z,0,1,0]],r,k)
    zz,xx=np.mgrid[0:m,0:m]; xx=s.X0+(xx+.5)*c1; zz=s.Z0+(zz+.5)*c1
    for x,z,w,d,yw,fall,k in rects:   # 方的东西（木箱、船屋、水槽）脚边一圈暗：中心 x,z 宽 w 深 d 转角 yw，往外 fall 米淡完
      u=np.abs((xx-x)*np.cos(yw)-(zz-z)*np.sin(yw))-w/2; v=np.abs((xx-x)*np.sin(yw)+(zz-z)*np.cos(yw))-d/2; q=np.hypot(np.maximum(u,0),np.maximum(v,0)); b=k*np.exp(-(q/fall)**2*2.2); blob=1-(1-blob)*(1-b)
    return np.clip(np.clip(ao,0,1)*(1-blob),.12,1)
  def maps(s,ao,ws,wr,wp):
    m=1024; gz_,gx_=np.gradient(gf(s.H,1.1),s.C); nl=np.sqrt(gx_**2+gz_**2+1); nx,nz=[cv2.resize((-g/nl).astype(np.float32),(m,m),interpolation=cv2.INTER_AREA) for g in(gx_,gz_)]
    cv2.imwrite(s.OUT+'/nao.png',np.stack([u8(ao),u8(nz*.5+.5),u8(nx*.5+.5)],-1)); cv2.imwrite(s.OUT+'/splat.png',np.stack([u8(ws),u8(wr),u8(wp)],-1))
    cv2.imwrite(s.OUT+'/tint.png',u8(cv2.resize(s.T['col'],(512,512),interpolation=cv2.INTER_AREA)[...,::-1]*.5))
  def mesh(s,bed=None,max_error=.05):
    """自适应三角网 terrain.bin；bed = 水底遮罩（压到 -1 以下，省三角面）"""
    from pydelatin import Delatin
    N,S,X0,Z0,H,dw=s.N,s.S,s.X0,s.Z0,s.H,s.T['dw']; far=np.clip((dw-14)/30,0,1); hm=H*(1-far)+gf(H,9)*far
    if bed is not None: hm=np.where(bed,np.minimum(hm,-1.0),hm)
    hm=hm.astype(np.float32); K2=2; hs=np.ascontiguousarray(cv2.resize(hm,(N//K2+1,N//K2+1),interpolation=cv2.INTER_LINEAR)); wgt=1/(1+3.2*np.clip((cv2.resize(dw,(N//K2+1,)*2)-10)/40,0,1))
    tin=Delatin((hs*wgt).astype(np.float32),max_error=max_error); V=tin.vertices.reshape(-1,3); F=tin.triangles.reshape(-1,3); mm=N//K2; x=X0+V[:,0]*S/mm; z=Z0+(V[:,1])*S/mm; ii=V[:,0].astype(int); jj=V[:,1].astype(int); y=hs[jj,ii]
    if abs(hs[jj,ii]*wgt[jj,ii]-V[:,2]).max()>1e-2: jj=mm-jj; z=Z0+jj*S/mm; y=hs[jj,ii]; assert abs(y*wgt[jj,ii]-V[:,2]).max()<1e-2
    v=np.stack([x,y,z],1); a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]]; ny=np.cross(b-a,c-a)[:,1]; F[ny<0]=F[ny<0][:,::-1]
    cen=(v[F[:,0]]+v[F[:,1]]+v[F[:,2]])/3; CELL=32; key=((cen[:,0]-X0)//CELL).astype(int)*100+((cen[:,2]-Z0)//CELL).astype(int); hd=[];blobv=[];blobi=[];vo=io=0
    for kx in np.unique(key):
      f_=F[key==kx]; u,inv=np.unique(f_,return_inverse=True); vv=v[u].astype(np.float32); assert len(u)<65536; ix=inv.reshape(-1).astype(np.uint16); hd.append([vo,len(u),io,len(ix)]); blobv.append(vv); blobi.append(ix); vo+=len(u); io+=len(ix)
    print('terrain tris',len(F),'chunks',len(hd),'verts',vo)
    j=json.dumps(dict(chunks=hd)).encode(); j+=b' '*(-len(j)%4); bv=np.concatenate(blobv).tobytes(); bi=np.concatenate(blobi).tobytes(); open(s.OUT+'/terrain.bin','wb').write(struct.pack('<III',len(j),len(bv),len(bi))+j+bv+bi)
  def write(s):
    """布点表 place.bin：每株 10 字节（xyz 量到 8 毫米、大小、朝向、随机数）；坐标要在 ±256 米内"""
    P=s.P; order=list(P); j=json.dumps({k:len(P[k]) for k in order}).encode(); j+=b' '*(-len(j)%4)
    arr=np.concatenate([np.array(P[k],np.float64) for k in order]); pk=np.zeros(len(arr),dtype=[('p','<u2',3),('s','<u2'),('y','u1'),('r','u1')])
    pk['p']=np.round((arr[:,:3]+256)*128); pk['s']=np.round(arr[:,4]*3000); pk['y']=np.round((arr[:,3]%6.2831853)/6.2831853*255.99-.5).clip(0,255); pk['r']=np.floor(arr[:,5]*255.99)
    open(s.OUT+'/place.bin','wb').write(struct.pack('<I',len(j))+j+pk.tobytes()); np.savez(s.OUT+'/place.npz',**{k:np.array(v) for k,v in P.items()}); print('共',len(arr),'株',{k:len(P[k]) for k in order})
