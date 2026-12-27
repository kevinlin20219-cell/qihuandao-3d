#!/usr/bin/env python3
"""看踢花瓣：让北北在落花地里跑一段再跳一下，连拍几张。python3 kick.py 网址 输出.jpg"""
import asyncio,sys,json,io; from playwright.async_api import async_playwright; from PIL import Image
URL,OUT=sys.argv[1:3]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"]); pg=await b.new_page(viewport={"width":960,"height":600}); pg.set_default_timeout(600000); er=[]; pg.on("pageerror",lambda e:er.append(str(e)[:300])); pg.on("console",lambda m:er.append(m.text[:600]) if m.type=='error' or 'Shader' in m.text else None); E=pg.evaluate
    await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await E("localStorage.clear()"); await E("document.getElementById('start').click()"); await asyncio.sleep(1.5); await E("window.__qhdManual=true; window.__qhdNoRender=true; window.__qhdFixedDt=1/30; window.__st=()=>{__qhdStep(); __qhd.scene.updateMatrixWorld()}"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save(); for(let i=0;i<5;i++) __qhdStep()})()"); await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}")
    rd=lambda: pg.wait_for_function("__qhd.game.ch5Play&&__qhd.game.ch5Play.art&&__qhd.game.ch5Play.art.ready",polling=300); await E("__qhdChapter('ch5')"); await rd(); await E("window.__J=__qhd.game.ch5Play.jumps().map(j=>JSON.stringify(j[1]))"); await E("__qhdChapter('ch1')"); await E("__qhdStep(),__qhdStep()"); await E("(()=>{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={}).ch5=JSON.parse(__J[2]); localStorage[k]=JSON.stringify(o)})()"); await E("__qhdChapter('ch5')"); await rd(); await E("for(let i=0;i<20;i++) __qhdStep()")
    await E("(()=>{const g=__qhd.game,W=(x,y,z)=>g.ch5.world(x,y,z); let k=0; for(const id of Object.keys(g.actors)){const a=g.actors[id]; if(a!==g.leader) a.teleport(W(-13.5-(k++)*.7,0,25.2),0)} g.leader.teleport(W(-12.6,0,25.0),Math.PI); for(let i=0;i<6;i++)__qhdStep()})()"); print('落花',await E("(()=>{const p=__qhd.game.ch5Play,q=p.local(); return [q.x,q.z,p.art.kick.dens(q.x,q.z),p.art.kick.dens(4,26)]})()"))
    sh=[]
    async def shot(cam):
      await E("(()=>{const q=%s,p=__qhd.game.leader.pos; __qhd.camOverride={pos:[p.x+q[0],p.y+q[1],p.z+q[2]],look:[p.x+q[3],p.y+q[4],p.z+q[5]]}; window.__qhdNoRender=false; __qhdStep(); window.__qhdNoRender=true})()"%json.dumps(cam)); sh.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'))
    A=[2.1,.7,.9,0,.36,-.1]; await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}))"); await E("for(let i=0;i<16;i++)__st()"); 
    for _ in range(3): await shot(A); await E("for(let i=0;i<5;i++)__st()")
    await E("dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'}))"); await E("for(let i=0;i<8;i++)__st()"); await shot([2.4,2.9,-.2,.2,0,1.6]); await E("dispatchEvent(new KeyboardEvent('keydown',{code:'Space'}))"); await E("for(let i=0;i<3;i++)__st()"); await E("dispatchEvent(new KeyboardEvent('keyup',{code:'Space'}))"); await E("for(let i=0;i<40&&__qhd.game.leader.pos.y>.01+__qhd.game.ch5.world(0,0,0).y;i++)__st()"); await E("for(let i=0;i<4;i++)__st()"); await shot(A); await E("for(let i=0;i<150;i++)__st()"); await shot([2.4,2.9,-.2,.2,0,1.6])
    print('踢起',await E("__qhd.game.ch5Play.art.kick.count"),'报错',er[:3]); s=Image.new('RGB',(1920,1800)); [s.paste(im,(i%2*960,i//2*600)) for i,im in enumerate(sh)]; s.save(OUT,quality=88); await b.close()
asyncio.run(main())
