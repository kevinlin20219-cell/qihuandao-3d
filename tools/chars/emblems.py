"""胸前图案（矢量重画）。"""
import numpy as np, cairocffi as ca
from head import hx
def _p(c,col,a=1): c.set_source_rgba(*hx(col),a); c.fill()
def _e(c,x,y,rx,ry,col,rot=0,a=1): c.save(); c.translate(x,y); c.rotate(rot); c.scale(rx,ry); c.arc(0,0,1,0,7); c.restore(); _p(c,col,a)
def bearshape(a):
    "熊头外形：圆脸 + 两只耳朵"
    r=np.full(len(a),.0)
    for cx,cy,rx,ry in((0,-.10,.82,.76),(-.60,.62,.30,.30),(.60,.62,.30,.30)):
        d=np.stack([np.cos(a),np.sin(a)],1)
        A=(d[:,0]/rx)**2+(d[:,1]/ry)**2; B=-2*(d[:,0]*cx/rx**2+d[:,1]*cy/ry**2); C=(cx/rx)**2+(cy/ry)**2-1; D=B*B-4*A*C; r=np.maximum(r,np.where(D>0,(-B+np.sqrt(np.maximum(D,0)))/(2*A),0))
    return r
def bear(col='9a5a2c',mz='fff3e0',clover=False):
    def d(c):
        c.set_source_rgb(*(hx(col)*.70)); c.paint(); 
        for s in(-1,1): _e(c,s*.60,.62,.28,.28,col); _e(c,s*.60,.62,.16,.16,'f2b9a0')
        _e(c,0,-.10,.79,.73,col); _e(c,0,-.34,.40,.33,mz)
        for s in(-1,1): _e(c,s*.36,.10,.105,.125,'2a1a14'); _e(c,s*.36-.035,.145,.036,.040,'ffffff'); _e(c,s*.55,-.20,.14,.10,'f08a78',a=.55)
        _e(c,0,-.20,.125,.090,'2a1a14'); c.set_line_width(.045); c.set_line_cap(ca.LINE_CAP_ROUND); c.set_source_rgb(*hx('2a1a14')); c.move_to(0,-.28); c.line_to(0,-.36); c.stroke()
        for s in(-1,1): c.new_path(); c.move_to(0,-.36); c.curve_to(s*.05,-.47,s*.17,-.47,s*.20,-.37); c.stroke()
        if clover: # 头顶别一片三叶草
            for x,y in((.40,.70),(.62,.70),(.51,.88)): _e(c,x,y,.135,.135,'3f8f45')
            c.set_source_rgb(*hx('2f7038')); c.set_line_width(.05); c.move_to(.51,.72); c.line_to(.44,.50); c.stroke()
    return d
circle=lambda a:np.ones(len(a))*.98
def ball(c):
    c.set_source_rgb(*hx('2b2f33')); c.paint(); _e(c,0,0,.90,.90,'fbfbf7')
    def pent(x,y,r,ro):
        t=ro+np.arange(5)*2*np.pi/5; c.new_path(); [c.line_to(x+r*np.cos(u),y+r*np.sin(u)) for u in t]; c.close_path()
    c.save(); c.arc(0,0,.90,0,7); c.clip(); c.set_source_rgb(*hx('2b2f33')); pent(0,0,.33,np.pi/2); c.fill(); c.set_line_width(.055)
    for k in range(5): t=np.pi/2+k*2*np.pi/5; pent(np.cos(t)*.90,np.sin(t)*.90,.30,t+np.pi); c.fill(); c.move_to(np.cos(t)*.32,np.sin(t)*.32); c.line_to(np.cos(t)*.62,np.sin(t)*.62); c.stroke(); u=t+np.pi/5; [ (c.move_to(np.cos(u)*.60,np.sin(u)*.60),c.line_to(np.cos(w)*.70,np.sin(w)*.70),c.stroke()) for w in(u-.36,u+.36)]; c.move_to(np.cos(u)*.60,np.sin(u)*.60); c.line_to(np.cos(u)*.92,np.sin(u)*.92); c.stroke()
    c.restore()
def compass(bg='fdf0d2',ink='23405e',red='e2452f',ring='f0a73a'):
    def d(c):
        c.set_source_rgb(*(hx(ring)*.8)); c.paint(); _e(c,0,0,.93,.93,ring); _e(c,0,0,.76,.76,bg); c.set_source_rgb(*hx(ink)); c.set_line_width(.045)
        for k in range(8): t=k*np.pi/4; c.move_to(np.cos(t)*.66,np.sin(t)*.66); c.line_to(np.cos(t)*.74,np.sin(t)*.74); c.stroke()
        for k in range(4):
            t=np.pi/2+k*np.pi/2; L=.62 if k%2==0 else .42
            for s,cl in((-1,red if k==0 else ink),(1,None)): c.new_path(); c.move_to(np.cos(t)*L,np.sin(t)*L); c.line_to(np.cos(t+s*np.pi/4)*.17,np.sin(t+s*np.pi/4)*.17); c.line_to(0,0); c.close_path(); q=hx(cl) if cl else np.minimum(hx(red if k==0 else ink)*1.35+.12,1); c.set_source_rgb(*q); c.fill()
        _e(c,0,0,.07,.07,ring)
    return d
def star(c):
    c.set_source_rgb(*hx('c77f1e')); c.paint(); t=np.arange(10)*np.pi/5+np.pi/2; c.new_path(); [c.line_to(np.cos(u)*(.9 if i%2==0 else .42),np.sin(u)*(.9 if i%2==0 else .42)) for i,u in enumerate(t)]; c.close_path(); _p(c,'ffd45a')
def starshape(a): u=((a-np.pi/2)%(2*np.pi/5)); u=np.minimum(u,2*np.pi/5-u); return .5/np.cos(np.clip(u,0,1))*(1+.85*(1-u/(np.pi/5))**1.4)*.98
def knot(c): c.set_source_rgb(*hx('8a5a2c')); c.paint(); _e(c,0,0,.92,.92,'fdf0d2'); c.set_source_rgb(*hx('c98a3f')); c.set_line_width(.17); c.set_line_cap(ca.LINE_CAP_ROUND); [(c.new_sub_path(),c.arc(x,0,.34,0,6.29),c.stroke()) for x in(-.24,.24)]
