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
low=lo[:,1]<np.interp(P[:,:,2].mean(1),[-26,-18],[1.5,0])+4.6; Q=np.round(P[near&low]*8192).astype(np.int32)
V,inv=np.unique(Q.reshape(-1,3),axis=0,return_inverse=True); F=inv.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; _,u=np.unique(np.sort(F,1),axis=0,return_index=True); F=F[np.sort(u)]
o=np.full(len(V),-1); fl=F.ravel(); _,fi=np.unique(fl,return_index=True); order=fl[np.sort(fi)]; o[order]=np.arange(len(order)); V=V[order]; F=o[F]  # 顶点按第一次用到的顺序排，差分后很小
zz=lambda a:((a<<1)^(a>>31)).astype(np.uint32); planes=lambda a:np.frombuffer(a.astype('<u4').tobytes(),np.uint8).reshape(-1,4).T.tobytes()
dv=zz(np.diff(V,axis=0,prepend=np.zeros((1,3),np.int32)).astype(np.int32).T.ravel()); di=zz(np.diff(F.ravel(),prepend=0).astype(np.int32))
cyl=[[round(float(a),4) for a in c] for c in json.load(open('/tmp/col_old.json'))['cyl'] if any(a-4<c[0]<b+4 and p-4<c[2]<q+4 for a,b,p,q in WALK)]
j=json.dumps(dict(nv=len(V),nt=len(F),cyl=cyl)).encode(); j+=b' '*(-len(j)%4); b=struct.pack('<I',len(j))+j+planes(dv)+planes(di); os.makedirs(D,exist_ok=True); open(D+'/col.wasm','wb').write(b)
print('三角',len(P),'→',len(F),'顶点',len(V),'圆柱',len(cyl),'KB',len(b)//1024,'gzip',len(gzip.compress(b,6))//1024)
# ---- 玩法道具清单 ----
rd=lambda n:json.load(open(f'{A}/{n}/scene_manifest.json')); fix=lambda g:os.path.relpath(os.path.normpath(os.path.join(A,'x',g)),D); items=[]
G,E,L,M,B=map(rd,('ch1_gate9','entry_stone_v011','ch1_landscape_v10','ch1_mech_v3','ch1_bridge_v1'))
for m,keep in((G,None),(E,{'entry_complete_candidate_v005'}),(L,{'ch1_vine_curtain_v001','ch1_canyon_haul_art_v001','ch1_leaf_note_stone_v001','ch1_moss_deer_v002'}),(M,None),(B,None)):
  for it in m['items']:
    if keep is None or it['id'] in keep: items.append({**{k:v for k,v in it.items() if k not in('hideGrayInBox',)},'glb':fix(it['glb'])})
json.dump(dict(batch='ch1_props',chapter=1,icons={k:fix(v) for k,v in G['icons'].items()},items=items,gate_visual=E['gate_visual'],wind=E['wind']),open(D+'/props.json','w'),ensure_ascii=False); print('道具',len(items),[i['id'] for i in items]); assert all(os.path.exists(os.path.join(D,i['glb'])) for i in items)
