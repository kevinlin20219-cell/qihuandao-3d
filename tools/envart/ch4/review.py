#!/usr/bin/env python3
"""第四章评审图：照评审标准 v2 的 16 个固定机位 + 3 张走动连拍。先构建并开服务，再：python3 review.py <网址> <输出目录> [只拍这几张,逗号分开]
机位在 cams_review.json：jump = 跳段清单第几个存档；at = 谁站在哪（章节坐标 x、z、朝向；不写就用读档后的站位）；p / l = 镜头和看向；pre = 拍之前再摆一下；steps = 摆好以后再走几帧。
规矩：不许为了好看改机位，不裁剪、不调色；界面和名牌关掉，人物留着。走动连拍 = 真的按住 W 走，每 4 帧拍一张；side = 从侧面跟着拍，看得清脚。"""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); URL, OUT = sys.argv[1], sys.argv[2]; SEL = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None; os.makedirs(OUT, exist_ok=True)
async def main():
    C = [c for c in json.load(open(os.environ.get('CAMS', HERE + '/cams_review.json'))) if not SEL or c['n'] in SEL or c['n'][:2] in SEL]
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"]); pg = await b.new_page(viewport={"width": 1440, "height": 900}); pg.set_default_timeout(900000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300])); pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "warning" and '第四章' in m.text else None)
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5); E = lambda s: pg.evaluate(s)
        await E("window.__qhdManual=true; window.__qhdNoRender=true; window.__qhdFixedDt=1/30"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save(); for(let i=0;i<5;i++) __qhdStep()})()")
        await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}")
        ready = lambda: pg.wait_for_function("__qhd.game.ch4Play&&__qhd.game.ch4Play.art&&__qhd.game.ch4Play.art.loaded", polling=300); await E("__qhdChapter('ch4')"); await ready(); await E("window.__J=__qhd.game.ch4Play.jumps().map(j=>JSON.stringify(j[1]))"); cur = None; ST = {}
        for c in C:
            key = (c['jump'], json.dumps(c.get('save')))
            if key != cur:
                await E("__qhdChapter('ch1')"); await E("__qhdStep(),__qhdStep()"); await E(f"(()=>{{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={{}}).ch4=Object.assign(JSON.parse(__J[{c['jump']}]),{json.dumps(c.get('save') or {})}); localStorage[k]=JSON.stringify(o)}})()"); await E("__qhdChapter('ch4')"); await ready(); await E("for(let i=0;i<20;i++) __qhdStep()"); cur = key
            await E(f"(()=>{{const c={json.dumps(c, ensure_ascii=False)},g=__qhd.game,p=g.ch4Play,W=(x,y,z)=>g.ch4.world(x,y,z); __qhd.camOverride=null; if(!p.tagsOff){{p.tagsOff=1; p.tags.off(); p.tags.tick=()=>{{}}}} for(const a of Object.values(g.actors)) a.noTag=true; for(const id in (c.at||{{}})){{const q=c.at[id]; g.actors[id].teleport(W(q[0],q[3]??0,q[1]),q[2])}} if(c.pre) (new Function('g','p','W',c.pre))(g,p,W); if(c.p){{const a=W(...c.p),l=W(...c.l); __qhd.camOverride={{pos:[a.x,a.y,a.z],look:[l.x,l.y,l.z]}}}} for(let i=0;i<(c.steps||14);i++) __qhdStep(); if(!c.keep) g.ui.clearLines?.(); }})()")
            if c.get('walk'):
                await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}))"); await E("for(let i=0;i<24;i++) __qhdStep()")
                for k in range(3): await E("window.__qhdNoRender=false; for(let i=0;i<4;i++){window.__qhdNoRender=i<3; const q=" + json.dumps(c.get('side')) + "; if(q){const p=__qhd.game.leader.pos; __qhd.camOverride={pos:[p.x+q[0],p.y+q[1],p.z+q[2]],look:[p.x,p.y+.55,p.z+.4]}} __qhdStep()}"); await pg.screenshot(path=f"{OUT}/{c['n']}_{k+1}.png"); await E("window.__qhdNoRender=true")
                await E("dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'}))"); print(c['n'], 'ok', flush=True); continue
            t = time.time(); await E(f"(()=>{{const at={json.dumps(c.get('at') or {})},g=__qhd.game; if({json.dumps(bool(c.get('unpin')))}) {{g.ch4Play.pins.clear(); for(const id in at){{const q=at[id]; g.actors[id].teleport(g.ch4.world(q[0],q[3]??0,q[1]),q[2])}} for(let i=0;i<30;i++) __qhdStep();}} for(const id in at){{const q=at[id]; g.actors[id].teleport(g.ch4.world(q[0],q[3]??0,q[1]),q[2])}} window.__qhdNoRender=false; __qhdStep(); window.__qhdNoRender=true}})()"); i = await E("(()=>{const r=__qhd.renderer.info; return [r.render.calls,r.render.triangles]})()"); await pg.screenshot(path=f"{OUT}/{c['n']}.png"); ST[c['n']] = i; print(c['n'], i, '%.1fs' % (time.time() - t), flush=True)
        json.dump(ST, open(OUT + '/stats.json', 'w')); print('报错/警告', sorted(set(errs))[:8]); await b.close()
asyncio.run(main())
