#!/usr/bin/env python3
"""拍各章的樱花：sak_shot.py 网址 输出目录 [ch1,ch2,…]。前面加 OLD=1 就拍没换以前的旧樱花。机位写在下面，坐标是各章自己的。"""
import asyncio,glob,os,sys,time
from playwright.async_api import async_playwright
C={'ch1':[('远处西',[-7.6,4.6,-96],[-11.6,5.4,-100]),('路尽头',[11,6,-113],[21.5,9.4,-123])],
 'ch2':[('西栅栏',[-14,2.4,14],[-24.9,4,21.6]),('东栅栏',[13,2.5,-8],[24.6,4,-18.6]),('漂流',[40,4.2,51],[52.8,4,62.2]),('漂流尾',[22,2.8,60],[30,4,71.4])],
 'ch3':[('西岸',[-12.5,2.6,24],[-19.8,3.8,29.9]),('东岸',[12,2.6,23],[19.6,4,30.6]),('小岛',[-10,2.4,-9],[-15.4,2.4,-17.6]),('碎片',[-18.6,2.4,22.5],[-19.3,3.7,28.9])]}
OLD='true||' if os.environ.get('OLD') else ''; URL,OUT=sys.argv[1:3]; WANT=sys.argv[3].split(',') if len(sys.argv)>3 else list(C); os.makedirs(OUT,exist_ok=True)
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"])
    pg=await b.new_page(viewport={"width":1280,"height":800}); pg.set_default_timeout(400000); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:300])); pg.on('console',lambda q: er.append(q.text[:300]) if q.type=='error' or '樱花' in q.text else None)
    await pg.add_init_script("window.__qhdManual=true;window.__qhdNoRender=true;window.__qhdFixedDt=1/30;"); await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5)
    await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}")
    for ch in WANT:
      if ch!='ch1': await pg.evaluate(f"__qhdChapter('{ch}')")
      ok=False; RD={'ch1':"(()=>{let k=0;__qhd.scene.traverse(o=>{if(/cherry/.test(o.name)&&o.isMesh)k++});return k>0})()",'ch2':'__qhd.game.ch2Play?.artDone','ch3':'__qhd.game.ch3Play?.art?.ready'}[ch]
      for _ in range(200):
        if await pg.evaluate("(()=>{for(let i=0;i<2;i++)__qhdStep(); let k=0; __qhd.scene.traverse(o=>{if(o.name==='hero_sakura'){let p=o,v=true;while(p){v=v&&p.visible;p=p.parent} if(v&&o.parent?.parent)k++}}); return ("+OLD+"k>0)&&!!("+RD+")})()"): ok=True; break
        await asyncio.sleep(.4)
      print(ch,'樱花就位' if ok else '没等到',flush=True); await pg.evaluate("for(let i=0;i<40;i++)__qhdStep()")
      for n,p,l in C[ch]:
        t=time.time(); r=await pg.evaluate("""([ch,p,l])=>{const g=__qhd.game,W=ch==='ch1'?(x,y,z)=>({x,y,z}):(x,y,z)=>g[ch].world(x,y,z),a=W(...p),b=W(...l); for(const q of Object.values(g.actors)) q.noTag=true; const P3=g.ch3Play; if(ch==='ch3'){P3.direct=()=>{}; P3.shotTo=null; P3.shotK=0; P3.lantern&&(P3.lantern.intro=null)} for(let i=0;i<8;i++){__qhd.camOverride={pos:[a.x,a.y,a.z],look:[b.x,b.y,b.z]};__qhdStep()} window.__qhdNoRender=false; __qhdStep(); __qhdStep(); window.__qhdNoRender=true; const i=__qhd.renderer.info; return [i.render.calls,i.render.triangles,i.memory.textures]}""",[ch,p,l]); await pg.screenshot(path=f'{OUT}/{ch}_{n}.jpg',quality=93,type='jpeg'); print(ch,n,r,'%.1fs'%(time.time()-t),flush=True)
    print('报错',sorted(set(er))[:6]); await b.close()
asyncio.run(m())
