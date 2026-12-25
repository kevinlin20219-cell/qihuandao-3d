"""读进原模型（网格 + 贴图），按像素拿到三维位置，方便「在身体上」改颜色；也能从正面投影看脸。"""
import numpy as np, json, cv2, ctypes, os
from kit import L, fp, ip, unit, ss
class Old:
    def __init__(s,id,tex=2048):
        s.id=id; D=f'/home/claude/oldm/{id}/'; r=lambda k,t:np.fromfile(D+k+'.bin',t); s.P=r('P',np.float32).reshape(-1,3); s.N=r('N',np.float32).reshape(-1,3); s.U=r('U',np.float32).reshape(-1,2); s.JI=r('JI',np.uint16).reshape(-1,4); s.JW=r('JW',np.float32).reshape(-1,4); s.F=r('I',np.uint32).astype(np.int32).reshape(-1,3); m=json.load(open(D+'m.json')); s.names=m['names']; s.pr=m['pr']; s.tex=tex
        s.prim=np.repeat(np.arange(len(s.pr)),[int(p[0]) for p in s.pr]); s.mat=np.array([p[1] for p in s.pr])[s.prim]; T=f'/home/claude/oldtex/{id}/'; s.im={}
        for mi in sorted(set(s.mat)):
            for k in('map','normalMap','roughnessMap'):
                f=f'{T}{mi}_{k}.png'
                if os.path.exists(f): s.im[mi,k]=cv2.imread(f)[...,::-1].astype(np.float32)/255
        s.tm={}
    def texel(s,mi):
        "这张贴图每个像素：(像素序号, 位置, 法线, 三角形)"
        if mi not in s.tm:
            t=s.tex; fi=np.nonzero(s.mat==mi)[0]; f=np.ascontiguousarray(s.F[fi]); tri=np.zeros(t*t,np.int32); bc=np.zeros((t*t,3),np.float32); L.raster(fp(np.ascontiguousarray(s.U)),ip(f),ctypes.c_long(len(f)),t,ip(tri),fp(bc)); ok=np.nonzero(tri>=0)[0]; T=fi[tri[ok]]; B=bc[ok][:,:,None]; s.tm[mi]=(ok,(s.P[s.F[T]]*B).sum(1),unit((s.N[s.F[T]]*B).sum(1)),T)
        return s.tm[mi]
    def sample(s,mi,uv,k='map'):
        im=s.im[mi,k]; h,w=im.shape[:2]; n=len(uv); W=4096; m=-(-n//W)*W; g=lambda a,q:np.pad((a*q-.5).astype(np.float32),(0,m-n)).reshape(-1,W); return cv2.remap(im,g(uv[:,0]%1,w),g(uv[:,1]%1,h),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(m,-1)[:n]
    def fcol(s):
        "每个三角形中心的颜色"
        c=np.zeros((len(s.F),3),np.float32); uv=s.U[s.F].mean(1)
        for mi in set(s.mat):
            k=s.mat==mi; c[k]=s.sample(mi,uv[k]) if (mi,'map') in s.im else [p[2][:3] for p in s.pr if p[1]==mi][0]
        return c
    def front(s,x0,x1,y0,y1,ppm,keep=None,near=1,sgn=1):
        "正面投影 → (颜色图, z 图, 法线图, 三角形图)"
        W,H=round((x1-x0)*ppm),round((y1-y0)*ppm); xy=np.c_[(s.P[:,0]-x0)*ppm*sgn+(W if sgn<0 else 0),(y1-s.P[:,1])*ppm].astype(np.float32); z=(s.P[:,2]*sgn).astype(np.float32).copy(); keep=(np.ones(len(s.F),bool) if keep is None else keep).astype(np.uint8); tri=np.zeros(W*H,np.int32); bc=np.zeros((W*H,3),np.float32); zb=np.zeros(W*H,np.float32)
        L.rasterz(fp(np.ascontiguousarray(xy)),fp(z),ip(np.ascontiguousarray(s.F)),keep.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)),ctypes.c_long(len(s.F)),W,H,near,ip(tri),fp(bc),fp(zb))
        ok=np.nonzero(tri>=0)[0]; T=tri[ok]; B=bc[ok][:,:,None]; C=np.zeros((W*H,3),np.float32); uv=(s.U[s.F[T]]*B).sum(1)
        for mi in set(s.mat[T]): k=s.mat[T]==mi; C[ok[k]]=s.sample(mi,uv[k]) if (mi,'map') in s.im else [p[2][:3] for p in s.pr if p[1]==mi][0]
        N=np.zeros((W*H,3),np.float32); N[ok]=unit((s.N[s.F[T]]*B).sum(1)); return C.reshape(H,W,3),np.where(tri>=0,zb,np.nan).reshape(H,W),N.reshape(H,W,3),tri.reshape(H,W)
