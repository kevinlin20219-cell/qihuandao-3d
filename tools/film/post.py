"""后期：线性 EXR → 动态模糊（按深度和前后镜头算）→ 泛光 → AgX 色调 → 暗角颗粒。post.dev(img线性) 返回 uint8 RGB"""
import numpy as np, cv2, os, sys
import PyOpenColorIO as ocio, OpenEXR, glob, importlib.util  # pip install opencolorio openexr
_p={}
def proc(lk='AgX - Medium High Contrast'):
    if lk not in _p:
        root=os.path.dirname(importlib.util.find_spec('bpy').origin); c=ocio.Config.CreateFromFile(glob.glob(root+'/**/config.ocio',recursive=True)[0])
        dv=ocio.DisplayViewTransform(src=ocio.ROLE_SCENE_LINEAR,display='sRGB',view='AgX'); g=ocio.GroupTransform(); 
        if lk: g.appendTransform(ocio.LookTransform(src=ocio.ROLE_SCENE_LINEAR,dst=ocio.ROLE_SCENE_LINEAR,looks=lk))
        g.appendTransform(dv); _p[lk]=c.getProcessor(g).getDefaultCPUProcessor()
    return _p[lk]
def read(path,alpha=False):
    with OpenEXR.File(path) as f:
        d={}
        for p in f.parts:
            for n,c in p.channels.items(): d[n]=c.pixels
    c=next(d[n] for n in d if n.endswith('Combined') or n.endswith('Combined.RGBA')) if any('Combined' in n for n in d) else None
    z=next((d[n] for n in d if 'Depth' in n),None)
    if alpha: return np.array(c,np.float32),(z if z is None or z.ndim==2 else z[...,0])
    return np.array(c[...,:3],np.float32),(z if z is None or z.ndim==2 else z[...,0])
def bloom(im,k=.10,th=1.0):
    h,w=im.shape[:2]; s=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA); l=s.max(-1,keepdims=True); s=s*np.clip((l-th)/np.maximum(l,1e-4),0,1); s=np.minimum(s,40); o=0
    for g,a in((3,.45),(10,.3),(30,.25)): q=max(1,int(g/3)); t=cv2.resize(s,(s.shape[1]//q,s.shape[0]//q),interpolation=cv2.INTER_AREA); o=o+a*cv2.resize(cv2.GaussianBlur(t,(0,0),g/q),(w,h),interpolation=cv2.INTER_LINEAR)
    return im+o*k*3
def dev(im,ev=0.,look='AgX - Medium High Contrast',bl=.10,vig=.22,sat=1.12,grain=.006,seed=0,tint=None,th=1.0):
    im=bloom(np.nan_to_num(im.astype(np.float32))*2**ev,bl,th); 
    if tint is not None: im=im*np.asarray(tint,np.float32)
    im=np.ascontiguousarray(np.maximum(im,0),dtype=np.float32); h,w=im.shape[:2]; proc(look).applyRGB(im); y=im@np.array((.2126,.7152,.0722),np.float32); im=y[...,None]+(im-y[...,None])*sat
    Y,X=np.ogrid[0:h,0:w]; r=((X/w-.5)**2+((Y/h-.5)*.8)**2)*2.2; im=im*(1-vig*np.clip(r,0,1)[...,None]).astype(np.float32); g=np.random.default_rng(seed).normal(0,grain,(h,w,1)).astype(np.float32); return (np.clip(im+g,0,1)*255+.5).astype(np.uint8)
def jpg(path,im): cv2.imwrite(path,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
