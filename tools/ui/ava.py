import asyncio,json,base64,sys
sys.path.insert(0,'/home/claude/tools_c')
from playwright.async_api import async_playwright
from PIL import Image
import io
JS="""()=>{const G=__qhd,g=G.game,out={};const Scene=G.scene.constructor,Cam=G.camera.constructor,Dir=G.sun.constructor;const sc=new Scene();
 let Hemi=null;G.scene.traverse(o=>{if(o.isHemisphereLight)Hemi=o.constructor});
 const V=G.camera.position.constructor;const k=new Dir(0xfff1dc,1.75);k.position.set(1.6,2.2,3);sc.add(k,k.target);const f=new Dir(0xcfe4ff,.8);f.position.set(-3,1,2);sc.add(f,f.target);const r=new Dir(0xffffff,1.6);r.position.set(-1,2.5,-3);sc.add(r,r.target);
 if(Hemi){sc.add(new Hemi(0xffffff,0xd8cfae,1.0));} sc.environment=G.scene.environment;
 const RT=G.composer.readBuffer.constructor;const S=384;const rt=new RT(S,S,{samples:4});const R=G.renderer;
 for(const [id,a] of [...Object.entries(g.actors),...((g.ch2Play||{}).extras||[]).map(a=>[a.id||(a.def||{}).id,a])]){ if(!a.model) {out[id]='nomodel';continue;} const m=a.model,p=m.parent;const vis=m.visible;const sv=[m.position.clone(),m.quaternion.clone(),m.scale.clone()];m.visible=true;
  sc.add(m);m.position.set(0,0,0);m.quaternion.identity();m.updateMatrixWorld(true);
  let head=null;m.traverse(o=>{if(o.isBone&&/head/i.test(o.name)&&!/end|top/i.test(o.name)&&!head)head=o});const hp=new V();head.getWorldPosition(hp);
  const cam=new Cam(20,1,.05,20);const res=[];
  for(const [yaw] of [[window.__yaw??0.32]]){const cy=hp.y+(window.__dy??.085);const d=window.__d??1.42;cam.position.set(hp.x+Math.sin(yaw)*d,cy+.05,hp.z+Math.cos(yaw)*d);cam.lookAt(hp.x,cy,hp.z);cam.updateMatrixWorld();
   const oc=R.getClearColor(new G.sun.color.constructor()),oa=R.getClearAlpha();R.setClearColor(0x000000,0);R.setRenderTarget(rt);R.clear();R.render(sc,cam);const px=new Uint8Array(S*S*4);R.readRenderTargetPixels(rt,0,0,S,S,px);R.setRenderTarget(null);R.setClearColor(oc,oa);
   let s='';for(let i=0;i<px.length;i+=8192)s+=String.fromCharCode.apply(null,px.subarray(i,i+8192));res.push(btoa(s));}
  p.add(m);m.position.copy(sv[0]);m.quaternion.copy(sv[1]);m.scale.copy(sv[2]);m.visible=vis;out[id]={px:res[0],hy:hp.y,h:head.name};}
 rt.dispose();return out}"""
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.connect_over_cdp("http://127.0.0.1:9333",timeout=600000); pg=b.contexts[0].pages[0]
    if len(sys.argv)>1: await pg.evaluate(sys.argv[1])
    o=await pg.evaluate(JS); import numpy as np
    ims=[]
    for k,v in o.items():
      if isinstance(v,str): print(k,v); continue
      a=np.frombuffer(base64.b64decode(v['px']),np.uint8).reshape(384,384,4)[::-1].astype(np.float32)/255
      al=a[...,3:]; rgb=np.clip(a[...,:3]/np.maximum(al,1e-3),0,1); rgb=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)
      im=Image.fromarray((np.concatenate([rgb,al],-1)*255).round().clip(0,255).astype(np.uint8),'RGBA'); im.save(f'raw_{k}.png'); ims.append(im); print(k,v['hy'],v['h'],float(rgb[al[...,0]>.5].mean()))
    W=Image.new('RGB',(384*len(ims),384),(90,140,100))
    for i,im in enumerate(ims): W.paste(im,(384*i,0),im)
    W.save('ava_sheet.jpg')
asyncio.run(main())
