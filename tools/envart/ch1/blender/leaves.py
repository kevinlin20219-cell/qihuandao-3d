#!/usr/bin/env python3
"""Blender（pip install bpy）渲叶团贴图：真的立体叶片，一片片摆成一簇，打柔光渲出来 → $OUT/bl/<名字>.png（512²，带透明）。
叶子要大、要留空隙：贴到树上隔二十米还认得出是叶子，不会糊成毛毡。改完跑 tiles1.py 拼进 leaf1.png。用法：leaves.py [名字…]"""
import bpy, math, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
OUT=os.environ.get('OUT','/home/claude/w_ch1')+'/bl/'
def leaf(nm,L,W,fold,curl,tip,seg=7):
  """一片叶子：沿 +Y 长，中脉对折、叶尖往下弯。tip 越大越尖"""
  V=[];F=[]
  for i in range(seg+1):
    t=i/seg; w=W*(math.sin(math.pi*min(1,t**.80))**.80)*(1-tip*t*.55) if 0<t<1 else .004; y=L*t; z=-curl*L*t*t
    for s in(-1,-.5,0,.5,1): V.append((s*w,y,z+abs(s)*w*fold))
  for i in range(seg):
    for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
  m=bpy.data.meshes.new(nm); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
  for p in m.polygons:
    for li in p.loop_indices: v=m.vertices[m.loops[li].vertex_index].co; u.data[li].uv=(v.x/W*.5+.5,v.y/L)
    p.use_smooth=True
  m.update(); return m
def mat(cols,vein,back=.25):
  M=bpy.data.materials.new('leaf'); M.use_nodes=True; N=M.node_tree.nodes; K=M.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); tr=N.new('ShaderNodeBsdfTranslucent'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=back
  oi=N.new('ShaderNodeObjectInfo'); cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[-1],1)
  for k,c in enumerate(cols[1:-1]): x=e.new((k+1)/(len(cols)-1)); x.color=(*c,1)
  K.new(oi.outputs['Random'],cr.inputs[0]); uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(uv.outputs[0],sp.inputs[0])
  def math_(op,a,b=None):
    n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=op in('MULTIPLY_ADD',); K.new(a,n.inputs[0]); 
    if b is not None:
      if hasattr(b,'links'): K.new(b,n.inputs[1])
      else: n.inputs[1].default_value=b
    return n.outputs[0]
  ax=math_('ABSOLUTE',math_('SUBTRACT',sp.outputs[0],.5)); mid=math_('LESS_THAN',ax,.030)
  sv=math_('SINE',math_('MULTIPLY',math_('SUBTRACT',sp.outputs[1],math_('MULTIPLY',ax,.55)),46.)); sv=math_('MULTIPLY',math_('GREATER_THAN',sv,.95),.16); vv=math_('MAXIMUM',mid,sv)
  m1=N.new('ShaderNodeMix'); m1.data_type='RGBA'; K.new(vv,m1.inputs[0]); K.new(cr.outputs[0],m1.inputs[6]); m1.inputs[7].default_value=(*vein,1)
  g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; K.new(m1.outputs[2],g.inputs[6]); r2=N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color=(.55,.62,.55,1); r2.color_ramp.elements[1].color=(1.12,1.10,1.0,1); r2.color_ramp.elements[1].position=.75; K.new(sp.outputs[1],r2.inputs[0]); K.new(r2.outputs[0],g.inputs[7])   # 叶根深、叶尖亮
  K.new(g.outputs[2],d.inputs[0]); K.new(g.outputs[2],tr.inputs[0]); K.new(d.outputs[0],mx.inputs[1]); K.new(tr.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0]); return M
def scene(res=512,span=2.0,sam=48):
  bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=sam; S.cycles.use_denoising=True; S.cycles.device='CPU'; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=res; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.cycles.max_bounces=4; S.cycles.filter_width=1.0
  w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.92,1.0,1); w.node_tree.nodes['Background'].inputs[1].default_value=.85
  c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); co.location=(0,0,6); S.camera=co
  l=bpy.data.lights.new('s','SUN'); l.energy=2.6; l.angle=.35; l.color=(1,.95,.82); lo=bpy.data.objects.new('s',l); S.collection.objects.link(lo); lo.rotation_euler=Vector((-.30,-.85,-1.05)).to_track_quat('-Z','Y').to_euler(); return S   # 主光从上前方来：叶团自己上亮下暗
