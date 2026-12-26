"""把整章放进 Blender 烘三样光：天光（白天空，带雪地反弹）、灯光（窗户和灯笼）、太阳照不照得到。
每个顶点存 (天光, 灯光, 太阳)；近处雪地存成一张 1024×2048 的图。用法：OUT=... python3 bake6.py [采样]"""
import sys,time,pickle
from scene6 import *
from props_b import _T,_H,_X0,_Z0,_ST
import bpy,mathutils
from mathutils.bvhtree import BVHTree
SPP=int(sys.argv[1]) if len(sys.argv)>1 else 48; OUT=os.environ.get('OUT','/home/claude/w6'); t0=time.time(); say=lambda *a:print(round(time.time()-t0),*a,flush=True)
SUN=nz(V(-21,16,9)); B2=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)
S,legs=statics(); M=movers(); N=natures(); SC=scatter(); Tt=_T; say('建好了')
bl_reset(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=False; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=2; sc.cycles.use_adaptive_sampling=False
def mat(name,emit=0.):
  m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; p=T.nodes['Principled BSDF']; a=T.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; T.links.new(a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=1.; p.inputs['Specular IOR Level'].default_value=0.; return m
MT=mat('m'); MI=mat('img'); W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; BG=W.node_tree.nodes['Background']; BG.inputs[0].default_value=(1,1,1,1); BG.inputs[1].default_value=1.
def obj(P,Nn,F,C,name,m=MT):
  o=bl_from(B2(P),F,name); a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.clip(C,0,.9),np.ones((len(C),1))],1).astype(np.float32).ravel()); b=o.data.color_attributes.new('Bake','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=b; o.data.color_attributes.render_color_index=1; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o.data.normals_split_custom_set_from_vertices(B2(Nn).tolist()); return o
def split(m):
  P,Nn,U,C,L,Sn,F=m.arrays(); sn=(np.clip(Sn,0,1)*ss(.5,.85,Nn[:,1]))[:,None]; C=np.where((L==SNOW)[:,None],.86*C,C*.8*(1-sn)+.84*sn); C=np.where((L==EMIT)[:,None],.3,C); return P,Nn,F[L[F[:,0]]!=EMIT],C   # 发光面不挡灯
OB={}
for k,m in S.items(): OB[k]=obj(*[split(m)[i] for i in(0,1,2,3)],k)
# 会动的：先放在开场的位置，单独烘（各自只受自己和地面影响）
HOMES={'gate_yard':(0,0,36),'gate_w1':(0,0,15.9),'gate_court':(2.2,Y1,0),'gate_w2':(0,Y1,-20.1),'gate_bridge':(0,Y2,-25.1),'door':(0,Y2,-75.1),'mill':(8.5,1.35,43.),**{f'valve{i}':(x,Y1+(.62 if i==2 else 1.05),z+1.42) for i,(x,z) in enumerate(((-15,-9),(4.5,-14.8),(15,-9)))}}
for k,h in HOMES.items(): P,Nn,F,C=split(M[k]); OB[k]=obj(P+V(*h),Nn,F,C,k)
# 地形（近处用图、远处用顶点）和树
P,Nn,F=Tt['P'],Tt['N'],Tt['F']; rk=Tt['rock'][:,None]; TC_=.84*(1-rk)+rk*hexc(0x7e8790); G=obj(P,Nn,F,TC_*np.ones(3),'ground'); OB['ground']=G
def solid(m):
  """雪松的针叶是镂空的贴图：烘光、查影子时把每一瓣收窄一点，免得挡掉太多光"""
  o=Mesh(); P,Nn,U,C,L,Sn,F=m.arrays(); f=F[L[F[:,0]]!=14]; o.add(P*V(.86,1,.86),Nn,U,f,C,np.where(L>12,LEAF,L),Sn); return o
def insts(name,m):
  P,Nn,F,C=split(m); o=bl_from(B2(P),F,'I_'+name); a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel()); o.data.materials.append(MT); me=o.data; bpy.data.objects.remove(o); return me
