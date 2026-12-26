#!/usr/bin/env python3
"""Blender 渲一圈积云 → site/models/ch1_env/cloud2.webp（2048×512，左右接得上；横向 = 一圈方位，纵向 = 0 到 60 度仰角）。
一朵云 = 一堆大小球融成一团、底部压平、表面推出小鼓包，太阳从右上方来。R = 受光（亮部 1、背光约 .3），G = 云的厚薄（边缘是软的）。"""
import bpy, numpy as np, os, cv2
from mathutils import Vector
OUT=os.environ.get('OUT','/home/claude/w_ch1')+'/bl/'; HERE=os.path.dirname(os.path.abspath(__file__)); W,H=2048,512
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=40; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.film_transparent=True; S.render.resolution_x=W; S.render.resolution_y=H; S.view_settings.view_transform='Raw'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=40; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); co.location=(0,-40,5); co.rotation_euler=(np.pi/2,0,0); S.camera=co   # 画面 40 × 10 米
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.34
l=bpy.data.lights.new('s','SUN'); l.energy=2.7; l.angle=.12; lo=bpy.data.objects.new('s',l); S.collection.objects.link(lo); lo.rotation_euler=Vector((-.62,.42,-.72)).to_track_quat('-Z','Y').to_euler()
M=bpy.data.materials.new('m'); M.use_nodes=True; N=M.node_tree.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.86,.86,.86,1); M.node_tree.links.new(d.outputs[0],o.inputs[0])
r=np.random.default_rng(17); tx=[bpy.data.textures.new('t%d'%k,'CLOUDS') for k in(0,1)]; tx[0].noise_scale=.55; tx[1].noise_scale=.20
def cloud(cx,base,wd,ht,y,seed):
  q=np.random.default_rng(seed); mb=bpy.data.metaballs.new('m'); mb.resolution=.10; mb.threshold=.35; ob=bpy.data.objects.new('m',mb); S.collection.objects.link(ob); n=int(16+wd*5)
  pk=[(q.uniform(-.42,.42),q.uniform(.55,1.)) for _ in range(3)]
  for k in range(n):
    u=q.uniform(-1,1); top=max(p*np.exp(-((u*.5-a)/.17)**2) for a,p in pk)*(1-abs(u)**3)+.16*(1-u*u); v=q.uniform(0,1)**.8*top; e=mb.elements.new(); e.co=(u*wd*.5,q.normal(0,.22)*wd*.3,v*ht+.12*ht); e.radius=(.20+.17*q.random())*min(wd*.42,ht)*(1.25-.55*v)+.22
  dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob)
  for v in me.vertices:
    if v.co.z<0: v.co.z*=.12   # 云底是平的
  for f in me.polygons: f.use_smooth=True
  me.materials.append(M); bpy.context.view_layer.update()
  for dx in(0,-40,40):
    if abs(cx+dx)-wd>21: continue
    a=bpy.data.objects.new('c',me); S.collection.objects.link(a); a.location=(cx+dx,y,base)
    for t,s in zip(tx,(.34,.13)): m=a.modifiers.new('d','DISPLACE'); m.texture=t; m.strength=s*min(1.3,ht*.6); m.texture_coords='LOCAL'
k=0
for i in range(12): cloud(-20+i*3.35+r.uniform(-.7,.7),r.uniform(.60,1.5),r.uniform(1.7,3.1),r.uniform(.8,1.45),4+i%3,100+i)      # 天边一圈大的
for i in range(11): cloud(-19+i*3.7+r.uniform(-1.,1.),r.uniform(2.6,4.4),r.uniform(1.2,2.3),r.uniform(.45,.8),0,200+i)            # 中间几朵
for i in range(7): cloud(-18+i*5.8+r.uniform(-1.6,1.6),r.uniform(5.2,6.8),r.uniform(1.,1.7),r.uniform(.3,.5),0,300+i)              # 高处小的
os.makedirs(OUT,exist_ok=True); S.render.filepath=OUT+'cloud.png'; bpy.ops.render.render(write_still=True)
im=cv2.imread(OUT+'cloud.png',-1).astype(np.float32)/65535; a=im[...,3]; L=im[...,1]/np.maximum(a,1e-3); m=a>.5; lo_,hi=np.percentile(L[m],[3,97]); L=np.clip((L-lo_)/(hi-lo_),0,1)*.70+.28; T=lambda q,s:cv2.GaussianBlur(np.concatenate([q[:,-64:],q,q[:,:64]],1),(0,0),s)[:,64:-64]
Ls=T(np.where(m,L,0),3)/np.maximum(T(m.astype(np.float32),3),1e-3); L=np.where(m,L,np.clip(Ls,0,1)); L=T(L,.8); G=np.clip(T(a,1.6)*1.5-.35,0,1)*(.82+.18*np.clip(T(a,14)*1.6-.5,0,1)); yy=np.linspace(1,0,H)[:,None]; G*=np.clip(yy/.035,0,1)
u8=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8); cv2.imwrite(HERE+'/../../../../site/models/ch1_env/cloud2.webp',np.stack([np.zeros((H,W),np.uint8),u8(G),u8(L)],-1),[cv2.IMWRITE_WEBP_QUALITY,90])
bg=np.linspace(0,1,H)[:,None,None]*np.array([.62,.84,1.])+(1-np.linspace(0,1,H)[:,None,None])*np.array([.75,.55,.35]); col=np.array([.66,.60,.62])+(np.array([.86,.98,1.])-np.array([.66,.60,.62]))*np.clip((L-.36)/.57,0,1)[...,None]; cv2.imwrite('/tmp/cloudp.jpg',u8(bg*(1-G[...,None])+col*G[...,None])); print('云',(G>.5).mean().round(3))
