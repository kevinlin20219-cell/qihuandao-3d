import asyncio,sys,json,base64,numpy as np,cv2
sys.argv=['shot1.py','noop']; src=open('/home/claude/qihuandao-3d/tools/envart/ch1/shot1.py').read().replace('asyncio.run(main())',''); exec(src)
async def m(cams,hides,crop,out,file='tools/envart/ch1/cams_review.json'):
  C={c['n']:c for c in json.load(open(file))}
  async with async_playwright() as pw:
    b,pg=await conn(pw); w,h=map(int,open(URLF+"_wh").read().split()); await pg.set_viewport_size({"width":w,"height":h}); R=[]
    for n in cams:
      await pg.evaluate(CAM,C[n]); T=[]
      for hd in hides:
        d=await pg.evaluate("""hd=>{const S=__qhd.scene,off=[]; S.traverse(o=>{const nm=o.name||''; if(hd&&new RegExp(hd).test(nm)&&o.visible){off.push(o)}}); const old=S.onBeforeRender; S.onBeforeRender=function(...a){old.apply(S,a); off.forEach(o=>o.visible=false)}; __qhdStep(); const u=__qhd.renderer.domElement.toDataURL('image/jpeg',.92); S.onBeforeRender=old; off.forEach(o=>o.visible=true); return [u,off.map(o=>o.name)]}""",hd)
        im=cv2.imdecode(np.frombuffer(base64.b64decode(d[0].split(',')[1]),np.uint8),1); x,y,cw,ch=crop; im=im[y:y+ch,x:x+cw].copy(); cv2.putText(im,hd or 'base',(5,20),0,.6,(0,0,255),2); T.append(im); print(n,hd,d[1][:6])
      R.append(np.hstack(T))
    cv2.imwrite(out,np.vstack(R),[1,88])
