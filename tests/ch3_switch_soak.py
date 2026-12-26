"""第三章：① 每个跳段（= 每种存档）都能接上，脚在地上、目标和提示正常；② 一、二、三章来回切 5 轮，几何体 / 贴图 / 碰撞体 / 角色都回到原数；
③ 在第三章里走 30 分钟（游戏内时间），JS 堆不涨。用法：python3 tests/ch3_switch_soak.py <网址>"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch3_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
async def main():
    bad = []
    def ck(n, ok, i=None): print("OK  " if ok else "FAIL", n, json.dumps(i, ensure_ascii=False)[:420] if i is not None else "", flush=True); ok or bad.append(n)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--js-flags=--expose-gc"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)")
        await E("__qhdChapter('ch3')"); await E("__T.P().openJump()"); n = await E("document.querySelectorAll('#ch3panel button[data-a^=j]').length"); names = await E("[...document.querySelectorAll('#ch3panel button[data-a^=j]')].map(b=>b.textContent)"); await E("__T.P().closePanel()")
        saves = await E("__qhd.game.ch3Play.jumps().map(x=>x[1])"); ck("跳段数量", n == len(saves), n)
        for name, sv in zip(names, saves):
            await E("__qhdChapter('ch1')"); await E("s=>0" if False else f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch3={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch3')"); await pg.wait_for_function("!__qhd.game.ch3Play?.art||!__qhd.game.ch3Play.art.busy",polling=200); await E("__T.step(20)")
            ys = await E("Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)])"); s = await E("__T.st()"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); h = await E("__T.P().lastHint")
            ck("接上：" + name, all(-0.2 < y[2] < 0.6 for y in ys) and s["stage"] == sv["stage"] and h["tier"] == 3 and len(s["obj"]) > 4, [s["stage"], s["step"], s["obj"], [y for y in ys if not -0.2 < y[2] < 0.6]])
        await E("__qhdChapter('ch1')"); log = []
        for i in range(8):
            for ch in ("ch2", "ch3", "ch1"):
                await E(f"__qhdChapter('{ch}')")
                if ch == "ch2":
                    for _ in range(60):
                        if await E("!!__qhd.ch2art"): break
                        await asyncio.sleep(0.5)
                if ch == "ch3" and i % 2: await pg.wait_for_function("!__qhd.game.ch3Play?.art||!__qhd.game.ch3Play.art.busy",polling=200) # 一轮等它加载完、一轮没加载完就走，两种都要干净
                await E("window.__qhdNoRender=false; __T.step(3); window.__qhdNoRender=true")
            await asyncio.sleep(2.5); await E("gc&&gc()"); await asyncio.sleep(0.5)
            log.append(await E("(async()=>{for(let i=0;i<4;i++){gc&&gc();await new Promise(r=>setTimeout(r,150))} const m=__qhd.renderer.info.memory; return {geo:m.geometries,tex:m.textures,col:__qhd.ph.world.colliders.len(),act:Object.keys(__qhd.game.actors).length,heap:Math.round(performance.memory.usedJSHeapSize/1048576)}})()"))
        ck("三章来回切 7 轮不涨", all(all(x[k] == log[1][k] for k in ("geo", "tex", "col", "act")) for x in log[1:]) and min(x["heap"] for x in log[-2:]) < min(x["heap"] for x in log[1:3]) + 15, log)
        await E("__qhdChapter('ch3')"); await pg.wait_for_function("!__qhd.game.ch3Play?.art||!__qhd.game.ch3Play.art.busy",polling=200); hp = []
        for i in range(6): # 每轮 5 分钟游戏时间：来回走、换人、开关面板
            await E("(()=>{for(let k=0;k<10;k++){ __T.walk(-8+(k%5)*4,22,15); __T.key('Digit'+(1+k%3)); __T.P().openNotes(k%2); __T.P().closePanel(); __T.step(220,0.1); }})()"); hp.append(await E("(async()=>{for(let i=0;i<4;i++){gc&&gc();await new Promise(r=>setTimeout(r,150))} return Math.round(performance.memory.usedJSHeapSize/1048576)})()"))
        ck("30 分钟内存不涨", max(hp[1:]) <= hp[0] + 8, hp); known = [x for x in errs if "isReady" in x]; print("已知问题（第二章编译途中离开，chapter2_play.ts，等主对话修）：", len(known), "次"); ck("没有别的报错", len(known) == len(errs), errs[:3]); await b.close()
    sys.exit(1 if bad else 0)
asyncio.run(main())
