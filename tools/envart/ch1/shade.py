#!/usr/bin/env python3
"""算「晒太阳」图 shade.webp：每半米一格，离地 0.9 米处有没有被树、石头挡住太阳（用游戏自己的阴影贴图，和画面里的影子一致）。
布点变了就重算：先构建好、8812 开着、shot1.py start 过，再跑 shade.py。范围 x -28..28、z -93..37。"""
import asyncio,sys,os,json,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1'); sys.argv=['shot1.py','noop']; exec(open(HERE+'/shot1.py').read().replace('asyncio.run(main())',''))
T=np.load(OUT+'/terrain.npz'); H=T['H']; C=224/2048; xs=np.arange(-27.75,28,.5); zs=np.arange(-92.75,37,.5); W,L=len(xs),len(zs)
from scipy.ndimage import map_coordinates
gx,gz=np.meshgrid(xs,zs); Y=map_coordinates(H,[(gz+142)/C-.5,(gx+112)/C-.5],order=1); Y=np.where(Y<-1,1.4,Y)+.9
JS="""async ([Y,W,L])=>{const Q=__qhd,g=Q.game,R=Q.renderer,S=Q.scene,V=g.leader.pos.constructor; let Me,Bg,Ba,Mat,RT,Or; S.traverse(o=>{ if(!Me&&o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&o.name==='ch1w_terrain'){Me=o.constructor;Bg=o.geometry.constructor;Ba=o.geometry.attributes.position.constructor;} }); const T=window.__THREE_LIB;
 const P=new Float32Array(W*L*12),N=new Float32Array(W*L*12),I=new Uint32Array(W*L*6); for(let j=0;j<L;j++)for(let i=0;i<W;i++){const k=j*W+i,x=-28+i*.5,z=-93+j*.5,y=Y[k]; [[0,0],[1,0],[1,1],[0,1]].forEach(([a,b],q)=>{P.set([x+a*.5,y,z+b*.5],(k*4+q)*3);N.set([-.80,.46,-.46],(k*4+q)*3)}); I.set([0,2,1,0,3,2].map(v=>v+k*4),k*6)}
 const geo=new Bg(); geo.setAttribute('position',new Ba(P,3)); geo.setAttribute('normal',new Ba(N,3)); geo.setIndex(new Ba(I,1)); let lam; S.traverse(o=>{ if(!lam&&o.material?.isMeshLambertMaterial) lam=o.material.constructor });
 const mat=new lam({color:0xffffff,side:2,fog:false}); const me=new Me(geo,mat); me.receiveShadow=true; me.frustumCulled=false; me.layers.set(5); S.add(me); const cam=new (Object.getPrototypeOf(Q.sun.shadow.camera).constructor)(-28,28,65,-65,.1,200); cam.position.set(0,80,-28); cam.up.set(0,0,-1); cam.lookAt(0,0,-28); cam.layers.set(5); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
 const rt=Q.composer.readBuffer.clone(); rt.samples=0; rt.setSize(W,L); const out=new Float32Array(W*L), lights=[]; S.traverse(o=>{if(o.isLight)lights.push([o,o.intensity])});
 for(let z0=30;z0>-100;z0-=16) for(const x0 of [-14,14]){ g.leader.teleport(new V(x0,2,z0),0); window.__qhdNoRender=true; __qhdStep(); window.__qhdNoRender=false; __qhdStep(); const sun=Q.sun; lights.forEach(([l,v])=>{l.intensity=l===sun?1:0}); Q.sun.layers.enable(5); const obr=S.onBeforeRender,bg=S.background; S.onBeforeRender=()=>{}; S.background=null; const au=R.shadowMap.autoUpdate; R.shadowMap.autoUpdate=false; R.shadowMap.needsUpdate=false; const r0=R.getRenderTarget(); R.setRenderTarget(rt); R.setClearColor(0,1); R.clear(); R.render(S,cam); const buf=rt.texture.type===1016?new Uint16Array(W*L*4):new Uint8Array(W*L*4); R.readRenderTargetPixels(rt,0,0,W,L,buf); R.setRenderTarget(r0); R.shadowMap.autoUpdate=au; S.onBeforeRender=obr; S.background=bg; lights.forEach(([l,v])=>{l.intensity=v});
   const hf=h=>{const s=(h&0x8000)?-1:1,e=(h>>10)&31,f=h&1023; return e===0?s*f*Math.pow(2,-24):s*Math.pow(2,e-15)*(1+f/1024)}; for(let j=0;j<L;j++)for(let i=0;i<W;i++){const x=-28+i*.5+.25,z=-93+j*.5+.25; if(Math.abs(x-x0)<=14.5&&Math.abs(z-z0)<=8.5){const p=((L-1-j)*W+i)*4; out[j*W+i]=buf.BYTES_PER_ELEMENT===2?hf(buf[p]):buf[p]/255}} }
 S.remove(me); geo.dispose(); mat.dispose(); rt.dispose(); return Array.from(out)}"""
async def go():
  async with async_playwright() as pw:
    b,pg=await conn(pw); r=np.array(await pg.evaluate(JS,[Y.ravel().round(3).tolist(),W,L])).reshape(L,W); print('范围',r.min(),r.max(),'晒到的比例',(r>r.max()*.5).mean()); r=cv2.GaussianBlur((r/max(r.max(),1e-6)).astype(np.float32),(0,0),.9); cv2.imwrite(HERE+'/../../../site/models/ch1_env/shade.webp',np.repeat((r*255).astype(np.uint8)[...,None],3,2),[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite('/tmp/shade.png',cv2.resize((r*255).astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST))
asyncio.run(go())
