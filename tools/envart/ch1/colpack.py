#!/usr/bin/env python3
"""第一章碰撞单独打包（只需做一次；以后碰撞再改才重做）。旧版美术里的可走地面、石头、树干碰撞 → site/models/ch1_env/col.wasm + 只含玩法道具的清单 props.json
先用旧版网址开 shot1.py：shot1.py eval "$(cat dump_tri.js)" > /tmp/tri_old.json；shot1.py eval "$(cat dump_col.js)" > /tmp/col_old.json
只丢掉碰不到的三角：可走范围外 1.5 米以上、离地 4.6 米以上（旧树的高处枝条，新树上没有）。坐标取整到 1/8192 米。"""
import json,base64,struct,gzip,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+'/../../../site/models/ch1_env'; A=HERE+'/../../../site/models/ch1_art_v033'
WALK=[(-10,10,14.6,32),(-21,21,-15,15),(-27.2,-21,-10.4,-5.6),(21,25,-10.4,-5.6),(-2.6,2.6,-18,-14.5),(-8,8,-38,-15),(-13,13,-50,-38),(-10,10,-92,-72)]
P=np.concatenate([np.frombuffer(base64.b64decode(v),np.float32).reshape(-1,3)[np.frombuffer(base64.b64decode(i),np.uint32)] for v,i in json.load(open('/tmp/tri_old.json'))]).reshape(-1,3,3); lo,hi=P.min(1),P.max(1)
near=np.zeros(len(P),bool)
for a,b,c,d in WALK: near|=(hi[:,0]>a-1.5)&(lo[:,0]<b+1.5)&(hi[:,2]>c-1.5)&(lo[:,2]<d+1.5)
low=lo[:,1]<np.interp(P[:,:,2].mean(1),[-26,-18],[1.5,0])+4.6; P=P[near&low]
# ---- 12-25 放宽活动范围：外面这一圈的地面用新地形补，树和石头用圆柱挡；桥头两侧各挪走一块大石头（bake.py 的 ROCKMOVE），旧的碰撞去掉 ----
WIDE=[(-15,15,14.4,36),(-27.2,25.2,-15,15),(-18,18,-50.3,-33),(-15,15,-92,-71.7)]; OUT=os.environ.get('OUT','/home/claude/w_ch1'); T=np.load(OUT+'/terrain.npz'); M=json.load(open(OUT+'/meta.json')); TH=T['H']; TN=TH.shape[0]; TC=M['S']/TN
from scipy.ndimage import map_coordinates
hy=lambda x,z:map_coordinates(TH,[(np.asarray(z,float)-M['Z0'])/TC-.5,(np.asarray(x,float)-M['X0'])/TC-.5],order=1)
cx,cz=P[:,:,0].mean(1),P[:,:,2].mean(1); gone=np.zeros(len(P),bool); HOLE=[(-10.25,-44.1,2.9),(10.15,-44.1,2.9),(-6.5,-40.,.8)]
for x,z,r in HOLE: gone|=(np.hypot(cx-x,cz-z)<r)
P=P[~gone]; K=.5; new=[]
in_=lambda x,z,W,m=0.:np.any([(x>a-m)&(x<b+m)&(z>c-m)&(z<d+m) for a,b,c,d in W],0)
for a,b,c,d in WIDE:
  xs=np.arange(a-1,b+1+K,K); zs=np.arange(c-1,d+1+K,K); X_,Z_=np.meshgrid(xs,zs); Y_=hy(X_,Z_); V_=np.stack([X_,Y_,Z_],-1); q=[V_[:-1,:-1],V_[1:,:-1],V_[:-1,1:],V_[1:,1:]]; mx_,mz_=(X_[:-1,:-1]+K/2),(Z_[:-1,:-1]+K/2)
  k=~in_(mx_,mz_,WALK,-1.2); 
  for x,z,r in HOLE: k|=np.hypot(mx_-x,mz_-z)<r+.6
  done=np.any([(mx_>e-1)&(mx_<f+1)&(mz_>g-1)&(mz_<h_+1) for e,f,g,h_ in WIDE[:WIDE.index((a,b,c,d))]],0) if WIDE.index((a,b,c,d)) else np.zeros_like(k); k&=~done
  new+=[np.stack([q[0][k],q[1][k],q[2][k]],1),np.stack([q[2][k],q[1][k],q[3][k]],1)]
