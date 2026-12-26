"""真实漂流画面：从存档直接上筏，按航线漂，在几处截图（带角色）"""
import asyncio,json,base64,sys
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.connect_over_cdp("http://127.0.0.1:"+__import__("os").environ.get("SPORT","9333"),timeout=600000); pg=b.contexts[0].pages[0]; pg.set_default_timeout(900000); await pg.add_init_script("window.__qhdMsaaOff=true;"+("Object.defineProperty(window,'__qhdKtx',{get(){},set(){}});" if __import__("os").environ.get("NOKTX") else "")); await pg.evaluate("window.__qhdMsaaOff=true")
    await pg.evaluate("()=>{const p=__qhd.game.ch2Play; if(!document.querySelector('[data-a=raft]')) p.openJump(); setTimeout(()=>document.querySelector('[data-a=raft]').click(),50)}")
    await asyncio.sleep(3); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('startCh2').click()")
    for _ in range(240):
      if await pg.evaluate("!!(window.__qhd&&__qhd.ch2art&&__qhd.game.ch2Play)"): break
      await asyncio.sleep(.5)
    await asyncio.sleep(1.5); await pg.evaluate("window.__qhdManual=true; window.__qhdFixedDt=1/30")
    print(await pg.evaluate("""()=>{const p=__qhd.game.ch2Play,s=p.s; __qhd.camOverride=null; for(const a of Object.values(p.g.actors)) a.teleport(p.g.ch2.world(-8.2+Math.random(),0.05,5.5+Math.random())); __qhd.cam.yaw=0.4; p.board(); return [s.stage,!!p.raft,Object.keys(p.g.actors).join()]}"""))
    await pg.evaluate("window.__qhdNoRender=true")
    marks=[float(x) for x in sys.argv[2].split(',')]; i=0
    for k in range(4000):
      r=await pg.evaluate("""()=>{const p=__qhd.game.ch2Play; for(let i=0;i<4;i++){ const R=p.raft; if(!R) break; const T=[[25,1],[31,-1],[37,.9],[51,.6]]; let want=0; const nx=T.find(([d])=>d>R.d-1.1); if(nx&&nx[0]-R.d<6) want=nx[1]>0?-1.3:1.3; window.__qhdTestSteer=Math.sign(want-R.u)*(Math.abs(want-R.u)>.15?1:0); if(R.rhythm&&R.rhythm.beat>=3&&R.rhythm.t>1.85) p.raftPaddle(); __qhdStep(); } return p.raft?p.raft.d:-1}""")
      if r<0: break
      if i<len(marks) and r>=marks[i]:
        await pg.evaluate("window.__qhdMsaaOff=false; window.__qhdNoRender=false"); d=await pg.evaluate("()=>{__qhdStep(); return __qhd.renderer.domElement.toDataURL('image/jpeg',0.92)}"); open(f"{sys.argv[1]}/raft_{int(marks[i]):02d}.jpg","wb").write(base64.b64decode(d.split(",")[1])); await pg.evaluate("window.__qhdMsaaOff=true; window.__qhdNoRender=true"); print('shot',marks[i],round(r,1)); print('CAM',await pg.evaluate('()=>JSON.stringify(Array.from(__qhd.camera.matrixWorld.elements))')); i+=1
      if i>=len(marks): break
    await pg.evaluate("window.__qhdNoRender=false")
asyncio.run(m())