for k,L in SC.items():
  if k in('tuft','clod0','clod1','litter','hare','skirt'): continue
  me=insts(k,solid(N[k+'_2']) if k.startswith('spruce') else N[k])
  for x,y,z,a,s,c in L: o=bpy.data.objects.new(k,me); o.location=(x,-z,y); o.rotation_euler=(0,0,a); o.scale=(s,s,s); sc.collection.objects.link(o)
say('摆好了',len(sc.objects))
def probes(Q,Nn,name):
  """每个顶点一个极小的三角片，朝着法线，放在取样位置上：拿它来收光"""
  a=np.where(np.abs(Nn[:,1:2])>.9,V(1,0,0),V(0,1,0)); T=nz(np.cross(a,Nn)); Bt=np.cross(Nn,T); c=Q+Nn*.006; p=np.stack([c+T*.002,c+Bt*.002-T*.001,c-Bt*.002-T*.001],1).reshape(-1,3); f=np.arange(len(p)).reshape(-1,3); return obj(p,np.repeat(Nn,3,0),f,np.full((len(p),3),.8),name)
def pbake(o,direct=False): return bake(o,direct).reshape(-1,3).mean(1)
def bake(o,direct=False):
  for q in sc.objects: q.select_set(False)
  o.select_set(True); bpy.context.view_layer.objects.active=o; sc.render.bake.target='VERTEX_COLORS'; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=not direct; sc.render.bake.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE'); n=len(o.data.vertices); a=np.zeros(n*4,np.float32); o.data.color_attributes['Bake'].data.foreach_get('color',a); return a.reshape(-1,4)[:,:3].mean(1)
# 近处雪地的图：一张平铺在 xz 上的细网格面
bx,bz=Tt['BX'],Tt['BZ']; X1,X2=float(bx[0]),float(bx[1]); Z1,Z2=float(bz[0]),float(bz[1]); TW,TH=512,1024
xs=X1+(np.arange(TW)+.5)/TW*(X2-X1); zs=Z1+(np.arange(TH)+.5)/TH*(Z2-Z1)
from scipy.ndimage import map_coordinates,gaussian_filter
UX,UZ=np.meshgrid(xs,zs); HH=map_coordinates(_H,[(UZ-_Z0)/_ST,(UX-_X0)/_ST],order=1,mode='nearest'); 
BV=BVHTree.FromPolygons(P.tolist(),F.tolist()); hh=HH.ravel().copy(); pt=np.stack([UX.ravel(),HH.ravel(),UZ.ravel()],1)
for i,(x,y,z) in enumerate(pt.tolist()): h=BV.ray_cast((x,60.,z),(0,-1,0))[0]; hh[i]=h[1] if h else y
pt[:,1]=hh+.012; HN=hh.reshape(TH,TW); nx=-np.gradient(HN,(X2-X1)/TW,axis=1); nz2=-np.gradient(HN,(Z2-Z1)/TH,axis=0); Np=nz(np.stack([nx.ravel(),np.ones(TW*TH),nz2.ravel()],1)); idx=np.arange(TW*TH).reshape(TH,TW); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); fF=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); NG=obj(pt,Np,fF,np.full((len(pt),3),.84),'near'); say('近处网格',len(pt))
sky={}; PR={}
for k in OB:
  if k=='ground': continue
  m=S.get(k) or M[k]; PR[k]=probes(m.probe()+V(*HOMES.get(k,(0,0,0))),nz(m.arrays()[1]),'p_'+k); PR[k].hide_render=True
G.hide_render=False; NG.hide_render=True
def pb(k,direct=False):
  if k=='ground': return bake(OB[k],direct)
  if direct:      # 灯光变化快：在顶点原处取样（只往里挪一点点），砖和砖之间才连得上
    m=S.get(k) or M[k]; P_,N_,*_=m.arrays(); o=probes(P_*.86+m.probe()*.14+V(*HOMES.get(k,(0,0,0))),nz(N_),'l_'+k); v=pbake(o,True); bpy.data.objects.remove(o); return v
  PR[k].hide_render=False; v=pbake(PR[k],direct); PR[k].hide_render=True; return v
