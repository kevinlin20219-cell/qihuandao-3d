"""建模时的快速预览（Cycles，低采样）：shoot([(Mesh, 位移)...], [(镜头, 看向)...], 输出)"""
import numpy as np, math, cv2
from kit import *
def shoot(items,cams,out,res=(760,480),spp=20,sun=(-.6,.55,.5),ground=True,fov=45):
  bpy=bl_reset(); import mathutils; s=bpy.context.scene; mt=bpy.data.materials.new('m'); mt.use_nodes=True; N=mt.node_tree.nodes; L=mt.node_tree.links; p=N['Principled BSDF']; a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; L.new(a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.7
  em=bpy.data.materials.new('e'); em.use_nodes=True; n2=em.node_tree.nodes; l2=em.node_tree.links; e=n2.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.6,.25,1); e.inputs[1].default_value=2.5; l2.new(e.outputs[0],n2['Material Output'].inputs[0])
  g=Mesh(); ground and box(g,(0,-.5,0),(80,1,80),(.86,.90,.95),SNOW)
  for m,t in list(items)+([(g,(0,0,0))] if ground else []):
    P,Nn,U,C,La,S,F=m.arrays(); sn=(np.clip(S,0,1)*ss(.45,.85,Nn[:,1]))[:,None]; C=C*(1-sn)+sn*V(.9,.93,.97); q=P+V(*t); o=bl_from(np.stack([q[:,0],-q[:,2],q[:,1]],1),F); ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([np.clip(C,0,1),np.ones((len(C),1))],1).astype(np.float32).ravel()); o.data.materials.append(mt); o.data.materials.append(em); o.data.polygons.foreach_set('material_index',(La[F[:,0]]==10).astype(int)); o.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); nn=np.stack([Nn[:,0],-Nn[:,2],Nn[:,1]],1); o.data.normals_split_custom_set_from_vertices(nn.tolist())
  s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='Standard'
  l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; l.color=(1,.93,.82); lo=bpy.data.objects.new('s',l); lo.rotation_euler=mathutils.Vector((sun[0],-sun[2],sun[1])).to_track_quat('Z','Y').to_euler(); s.collection.objects.link(lo); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.70,.92,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
  ims=[]
  for i,(c,k) in enumerate(cams):
    cd=bpy.data.cameras.new('c'); cd.angle=math.radians(fov); co=bpy.data.objects.new('c',cd); C=mathutils.Vector((c[0],-c[2],c[1])); K=mathutils.Vector((k[0],-k[2],k[1])); co.location=C; co.rotation_euler=(C-K).to_track_quat('Z','Y').to_euler(); s.collection.objects.link(co); s.camera=co; s.render.filepath=f'/tmp/pv{i}.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(f'/tmp/pv{i}.png'))
  n=2 if len(ims)>1 else 1; ims+= [np.zeros_like(ims[0])]*(-len(ims)%n); cv2.imwrite(out,np.concatenate([np.concatenate(ims[i:i+n],1) for i in range(0,len(ims),n)]),[cv2.IMWRITE_JPEG_QUALITY,88])
