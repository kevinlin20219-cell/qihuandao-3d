"""剪辑：各场景的帧 → 交叉过渡 → 放大到 1080p → 片尾字 → H.264 + 配乐。python3 cut.py [输出.mp4] [crf]"""
import cv2, numpy as np, os, subprocess, sys; import title, trans
FW=os.environ.get('FW','/home/claude/fw'); D=FW+'/frames'; OUT=sys.argv[1] if len(sys.argv)>1 else FW+'/opening.mp4'; CRF=sys.argv[2] if len(sys.argv)>2 else '21'
# (场景, 起帧, 止帧)；重叠的帧数就是交叉淡化的长度
SEQ=[('leaf',0,77),('river',96,245),('uw',252,262),('night',271,312),('green',325,375),('cherry',386,426),('snow',443,475),('sky',468,566),('hill',558,767)]
W,H=1920,1080
CUT={'hill':(585,618,637,668),'night':(263,)}; DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _r={}
def raw(n,f):
    if (n,f) not in _r:
        if len(_r)>14: _r.pop(next(iter(_r)))
        _r[n,f]=cv2.imread(f'{D}/{n}/{f:04d}.png')
    return _r[n,f]
def calm(n,f,R=2):
    """按运动对齐前后各两帧再平均，压掉逐帧闪动；对不上的地方（遮挡、快动作）自动不参与"""
    a=raw(n,f); g=cv2.cvtColor(a,6); h,w=g.shape; Y,X=np.mgrid[0:h,0:w].astype(np.float32); A=a.astype(np.float32); S=A.copy(); W0=np.ones((h,w,1),np.float32); A1=cv2.GaussianBlur(A,(0,0),2.2); sh=lambda q:sum(q>c for c in CUT.get(n,()))
    for d in range(-R,R+1):
        q=f+d
        if d==0 or sh(q)!=sh(f) or raw(n,q) is None: continue
        b=raw(n,q); fl=DIS.calc(g,cv2.cvtColor(b,6),None); 
        if np.abs(fl).mean()>14: continue # 飞得快的镜头有动态模糊，不用管
        B=cv2.remap(b,X+fl[...,0],Y+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); e=np.abs(cv2.GaussianBlur(B,(0,0),2.2)-A1).max(-1,keepdims=True); k=np.exp(-(e/7.)**2)*(.9 if abs(d)==1 else .7); S+=B*k; W0+=k
    return np.clip(S/W0,0,255).astype(np.uint8)
def rd(n,f):
    a=cv2.resize(calm(n,f),(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),1.6); return cv2.addWeighted(a,1.5,b,-.5,0)
def tear(a,b,k):
    """落出云底：大团的软云从中间往外散开，一边散一边扑过镜头"""
    if 'n' not in _t:
        g=np.random.default_rng(12); q=sum(cv2.resize(g.random((4*2**o,7*2**o)).astype(np.float32),(960,540),interpolation=cv2.INTER_CUBIC)*.42**o for o in range(4)); q=(q-q.min())/(q.max()-q.min()); _t['n']=cv2.GaussianBlur(q,(0,0),7); Y,X=np.mgrid[0:540,0:960].astype(np.float32); _t['g']=(X-480,Y-260)
    X,Y=_t['g']; z=.80-.42*k; n=cv2.remap(_t['n'],X*z+480,Y*z+260,cv2.INTER_LINEAR); r=np.sqrt((X/480)**2+(Y/330)**2); m=np.clip((k*2.15-.42*r-.75*n)/.95,0,1); m=cv2.resize(m*m*(3-2*m),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
    a=a.astype(np.float32); a=a+(np.array((240,243,247),np.float32)-a)*.30*m*(1-m)*4   # 散开的边上透亮
    return np.clip(a*(1-m)+b*m,0,255).astype(np.uint8)
_t={}
TR=[(78,95,'leaf','river',trans.drop),(246,251,'river','uw',trans.dive),(263,270,'uw','night',trans.rise),(313,324,'night','green',trans.beam),(376,385,'green','cherry',trans.petals),(427,437,'cherry','snow',trans.tilt)]
def frame(f):
    for a,b,n0,n1,fn in TR:
        if fn is trans.beam and a<=f<=b and trans.GLASS is None: trans.GLASS=rd('green',354)
        if a<=f<=b: s0=min(86,int(round(trans.drop_src(f)[1]))) if n0=='leaf' else min({'green':384}.get(n0,9999),f); return fn(rd(n0,s0),rd(n1,max({'river':80,'uw':247,'night':265}.get(n1,0),f)),f)[...,::-1]
    if 438<=f<=442: return trans.U(trans.flakes(rd('snow',f),rd('cherry',min(440,f)),.63*(443-f)/6,-.25))[...,::-1]
    L=[(n,a,b) for n,a,b in SEQ if a<=f<=b]
    if len(L)==1: im=rd(L[0][0],f); im=trans.dusk(im,f) if L[0][0]=='uw' else im
    else: (n0,_,b0),(n1,a1,_)=L; k=(f-a1+1)/(b0-a1+2); im=cv2.addWeighted(rd(n0,f),1-k,rd(n1,f),k,0) if n1!='hill' else tear(rd(n0,f),rd(n1,f),k)
    return title.over(im[...,::-1],f/24.) if f/24.>=29.2 else im[...,::-1]
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',FW+'/score.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf',CRF,'-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(768):
        im=frame(f); p.stdin.write(np.ascontiguousarray(im).tobytes())
        if f==767: cv2.imwrite(FW+'/last_title.jpg',im[...,::-1],[1,92]); cv2.imwrite(FW+'/last.jpg',rd('hill',767),[1,86])
    p.stdin.close(); assert p.wait()==0; os.replace(OUT+'.tmp.mp4',OUT); print(OUT,os.path.getsize(OUT)/1e6,'MB')
