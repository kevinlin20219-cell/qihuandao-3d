"""剪辑：各场景的帧 → 交叉过渡 → 放大到 1080p → 片尾字 → H.264 + 配乐。python3 cut.py [输出.mp4] [crf]"""
import cv2, numpy as np, os, subprocess, sys; import title, trans
FW=os.environ.get('FW','/home/claude/fw'); D=FW+'/frames'; OUT=sys.argv[1] if len(sys.argv)>1 else FW+'/opening.mp4'; CRF=sys.argv[2] if len(sys.argv)>2 else '21'
# (场景, 起帧, 止帧)；重叠的帧数就是交叉淡化的长度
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
    a=rd0(n,f); return trans.seam(a,f) if n=='night' else trans.ember(a,f) if n=='uw2' else trans.clouds(a,f) if n=='hillB' else a
def rd0(n,f):
    a=cv2.resize(calm(n,f),(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),1.6); return cv2.addWeighted(a,1.5,b,-.5,0)
def tear(a,b,k):
    """落出云底：大团的软云从中间往外散开，一边散一边扑过镜头"""
    if 'n' not in _t:
        g=np.random.default_rng(12); q=sum(cv2.resize(g.random((4*2**o,7*2**o)).astype(np.float32),(960,540),interpolation=cv2.INTER_CUBIC)*.42**o for o in range(4)); q=(q-q.min())/(q.max()-q.min()); _t['n']=cv2.GaussianBlur(q,(0,0),7); Y,X=np.mgrid[0:540,0:960].astype(np.float32); _t['g']=(X-480,Y-260)
    X,Y=_t['g']; z=.80-.42*k; n=cv2.remap(_t['n'],X*z+480,Y*z+260,cv2.INTER_LINEAR); r=np.sqrt((X/480)**2+(Y/330)**2); m=np.clip((k*2.15-.42*r-.75*n)/.95,0,1); m=cv2.resize(m*m*(3-2*m),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
    a=a.astype(np.float32); a=a+(np.array((240,243,247),np.float32)-a)*.30*m*(1-m)*4   # 散开的边上透亮
    return np.clip(a*(1-m)+b*m,0,255).astype(np.uint8)
_t={}
# 第六版（12-28）：f 一律是成片帧号；每段写明用哪一场、帧号差多少（见 edl.py）
import edl; O=edl.OFF
SEG=[(0,67,'leaf',10),(86,148,'wood',0),(155,231,'river',14),(238,246,'uw2',0),(259,300,'night',12),(313,358,'green',17),(369,409,'cherry2',17),(426,462,'snow2',0),(471,567,'sky3',0),(577,595,'hill',-10),(596,634,'hillB',-10),(635,663,'hillC',-24),(664,711,'hillD',-27),(712,810,'hill',-43)]
def between(n,x):
    i=int(np.floor(x)); k=x-i
    if k<.02 or i>=767: return rd(n,min(767,i))
    a,b=raw(n,i),raw(n,i+1); ga,gb=cv2.cvtColor(a,6),cv2.cvtColor(b,6); h,w=ga.shape; Y,X=np.mgrid[0:h,0:w].astype(np.float32); fw=DIS.calc(ga,gb,None); bw=DIS.calc(gb,ga,None); q=lambda im,fl,s:cv2.remap(im,X+fl[...,0]*s,Y+fl[...,1]*s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=cv2.addWeighted(q(a,bw,k),1-k,q(b,fw,1-k),k,0); r=cv2.resize(m,(W,H),interpolation=cv2.INTER_LANCZOS4); return cv2.addWeighted(r,1.5,cv2.GaussianBlur(r,(0,0),1.6),-.5,0)
def wd(f):
    i,z=edl.WOOD.get(f,(f,1.)); a=rd('wood',i); return a if z==1. else cv2.warpAffine(a,np.float32([[z,0,W*(1-z)/2],[0,z,H*(1-z)/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pick(f):
    if f in(86,87): return wd(f)
    if 68<=f<=85: g=f+10; s0=min(86,int(round(trans.drop_src(g)[1]))); return trans.drop(rd('leaf',s0),wd(f),g)
    if 149<=f<=154: return trans.gate(rd('wood',149),rd('river',f+14),f)
    if 232<=f<=237: return trans.dive(trans.falls(rd('river',f+14),f),rd('uw2',f),f+14)
    if 247<=f<=258: return trans.wet(trans.rise(rd('uw2',f),rd('night',max(264,f+12)),f),f)
    if 301<=f<=312:
        if trans.GLASS is None: trans.GLASS=rd('green',354)
        return trans.beam(rd('night',f+12),rd('green',f+17),f+12)
    if 359<=f<=368: return trans.petals(rd('green',min(384,f+17)),rd('cherry2',f+17),f+17)
    if 410<=f<=420: return trans.tilt(rd('cherry2',f+17),rd('snow2',f),f+17)
    if 421<=f<=425: return trans.U(trans.flakes(rd('snow2',f),rd('cherry2',min(440,f+17)),.63*(426-f)/6,-.25))
    if 463<=f<=470: return cv2.addWeighted(rd('snow2',f),1-(f-462)/9,rd('sky3',f+10),(f-462)/9,0)
    if 471<=f<=472: return rd('sky3',473)   # 第七版剪掉了这两帧，只供量色
    if 568<=f<=576: return tear(rd('sky3',f),rd('hill',f-10),(f-567)/10)
    if f>=760: # 片尾慢慢收住：最后两秒多越走越慢，用前后两帧按运动补出中间帧
        u=(f-760)/(822-760); x=717+50*(1.24*u-.24*u**2.2)/1.0; return between('hill',min(767.,x))
    for a,b,n,o in SEG:
        if a<=f<=b: return trans.wet(rd(n,f+o),f) if n=='night' else trans.falls(rd(n,f+o),f) if n=='river' else rd(n,f+o)
def frame(n,raw_=False):
    f=n if raw_ else edl.old(n); im=pick(f); im=grade.apply(im,f) if grade else im; t=(f-43)/24.; return title.over(im[...,::-1],t) if t>=29.2 else im[...,::-1]
try: import grade
except ImportError: grade=None
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',FW+'/score.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf',CRF,'-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(edl.END):
        im=frame(f); p.stdin.write(np.ascontiguousarray(im).tobytes())
        if f==edl.END-1: cv2.imwrite(FW+'/last_title.jpg',im[...,::-1],[1,92]); cv2.imwrite(FW+'/last.jpg',rd('hill',767),[1,86])
    p.stdin.close(); assert p.wait()==0; os.replace(OUT+'.tmp.mp4',OUT); print(OUT,os.path.getsize(OUT)/1e6,'MB')
