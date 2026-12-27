#!/usr/bin/env python3
"""第一章能走到哪里：用真的角色碰撞一格一格走（1 米一格），每个阶段算一遍。查四件事：有没有进得去出不来的坑、没做完机关不能绕过去、边上不会掉下去、走得到的范围多大。
reach.py [输出图]，8812 开着。"""
import asyncio,sys,glob,json
from playwright.async_api import async_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/reach.png'
JS="""async()=>{const G=__qhd.game,ph=G.ph,a=G.actors.tangtuan,h=a.def.height/2,W=ph.world;
 for(const i of G.squad) if(i!=='tangtuan') G.actors[i].teleport(a.pos.clone().set(0,300+Math.random(),0));
 const V=(x,y,z)=>a.pos.clone().set(x,y,z), dt=1/20;
 const setp=(x,y,z)=>{a.body.setTranslation({x,y:y+h,z},true);W.propagateModifiedBodyPositionsToColliders()};
 const go=(p,dx,dz)=>{ // 从 p 往一个方向走 1 米，会落地；返回走到的点
   setp(p[0],p[1],p[2]); let vy=-1,x=p[0],y=p[1],z=p[2],air=0; const tx=x+dx,tz=z+dz;
   for(let i=0;i<16;i++){ const ex=tx-x,ez=tz-z,d=Math.hypot(ex,ez),s=Math.min(d,2.6*dt)/(d||1);
     vy-=22*dt; a.ctrl.computeColliderMovement(a.collider,{x:ex*s,y:vy*dt,z:ez*s},undefined,__QC); const m=a.ctrl.computedMovement(); x+=m.x;y+=m.y;z+=m.z; setp(x,y,z);
     if(a.ctrl.computedGrounded()){vy=-1;air=0}else air++; if(y<-12) break }
   for(let i=0;i<70&&!a.ctrl.computedGrounded()&&y>-12;i++){vy-=22*dt;a.ctrl.computeColliderMovement(a.collider,{x:0,y:vy*dt,z:0},undefined,__QC);const m=a.ctrl.computedMovement();y+=m.y;x+=m.x;z+=m.z;setp(x,y,z)}
   return [x,y,z,Math.hypot(tx-x,tz-z)] };
 const flood=(sx,sy,sz)=>{const key=(x,z)=>Math.round(x)+','+Math.round(z),R={},ED=[],q=[[sx,sy,sz]],fall=[];R[key(sx,sz)]=sy;
   while(q.length){const p=q.shift();for(const[dx,dz]of[[1,0],[-1,0],[0,1],[0,-1]]){const cx=Math.round(p[0])+dx,cz=Math.round(p[2])+dz,k=cx+','+cz;const r=go(p,cx-p[0],cz-p[2]);if(r[3]<.45&&r[1]>=p[1]-3)ED.push([Math.round(p[0])+','+Math.round(p[2]),k]);if(k in R)continue;
     if(r[1]<p[1]-3){fall.push([+p[0].toFixed(1),+p[1].toFixed(1),+p[2].toFixed(1),dx,dz,+r[1].toFixed(1)]);R[k]=null;continue}
     if(r[3]<.45){R[k]=r[1];q.push(r)}}}
   return {R,fall,ED}};
 const out={}; const run=(n,sx,sy,sz)=>{const t=performance.now();const f=flood(sx,sy,sz);out[n]={R:f.R,fall:f.fall,ED:f.ED,ms:Math.round(performance.now()-t)}};
 const st=n=>{window.__qhdNoRender=true;for(let i=0;i<n;i++)__qhdStep()};
 G.noSave=true; run('0 石门关着',0,.1,22); G.openGate(true);st(60); run('1 藤蔓没开',0,.1,8); G.removeVines(true);G.applyStage(2);st(30); run('2 巨石没推',0,.6,-20);
 G.applyStage(3,true);st(60); run('3 桥没升',0,1.6,-31); G.raiseBridge(); st(400); G.openBridgeGates&&G.openBridgeGates(); run('4 桥升起',0,1.6,-48);
 return out}"""
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    p=await b.new_page(viewport={'width':320,'height':200}); p.set_default_timeout(280000); E=[]; p.on('pageerror',lambda e:E.append(str(e)))
    await p.add_init_script("window.__qhdManual=true;window.__qhdNoRender=true;window.__qhdFixedDt=1/30;")
    await p.goto('http://localhost:8812/?quality=low&warm=0&music=0&voice=0',wait_until='domcontentloaded'); await p.wait_for_function("window.__qhd&&!document.querySelector('#start').disabled")
    await p.evaluate("document.querySelector('#start').click()")
    for _ in range(80):
      await asyncio.sleep(.5)
      if await p.evaluate("()=>{const a=__qhd.game.time;__qhdStep();return __qhd.game.time>a}"): break
    await p.evaluate("window.__QC=%s"%QC); r=await p.evaluate(JS); await b.close(); print('报错',E[:3])
  import cv2,numpy as np
  T=[]
  for n,d in r.items():   # 进得去、出不来的格子：反着从起点找，谁走不回起点
    B={}; [B.setdefault(b,[]).append(a) for a,b in d.pop('ED')]; st=next(iter(d['R'])); seen={st}; q=[st]
    while q:
      for a in B.get(q.pop(),[]):
        if a not in seen: seen.add(a); q.append(a)
    bad=sorted(k for k,v in d['R'].items() if v is not None and k not in seen); print(n,'进得去出不来',len(bad),bad[:20])
  for n,d in r.items():
    c=[tuple(map(int,k.split(','))) for k,v in d['R'].items() if v is not None]; xs=[q[0] for q in c]; zs=[q[1] for q in c]
    print(n,'格',len(c),'x',min(xs),max(xs),'z',min(zs),max(zs),'掉落',len(d['fall']),d['fall'][:6],d['ms'],'ms')
    I=np.full((140*5,64*5,3),40,np.uint8)
    for k,v in d['R'].items():
      x,z=map(int,k.split(',')); X,Z=(x+32)*5,(z+97)*5
      if 0<=X<320 and 0<=Z<700: I[Z:Z+5,X:X+5]=(60,60,230) if v is None else (90,min(255,int(130+v*18)) if v>-4 else 60,90)
    T.append(cv2.copyMakeBorder(I,0,0,2,2,cv2.BORDER_CONSTANT,value=(0,0,0)))
  cv2.imwrite(OUT,np.hstack(T)); json.dump(r,open('/tmp/reach.json','w'))
QC='131073' # src/physics.ts 的 QUERY_CHAR
asyncio.run(m())
