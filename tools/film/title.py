"""片尾：八颗光点 → 片名。title.over(im_rgb8, t) 返回加好字的画面（29.2 秒起）"""
import numpy as np, cv2, math, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
SF='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'; CR=(255,244,222); GD=(246,205,120)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
EN='/mnt/skills/examples/canvas-design/canvas-fonts/LibreBaskerville-Regular.ttf'  # OFL
def font(w,s): return ImageFont.truetype(EN,int(round(s))) if w=='EN' else ImageFont.truetype(SF%w,int(round(s)),index=2)
_c={}
def glyphs(h):
    """每个字单独一张：(名字, 灰度图, x, y)；按 720 高设计"""
    if h in _c: return _c[h]
    k=h/720; X0=92*k; out=[]
    def line(txt,w,size,sp,y,x0=X0,kind='a'):
        f=font(w,size*k); x=x0
        for c in txt:
            b=f.getbbox(c); wd=f.getlength(c); p=int(8*k); im=Image.new('L',(int(b[2]-b[0]+2*p+2),int(b[3]-b[1]+2*p+2))); ImageDraw.Draw(im).text((p-b[0],p-b[1]),c,255,f); out.append((kind,c,np.asarray(im,np.float32)/255,int(x+b[0]-p),int(y*k+b[1]-p),wd)); x+=wd+sp*size*k
        return x-sp*size*k
    e=line('奇幻岛','Bold',128,.17,96,kind='main'); e2=line('艺窝孩子的冒险之旅！','SemiBold',35,.20,268,X0+6*k,'sub'); line('THE YIWO KIDS’ ADVENTURE!','EN',18.5,.30,350,X0+7*k,'en'); _c[h]=(out,e,e2,k,X0); return _c[h]
def put(im,g,x,y,col,a): # 叠一个字
    H,W=im.shape[:2]; h,w=g.shape; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    m=(g[y0-y:y1-y,x0-x:x1-x]*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-m)+np.array(col,np.float32)*m
def star(cr,x,y,r,a,col=GD): # 四角星
    cr.save(); cr.translate(x,y); cr.move_to(0,-r)
    for i in range(4): an=math.pi/2*i; q=(math.sin(an+math.pi/2)*r,-math.cos(an+math.pi/2)*r); c=.09*r; m=(math.sin(an+math.pi/4)*c,-math.cos(an+math.pi/4)*c); cr.curve_to(*m,*m,*q)
    cr.close_path(); cr.set_source_rgba(*[v/255 for v in col],a); cr.fill(); cr.restore()
