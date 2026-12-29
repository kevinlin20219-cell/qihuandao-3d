import ctypes, numpy as np, cv2, os, sys
MAC=sys.platform=='darwin'; _l=ctypes.CDLL(os.environ.get('CLOUDLIB') or os.environ.get('FW','/home/claude/fw')+('/cloud.dylib' if MAC else '/cloud.so')); ROWS=hasattr(_l,'rows'); _f=ctypes.POINTER(ctypes.c_float); _p=lambda a:a.ctypes.data_as(_f)
SEA=dict(z0=-140.,z1=200.,scale=820.,cover=.70,dens=.05,ds=105.,da=.50,sun=(-.62,.55,.30),suncol=(2.7,2.0,1.35),top=(.20,.30,.52),bot=(.10,.145,.26),t=0.,wind=6.,fog=(.80,.88,1.0),fogk=1/9000.,mode=0,far=16000.,steps=110)
def clouds(w,h,pos=None,R=None,fov=None,depth=None,equi=False,seed=0,half=True,**k):
    """返回 (h,w,4)：预乘颜色 + 透过率。R: 3x3，列=右、上、前"""
    c=dict(SEA); c.update(k); s=np.array(c['sun'],float); s/=np.linalg.norm(s); P=np.array([c['z0'],c['z1'],c['scale'],c['cover'],c['dens'],c['ds'],c['da'],*s,*c['suncol'],*c['top'],*c['bot'],c['t'],c['wind'],*c['fog'],c['fogk'],c['mode'],c['far'],c['steps']],np.float32); q=2 if half else 1; W,H=w//q,h//q; out=np.zeros((H,W,4),np.float32); B=(np.eye(3) if R is None else np.asarray(R)).T.astype(np.float32).ravel().copy(); o=np.array(pos if pos is not None else (0,0,0),np.float32); d=None
    if depth is not None: d=np.ascontiguousarray(cv2.resize(depth.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST) if half else depth.astype(np.float32))
    A=(W,H,_p(o),_p(B),ctypes.c_float(np.tan(np.radians(fov)/2) if fov else 1.),_p(d) if d is not None else None,_p(P),_p(out),int(equi),seed)
    if ROWS: # 苹果版没有 OpenMP：按行分给多个线程
        from concurrent.futures import ThreadPoolExecutor as TP; _l.init_()
        with TP(os.cpu_count()) as ex: list(ex.map(lambda j:_l.rows(j,min(j+8,H),*A),range(0,H,8)))
    else: _l.render(*A)
    if half: out=cv2.resize(cv2.GaussianBlur(out,(0,0),.6),(w,h),interpolation=cv2.INTER_CUBIC); out[...,3]=np.clip(out[...,3],0,1); out[...,:3]=np.maximum(out[...,:3],0)
    return out
