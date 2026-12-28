"""第三章支线自动测试：六盏小路灯、四块碎片、沉船、甲寻的挑战、坐船来回、存档续上；顺便检查声音（带声音的网址，不加 music=0）。
用法：python3 tests/ch3_side_test.py <网址> <输出目录>    网址带 ?intro=0&quality=low&warm=0&env_manifest="""
import asyncio, json, os, sys, importlib.util
from playwright.async_api import async_playwright
sp = importlib.util.spec_from_file_location("full", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ch3_full_playthrough.py")); argv = sys.argv[:]; full = importlib.util.module_from_spec(sp); sp.loader.exec_module(full); H = full.H
URL, OUT = argv[1], argv[2]; os.makedirs(OUT, exist_ok=True)
async def main():
    R = {"checks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 960, "height": 540}); pg.set_default_timeout(600000); pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok and info is None else json.dumps(info, ensure_ascii=False)[:500], flush=True)
        ready = lambda: pg.wait_for_function("__qhd.game.ch3Play&&(!__qhd.game.ch3Play.art||__qhd.game.ch3Play.art.ready)", polling=300)
        async def jump(i, side=None):
            if await E("__qhd.game.chapter") == "ch3": await E(f"window.__sv=JSON.parse(JSON.stringify(__T.P().jumps()[{i}][1]))"); await E("__T.P().closePanel()")
            else: await E("__qhdChapter('ch3')"); await ready(); await E("__T.step(2)"); await E(f"window.__sv=JSON.parse(JSON.stringify(__T.P().jumps()[{i}][1]))")
            if side: await E(f"Object.assign(window.__sv.side,{json.dumps(side)})")
            await E("__qhdChapter('ch1')"); await E("__T.step(2)"); await E("__qhd.game.constructor && (()=>{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={}).ch3=window.__sv; localStorage[k]=JSON.stringify(o)})()"); await E("__qhdChapter('ch3')"); await ready(); await E("__T.step(3)"); await E("__T.quiet()")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(5)")
        S = "JSON.parse(JSON.stringify(__T.P().s.side))"
        # ---- 开头：灯没亮点不了小路灯 ----
        await jump(0); await E("__T.walk(-10.2,33.6)"); await E("__T.key('KeyE')"); ck("没有萤火虫时点不了小路灯", await E("__T.P().s.side.lamps.length===0"), await E("__T.st()"))
        # ---- 排座位那一段：岸上四盏灯、三块碎片、挑战 ----
        await jump(3); s = await E("__T.st()"); ck("跳到排座位", s["stage"] == "seat", s)
        for i, (x, z) in enumerate([(-10.2, 33.5), (10.4, 36.1), (24.0, 24.2), (-24.4, 24.0)]):
            await E(f"__T.route({json.dumps([[0,30],[x,z]] if i<2 else [[0,26],[x*0.6,23.5],[x,z]])})"); await E("__T.key('KeyE')"); ck(f"点亮第 {i+1} 盏小路灯", await E(f"__T.P().s.side.lamps.length==={i+1}"), await E("__T.loc()")); await E("__T.quiet()")
        await E("__T.route([[0,24],[20,22],[24.4,19.4]])"); await E("__T.step(5)"); ck("捡到碎片 1", 0 in (await E(S))["shards"], await E("__T.loc()")); await E("__T.quiet()")
        await E("__T.who('oudi')"); await E("__T.route([[0,24],[-15,24.5],[-17.4,25.6]])"); await E("__T.key('KeyQ')"); await E("__T.step(30)"); ck("欧弟把树上的碎片踢下来", (await E(S))["tree"] >= 1, await E(S)); await E("__T.quiet()"); await E("__T.walk(-18.6,26.4,10,0.3)"); await E("__T.step(5)"); s = await E(S); ck("捡到碎片 2", 1 in s["shards"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        # 挑战：先故意超时，再按路线跑完
        await E("__T.who('jiaxun')"); await E("__T.walk(-4.5,26.2)"); await E("__T.key('KeyE')"); ck("小旗子：先看路线", await E("__T.P().side.race&&__T.P().side.race.phase==='look'")); await E("__T.key('KeyQ')"); ck("Q 画出路线", await E("__T.P().side.race.route>0")); await E("__T.quiet()")
        await E("__T.key('KeyE')"); await E("__T.step(30)"); ck("喊完口令开始跑", await E("__T.P().side.race&&__T.P().side.race.phase==='run'"), await E("__T.g().squad.join()")); await E("__T.key('KeyE')"); await E("__T.step(400)"); s = await E(S); ck("超时：不罚，可以再来", s["races"] == 1 and s["best"] is None and await E("!__T.P().side.race"), s); await E("__T.quiet()"); ck("超时后大家回到队里", await E("__T.g().squad.length") >= 6, await E("__T.g().squad.join()"))
        await E("__T.who('jiaxun')"); await E("__T.walk(-4.5,26.2)"); await E("__T.key('KeyE')"); await E("__T.quiet()"); await E("__T.key('KeyE')"); await E("__T.step(26)")
        r = await E("""(()=>{const P=__T.P(),O=__T.O(); dispatchEvent(new KeyboardEvent('keydown',{code:'ShiftLeft'})); let n=0; while(P.side.race&&P.side.race.phase==='run'&&n++<12){ const pts=P.side.plan(); if(pts.length<2) break; const q=pts[1]; let t=0; while(P.side.race&&P.side.race.phase==='run'&&t<12){ const p=__T.g().leader.pos,dx=O.x+q.x-p.x,dz=O.z+q.z-p.z,d=Math.hypot(dx,dz); if(d<1.1) break; window.__qhdTestWish={x:dx/d,z:dz/d}; __T.step(1,0.05); t+=.05; } } window.__qhdTestWish=null; dispatchEvent(new KeyboardEvent('keyup',{code:'ShiftLeft'})); __T.step(3); return P.s.side})()"""); ck("按路线跑：限时内拿全八颗", r["best"] is not None and r["best"] <= 36, r); await E("__T.quiet()")
        # ---- 过湖：沉船 ----
        await jump(4, {"lamps": [0, 1, 2, 3], "shards": [0, 1], "tree": 2}); await E("__T.who('hanhan')"); await E("__T.route([[12,20],[14,14],[14,8.6]])"); await E("__T.key('KeyE')"); await E("__T.click('go')"); await E("__T.step(20)"); ck("上船出发", await E("__T.st().stage==='cross'"), await E("__T.st()"))
        await E("(()=>{const k=c=>dispatchEvent(new KeyboardEvent('keydown',{code:c})); let t=0; while(__T.P().s.stage==='cross'&&t<400){ const R=__T.P().boat.riding; if(R&&R.phase==='call'&&R.beat>=3){ __T.key('KeyF') } k('KeyW'); __T.step(1); t+=.1 } dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'})); return t})()"); s = await E(S); ck("划船路过沉船，伙伴看见了", s["wreck"], [s, await E("__T.st().stage")]); await E("__T.quiet()")
        # ---- 灯塔岛：坐船来回、第 5、6 盏灯、碎片 3 ----
        await jump(5, {"lamps": [0, 1, 2], "shards": [0, 1], "tree": 2, "wreck": True}); await E("__T.who('paipai')"); await E("__T.route([[9.6,-44.2]])"); await E("__T.key('KeyE')"); await E("__T.step(20)"); ck("别人开不了船，只提示换涵涵", not await E("__T.P().side.ashore") and "换涵涵" in await E("__T.keys()"), await E("__T.keys()")); await E("__T.quiet()"); await E("__T.who('hanhan')"); await E("__T.walk(9.6,-44.2)"); await E("__T.key('KeyE')"); await E("__T.step(20)"); a = await E("__T.loc()"); ck("坐船回到湖岸", a[2] > 5 and await E("__T.P().side.ashore"), a); await E("__T.quiet()")
        await E("__T.route([[14,16],[14,20],[18,23],[24.0,24.2]])"); await E("__T.key('KeyE')"); s = await E(S); ck("回岸上补亮第 4 盏", len(s["lamps"]) == 4, [s, await E("__T.loc()")]); await E("__T.quiet()")
        await E("__T.route([[18,23],[14,20],[14,16],[14,8.6]])"); await E("__T.who('hanhan')"); await E("__T.walk(14,9)"); await E("__T.key('KeyE')"); await E("__T.step(20)"); a = await E("__T.loc()"); ck("再坐船去灯塔岛", a[2] < -38 and not await E("__T.P().side.ashore"), a); await E("__T.quiet()")
        for x, z, pts in ((20.0, -61.8, [[12,-47],[14,-56],[19.2,-60.9]]), (-4.2, -62.0, [[12,-64],[4,-63],[-3,-61.6]])): await E(f"__T.route({json.dumps(pts)})"); await E("__T.key('KeyE')"); await E("__T.step(3)"); ck(f"灯塔岛的小路灯 {x}", True if len((await E(S))["lamps"]) >= (5 if x > 0 else 6) else False, [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await E("(()=>{const a=__T.P().side.shardAt(2).at; __T.walk(a.x,a.z,15,.3)})()"); await E("__T.step(5)"); s = await E(S); ck("六盏全亮，捡到碎片 3", 2 in s["shards"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch3')"); await ready(); await E("__T.step(3)"); s2 = await E(S); ck("离开再进来，支线进度还在", s2["lamps"] == s["lamps"] and s2["shards"] == s["shards"], s2)
        # ---- 第 4 块：第五章唱完歌以后，北北在小船边吹给小鱼听 ----
        await E("__T.quiet()"); await E("__T.who('paipai')"); await E("__T.walk(9.6,-44.2)"); n4 = await E("__T.P().side.shards&&__T.P().s.side.shards.length"); await E("__T.key('KeyE')"); await E("__T.step(90)"); ck("没学会新歌，拿不到第 4 块", 3 not in (await E(S))["shards"] and "吹新歌" not in await E("__T.keys()"), [n4, await E("__T.keys()")]); await E("__T.quiet()")
        html = await E("__T.P().side.html()")
        async def sung(): # 离开第三章，给第五章写上「唱过歌」，再回来
            await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("(()=>{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={}).ch5={sung:true}; localStorage[k]=JSON.stringify(o)})()"); await E("__qhdChapter('ch3')"); await ready(); await E("__T.step(3)"); await E("__T.quiet()")
        await sung(); await E("__T.who('paipai')"); await E("__T.walk(9.6,-44.2)"); ck("唱过歌：船边提示请北北吹歌", "请北北吹新歌" in await E("__T.keys()"), await E("__T.keys()")); await E("__T.key('KeyE')"); ck("北北开始吹歌", await E("__T.P().side.tune>=0"), [await E("__T.keys()"), await E("__T.loc()")]); await E("__T.step(150)"); s = await E(S); ck("小鱼让开，拿到第 4 块", 3 in s["shards"] and len(s["shards"]) == 4 and await E("__T.P().side.tune<0"), s); await E("__T.quiet()")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch3')"); await ready(); await E("__T.step(3)"); s = await E(S); ck("退出再进，第 4 块还在", 3 in s["shards"] and "碎片拿到了" in await E("__T.P().side.html()"), s)

        ck("笔记里写着沉船以后再来", "新歌" in html or "新曲子再来" in html, None)
        au = await E("(()=>{const a=__T.P().audio; return {on:!!a.ac, idx:!!a.idx, missing:a.missing, log:[...new Set(a.log)], own:!!window.__qhdOwnMusic}})()"); ck("声音：没有缺的音效", au["idx"] and not au["missing"], au)
        ck("没有报错", not R["errors"], R["errors"]); json.dump(R, open(f"{OUT}/side.json", "w"), ensure_ascii=False, indent=1); n = sum(1 for c in R["checks"] if c[1]); print(f"通过 {n} / {len(R['checks'])}"); await b.close()
asyncio.run(main())