for k in OB: sky[k]=pb(k); say('天光',k,round(float(sky[k].mean()),3))
NG.hide_render=False; G.hide_render=True; sky['near']=bake(NG); say('天光 near',round(float(sky['near'].mean()),3))
# 单独烘的零件和树石：各自站在一小块雪地上
def solo(names,parts,ground=True,i=[0]):
  i[0]+=1; ox=V(3000+i[0]*60,0,0); o_={}; PQ={}
  for k,(m,R,t,kk) in zip(names,parts): p,nn,f,c=split(m); k3=np.broadcast_to(np.asarray(kk,float),(3,)); p=(p*k3)@R.T+V(*t); nn=nz((nn/k3)@R.T); qq=(m.probe()*k3)@R.T+V(*t); a_=nz(m.arrays()[1]); a_=nz((a_/k3)@R.T); PQ[k]=(qq+ox,a_); f=f[:,::-1] if np.prod(k3)<0 else f; o_[k]=obj(p+ox,nn,f,c,'s_'+k)
  if ground: g=Mesh(); box(g,ox+V(0,-.5,0),(24,1.,24),(1,1,1),SNOW); p,nn,f,c=split(g); obj(p,nn,f,c,'g_'+names[0])
  for k in names: q=probes(*PQ[k],'q_'+k); sky[k]=pbake(q); q.hide_render=True