def layer(w,h): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); return s,cairo.Context(s)
def arr(s,w,h): return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4).astype(np.float32) # BGRA 预乘
SRC=[(.4119,.7535),(.4835,.7922),(.5558,.7371),(.6190,.8529),(.6875,.8238),(.7158,.6892),(.8067,.7256),(.8594,.6854)] # 八个孩子在起飞那一刻的位置（sc_hill.py proj 算的）
def over(rgb,t):
    if t<29.2: return rgb
    h,w=rgb.shape[:2]; G,e,e2,k,X0=glyphs(h); im=rgb.astype(np.float32); Y,X=np.mgrid[0:h,0:w].astype(np.float32); X/=w; Y/=h
    q=ss(29.5,30.6,t); d=np.exp(-((X-.215)/.27)**2-((Y-.30)/.27)**2); d=(np.clip(d*1.15,0,1)*q)[...,None]; im=im*(1-d*.80)+im*np.array((.50,.46,.52),np.float32)*d*.80+np.array((16,14,24),np.float32)*d*.8-d*18   # 只压暗片名背后那一块，别处保持阳光
    main=[g for g in G if g[0]=='main']; cen=[(g[3]+g[2].shape[1]/2,g[4]+g[2].shape[0]/2) for g in main]
    # 八颗光点
    s,cr=layer(w,h); T_=[(cen[i%3][0]+(-34,30,6)[i//3]*k,cen[i%3][1]+(-30,26,40)[i//3]*k) for i in range(8)]
    for i,(sx,sy) in enumerate(SRC):
        t0=29.42+i*.10; dur=.92; u=(t-t0)/dur
        for j in range(26):
            v=u-j*.018
            if v<=0 or v>=1: continue
            v2=v*v*(3-2*v); x0,y0=sx*w,sy*h; x1,y1=T_[i]; cx,cy=x0*.62+x1*.38+(60-16*i)*k,h*(.10+.02*i); x=(1-v2)**2*x0+2*v2*(1-v2)*cx+v2*v2*x1; y=(1-v2)**2*y0+2*v2*(1-v2)*cy+v2*v2*y1; a=(1-j/26)**1.8*(1-ss(.9,1,u)*.6); cr.arc(x,y,(5.4 if j==0 else 3.4*(1-j/26)+.4)*k,0,6.2832); cr.set_source_rgba(1.,.86 if j else .97,.52 if j else .86,a); cr.fill()
    if t>30.35: # 小星星
        for i,(x,y,r) in enumerate(((.075,.12,7),(.415,.095,13),(.452,.16,8),(.055,.44,10),(.40,.545,8),(.545,.08,6),(.62,.20,9),(.70,.07,5),(.82,.16,8),(.915,.09,6),(.30,.055,5),(.50,.33,6))): a=ss(30.4+i*.05,30.8+i*.05,t)*(.55+.45*math.sin(t*3.1+i*1.7)**2); star(cr,x*w,y*h,r*k*(1+.12*math.sin(t*4+i)),a)
    a=ss(30.55,30.95,t) # 金线 + 小星
    if a>0:
        y=330*k; xm=X0+168*k; xl,xr=X0+7*k,X0+440*k
        for x0,x1,r in((xm-14*k,xl+(xm-xl)*(1-a),1),(xm+14*k,xm+(xr-xm)*a,-1)):
            gd=cairo.LinearGradient(xm,0,xl if r==1 else xr,0); gd.add_color_stop_rgba(0,*[v/255 for v in GD],.95*a); gd.add_color_stop_rgba(1,*[v/255 for v in GD],.0); cr.set_source(gd); cr.set_line_width(1.5*k); cr.move_to(x0,y); cr.line_to(x1,y); cr.stroke()
        star(cr,xm,y,8*k,a)
    L=arr(s,w,h); 
    # 片名
    N_=[g for g in G if g[0]!='main']; sh=np.zeros((h,w),np.float32); T=[]
    for i,g in enumerate(main): T.append((g,ss(30.22+i*.13,30.72+i*.13,t),1-ss(30.3+i*.13,31.1+i*.13,t)))
    sub=[g for g in G if g[0]=='sub']; en=[g for g in G if g[0]=='en']
    for i,g in enumerate(sub): T.append((g,ss(30.52+i*.030,30.77+i*.030,t),0))
    for i,g in enumerate(en): T.append((g,ss(30.66+i*.012,30.92+i*.012,t)*.92,0))
    tm=np.zeros_like(im); buf=np.zeros((h,w,3),np.float32)
    for g,a,gl in T: put(buf,g[2],g[3],g[4],(1,1,1),a)
    m=cv2.GaussianBlur(buf[...,0],(0,0),7*k); im=im*(1-.55*np.clip(cv2.warpAffine(m,np.float32([[1,0,0],[0,1,3*k]]),(w,h))*1.6,0,1))[...,None]
    glow=np.zeros((h,w,3),np.float32)
    for g,a,gl in T:
        put(im,g[2],g[3],g[4],GD if g[0]=='en' and 0 else CR if g[0]!='en' else (244,226,190),a)
        if g[0]=='main': put(glow,g[2],g[3],g[4],(255,200,110),a*(.25+1.6*gl))
    im+=cv2.GaussianBlur(glow,(0,0),16*k)*.75+cv2.GaussianBlur(glow,(0,0),5*k)*.30
    A=L[...,3:]/255; pt=L[...,2::-1]; im=im*(1-A)+pt; im+=cv2.GaussianBlur(pt,(0,0),9*k)*1.5+cv2.GaussianBlur(pt,(0,0),2.6*k)*.6
    # 光之叶：从远处飞近，落在「岛」字上
    u=(t-30.2)/1.35
    if u>0:
        u=min(1,u); v=u*u*(3-2*u); tx,ty=main[2][3]+main[2][2].shape[1]*.80,main[2][4]+12*k; x=(1-v)**2*w*.70+2*v*(1-v)*w*.60+v*v*tx+26*k*math.sin(u*9)*(1-u); y=(1-v)**2*h*.36+2*v*(1-v)*h*.02+v*v*ty; r=(9+44*math.sin(math.pi*min(u,.62)/1.24)-0*u)*k if u<.62 else (53-26*ss(.62,1,u))*k; dt_=max(0.,t-31.55); an=-.9+u*5.2*(1-u)+(.55 if u>=1 else .55*v)+.30*math.exp(-6.5*dt_)*math.sin(20*dt_); fl=.55+.45*math.cos(u*13)*(1-u)+.40*u; s,cr=layer(w,h); cr.translate(x,y); cr.rotate(an); cr.scale(max(.25,fl)*r,r); cr.move_to(0,-1); cr.curve_to(.62,-.55,.62,.35,0,1); cr.curve_to(-.62,.35,-.62,-.55,0,-1); gd=cairo.LinearGradient(-.5,-.6,.5,.7); gd.add_color_stop_rgba(0,1,.90,.55,1); gd.add_color_stop_rgba(.55,1,.70,.22,1); gd.add_color_stop_rgba(1,.90,.46,.08,1); cr.set_source(gd); cr.fill(); cr.set_source_rgba(1,.97,.80,.95); cr.set_line_width(.055); cr.move_to(0,-.95); cr.line_to(0,1.28); cr.stroke(); cr.set_line_width(.03)
        for j in range(6): yy=-.55+j*.24; ww=.40*math.sin(math.pi*(yy+1)/2)**.8; [ (cr.move_to(0,yy+.14),cr.line_to(sg*ww,yy-.10),cr.stroke()) for sg in(-1,1)]
        L=arr(s,w,h); A=L[...,3:]/255; pt=L[...,2::-1]; im=im*(1-A)+pt; im+=cv2.GaussianBlur(pt,(0,0),13*k)*.9
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    import sys; p=sys.argv[1]; b=cv2.resize(cv2.imread(p),(1280,720),interpolation=cv2.INTER_CUBIC)[...,::-1]; o=[over(b,t)[...,::-1] for t in(29.9,30.4,30.9,31.9)]; cv2.imwrite('/tmp/title.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]),[1,90])