new=np.concatenate(new).astype(np.float32); print('补地面三角',len(new)); P=np.concatenate([P,new]); Q=np.round(P*8192).astype(np.int32)
V,inv=np.unique(Q.reshape(-1,3),axis=0,return_inverse=True); F=inv.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; _,u=np.unique(np.sort(F,1),axis=0,return_index=True); F=F[np.sort(u)]
o=np.full(len(V),-1); fl=F.ravel(); _,fi=np.unique(fl,return_index=True); order=fl[np.sort(fi)]; o[order]=np.arange(len(order)); V=V[order]; F=o[F]  # 顶点按第一次用到的顺序排，差分后很小
zz=lambda a:((a<<1)^(a>>31)).astype(np.uint32); planes=lambda a:np.frombuffer(a.astype('<u4').tobytes(),np.uint8).reshape(-1,4).T.tobytes()
dv=zz(np.diff(V,axis=0,prepend=np.zeros((1,3),np.int32)).astype(np.int32).T.ravel()); di=zz(np.diff(F.ravel(),prepend=0).astype(np.int32))
cyl=[[round(float(a),4) for a in c] for c in json.load(open('/tmp/col_old.json'))['cyl'] if any(a-4<c[0]<b+4 and p-4<c[2]<q+4 for a,b,p,q in WALK)]
PL=np.load(OUT+'/place.npz',allow_pickle=True); TR={'elder':(.86,2.4),'oak':(.40,1.8),'broad':(.40,1.8),'maple':(.40,1.8),'birch':(.24,1.8),'young':(.15,1.6),'pine':(.28,1.8),'tfern':(.18,1.2),'cherry':(.35,1.8),'stump':(.42,.35)}; n0=len(cyl)
for t in PL.files:
  for p in PL[t]:
    x,y,z,sc=map(float,(p[0],p[1],p[2],p[4]))
    if not in_(x,z,WIDE,.8) or (in_(x,z,WALK,.2) and not any(np.hypot(x-m[2],z-m[3])<.1 for m in M.get('rockmove',[]))): continue
    if t in TR: r,h=TR[t]; cyl.append([round(x,3),round(y+h*sc,3),round(z,3),round(r*sc,3),round(h*sc,3)])
    elif t.startswith('rock') and sc>.45: top=y+1.0*sc; lo_=top-2.2*sc; cyl.append([round(x,3),round((top+lo_)/2,3),round(z,3),round(.70*sc,3),round((top-lo_)/2,3)])
for p in PL['mlog']:   # 倒木：沿着树干排几根矮圆柱
  x,y,z,yw,sc=map(float,p[:5])
  if in_(x,z,WIDE,1.5): cyl+=[[round(x+np.cos(yw)*u*sc,3),round(y+.26*sc,3),round(z-np.sin(yw)*u*sc,3),round(.27*sc,3),round(.30*sc,3)] for u in np.arange(-1.45,1.5,.42)]
print('补圆柱',len(cyl)-n0); j=json.dumps(dict(nv=len(V),nt=len(F),cyl=cyl)).encode(); j+=b' '*(-len(j)%4); b=struct.pack('<I',len(j))+j+planes(dv)+planes(di); os.makedirs(D,exist_ok=True); open(D+'/col.wasm','wb').write(b)
print('三角',len(P),'→',len(F),'顶点',len(V),'圆柱',len(cyl),'KB',len(b)//1024,'gzip',len(gzip.compress(b,6))//1024)
# ---- 玩法道具清单 ----
rd=lambda n:json.load(open(f'{A}/{n}/scene_manifest.json')); fix=lambda g:os.path.relpath(os.path.normpath(os.path.join(A,'x',g)),D); items=[]
G,E,L,M,B=map(rd,('ch1_gate9','entry_stone_v011','ch1_landscape_v10','ch1_mech_v3','ch1_bridge_v1'))
for m,keep in((G,None),(E,{'entry_complete_candidate_v005'}),(L,{'ch1_vine_curtain_v001','ch1_canyon_haul_art_v001','ch1_leaf_note_stone_v001','ch1_moss_deer_v002'}),(M,None),(B,None)):
  for it in m['items']:
    if it['id']=='workbench': continue   # 木盒 12-25 换成自己做的（src/level/ch1_bench.ts）
    if keep is None or it['id'] in keep: items.append({**{k:v for k,v in it.items() if k not in('hideGrayInBox',)},'glb':fix(it['glb'])})
json.dump(dict(batch='ch1_props',chapter=1,icons={k:fix(v) for k,v in G['icons'].items()},items=items,gate_visual=E['gate_visual'],wind=E['wind']),open(D+'/props.json','w'),ensure_ascii=False); print('道具',len(items),[i['id'] for i in items]); assert all(os.path.exists(os.path.join(D,i['glb'])) for i in items)
