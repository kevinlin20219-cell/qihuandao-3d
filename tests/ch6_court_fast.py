"""风口广场：跑得再快、沿着砖缝走、电脑很卡（一帧 0.25 秒），都不能不翻冰砖就穿过去（用户 12-27 18:07 发现）。
用法：python3 tests/ch6_court_fast.py <网址>"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
H = re.search(r'H = r"""(.*?)"""', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ch6_full_playthrough.py')).read(), re.S).group(1)
GO = """((x0,z0,x1,z1,v,dt)=>{ const P=__T.P(), C=P.court, a=__qhd.game.actors.tangtuan; P.s.stage='court'; P.s.cround=1; P.s.known=[35]; P.s.at=35; P.s.flags=[]; C.trail=[35]; C.demoed=true; C.last=null; C.edge=0; P.g.ui.clearLines(); const L=Math.hypot(x1-x0,z1-z0), n=Math.ceil(L/(v*dt)); let hit=0;
 for(let i=0;i<=n;i++){ const k=Math.min(1,i/n); a.teleport(P.W(x0+(x1-x0)*k,z0+(z1-z0)*k),0); const k0=P.s.known.length, f0=P.s.flags.length; C.update(); if(P.s.flags.length>f0){ hit=1; P.flights&&P.flights.clear(); break; } } return [P.s.known.length-1, P.s.flags.length, hit]; })"""
async def main():
    bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); pg = await b.new_page(viewport={"width": 800, "height": 500}); await pg.goto(sys.argv[1]); await pg.wait_for_function("window.__qhd&&__qhd.game", timeout=180000)
        E = pg.evaluate; await E("window.__qhdManual=true; window.__qhdNoRender=true"); await E(H); await E("__T.step(10)"); await E("__qhdChapter('ch6')"); await E("__T.step(8)")
        c = 11 / 6
        for name, a in (("沿竖着的砖缝跑", (0, .4, 0, 10.6)), ("沿右边第一条缝跑", (-5.5 + 5 * c, .4, -5.5 + 5 * c, 10.6)), ("沿横着的砖缝跑", (5.2, c, -5.2, c)), ("斜着跑", (4.6, .5, -5, 10.4))):
            for v, dt in ((5, 1 / 60), (7, 1 / 60), (7, .25)):
                r = await E(f"{GO}({','.join(str(round(q, 4)) for q in a)},{v},{dt})"); ok = r[2] == 1 or r[0] >= 4; bad += not ok; print("OK  " if ok else "FAIL", name, f"{v} 米/秒 每帧 {dt:.3f} 秒", "翻开", r[0], "踩到风口", r[1], flush=True)
        # 只擦过一个角，不该算
        r = await E(f"{GO}({5.5 - c - .15},{c + .1},{5.5 - c + .1},{c - .15},3,.016)"); ok = r[1] == 0 and r[0] == 0; bad += not ok; print("OK  " if ok else "FAIL", "擦过砖角不算", r); await b.close()
    sys.exit(1 if bad else 0)
asyncio.run(main())
