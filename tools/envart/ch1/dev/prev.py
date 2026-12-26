import bpy,numpy as np,sys,math
from mathutils import Vector
z=np.load('/tmp/rk.npz'); names=sys.argv[1].split(','); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=True; S.render.resolution_x=1600; S.render.resolution_y=900; S.view_settings.view_transform='Standard'
M=bpy.data.materials.new('m'); M.use_nodes=True; N=M.node_tree.nodes; a=N.new('ShaderNodeVertexColor'); a.layer_name='c'; g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; g.inputs[7].default_value=(.62,.58,.50,1); M.node_tree.links.new(a.outputs[0],g.inputs[6]); M.node_tree.links.new(g.outputs[2],N['Principled BSDF'].inputs[0]); N['Principled BSDF'].inputs['Roughness'].default_value=.9
cols=int(sys.argv[2])
for k,nm in enumerate(names):
  p=z[nm+'_p']; p=np.c_[p[:,0],-p[:,2],p[:,1]]; m=bpy.data.meshes.new(nm); m.from_pydata(p.tolist(),[],z[nm+'_i'].tolist()); c=m.color_attributes.new(name='c',type='FLOAT_COLOR',domain='POINT'); 
  for i,v in enumerate(z[nm+'_c'][:,0]): c.data[i].color=(v,v,v,1)
  n=z[nm+'_n']; [setattr(f,'use_smooth',True) for f in m.polygons]; m.normals_split_custom_set_from_vertices(np.c_[n[:,0],-n[:,2],n[:,1]].tolist()); m.materials.append(M); o=bpy.data.objects.new(nm,m); S.collection.objects.link(o); st=float(sys.argv[3]); o.location=((k%cols-(cols-1)/2)*st,(k//cols)*st*1.0,0)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; l.color=(1,.85,.62); lo=bpy.data.objects.new('s',l); S.collection.objects.link(lo); lo.rotation_euler=Vector((-.7,.55,-.55)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c'); c.lens=50; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); D=float(sys.argv[4]); co.location=(0,-D,D*.42); co.rotation_euler=(Vector((0,0,.3))-co.location).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.filepath='/tmp/pv.png'; bpy.ops.render.render(write_still=True)
