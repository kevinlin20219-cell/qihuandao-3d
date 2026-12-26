#!/usr/bin/env python3
"""雪橇连拍（先用 shot6.py start 开着浏览器）：film6.py 段落 输出图 起(秒) 隔几秒 几张 [准备时跑的 js] [每帧前跑的 js]
段落 = 已经过了几个岔口（0…3）。游戏自己的镜头，一格一格走。"""
import asyncio,sys,base64,io,json
sys.argv,av=[sys.argv[0],'x'],sys.argv
import importlib.util,os; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shot6.py'),encoding='utf-8').read().replace('asyncio.run(main())',''); exec(src)
from PIL import Image
async def go():
  fork,out,t0,dt,n=int(av[1]),av[2],float(av[3]),float(av[4]),int(av[5]); pre=av[6] if len(av)>6 else ''; each=av[7] if len(av)>7 else ''
  async with async_playwright() as pw:
    b,pg=await conn(pw)
    await pg.evaluate("([f,pre])=>{const g=__qhd.game,p=g.ch6Play; __qhd.camOverride=null; g.cinematic=null; p.script=null; p.closePanel(); p.s.stage='sled'; p.s.fork=f; p.s.asked=true; p.look6.set('dusk',true); p.setSquad(['youyou'],'youyou'); p.sled.restore(); g.ui.clearLines(); g.ui.fade(false); p.art.snap(); p.look6.update(0,true); if(f===0) p.sled.mode='ride'; if(f===3){ p.sled.ready=true; } window.__qhdNoRender=true; for(let i=0;i<10;i++) __qhdStep(); (new Function('g','p',pre))(g,p); }",[fork,pre]); T=0; ims=[]; info=[]
    for i in range(n):
      k=round((t0 if i==0 else dt)*30)
      r=await pg.evaluate("([k,each])=>{const g=__qhd.game,p=g.ch6Play,f=new Function('g','p',each); let vm=0; window.__qhdNoRender=true; for(let i=0;i<k-1;i++){ f(g,p); __qhdStep(); } window.__qhdNoRender=false; f(g,p); __qhdStep(); window.__qhdNoRender=true; const s=p.sled,D=p.arrive.deer.position,B=s.body.position; return [__qhd.renderer.domElement.toDataURL('image/jpeg',.9),{d:+s.d.toFixed(1),v:+s.v.toFixed(1),m:s.mode,deer:+D.distanceTo(B).toFixed(2),air:+s.hop(s.d).air.toFixed(2),fov:+__qhd.camera.fov.toFixed(1),c:__qhd.frameStats,st:s.fx.stat}]}",[k,each])
      ims.append(Image.open(io.BytesIO(base64.b64decode(r[0].split(',')[1]))).resize((960,540))); print(json.dumps(r[1]))
    W=Image.new('RGB',(1920,540*((n+1)//2))); [W.paste(im,((i%2)*960,(i//2)*540)) for i,im in enumerate(ims)]; W.save(out,quality=86)
asyncio.run(go())
