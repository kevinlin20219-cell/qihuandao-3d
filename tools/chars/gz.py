# gz.py 输出 "id 方位 俯仰 高度比 [zoom] [blink] [开关JS]"… ：第一章白盒里快速放大看某处（同一个游戏渲染管线）。zoom=相对1.55米特写再放大几倍
import asyncio,sys,base64,io,os
from playwright.async_api import async_playwright
from PIL import Image
FL=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"]
out=sys.argv[1]; specs=[a.split(None,6) for a in sys.argv[2:]]; ver=os.environ.get('VER','v2'); art=os.environ.get('ART','0')
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=FL); pg=await b.new_page(viewport=dict(width=320,height=200)); errs=[]; pg.set_default_timeout(600000)
    pg.on('pageerror',lambda e: errs.append(str(e)[:200])); await pg.add_init_script("window.__qhdManual=true; window.__qhdFixedDt=1/30;")
    await pg.goto('http://127.0.0.1:8812/?music=0&chapter=4'+('' if art=='1' else '&env_manifest=')+('&chars=v2' if ver=='v2' else '')); await pg.wait_for_selector('#start:not([disabled])',state='attached'); await pg.evaluate("document.getElementById('start').click()")
    ids={s[0] for s in specs}
    for i in range(400):
      r=await pg.evaluate("Object.keys(__qhd.models||{})")
      if ids<=set(r) and i>6: break
      await pg.evaluate("__qhdStep()"); await asyncio.sleep(.2)
    for _ in range(6): await pg.evaluate("__qhdStep()")
    await pg.set_viewport_size(dict(width=600,height=600)); await pg.evaluate("__qhdStep()"); ims=[]
    for s in specs:
      k,az,pt,ly=s[0],*map(float,s[1:4]); z=float(s[4]) if len(s)>4 else 1; bl=float(s[5]) if len(s)>5 else 0; js=s[6] if len(s)>6 else ''
      u=await pg.evaluate("""([k,az,pt,ly,z,bl,js])=>{const G=__qhd.game,A=G.actors[k],p=A.root.position,h=A.def.height; if(js)eval(js); if(!window.__home)window.__home={}; for(const [q,a] of Object.entries(G.actors)){ if(!__home[q])__home[q]=a.root.position.clone(); a.root.position.copy(__home[q]); if(q!==k)a.root.position.y-=30; } A.blinkT=bl>=0?99:A.blinkT; const f=A.root.rotation.y+az,d=1.55,L=[p.x,p.y+h*ly,p.z]; __qhd.camOverride={pos:[L[0]+Math.sin(f)*Math.cos(pt)*d,L[1]+Math.sin(pt)*d,L[2]+Math.cos(f)*Math.cos(pt)*d],look:L}; const o0=A.updateBlink; A.updateBlink=()=>{for(const l of A.lids)l.m.morphTargetInfluences[l.i]=bl}; const FW=2560*z,FH=1440*z; __qhd.camera.setViewOffset(FW,FH,(FW-600)/2,(FH-600)/2,600,600); const sy={}; for(const [q,a] of Object.entries(G.actors)) {sy[q]=a.sync; } __qhdStep(); A.updateBlink=o0; return __qhd.renderer.domElement.toDataURL('image/png')}""",[k,az,pt,ly,z,bl,js]); ims.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
    print(errs[:3]); await b.close(); n=min(3,len(ims)); W=Image.new('RGB',(600*n,600*((len(ims)+n-1)//n))); [W.paste(q,(i%n*600,i//n*600)) for i,q in enumerate(ims)]; W.save(out,quality=92)
asyncio.run(main())
