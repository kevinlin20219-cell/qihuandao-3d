#!/usr/bin/env python3
"""过关极光连拍：filmend.py 输出图 隔几秒 几张"""
import asyncio,sys,base64,io,json,os
av=sys.argv; sys.argv=[av[0],'x']; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shot6.py'),encoding='utf-8').read().replace('asyncio.run(main())',''); exec(src)
from PIL import Image
async def go():
  out,dt,n=av[1],float(av[2]),int(av[3])
  async with async_playwright() as pw:
    b,pg=await conn(pw)
    await pg.evaluate("()=>{const g=__qhd.game,p=g.ch6Play; __qhd.camOverride=null; g.cinematic=null; p.script=null; p.closePanel(); Object.assign(p.s,{stage:'water',open:true,closed:true,thanked:true}); for(const q of p.parts) q.restore(); p.look6.set('night',true); p.setSquad(['tangtuan','paipai','jiaxun','jiashuo'],'tangtuan'); ['tangtuan','paipai','jiaxun','jiashuo'].forEach((id,i)=>p.place(id,[(i-1.5)*2+(i<2?-.9:.9),-79.5],Math.PI)); ['youyou','hanhan','beibei','oudi'].forEach((id,i)=>p.place(id,[(i-1.5)*2,-80.9],Math.PI)); g.ui.clearLines(); g.ui.fade(false); p.art.snap(); p.look6.update(0,true); window.__qhdNoRender=true; for(let i=0;i<6;i++) __qhdStep(); p.water.ending=true; p.water.aurora(); }"); ims=[]
    for i in range(n):
      r=await pg.evaluate("k=>{window.__qhdNoRender=true; for(let i=0;i<k-1;i++) __qhdStep(); window.__qhdNoRender=false; __qhdStep(); window.__qhdNoRender=true; const p=__qhd.game.ch6Play; return [__qhd.renderer.domElement.toDataURL('image/jpeg',.9),{t:+p.water.auT.toFixed(2),a:p.water.aur,st:p.s.stage,panel:!!p.panelEl,c:__qhd.frameStats}]}",round(dt*30)); ims.append(Image.open(io.BytesIO(base64.b64decode(r[0].split(',')[1]))).resize((960,540))); print(json.dumps(r[1]))
    W=Image.new('RGB',(1920,540*((n+1)//2))); [W.paste(im,((i%2)*960,(i//2)*540)) for i,im in enumerate(ims)]; W.save(out,quality=88)
asyncio.run(go())
