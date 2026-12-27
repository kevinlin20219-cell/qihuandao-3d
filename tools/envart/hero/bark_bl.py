#!/usr/bin/env python3
"""树皮贴图（通用精修）：一块 1 米 × 2 米、四边都接得上的厚树皮。先雕高度（竖着的厚皮互相咬合、裂沟、横断口、细木纹），
再在 Blender 里做成真的凹凸面拍遮蔽。→ site/models/hero_v1/hero_bark.webp（512×1024）：R 高低明暗（含遮蔽）、G 横向法线、B 纵向法线
用法：python3 bark_bl.py       约一分钟"""
import os,sys,numpy as np,cv2
H_=os.path.dirname(os.path.abspath(__file__)); W,H=512,1024; OUT='/home/claude/w_hero/trunk/'
def pn(fx,fy,seed,wu=0.,wv=0.):
  """能四边接上的柏林噪声；fx、fy = 横竖各几格；wu、wv = 把坐标扭一扭"""
  r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,(fy,fx)); gx,gy=np.cos(a),np.sin(a); v,u=np.mgrid[0:H,0:W].astype(float); x=(u/W+wu)*fx; y=(v/H+wv)*fy; i=np.floor(x).astype(int); j=np.floor(y).astype(int); fxx=x-i; fyy=y-j; s=lambda t:t*t*t*(t*(t*6-15)+10); sx,sy=s(fxx),s(fyy)
  g=lambda di,dj:gx[(j+dj)%fy,(i+di)%fx]*(fxx-di)+gy[(j+dj)%fy,(i+di)%fx]*(fyy-dj)
  return ((g(0,0)*(1-sx)+g(1,0)*sx)*(1-sy)+(g(0,1)*(1-sx)+g(1,1)*sx)*sy)*1.5
def plates(nx,ny,seed,wu,wv,asp):
  """长条厚皮：错开排的格子，每格一块；返回离缝多远（0 = 缝里）、第几块"""
  r=np.random.default_rng(seed); v,u=np.mgrid[0:H,0:W].astype(float); u=u/W+wu; v=v/H+wv; d1=np.full((H,W),9.); d2=d1.copy(); idx=np.zeros((H,W),int); k=0
  for a in range(nx):
    of=r.random()
    for b in range(ny):
      px=(a+.5+r.uniform(-.26,.26))/nx; py=(b+of+r.uniform(-.24,.24))/ny; du=(u-px+.5)%1-.5; dv=(v-py+.5)%1-.5; d=np.hypot(du*nx,dv*ny*asp); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idx=np.where(m,k,idx); d1=np.where(m,d,d1); k+=1
  e=d2-d1; gx=(np.roll(e,-1,1)-np.roll(e,1,1))*.5; gy=(np.roll(e,-1,0)-np.roll(e,1,0))*.5; gm=cv2.GaussianBlur(np.tile(np.hypot(gx,gy),(3,3)),(0,0),3)[H:2*H,W:2*W]; return e/np.maximum(gm,1e-4),r.random(k)[idx]   # 除以坡度 = 离缝几个像素：横着斜着的沟一样宽
def height():
  sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
  wu=pn(3,4,1)*.030+pn(7,11,2)*.012+pn(16,30,3)*.0035; wv=pn(9,6,4)*.022+pn(24,14,5)*.008
  e,t=plates(7,3,11,wu,wv*.6,.80); e2,t2=plates(15,5,12,wu*1.25,wv,.62); e3,t3=plates(31,9,15,wu*1.4,wv,.6)
  r=lambda x,w:1-np.exp(-(x/w)**1.35)                                    # 沟沿是圆的，慢慢沉下去，不是一道黑线
  fib=pn(40,6,13,wu*.9)*.5+pn(88,12,14,wu*.7)*.5
  h=(.14+.86*r(e,17.))*(.70+.30*r(e2,8.))*(.86+.14*r(e3,4.)); h=h*(.80+.20*t)+(t2-.5)*.10*r(e,20.)+fib*.17*(.4+.6*r(e,14.)); return np.clip(h,0,1.1)
def ao_blender(h):
  import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; m=48; g=np.pad(h,((m,m),(m,m)),mode='wrap')[::2,::2]; b,a=g.shape; yy,xx=np.mgrid[0:b,0:a].astype(float); st=2./W; V=np.stack([(xx-(a-1)/2)*st,((b-1)/2-yy)*st,g*.050],-1).reshape(-1,3); i=(np.arange(b-1)[:,None]*a+np.arange(a-1)[None]).ravel(); F=np.stack([i,i+a,i+a+1,i+1],-1)
  me=bpy.data.meshes.new('b'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new('b',me); S.collection.objects.link(o)
  mt=bpy.data.materials.new('m'); mt.use_nodes=True; N=mt.node_tree; N.nodes.clear(); d=N.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.75,.75,.75,1); q=N.nodes.new('ShaderNodeOutputMaterial'); N.links.new(d.outputs[0],q.inputs[0]); me.materials.append(mt); w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
  c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.; co=bpy.data.objects.new('c',c); co.location=(0,0,3); S.collection.objects.link(co); S.camera=co; S.render.engine='CYCLES'; S.cycles.samples=48; S.cycles.use_denoising=True; S.cycles.max_bounces=2; S.view_settings.view_transform='Raw'; S.render.resolution_x=W; S.render.resolution_y=H; S.render.image_settings.file_format='PNG'; S.render.filepath=OUT+'bark_ao.png'; bpy.ops.render.render(write_still=True); return cv2.imread(OUT+'bark_ao.png')[...,1].astype(float)/255
if __name__=='__main__':
  h=height(); A=ao_blender(h); lo,hi=np.percentile(A,[2,98]); A=np.clip((A-lo)/(hi-lo),0,1); R=np.clip(.10+.34*A+.50*h,0,1); hh=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),.9)[H:2*H,W:2*W]; gx=(np.roll(hh,-1,1)-np.roll(hh,1,1))*.5; gy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*.5; k=W*.050; nx,ny=-gx*k,-gy*k; l=np.sqrt(nx**2+ny**2+1); I=np.dstack([R,nx/l*.5+.5,ny/l*.5+.5]); I=(np.clip(I,0,1)*255+.5).astype('u1')
  from PIL import Image; f=H_+'/../../../site/models/hero_v1/hero_bark.webp'; Image.fromarray(I).save(f,quality=86,method=6); print('hero_bark.webp',os.path.getsize(f)//1024,'KB'); cv2.imwrite('/tmp/bark.png',np.hstack([np.tile(I[...,0],(1,2)),I[...,1]]))
