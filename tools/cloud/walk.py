"""走动连续截图（用游戏自己的镜头，看脚有没有陷进地里）：walk.py 输出目录 [x,z,dx,dz,yaw]"""
import asyncio,base64,sys,os
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.connect_over_cdp("http://127.0.0.1:"+os.environ.get("SPORT","9333"),timeout=600000); pg=b.contexts[0].pages[0]; pg.set_default_timeout(900000)
    x,z,dx,dz,yaw=[float(v) for v in (sys.argv[2] if len(sys.argv)>2 else "-12,13,.32,-.95,-0.3").split(",")]
    await pg.evaluate("""([x,z,dx,dz,yaw])=>{const g=__qhd.game,O=(a,b)=>g.ch2.world(a,.05,b); __qhd.camOverride=null; let i=0; for(const a of Object.values(g.ch2Play.g.actors)){ a.teleport(O(x-dx*(i?1.6*i:0)+(i%2?.5:-.5)*(i?1:0),z-dz*(i?1.6*i:0)),Math.atan2(dx,dz)); i++; } g.leader.teleport(O(x,z),Math.atan2(dx,dz)); __qhd.cam.yaw=yaw; window.__qhdTestWish={x:dx,z:dz}; window.__qhdNoRender=true; for(let k=0;k<40;k++) __qhdStep(); window.__qhdNoRender=false;}""",[x,z,dx,dz,yaw])
    for k in range(3):
      d=await pg.evaluate("()=>{window.__qhdNoRender=true; for(let k=0;k<7;k++) __qhdStep(); window.__qhdNoRender=false; window.__qhdMsaaOff=false; __qhdStep(); window.__qhdMsaaOff=true; const a=__qhd.game.leader.pos,O=__qhd.game.ch2.world(0,0,0); console.log(1); return [__qhd.renderer.domElement.toDataURL('image/jpeg',0.92),[a.x-O.x,a.y,a.z-O.z]]}")
      open(f"{sys.argv[1]}/walk_{k+1}.jpg","wb").write(base64.b64decode(d[0].split(",")[1])); print([round(v,2) for v in d[1]])
    await pg.evaluate("window.__qhdTestWish=null")
asyncio.run(m())
