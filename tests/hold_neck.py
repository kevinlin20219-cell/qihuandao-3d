#!/usr/bin/env python3
"""抱着小苗时，脖子会不会越转越歪：python3 tests/hold_neck.py <网址> [图片目录]
每一章跳到有人抱苗的几段，站着不动走 27 秒（3 轮低头看苗），量头比平时偏了多少度。低头本来就有 17 度，超过 32 度算不过。"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else None; CH = (sys.argv[3] if len(sys.argv) > 3 else 'ch4,ch5,ch7').split(',')
M = """(n)=>{const g=__qhd.game,A=g.actors,R={}; const nk=(a)=>{let n=null; a.model?.traverse(o=>{if(!n&&/Neck$/.test(o.name))n=o}); return n};
 for(let i=0;i<n;i++){__qhdStep(); for(const id in A){const a=A[id],b=nk(a); if(!b||!a.root.visible)continue; const r=R[id]??=({q:b.quaternion.clone(),m:0,at:0}),d=b.quaternion.angleTo(r.q)*57.3; if(d>r.m){r.m=d;r.at=i}}}
 return Object.fromEntries(Object.entries(R).map(([k,v])=>[k,[Math.round(v.m),v.at]]))}"""
async def main():
    bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"]); pg = await b.new_page(viewport={"width": 960, "height": 600}); pg.set_default_timeout(600000)
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5); E = pg.evaluate
        await E("window.__qhdManual=true; window.__qhdNoRender=true; window.__qhdFixedDt=1/30"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save(); for(let i=0;i<5;i++) __qhdStep()})()")
        for c in CH:
            await E(f"__qhdChapter('{c}')"); rd = f"__qhd.game.{c}Play&&__qhd.game.{c}Play.art&&(__qhd.game.{c}Play.art.loaded||__qhd.game.{c}Play.art.ready)"; await pg.wait_for_function(rd, polling=300)
            J = await E(f"__qhd.game.{c}Play.jumps().map(j=>[j[0],JSON.stringify(j[1])])")
            for k, (n, sv) in enumerate(J):
                await E("__qhdChapter('ch1')"); await E("__qhdStep(),__qhdStep()"); await E(f"(()=>{{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={{}}).{c}=JSON.parse({json.dumps(sv)}); localStorage[k]=JSON.stringify(o)}})()"); await E(f"__qhdChapter('{c}')"); await pg.wait_for_function(rd, polling=300)
                await E("for(let i=0;i<40;i++) __qhdStep()"); r = await E(f"({M})(820)"); w = {i: v for i, v in r.items() if v[0] > 32}; bad += bool(w); print('不过' if w else 'OK  ', c, k, n, json.dumps(w or {i: v[0] for i, v in r.items() if v[0] > 8}, ensure_ascii=False), flush=True)
                if OUT and w: os.makedirs(OUT, exist_ok=True)
        await b.close()
    print('结果', '全过' if not bad else f'{bad} 段不过'); sys.exit(bool(bad))
asyncio.run(main())