def put(S,me,M,p,R,s): o=bpy.data.objects.new('l',me); me.materials.clear() if False else None; o.matrix_world=Matrix.Translation(p)@R.to_matrix().to_4x4()@Matrix.Scale(s,4); S.collection.objects.link(o); return o
def clump(nm,seed,n,L,W,cols,vein,R_=.86,fold=.32,curl=.28,tip=.5,sprig=0,flat=.55,sq=(1,1),jit=.5):
  """一簇叶子：叶柄朝里、叶尖朝外，外圈一层层压着里圈；外轮廓故意不圆"""
  r=np.random.default_rng(seed); S=scene(); me=[leaf('a',L,W,fold,curl,tip),leaf('b',L*1.12,W*.92,fold*1.3,curl*1.5,tip)]; M=mat(cols,vein); [m.materials.append(M) for m in me]
  lob=[(r.uniform(0,6.28),r.uniform(.10,.24),k) for k in(2,3,5)]; P=[]
  for k in range(n*40):
    if len(P)>=n: break
    a=r.uniform(0,6.283); q=math.sqrt(r.random()) if k>16 else r.uniform(0,.30);   # 先把正中间铺满，不留洞
    e=R_*(1+sum(b*math.cos(a*c+o) for o,b,c in lob)*.62)-L*.80; x,y=math.cos(a)*q*e*sq[0],math.sin(a)*q*e*sq[1]
    if any((x-u)**2+(y-v)**2<(L*(.50 if sprig else .42))**2 for u,v,_,_ in P): continue
    P.append((x,y,q,a))
  P.sort(key=lambda t:-t[2])
  for x,y,q,a in P:   # 每个点一小撮三片，朝外张开
    for j in range(3 if not sprig else 2+(r.random()<.5)):
      yaw=a-math.pi/2+(j-1)*r.uniform(.55,.95)+r.normal(0,.22) if q>.22 else r.uniform(0,6.283)
      z=flat*(1-q*q)*.62+j*.025+r.uniform(0,.05); pit=-(.15+.95*q)*r.uniform(.4,1.)+r.normal(0,.16)+.25; R=Euler((pit,r.normal(0,.30),0)).to_quaternion(); Y=Euler((0,0,yaw)).to_quaternion(); put(S,me[r.integers(2)],M,Vector((x,y,z)),(Y@R),r.uniform(.80,1.15))
  S.render.filepath=OUT+nm+'.png'; bpy.ops.render.render(write_still=True); print(nm,len(P))
G=[(.060,.155,.022),(.105,.250,.035),(.165,.330,.050),(.235,.400,.070)]; D=[(.030,.115,.026),(.050,.165,.034),(.080,.215,.044),(.120,.265,.052)]; A=[(.30,.075,.018),(.46,.14,.022),(.58,.23,.030),(.66,.34,.05)]
JOB={'oak0':lambda:clump('oak0',3,56,.265,.088,G,(.30,.45,.11)),'oak1':lambda:clump('oak1',8,38,.28,.092,G,(.30,.45,.11),sprig=1),
 'bush0':lambda:clump('bush0',14,46,.27,.110,D,(.17,.33,.08),tip=.2,fold=.24),'birch0':lambda:clump('birch0',31,48,.235,.095,[(.105,.235,.035),(.165,.320,.050),(.240,.400,.075),(.33,.46,.10)],(.36,.48,.14),tip=.1,sprig=1),
 'maple0':lambda:clump('maple0',21,50,.27,.096,A,(.72,.42,.10))}
if __name__=='__main__':
  os.makedirs(OUT,exist_ok=True)
  for k in sys.argv[1:] or JOB: JOB[k]()
