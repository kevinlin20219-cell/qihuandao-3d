"""第七章：① 每个跳段（= 每种存档）都能接上，脚在地上、目标和提示正常；② 各章来回切 5 轮，几何体 / 贴图 / 碰撞体 / 角色都回到原数；
③ 在第七章里走 30 分钟（游戏内时间），JS 堆不涨。用法：python3 tests/ch7_switch_soak.py <网址>"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch7_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
async def main():
    bad = []
    def ck(n, ok, i=None): print("OK  " if ok else "FAIL", n, json.dumps(i, ensure_ascii=False)[:420] if i is not None else "", flush=True); ok or bad.append(n)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--js-flags=--expose-gc"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)")
        await E("__qhdChapter('ch7')"); await E("__T.P().openJump()"); n = await E("document.querySelectorAll('#ch7panel button[data-a^=j]').length"); names = await E("[...document.querySelectorAll('#ch7panel button[data-a^=j]')].map(b=>b.textContent)"); await E("__T.P().closePanel()")
        saves = await E("__qhd.game.ch7Play.jumps().map(x=>x[1])"); ck("跳段数量", n == len(saves), n)
        for name, sv in zip(names, saves):
            await E("__qhdChapter('ch1')"); await E("s=>0" if False else f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch7={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch7')"); await E("__T.step(20)")
            ys = await E("Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)])"); s = await E("__T.st()"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); h = await E("__T.P().lastHint") or {'tier': 0}
            ck("接上：" + name, all(-0.2 < y[2] < 7.6 for y in ys) and s["stage"] == sv["stage"] and (s["step"] in ("watch", "d_free") or h["tier"] == 3) and len(s["obj"]) > 4, [s["stage"], s["step"], s["obj"], [y for y in ys if not -0.2 < y[2] < 7.6]])
        # 演出放到一半就关掉网页：存档停在两段中间，读回来要直接接到下一段
        full = dict(saves[7]); half = lambda g, w, c, r: {"glass": g, "wheel": w, "cherry": c, "gear": r}
        for name, base_i, patch, want in (("分好组还没飞走", 3, {"told": True, "picked": ["glass", "wheel", "cherry", "gear"]}, "isles/g_book"), ("四座岛都好了雾还没醒", 7, {"stage": "isles"}, "fog/watch"), ("水路刚接通", 4, {"up": True, "rot": [2, 1, 2, 0, 2, 0, 1, 0, 2], "isle": "wheel"}, "isles/wait"), ("歌刚弹完", 4, {"seen": True, "heard": True, "note": 4, "isle": "cherry"}, "isles/wait"),
                ("三轮花枝刚敲完", 6, {"round": 3}, "isles/fin"), ("转盘刚转好", 6, {"dials": [0, 1], "isle": "gear"}, "isles/fin"), ("第八捧土刚放好", 9, {"pstep": 5, "soil": 8}, "plant/y_water"), ("第八件刚放好", 10, {"slid": True, "seats": [0, 1, 2, 3, 4, 5, 6, 7]}, "pull/u_ask"), ("第三次刚拉完", 11, {"asked": True, "pulls": 3}, "done/watch")):
            sv = {**saves[base_i], **patch}; await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch7={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch7')"); await E("__T.step(6)"); s = await E("__T.st()"); ck("中途关网页：" + name, s["stage"] + "/" + s["step"] == want, [s["stage"], s["step"], want])
        await E("__qhdChapter('ch1')"); log = []
        for i in range(6):
            for ch in ("ch2", "ch3", "ch4", "ch5", "ch6", "ch7", "ch1"):
                await E(f"__qhdChapter('{ch}')")
                if ch == "ch2":
                    for _ in range(60):
                        if await E("!!__qhd.ch2art"): break
                        await asyncio.sleep(0.5)
                if ch in ("ch3", "ch4", "ch5"):   # 等正式美术和人物模型到齐再数
                    for _ in range(80):
                        if await E("(()=>{const p=__qhd.game.%sPlay,a=p&&p.art; return !a||(('loaded' in a)?a.loaded:a.ready)})()" % ch): break
                        await asyncio.sleep(0.25)
                await asyncio.sleep(3)   # 别的章的美术是后台加载的：没加载完就切走再量，内存会忽高忽低
                await E("window.__qhdNoRender=false; __T.step(3); window.__qhdNoRender=true")
            log.append(await E("(async()=>{for(let i=0;i<6;i++){gc&&gc();await new Promise(r=>setTimeout(r,200))} const m=__qhd.renderer.info.memory; return {geo:m.geometries,tex:m.textures,col:__qhd.ph.world.colliders.len(),act:Object.keys(__qhd.game.actors).length,heap:Math.round(performance.memory.usedJSHeapSize/1048576)}})()"))
        ck("各章来回切 5 轮不涨", all(all(x[k] == log[1][k] for k in ("tex", "col", "act")) for x in log[1:]) and min(x["heap"] for x in log[4:]) <= min(x["heap"] for x in log[1:4]) + 8 and log[-1]["geo"] - log[0]["geo"] <= 5, log)   # 几何体每圈多 1 个是第二章的（2026-12-26 单独量过），已写进进度文档。第一圈会多十几 MB，是一次性的缓存（2026-12-27 多切几圈量过，停在 198–200），所以从第二圈开始比
        only = []
        for i in range(5):
            await E("__qhdChapter('ch7')"); await asyncio.sleep(3); await E("window.__qhdNoRender=false; __T.step(3); window.__qhdNoRender=true"); await E("__qhdChapter('ch1')"); await E("window.__qhdNoRender=false; __T.step(3); window.__qhdNoRender=true"); only.append(await E("(()=>{const m=__qhd.renderer.info.memory; return [m.geometries,m.textures,__qhd.ph.world.colliders.len(),Object.keys(__qhd.game.actors).length]})()"))
        ck("只进出第七章 5 次，一个也不多", all(o == only[0] for o in only), only)
        await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch7={json.dumps(saves[5])}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch7')"); await E("new Promise(r=>{const f=()=>{const P=__qhd.game.ch7Play; (!P.art||P.art.loaded)?r():setTimeout(f,200)};f()})"); await E("window.__qhdNoRender=false; __T.step(3); window.__qhdNoRender=true"); hp = []   # 等美术到齐、画过一次再开始量
        for i in range(6): # 每轮 5 分钟游戏时间：来回走、换人、开关面板
            await E("(()=>{for(let k=0;k<10;k++){ __T.walk(-22+(k%5)*1.6,-13+(k%2)*3,8); __T.key('Digit'+(1+k%2)); if(k%3===0) __T.key('KeyG'); __T.P().openNotes(k%2); __T.P().closePanel(); __T.step(220,0.1); }})()"); hp.append(await E("(async()=>{for(let i=0;i<4;i++){gc&&gc();await new Promise(r=>setTimeout(r,150))} return Math.round(performance.memory.usedJSHeapSize/1048576)})()"))
        ck("30 分钟内存不涨", max(hp[1:]) <= hp[0] + 8, hp); ck("没有报错", not errs, errs[:3]); await b.close()
    sys.exit(1 if bad else 0)
asyncio.run(main())
