"""山洞的贴图：cave_rock（石壁：rg 法线，b 高低）、cave_floor（地面，同样排法）、mural（墙上三幅画，带透明）。全部是算出来、画出来的，没有外来素材。
用法：python3 cave_tex.py [rock|mural|all]"""
import sys,os,math
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex.py'),encoding='utf8').read().split('\nA=np.ones')[0].replace("sys.argv[1] if len(sys.argv)>1 else ","" ); exec(compile(SRC,'tex.py','exec'))
import cairocffi as C
what=sys.argv[1] if len(sys.argv)>1 else 'all'
def save(H,k,n):
    H=(H-np.percentile(H,.5))/(np.percentile(H,99.5)-np.percentile(H,.5)); a=nor(H,k); a[...,2]=np.clip(H,0,1); Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(O+'/'+n,quality=88,method=6); print(n,os.path.getsize(O+'/'+n)//1024,'KB')
if what in('rock','all'):
    n=1024; wx=(noise(n,n,4,4,4,201)-.5)*1.5; wy=(noise(n,n,4,4,4,202)-.5)*1.1; d,v=cells(n,n,7,4,.95,203,wx,wy); d2,v2=cells(n,n,19,11,.95,204,wx*2.7,wy*2.7); Y=np.arange(n)[:,None]/n; lay=.5+.5*np.sin((Y*11+(noise(n,n,3,3,4,205)-.5)*2.6)*2*np.pi)
    # 凿出来的石面：每一小块是一个斜着的平面，平面和平面相交处是利落的棱；上面有细裂口、砂粒和小坑
    def facet(ny,nx,seed,slope,wx=0,wy=0):
        r=np.random.default_rng(seed); gy,gx=np.meshgrid(np.arange(ny),np.arange(nx),indexing='ij'); P=np.stack([(gy+.5+(r.random(gy.shape)-.5)*.9).ravel(),(gx+.5+(r.random(gy.shape)-.5)*.9).ravel()],1); G=(r.random((len(P),2))-.5)*2*slope; hh=r.random(len(P)); Q=[];M=[]
        for a in(-1,0,1):
            for b in(-1,0,1): Q.append(P+[a*ny,b*nx]); M.append(np.arange(len(P)))
        Q=np.concatenate(Q); M=np.concatenate(M); Y,X=np.meshgrid((np.arange(n)+.5)/n*ny,(np.arange(n)+.5)/n*nx,indexing='ij'); p=np.stack([(Y+wy).ravel(),(X+wx).ravel()],1); d,i=cKDTree(Q).query(p,k=7,workers=2); o=np.full(len(p),-9.)
        for k in range(7): e=p-Q[i[:,k]]; m=M[i[:,k]]; o=np.maximum(o,hh[m]*.55+(e*G[m]).sum(1)-.62*np.sqrt((e**2).sum(1)+.02))
        return o.reshape(n,n)
    w1=(noise(n,n,9,9,3,231)-.5); w2=(noise(n,n,9,9,3,232)-.5); H=facet(7,5,211,.55,w1*.5,w2*.5)*.46+facet(19,14,212,.6,w1*1.1,w2*1.1)*.17+facet(46,36,213,.6)*.055; d,v=cells(n,n,8,5,.95,214,w1*2.4,w2*2.0); ck=S(.045,.0,d)*S(.45,.62,noise(n,n,5,5,3,215)); H-=ck*.16; H+=(noise(n,n,200,180,2,209)-.5)*.045-S(.86,.94,noise(n,n,90,80,2,210))*.05
    save(H,20,'cave_rock.webp')
    # 地面：踩实的湿泥，嵌着大大小小磨平的石头
    wx=(noise(n,n,9,9,3,221)-.5)*.9; wy=(noise(n,n,9,9,3,222)-.5)*.9; d,v=cells(n,n,9,9,1.,223,wx,wy); d2,v2=cells(n,n,27,27,1.,224,wx*2,wy*2); d3,v3=cells(n,n,64,64,1.,225); mud=noise(n,n,8,8,5,226,.55)*.30+noise(n,n,120,120,2,227)*.05
    big=S(.10,.55,d)*(v>.74)*(.20+.16*v); mid_=S(.08,.5,d2)*(v2>.66)*(.08+.11*v2)*(1-(big>0.02)); sm=S(.05,.5,d3)*(v3>.45)*.07*(1-(big>.02))*(1-(mid_>.02)); H=mud+big+mid_+sm+(noise(n,n,70,70,3,228)-.5)*.05; save(gaussian_filter(H,.7,mode='wrap'),14,'cave_floor.webp')
if what in('mural','all'):
    W0,H0=2048,1024; sf=C.ImageSurface(C.FORMAT_ARGB32,W0,H0); g=C.Context(sf); g.set_line_cap(1); g.set_line_join(1); r=np.random.default_rng(77)
    col=lambda h,a=1.:g.set_source_rgba(*[(x/12.92 if False else x) for x in hexc(h)],a)
    def poly(P,close=False):
        """顺滑曲线"""
        P=[np.array(p,float) for p in P]; g.move_to(*P[0]); n=len(P)
        for i in range(n-1): a,b=P[i],P[i+1]; p=P[i-1] if i else a; q=P[i+2] if i+2<n else b; g.curve_to(*(a+(b-a+a-p)/6*1. if i else a+(b-a)/3),*(b-(q-a)/6),*b)
    def limb(P,w0,w1,c):
        """一笔由粗到细"""
        P=np.array(P,float); t=np.linspace(0,1,60); n=len(P)-1; u=t*n; i=np.minimum(u.astype(int),n-1); f=(u-i)[:,None]; A=P[np.maximum(i-1,0)]; B=P[i]; D=P[i+1]; E=P[np.minimum(i+2,n)]; Q=.5*((2*B)+(-A+D)*f+(2*A-5*B+4*D-E)*f*f+(-A+3*B-3*D+E)*f**3); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-6; Nn=np.stack([-T[:,1],T[:,0]],1); w=(w0+(w1-w0)*t**.8)*(1+.10*np.sin(t*19+w0)); X=np.concatenate([Q+Nn*w[:,None]/2,(Q-Nn*w[:,None]/2)[::-1]]); col(c); g.move_to(*X[0]); [g.line_to(*x) for x in X[1:]]; g.close_path(); g.fill(); [(g.arc(*p,q/2,0,7),g.fill()) for p,q in((Q[0],w[0]),(Q[-1],w[-1]))]
    blob=lambda x,y,a,b,t:(g.save(),g.translate(x,y),g.rotate(t),g.scale(a,b),g.arc(0,0,1,0,7),g.restore(),g.fill())
    # 正面大画 1536×1024（墙上 6.2×3.3 米，横向 248 像素一米、竖向 310）：先把坐标压成等比
    g.save(); g.scale(1,1024/817.5); CX=768; base=lambda x:742-58*(1-((x-CX)/690)**2)
    # 太阳、月亮、星星、飞鸟
    col('#c4552b',.92); blob(196,150,50,50,0); [limb([(196+math.cos(a)*68,150+math.sin(a)*68),(196+math.cos(a+.05)*(98+12*(i%2)),150+math.sin(a+.05)*(98+12*(i%2)))],11,5,'#c4552b') for i,a in enumerate(np.arange(14)/14*6.283)]
    col('#4d6f93'); g.arc(1336,146,54,.62,5.10); g.arc_negative(1366,134,47,4.75,.98); g.close_path(); g.fill()
    for x,y,s in((1228,92,10),(1262,206,8),(1440,86,9),(1450,232,11),(1180,176,7)): [limb([(x,y),(x+math.cos(a)*s*1.9,y+math.sin(a)*s*1.9)],s*.8,2,'#4d6f93') for a in np.arange(5)/5*6.283-1.57]
    for x,y,s in((352,118,30),(420,176,24),(316,232,22),(1096,112,26)): limb([(x-s,y-s*.35),(x-s*.4,y-s*.62),(x,y)],3,8,'#33241a'); limb([(x,y),(x+s*.4,y-s*.66),(x+s,y-s*.42)],8,3,'#33241a')
    # 大树：叶子是一枚枚手指印，外圈橙黄、里面绿
    tree='#4a2a17'
    for k in range(620):
        a=r.random()*6.283; q=math.sqrt(r.random()); x=CX+math.cos(a)*q*395; y=236+math.sin(a)*q*192; lob=.80+.20*math.sin(a*7+1); 
        if q>lob: continue
        col(['#5f7a33','#7d8f38','#c98f2c','#d8a63e','#b8642a'][min(4,int(q*4.2+r.random()*1.6))],.72+.25*r.random()); blob(x,y,17+r.random()*9,10+r.random()*5,math.atan2(y-330,x-CX)+r.normal()*.35)
    limb([(CX-6,690),(CX-12,600),(CX+2,500),(CX,392)],150,86,tree)
    for P,w,e in(([(CX-8,440),(CX-60,360),(CX-160,300),(CX-290,262)],62,14),([(CX+8,440),(CX+70,356),(CX+170,304),(CX+300,250)],62,14),([(CX-10,410),(CX-40,300),(CX-110,206),(CX-150,120)],50,12),([(CX+6,410),(CX+34,300),(CX+96,196),(CX+150,112)],50,12),([(CX,410),(CX-4,300),(CX+10,190),(CX-6,84)],46,11),([(CX-150,304),(CX-210,240),(CX-250,170)],22,8),([(CX+160,306),(CX+226,226),(CX+262,160)],22,8),([(CX-70,240),(CX-30,170),(CX-52,112)],20,7),([(CX+64,236),(CX+58,160),(CX+84,84)],20,7)): limb(P,w,e,tree)
    for sx in(-1,1):
        for P,w in(([(CX+sx*30,650),(CX+sx*110,700),(CX+sx*230,716),(CX+sx*330,756)],50),([(CX+sx*18,680),(CX+sx*70,742),(CX+sx*150,776)],38)): limb(P,w,7,tree)
    for k in range(9): x=CX-52+k*13; limb([(x,660),(x-6+k*1.2,590),(CX+(x-CX)*.6,500)],5,2,'#7c4e2c')
    # 树心：一圈圈往里转的线，里面亮着
    col('#f1d98a'); blob(CX-2,566,30,38,0); P=[(CX-2+math.cos(t)*t*2.9,566+math.sin(t)*t*3.7) for t in np.arange(.5,9.8,.35)]; col('#b8642a'); g.set_line_width(7); g.move_to(*P[0]); [g.line_to(*p) for p in P[1:]]; g.stroke()
    # 地上的草线、水波
    for k in range(3): col(['#33241a','#4f7d86','#4f7d86'][k],.85); g.set_line_width([9,7,6][k]); X=np.arange(70,1470,14); Yl=[base(x)+20+k*17+math.sin(x*(.02 if k==0 else .055)+k*2)*(3 if k==0 else 6) for x in X]; g.move_to(X[0],Yl[0]); [g.line_to(a,b) for a,b in zip(X[1:],Yl[1:])]; g.stroke()
    # 八个孩子：手拉着手，个头不一样，没有脸
    co=['#b4492c','#6f8a3e','#5e3a2a','#8a5f96','#c4708a','#4f86a0','#d9a33a','#c96a2e']; X=[118,268,418,566,970,1118,1268,1418]; T=[150,186,166,196,180,200,172,142]; hands=[]
    for x,h,c in zip(X,T,co):
        y=base(x)+14; ln=r.normal()*3
        for s in(-1,1): limb([(x+s*h*.075,y-h*.34),(x+s*h*.10,y-h*.16),(x+s*h*.125,y)],h*.125,h*.085,c); col(c); blob(x+s*h*.155,y-h*.015,h*.062,h*.034,0)
        col(c); g.move_to(x-h*.115,y-h*.70); g.curve_to(x-h*.05,y-h*.745,x+h*.05,y-h*.745,x+h*.115,y-h*.70); g.curve_to(x+h*.15,y-h*.52,x+h*.19,y-h*.40,x+h*.205,y-h*.285); g.curve_to(x+h*.08,y-h*.255,x-h*.08,y-h*.255,x-h*.205,y-h*.285); g.curve_to(x-h*.19,y-h*.40,x-h*.15,y-h*.52,x-h*.115,y-h*.70); g.fill(); col(c); blob(x+ln,y-h*.865,h*.135,h*.142,0); hands.append(((x-h*.09,y-h*.655),(x+h*.09,y-h*.655)))
        dk='#33241a' if c!='#33241a' else tree; [limb([(x-h*.135+h*.27*i/4,y-h*.335),(x-h*.115+h*.27*i/4,y-h*.365),(x-h*.09+h*.27*i/4,y-h*.335)],3.4,3.4,dk) for i in range(4)]
    for i in range(8):
        for s,o in((0,i-1),(1,i+1)):
            if o<0 or o>7: a=hands[i][s]; d=(-1 if s==0 else 1); limb([a,(a[0]+d*26,a[1]-14),(a[0]+d*44,a[1]-58)],T[i]*.095,T[i]*.066,co[i]); continue
            a=np.array(hands[i][s]); b=np.array(hands[o][1-s]); m=(a+b)/2+[0,24]
            if abs(b[0]-a[0])>250: m=a+(b-a)*.31+[0,16]   # 中间两个孩子的手，搭在树干上
            limb([a,(a+m)/2+[0,9],m],T[i]*.095,T[i]*.066,co[i]); col(co[i]); blob(*m,T[i]*.052,T[i]*.046,0)
    g.restore()
    # 左边斜墙：八个小手印，围着一个转圈的太阳（512×512，墙上 2.1×2.1 米）
    def hand(x,y,s,t,c,lr):
        g.save(); g.translate(x,y); g.rotate(t); g.scale(s*lr,s); col(c,.95); g.move_to(-.36,.42); g.curve_to(-.44,.10,-.42,-.10,-.36,-.22); g.curve_to(-.12,-.32,.14,-.32,.34,-.20); g.curve_to(.42,.0,.40,.26,.30,.44); g.curve_to(.10,.58,-.18,.58,-.36,.42); g.fill(); g.restore()
        for bx,by,ex,ey,w in((-.29,-.18,-.40,-.74,.17),(-.09,-.24,-.12,-.92,.18),(.11,-.24,.15,-.88,.18),(.28,-.16,.40,-.68,.16),(.32,.20,.70,-.14,.20)):
            R=lambda a,b:(x+(a*lr*math.cos(t)-b*math.sin(t))*s,y+(a*lr*math.sin(t)+b*math.cos(t))*s); limb([R(bx,by),R((bx+ex)/2,(by+ey)/2),R(ex,ey)],w*s*1.1,w*s,c)
    ox=1536+256
    for i in range(8): a=i/8*6.283-1.4; hand(ox+math.cos(a)*(172+9*math.sin(i*3)),256+math.sin(a)*(168+9*math.cos(i*2)),[46,56,50,58,53,58,51,44][i],a+1.57+r.normal()*.16,co[i],1 if i%2 else -1)
    col('#c4552b'); g.set_line_width(13); P=[(ox+math.cos(t)*t*4.6,256+math.sin(t)*t*4.6) for t in np.arange(.5,12.8,.25)]; g.move_to(*P[0]); [g.line_to(*p) for p in P[1:]]; g.stroke()
    # 右边斜墙：小船、大鱼、水波、星星
    oy=512
    for k in range(5): col('#4f7d86',.9); g.set_line_width(9-k); X=np.arange(34,480,8); Yl=[oy+300+k*44+math.sin(x*.045+k*1.7)*12 for x in X]; g.move_to(1536+X[0],Yl[0]); [g.line_to(1536+a,b) for a,b in zip(X[1:],Yl[1:])]; g.stroke()
    col('#6b3d20'); g.move_to(1536+128,oy+232); g.curve_to(1536+160,oy+318,1536+338,oy+318,1536+384,oy+224); g.curve_to(1536+310,oy+256,1536+200,oy+258,1536+128,oy+232); g.fill(); limb([(1536+252,oy+262),(1536+250,oy+150),(1536+254,oy+58)],13,8,'#6b3d20'); col('#e7dcc0'); g.move_to(1536+266,oy+64); g.curve_to(1536+372,oy+100,1536+372,oy+176,1536+352,oy+214); g.curve_to(1536+320,oy+206,1536+290,oy+208,1536+266,oy+216); g.close_path(); g.fill(); col('#c98f2c'); g.move_to(1536+240,oy+92); g.curve_to(1536+186,oy+140,1536+170,oy+186,1536+162,oy+216); g.line_to(1536+240,oy+218); g.close_path(); g.fill()
    for fx,fy,s,c in((150,396,56,'#b4492c'),(338,440,44,'#d9a33a')): col(c); blob(1536+fx,oy+fy,s,s*.42,.05); g.move_to(1536+fx+s*.8,oy+fy); g.line_to(1536+fx+s*1.5,oy+fy-s*.42); g.line_to(1536+fx+s*1.38,oy+fy+s*.02); g.line_to(1536+fx+s*1.5,oy+fy+s*.46); g.close_path(); g.fill(); [limb([(1536+fx-s*.3+i*s*.32,oy+fy-s*.30),(1536+fx-s*.18+i*s*.32,oy+fy),(1536+fx-s*.3+i*s*.32,oy+fy+s*.30)],5,4,'#33241a') for i in range(3)]
    for x,y,s in((92,86,13),(420,70,11),(446,170,8),(70,190,8)): [limb([(1536+x,oy+y),(1536+x+math.cos(a)*s*2,oy+y+math.sin(a)*s*2)],s*.8,2,'#4d6f93') for a in np.arange(5)/5*6.283-1.57]
    a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(H0,W0,4).astype(np.float32)/255; al=a[...,3]; rgb=a[...,2::-1]/np.maximum(al,1e-4)[...,None]
    # 颜料：边缘发毛，干笔飞白，一粒一粒露出石头；深浅不匀
    nz=lambda f,s,o=3:noise(H0,W0,f,f*2,o,s); yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32); dx=(nz(48,301)-.5)*13+(nz(9,303)-.5)*16; dy=(nz(48,302)-.5)*13+(nz(9,304)-.5)*16
    # 没画到的地方也要有邻近的颜色，免得缩小以后镶一圈黑边
    from scipy.ndimage import distance_transform_edt
    idx=distance_transform_edt(al<.5,return_distances=False,return_indices=True); rgb=rgb[idx[0],idx[1]]; wp=lambda q:map_coordinates(q,[yy+dy,xx+dx],order=1,mode='nearest'); al=wp(al); rgb=np.stack([wp(rgb[...,k]) for k in range(3)],-1)
    dry=nz(190,305,2)*.55+nz(34,306)*.45; al=al*S(.14,.40,dry+.10)*(.86+.14*nz(12,307)); rgb=np.clip(rgb*(.80+.40*nz(26,308))[...,None],0,1); e=S(0,14,np.minimum(np.minimum(xx,W0-1-xx),np.minimum(yy,H0-1-yy)))*S(0,10,np.abs(xx-1536))*np.where(xx>1536,S(0,10,np.abs(yy-512)),1); al*=e
    Image.fromarray((np.clip(np.dstack([rgb,al]),0,1)*255+.5).astype(np.uint8),'RGBA').save(O+'/mural.webp',quality=86,method=6,exact=True); print('mural',os.path.getsize(O+'/mural.webp')//1024,'KB'); bg=np.array(hexc('#a8977f')); Image.fromarray(((rgb*al[...,None]+bg*(1-al[...,None]))*255).astype(np.uint8)).save('/tmp/mural.jpg')