I3=np.eye(3); solo(['giantB','giantH','giantA','gA2'],[(M['giantB'],I3,(0,0,0),1.),(M['giantH'],I3,(0,3.2,.12),1.),(M['giantA'],rotm(-.35,0,.1),(1.15,2.5,.1),1.),(M['giantA'],rotm(-.35,0,-.1),(-1.15,2.5,.1),(-1,1,1))])
for k in('sled','deer'): solo([k],[(M[k],I3,(0,0,0),1.)])
for k in('pole','book','lever','flag','sheet','cup','pinpole','pinwheel','tile','iceshell','snowlump'): solo([k],[(M[k],I3,(0,0,0),1.)],False)
for k,m in N.items(): solo([k],[(m,I3,(0,0,0),1.)])
say('单件',{k:round(float(sky[k].mean()),2) for k in('giantB','giantH','giantA','sled','deer','spruce0_0','spruce0_1','spruce0_2','rock0','crag0')})
# 灯
BG.inputs[1].default_value=0.; L_=props_a.LAMPS+[(a,b,c,d) for a,b,c,d in ()]; 
for i,(x,y,z,k) in enumerate(L_): l=bpy.data.lights.new('l%d'%i,'POINT'); l.energy=16.*k; l.shadow_soft_size=.12; o=bpy.data.objects.new('l%d'%i,l); o.location=(x,-z,y+.02); sc.collection.objects.link(o)
for o in OB.values(): pass
sc.cycles.samples=max(16,SPP//2); lamp={}
for k in OB:
  if k=='ground': lamp[k]=np.zeros(len(P),np.float32); continue
  lamp[k]=pb(k,True); say('灯光',k,round(float(lamp[k].mean()),3),round(float(lamp[k].max()),2))
lamp['near']=bake(NG,True); say('灯光 near',round(float(lamp['near'].max()),2))
# 太阳：一根根射线
AP=[];AF=[];n=0
for k in list(S)+list(HOMES):
  o=OB[k]; me=o.data; m=len(me.vertices); a=np.zeros(m*3); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); f=np.zeros(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',f); AP.append(np.stack([a[:,0],a[:,2],-a[:,1]],1)); AF.append(f.reshape(-1,3)+n); n+=m
AP.append(P);AF.append(F+n);n+=len(P)
for k,L in SC.items():
  if k in('tuft','clod0','clod1','litter','hare','skirt'): continue
  p,_,_,_,_,_,f=(solid(N[k+'_1']) if k.startswith('spruce') else N[k]).arrays()
  for x,y,z,a,s,c in L: AP.append(p@rotm(0,a,0).T*s+V(x,y,z)); AF.append(f+n); n+=len(p)
AP=np.concatenate(AP); AF=np.concatenate(AF); say('太阳用的面',len(AF)); BV=BVHTree.FromPolygons(AP.tolist(),AF.tolist()); say('树建好')
r=np.random.default_rng(1); sd=[tuple(nz(SUN+r.normal(size=3)*.018)) for _ in range(3)]
def sunvis(P,Nn): 
  q=P+Nn*.035+SUN*.02; o=np.zeros(len(P),np.float32); f=(Nn@SUN>-.05); rc=BV.ray_cast
  for i in np.nonzero(f)[0].tolist(): p=tuple(q[i]); o[i]=sum(rc(p,d,140.)[0] is None for d in sd)/3
  return o
sun={}
for k in S: p,nn,*_=S[k].arrays(); sun[k]=sunvis(S[k].probe(),nz(nn))
for k,h in HOMES.items(): p,nn,*_=M[k].arrays(); sun[k]=np.ones(len(p),np.float32)
for k in S:                                                                  # 冰柱透光：不管朝哪边，只看这一处晒不晒得到太阳
  if S[k].ice is not None and S[k].ice.n: q=S[k].ice.arrays()[0]; sun['ic_'+k]=sunvis(q-V(0,.05,0),np.broadcast_to(SUN,q.shape))
sun['ground']=sunvis(P,Nn); say('太阳 顶点'); sun['near']=sunvis(pt+V(0,.02,0),Np); say('太阳 near')
near=lambda key,x,z:map_coordinates((sky if key=='sky' else sun)['near'].reshape(TH,TW),[(z-Z1)/(Z2-Z1)*TH-.5,(x-X1)/(X2-X1)*TW-.5],order=1,mode='nearest')
def heal(v,F,bad):
  v=v.copy(); e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]],F[:,[1,0]],F[:,[2,1]],F[:,[0,2]]])
  for _ in range(6):
    if not bad.any(): break
    ok=~bad[e[:,1]]; s_=np.zeros(len(v)); c_=np.zeros(len(v)); np.add.at(s_,e[ok,0],v[e[ok,1]]); np.add.at(c_,e[ok,0],1); f=bad&(c_>0); v[f]=(s_[f]/c_[f])*.92; bad=bad&~f
  return v
for k in S:
  p,nn,_,_,l,_,f=S[k].arrays(); g=np.array([gy(a,b) for a,_,b in p.tolist()]); h=p[:,1]-g; bad=(sky[k]<.02)
  low=(l==SNOW)&(h<.10)&(nn[:,1]>.2); w=np.where(low,ss(.10,.02,h),0); inb=(p[:,0]>X1)&(p[:,0]<X2)&(p[:,2]>Z1)&(p[:,2]<Z2); w=w*inb; bad&=w<.5; sky[k]=heal(sky[k],f,bad); lamp[k]=heal(lamp[k],f,bad); sky[k]=(sky[k]*(1-w)+near('sky',p[:,0],p[:,2])*w).astype(np.float32); sun[k]=(sun[k]*(1-w)+near('sun',p[:,0],p[:,2])*w).astype(np.float32)
pickle.dump(dict(sky=sky,lamp=lamp,sun=sun,shape=(TH,TW),legs=legs,scatter=SC),open(OUT+'/bake.pkl','wb')); im=np.dstack([np.clip(sun['near'],0,1),np.clip(lamp['near'],0,1),np.clip(sky['near'],0,1)]).reshape(TH,TW,3); cv2.imwrite(OUT+'/bake.jpg',(im**.45*255).astype(np.uint8)) if 'cv2' in globals() else __import__('cv2').imwrite(OUT+'/bake.jpg',(im**.45*255).astype(np.uint8)); say('完')
