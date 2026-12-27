"""第五章支线自动测试：四块碎片、七块音符石和「森林之歌」、叶笛、三个人一起去宝宝的窝、石头琴自由弹、笔记、存档续上；顺便查声音和漏配的配音。
途中故意犯错：叶子挑错、石头踩乱、没人敲鼓就过去、宝宝抬头还在走、按错的人。都不惩罚、不卡死。
用法：python3 tests/ch5_side_test.py <网址> <输出目录> [shots]    网址带 ?intro=0&quality=low&warm=0&env_manifest="""
import asyncio, json, os, sys, importlib.util
from playwright.async_api import async_playwright
sp = importlib.util.spec_from_file_location("full", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ch5_full_playthrough.py")); argv = sys.argv[:]; full = importlib.util.module_from_spec(sp); sp.loader.exec_module(full); H = full.H
URL, OUT, SHOTS = argv[1], argv[2], len(argv) > 3; os.makedirs(OUT, exist_ok=True)
S = "JSON.parse(JSON.stringify(__T.P().s.side))"
async def main():
    R = {"checks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720}); pg.set_default_timeout(600000); pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok else json.dumps(info, ensure_ascii=False)[:600], flush=True)
        ready = lambda: pg.wait_for_function("__qhd.game.ch5Play&&(!__qhd.game.ch5Play.art||__qhd.game.ch5Play.art.ready)", polling=300)
        async def shot(n):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(3,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); await E("window.__qhdNoRender=true")
        async def jump(k, side=None):
            """跳到第 k 段（跳段清单的编号），支线存档换成 side"""
            if await E("__qhd.game.chapter") != "ch5": await E("__qhdChapter('ch5')"); await ready(); await E("__T.step(2)")
            await E(f"window.__sv=JSON.parse(JSON.stringify(__T.P().jumps()[{k}][1])); Object.assign(window.__sv.side,{json.dumps(side or {})})"); await reenter()
        async def reenter(keep=False):
            if keep: await E("window.__sv=JSON.parse(JSON.stringify(__T.P().s))")
            await E("__qhdChapter('ch1')"); await E("__T.step(2)"); await E("(()=>{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={}).ch5=window.__sv; localStorage[k]=JSON.stringify(o)})()"); await E("__qhdChapter('ch5')"); await ready(); await E("__T.step(3)"); await E("__T.quiet()")
        async def go(*pts): await E(f"__T.route({json.dumps(pts)})"); await E("__T.step(3)")
        async def key(c, n=2): await E(f"__T.key('{c}')"); await E(f"__T.step({n})")
        say = lambda: E("document.getElementById('say').hidden?'':document.getElementById('say').innerText.replace(/\\s+/g,'')")
        q = lambda: E("__T.quiet()"); loc = lambda: E("__T.loc()")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(5)")

        # ---- 雾林那一段：入口的碎片、第一块音符石 ----
        await jump(1); s = await E(S); ck("一开始什么都没有", s == {"shards": [], "notes": [], "laid": False, "step": 0, "sang": False, "flute": False, "songs": [], "seen": []}, s)
        await go([0, 36], [2.6, 36], [2.8, 43], [-2, 44.6], [-4.4, 44.6]); s = await E(S); ck("树根缝里的碎片", s["shards"] == [0], [s, await loc()]); await shot("s01_root"); await q()
        await go([3.7, 47.6]); await key("KeyE"); s = await E(S); ck("敲响第一块音符石", s["notes"] == [2], [s, await loc()]); await shot("s02_note"); await q()
        # ---- 三棵树那一段 ----
        await jump(3, {"shards": [0], "notes": [2]}); await go([0, 9], [0, 13], [-9, 14.6], [-14.6, 17]); await key("KeyE"); s = await E(S); ck("雾林里的音符石", 4 in s["notes"], [s, await loc()]); await q()
        await go([-9, 14.6], [0, 13], [0, 5], [-5, 3]); await key("KeyQ"); ck("没有叶笛：Q 还是原来那句", "叶" not in await say(), await say()); await q()
        # ---- 花瓣路那一段：三根竹管都开了 ----
        await jump(5, {"shards": [0], "notes": [2, 4]}); await E("__T.who('oudi')"); await go([0, -8.6], [7.2, -11.2]); await key("KeyE"); s = await E(S); ck("湖边的音符石", 0 in s["notes"], [s, await loc()]); await q()
        await go([6, -6.5], [7.5, -4], [12, -5], [21.6, -5.6]); await key("KeyE"); s = await E(S); ck("右边树林的音符石", 6 in s["notes"], [s, await loc()]); await q()
        await go([12, -5], [7, 0], [6, 4], [-6, 5], [-9.4, 5.2], [-21.5, 5.6]); await key("KeyE"); s = await E(S); ck("左边树林的音符石", 1 in s["notes"], [s, await loc()]); await q()
        await go([-16, 5.4], [-15.4, -2], [-17.6, -5.2]); await key("KeyE"); t = await E("__T.txt()"); ck("挑叶子的面板", "哪一片叶子能吹响" in t, t); await shot("s03_leaf"); r = [await E(f"__T.click('l{i}')") for i in (0, 0, 1)]; t = await E("__T.txt()"); ck("挑错：告诉你为什么不响，还能再挑", r == ["ok", "disabled:l0", "ok"] and "吹不动" in t, [r, t]); await shot("s04_leaf2"); await E("__T.click('l2')"); await shot("s05_leaf3"); await E("__T.click('go')"); s = await E(S); ck("做成叶笛", s["flute"] and not await E("__T.P().panelOpen"), s); await q()
        n0 = await E("__T.P().snd.log.filter(x=>x==='flute').length"); await key("KeyQ"); ck("按 Q 吹叶笛", await E("__T.P().snd.log.filter(x=>x==='flute').length") == n0 + 1); await shot("s06_flute"); await key("KeyQ"); await key("KeyQ"); await E("__T.step(12)"); await q(); ck("小兽跟着叶笛跳", await E("__T.P().s.side.seen.includes('dance')"), await E(S))
        # ---- 镜子背面、小岛二的音符石 ----
        await jump(7, {"shards": [0], "notes": [0, 1, 2, 4, 6], "flute": True}); await E("__T.who('paipai')"); ck("大鼓肚兽还没安静：小岛二的石头不出来", not await E("__T.P().side.noteOn(3)"))
        await jump(8, {"shards": [0], "notes": [0, 1, 2, 4, 6], "flute": True}); await E("__T.who('paipai')"); await go([-10.6, -46.8]); await key("KeyE"); s = await E(S); ck("小岛二的音符石", 3 in s["notes"], [s, await loc()]); await q(); await E("__T.P().place('paipai',[9.6,-33.4])"); await go([8.0, -36.0]); s = await E(S); ck("镜子背面的碎片", 1 in s["shards"], [s, await loc()]); await shot("s07_mirror"); await q()
        # ---- 任务卡、按 H 指路、踢花瓣、吹叶笛的动作（用户 12-27 14:42 要的） ----
        await jump(11, {"shards": [0], "notes": [2], "flute": True, "seen": ["dance", "echo", "n0"]}); await E("__T.who('beibei')"); await E("__T.step(5)"); t = await E("(t=>[t.title,...t.list.map(l=>l.text)].join('|'))(__T.P().side.task())"); ck("任务卡写还剩几样", "樱花林的秘密" in t and "1/4" in t and "1/7" in t, t); await q(); await key("KeyH"); ck("按 H 说最近的一样在哪", "有一块" in await say(), await say()); await q()
        ck("音符石在发光", await E("(()=>{const m=__T.P().root.getObjectByName('ch5_noteglow');return !!m&&m.visible&&[...m.geometry.attributes.aK.array].filter((v,i)=>i%2==0&&v>.5).length===6})()"))
        r = await E("(()=>{const S=__T.P().art&&__T.P().art.world&&__T.P().art.world.sak; if(!S) return null; let bad=0; for(let z=54;z>-92;z-=.7) for(let x=-26;x<26;x+=.7){const v=S.coverAt(x,z); if(!(v>=0&&v<=1)) bad++} return [bad, S.coverAt(0,4), S.coverAt(-9,18)]})()"); ck("花瓣厚薄：空路是 0，树下厚", r is None or (r[0] == 0 and r[1] < .05 and r[2] > .4), r)
        await key("KeyQ"); await E("window.__qhdNoRender=false; __T.step(12,1/30); window.__qhdNoRender=true"); ck("吹叶笛：叶子举在嘴边", await E("(()=>{const S=__T.P().side,a=__qhd.game.leader,b=S.blade.position,p=__T.P().local(a);return !S.handled||(S.blade.visible&&b.y-p.y>a.def.height*.45&&b.y-p.y<a.def.height*.95)})()"), await E("[__T.P().side.handled,__T.P().side.blade.visible,__T.P().side.blade.position.y]")); await q()
        # ---- 花开以后：窝 ----
        await jump(11, {"shards": [0, 1], "notes": [0, 1, 2, 3, 4, 6], "flute": True, "seen": ["dance", "echo", "n0"]}); await E("__T.who('beibei')"); await go([11.6, -68.4], [12, -69]); await key("KeyE"); s = await E(S); ck("七块音符石找齐", len(s["notes"]) == 7, [s, await loc()]); await q()
        await go([4, -66.6], [-6, -66.6], [-8.4, -70.4], [-9.6, -76.6]); await E("__T.step(8)"); ck("发现窝", "nest" in (await E(S))["seen"], [await E(S), await loc()]); await shot("s08_nest"); await q()
        await go([-10, -81.6]); await key("KeyE"); ck("妈妈在：过不去", "妈妈守着窝" in await say(), await say()); await q(); await E("__T.who('oudi')"); await go([-10, -81.4]); await key("KeyE"); ck("脚步响的人不行", "脚步太响" in await say(), await say()); await q()
        await go([-9, -75], [-6, -67], [-0.6, -68.2]); await key("KeyE"); ck("敲鼓要涵涵", "换涵涵来敲" in await say(), await say()); await q(); await E("__T.who('hanhan')"); await go([-0.2, -68.6]); await key("KeyE"); ck("涵涵敲鼓，妈妈去跳舞，自动换派派", await E("__T.P().side.on") and await E("__qhd.game.active") == "paipai", await E("__T.st()")); await E("__T.step(60)"); ck("妈妈跳起来了", await E("__T.P().side.mom.mode") == "dance", await E("__T.P().side.mom.at")); await shot("s09_drum"); await q()
        await go([-6, -67], [-9, -75], [-7.4, -80.2]); await key("KeyE"); await E("__T.step(15)"); ck("派派放哨，换北北", await E("__T.P().side.watch") and await E("__qhd.game.active") == "beibei", await E("__T.st()")); await q()
        await E("__T.P().place('beibei',[-7.9,-75.8])"); await go([-8.2, -76.9]); r = await E("(()=>{const P=__T.P(),S=P.side; let t=0; __qhdTestWish={x:-.1,z:-1}; while(S.fails<1&&t<30){__T.step(1,.05);t+=.05} __qhdTestWish=null; return [S.fails,+t.toFixed(1)]})()"); await E("__T.step(20)"); p = await loc(); ck("宝宝抬头还在走：送回起点，不罚", r[0] == 1 and p[2] > -77, [r, p]); await shot("s10_caught"); await q()
        r = await E("(()=>{const P=__T.P(),S=P.side,O=__T.O(),g=__qhd.game; let t=0; while(t<80&&P.dist([-10.6,-83.2])>1.95){ const p=g.leader.pos,dx=O.x-10.4-p.x,dz=O.z-83.2-p.z,d=Math.hypot(dx,dz); __qhdTestWish=S.phase==='sleep'?{x:dx/d,z:dz/d}:null; __T.step(1,.05); t+=.05 } __qhdTestWish=null; return [S.fails,+t.toFixed(1),P.dist([-10.6,-83.2])]})()"); ck("听派派的：喊停就停，走到窝边", r[0] == 1 and r[2] < 2.05, r); await shot("s11_near"); await E("__T.hold('KeyE',1.1)"); await shot("s12_swap"); await E("__T.hold('KeyE',2.4)"); s = await E(S); ck("用花瓣团换到碎片", 2 in s["shards"], [s, await E("__T.st()")]); await E("__T.step(130)"); await q(); ck("妈妈回来，岗位都撤了", await E("__T.P().posts.size===0 && __T.P().side.mom.mode==='calm' && !__T.P().holdBack.has('oudi')"), [await E("__T.P().side.mom.mode"), await E("[...__T.P().posts.keys()]")])
        # ---- 走出一首歌 ----
        await jump(11, {"shards": [0, 1, 2], "notes": [0, 1, 2, 3, 4, 5, 6], "flute": True, "seen": ["dance", "echo", "n0", "nest"]}); await E("__T.who('beibei')"); await E("['beibei','hanhan','oudi','paipai'].forEach((id,i)=>__T.P().place(id,[-1+i*.8,7.4]))"); await E("__T.step(3)"); await go([0, 3.4]); await key("KeyE"); await E("__T.step(60)"); s = await E(S); ck("七块石头摆进小坑", s["laid"] and not await E("__T.P().busy"), s); await shot("s13_arc"); await q()
        A = await E("[0,1,2,3,4,5,6].map(i=>{const a=Math.PI*(1-i/6);return [Math.cos(a)*3.05,-1+Math.sin(a)*3.05]})")
        await go(A[3], [A[3][0], A[3][1] + 1]); s = await E(S); ck("先踩中间的：只响，不算", s["step"] == 0, s); await go([-4.6, 1.6], A[0], A[1]); s = await E(S); ck("从最大的开始，一步一块", s["step"] == 2, [s, await loc()]); await go([-3.6, 3.4], [2.4, 4.4], A[4], [2.2, 3.2]); s = await E(S); ck("踩乱了：重新走，不罚", s["step"] == 0, s); await q()
        await go([-4.6, 1.8], A[0]); await go(*A[1:]); s = await E(S); ck("走完七块：森林之歌", s["sang"], [s, await loc()]); await E("__T.step(30)"); await shot("s14_song"); await E("__T.idle()"); await shot("s15_rise"); await q(); await go([1.4, 1], [0.4, -0.6]); s = await E(S); ck("沙圈中间的第四块碎片", len(s["shards"]) == 4, [s, await loc()]); await q()
        # ---- 石头琴自由弹 ----
        await E("__T.P().place('beibei',[3.6,-68.6])"); await E("__T.step(3)"); await key("KeyE"); t = await E("__T.txt()"); ck("自由弹面板，三首歌都在", all(x in t for x in ("小星星", "樱花", "森林之歌")), t); await shot("s16_harp"); await key("KeyA"); await key("KeyL")
        for k in range(3):
            if not await E("__T.P().panelOpen"): await key("KeyE")
            await E(f"__T.click('g{k}')"); n = await E(f"(()=>{{const e=[...document.querySelectorAll('#ch5panel .c5n')].length; return e}})()"); seq = [[0,0,4,4,5,5,4,3,3,2,2,1,1,0],[3,3,4,3,3,4,3,4,5,4,3,4,3,2],[5,4,3,2,3,4,2,1,0,2,3,4,5,3,4,2]][k]
            if k == 0: await key("KeyL"); ck("按错：只响，不算", await E("document.querySelectorAll('#ch5panel .c5n.ok').length") == 0)
            for j, i in enumerate(seq):
                await key("Key" + "ASDJKL"[i], 1)
                if k == 2 and j == 7: await shot("s17_song")
            await asyncio.sleep(1.0); await E("__T.step(3)"); s = await E(S); ck(f"弹完第 {k+1} 首", k in s["songs"] and n == len(seq) and not await E("__T.P().panelOpen"), [s, n]); await q()
        ck("全找到了", "all" in (await E(S))["seen"], await E(S)); await key("KeyN"); await E("__T.click('p3')"); t = await E("__T.txt()"); ck("笔记：樱花林的秘密", "4/4" in t and "7/7" in t and "森林之歌" in t, t); await shot("s18_notes"); await E("__T.click('close')")
        await reenter(True); s = await E(S); ck("退出再进：支线都还在", len(s["shards"]) == 4 and s["sang"] and len(s["songs"]) == 3, s); ck("石头还在小坑里", await E("Math.abs(__T.P().side.stones[0].g.position.x+3.05)<.01"))
        await E("__T.P().place('beibei',[11.5,-81.8])"); await go([12.9, -83.1]); await E("__T.step(4)"); ck("做完支线照样能去结尾", await E("__T.P().s.stage==='done'"), await E("__T.st()")); await shot("s19_end")
        ck("没有找不到的声音", await E("__T.P().snd.missing") == [], await E("__T.P().snd.missing")); miss = await E("(window.__qhdLines&&__qhdLines.missing)||null"); print("漏配:", miss)
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); ck("离开第五章", await E("!__qhd.game.ch5Play"))
        await b.close()
    bad = [c for c in R["checks"] if not c[1]]; ck_n = len(R["checks"]); json.dump(R, open(f"{OUT}/result.json", "w"), ensure_ascii=False, indent=1); print(f"{ck_n-len(bad)}/{ck_n}", "报错", R["errors"][:4])
asyncio.run(main())
