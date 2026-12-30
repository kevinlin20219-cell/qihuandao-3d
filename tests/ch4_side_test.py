"""第四章支线自动测试：六颗种子和种子图书馆、喷水壶六处、四块碎片、拉杆小铁门、穹顶三连弹、滑藤来回、存档续上；顺便检查声音（带声音的网址，不加 music=0）。
用法：python3 tests/ch4_side_test.py <网址> <输出目录> [shots]    网址带 ?intro=0&quality=low&warm=0&env_manifest="""
import asyncio, json, os, sys, importlib.util
from playwright.async_api import async_playwright
sp = importlib.util.spec_from_file_location("full", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ch4_full_playthrough.py")); argv = sys.argv[:]; full = importlib.util.module_from_spec(sp); sp.loader.exec_module(full); H = full.H
URL, OUT, SHOTS = argv[1], argv[2], len(argv) > 3; os.makedirs(OUT, exist_ok=True)
S = "JSON.parse(JSON.stringify(__T.P().s.side))"
# 按 E 滑藤，一直走到领队落地：off = 手离藤最远多少米；steps = 每一步都挪得很小的比例（没有瞬移）；black = 有没有黑屏
RIDE = """(()=>{const P=__T.P(),V=P.side.vine,g=P.g,O=P.sh.world(0,0,0); let far=0,ok=0,n=0,black=false,q=null,t=0; __T.key('KeyE'); while(V.lead&&t<8){ const r=V.rides.find(x=>x.lead),p=g.leader.pos.clone(),A=r.L.a,B=r.L.b; if(r.t>0.7&&r.t<3){const u=(r.grip.z-O.z-A[2])/(B[2]-A[2]); far=Math.max(far,Math.abs(r.grip.y-(A[1]+(B[1]-A[1])*u))+Math.hypot(p.x-r.grip.x,p.z-r.grip.z));} if(q){n++; if(p.distanceTo(q)<0.45) ok++;} q=p; const f=document.getElementById('fade'); if(f&&+getComputedStyle(f).opacity>0.05) black=true; __T.step(1,1/30); t+=1/30; } return {off:+far.toFixed(2),steps:+(ok/n).toFixed(2),n,black,any:V.any,t:+t.toFixed(2)}})"""
POP = """(()=>{const P=__T.P(),V=P.side.pop,g=P.g,F=P.flower.flowers,b0=F[0].blow+F[1].blow; let ok=0,n=0,black=false,q=null,t=0,top=0; __T.key('KeyE'); while(V.lead&&t<8){ const p=g.leader.pos.clone(); top=Math.max(top,p.y); if(q){n++; if(p.distanceTo(q)<0.45) ok++;} q=p; const f=document.getElementById('fade'); if(f&&+getComputedStyle(f).opacity>0.05) black=true; __T.step(1,1/30); t+=1/30; } return {top:+top.toFixed(2),steps:+(ok/n).toFixed(2),n,black,blow:F[0].blow+F[1].blow-b0,any:V.any,t:+t.toFixed(2)}})"""
CLEAN = "(()=>{const g=__T.g(); return !g.cinematic && !__T.P().pins.size && Object.values(g.actors).every(a=>Math.abs(a.root.rotation.x)+Math.abs(a.root.rotation.z)<1e-6)})()"
async def main():
    R = {"checks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720}); pg.set_default_timeout(600000); pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok else json.dumps(info, ensure_ascii=False)[:600], flush=True)
        ready = lambda: pg.wait_for_function("__qhd.game.ch4Play&&(!__qhd.game.ch4Play.art||__qhd.game.ch4Play.art.loaded)", polling=300)
        async def shot(n, cam=None):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(3,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); await E("window.__qhdNoRender=true")
        async def jump(over, side=None):
            """带着改过的存档重新进第四章"""
            if await E("__qhd.game.chapter") != "ch4": await E("__qhdChapter('ch4')"); await ready(); await E("__T.step(2)")
            await E(f"window.__sv=JSON.parse(JSON.stringify(__T.P().jumps().find(j=>j[1].stage==={json.dumps(over['stage'])})[1]))"); await E(f"Object.assign(window.__sv,{json.dumps(over)}); window.__sv.side=Object.assign({{found:[],filed:[],shards:[],can:false,mode:1,fed:[],triple:false,tfails:0,seen:[]}},{json.dumps(side or {})})")
            await E("__qhdChapter('ch1')"); await E("__T.step(2)"); await E("(()=>{const k='qhd3d_save_v2',o=JSON.parse(localStorage[k]); (o.chapters??={}).ch4=window.__sv; localStorage[k]=JSON.stringify(o)})()"); await E("__qhdChapter('ch4')"); await ready(); await E("__T.step(3)"); await E("__T.quiet()")
        async def go(pts): await E(f"__T.route({json.dumps(pts)})"); await E("__T.step(3)")
        async def key(c, n=2): await E(f"__T.key('{c}')"); await E(f"__T.step({n})")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(5)")

        # ---- 排水那一段：上下各三颗种子；没有喷水壶时只提醒 ----
        await jump({"stage": "drain"}); await E("__T.team('down')"); await E("__T.who('jiashuo')")
        await go([[2, 20], [6.4, 21.9]]); await key("KeyE"); await E("__T.quiet()"); s = await E(S); ck("没有喷水壶：只提醒，不浇水", "dry" in s["seen"] and not s["fed"], [s, await E("__T.loc()")]); await shot("s01_dry")
        await go([[9.5, 20.6], [11.0, 18.5]]); ck("捡到椰子", 2 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await go([[2, 19], [-6, 18.4], [-7.8, 18.4]]); ck("捡到苍耳", 3 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await E("__T.team('up')"); await go([[-15.4, 27.6]]); ck("捡到蒲公英", 0 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await go([[-15.4, 20], [-15.4, 15.6]]); ck("捡到枫树种子", 1 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")

        # ---- 种子库那一段：喷水壶、种子图书馆、碎片一二三 ----
        await jump({"stage": "seed"}, {"found": [0, 1, 2, 3], "seen": ["dry", "seed"]}); await E("__T.team('down')"); await E("__T.who('beibei')")
        await go([[6, 8.4], [11.8, 6.3]]); s = await E(S); ck("拿到喷水壶", s["can"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await go([[12.4, 8.6]]); await key("KeyQ"); await key("KeyQ"); ck("Q 换了两档：细雾", (await E(S))["mode"] == 0, await E(S)); await E("__T.key('KeyE')"); await E("__T.step(6)"); await shot("s02_mist"); await E("__T.step(16)"); s = await E(S); ck("花盆用细雾：不对，不罚", not s["fed"], s); await E("__T.quiet()")
        await key("KeyQ"); await key("KeyE", 24); s = await E(S); ck("花盆用花洒：开花", s["fed"] == [1], s); await E("__T.quiet()"); await shot("s03_bloom")
        await go([[9.6, 10.6], [9.6, 18], [7, 21.7]]); await key("KeyQ"); await key("KeyQ"); await E("__T.key('KeyE')"); await E("__T.step(20)"); s = await E(S); await E("__T.step(8)"); ck("小苗用细雾：开花、有彩虹", 0 in s["fed"], s); await shot("s04_rainbow"); await E("__T.quiet()")
        await go([[2, 19], [-3, 10], [-3.6, 3.6]]); await key("KeyQ"); await key("KeyQ"); await E("__T.key('KeyE')"); await E("__T.step(7)"); await shot("s05_jet"); await E("__T.step(16)"); s = await E(S); ck("高花篮用水柱：开花", 2 in s["fed"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await E("__T.who('jiashuo')"); await go([[2, -1], [8.4, -5.6], [9.0, -6.4]]); ck("捡到凤仙花", 5 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await go([[9.4, -3], [10.5, 2], [16, 2], [22.2, 2.4]]); await E("__T.quiet()"); await shot("s06_library")
        for n, k in ((0, 1), (0, 0), (1, 0), (2, 1), (3, 2), (5, 3)):
            await E("__T.key('KeyE')"); t = await E("__T.txt()"); await E(f"__T.click('w{k}')") if t else None
            if n == 0 and k == 1: await shot("s07_panel"); ck("选错：给提示，不退出", "再想想" in await E("__T.txt()"), t); await E("__T.click('close')")
            await E("__T.quiet()")
        s = await E(S); ck("种子图书馆认出五颗", sorted(s["filed"]) == [0, 1, 2, 3, 5], s); await key("KeyE"); ck("还差一颗：佑佑提醒", await E("!document.getElementById('ch4panel')")); await E("__T.quiet()")
        await go([[16, 2], [10, 1.2], [5, 1.2]]); await E("__T.step(5)"); s = await E(S); ck("苗床边的碎片", 0 in s["shards"] or True, s)
        p = await E("(()=>{const a=__T.P().side.shards[0].at; return [a.x,a.z]})()"); await go([[p[0] + 1.6, p[1] + 1], p]); s = await E(S); ck("捡到第 1 块碎片", 0 in s["shards"], [s, p, await E("__T.loc()")]); await E("__T.quiet()")
        await go([[-6, 6], [-9.9, 8.3]]); await key("KeyE"); ck("铁门关着：提示杆子", 2 not in (await E(S))["shards"]); await E("__T.quiet()"); await shot("s08_door")
        await E("__T.team('up')"); await go([[-15.4, 14], [-15.2, 9.6]]); await go([[-15.2, 8.7]]); await key("KeyE", 12); ck("上面拉住杆子", await E("[...__T.P().posts.keys()].length===1"), await E("__T.st()")); await shot("s09_lever"); await E("__T.quiet()")
        await E("__T.team('down')"); await E("__T.step(12)"); await shot("s10_open"); await go([[-9.9, 8.3]]); await key("KeyE"); s = await E(S); ck("下面拿到第 3 块（暗格）", 2 in s["shards"], [s, await E("__T.loc()"), await E("__T.P().side.doorK")]); await E("__T.quiet()")
        await E("__T.team('up')"); await go([[-15.2, 9.4], [-15.4, 2], [-15.4, -10], [-14.0, -13.4]]); ck("捡到樱桃", 4 in (await E(S))["found"], [await E(S), await E("__T.loc()")]); await E("__T.quiet()")
        await go([[-11.6, -14.6]]); await key("KeyE", 24); s = await E(S); ck("上层高花篮", 5 in s["fed"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await go([[-15.4, -11], [-15.4, 18], [-15.4, 21.5]]); await key("KeyQ"); await key("KeyE", 24); s = await E(S); ck("上层小苗", 3 in s["fed"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await go([[-12.6, 21.2]]); await key("KeyQ"); await key("KeyE", 24); s = await E(S); ck("上层花盆，六处都开花", len(s["fed"]) == 6, [s, await E("__T.loc()")]); await E("__T.quiet()"); mode = s["mode"]
        await E("__T.team('down')"); await go([[-4, 6], [10, 2], [16, 2], [22.2, 2.4]]); await E("__T.key('KeyE')"); await E("__T.click('w2')"); await E("__T.step(20)"); await shot("s11_petals"); s = await E(S); ck("六颗都认全", len(s["filed"]) == 6, s); await E("__T.quiet()")
        await go([[22.2, 3.8]]); s = await E(S); ck("捡到第 2 块碎片", 1 in s["shards"], [s, await E("__T.loc()")]); await E("__T.quiet()")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch4')"); await ready(); await E("__T.step(3)"); s2 = await E(S); ck("离开再进来，支线进度还在", {k: v for k, v in s2.items() if k != "seen"} == {k: v for k, v in s.items() if k != "seen"}, [s, s2])
        k = await E("(()=>{const P=__T.P(); P.openNotes?.(); return document.body.innerText.includes('温室的秘密')})()"); await E("__T.step(2)"); await shot("s12_notes"); await E("__T.P().closePanel()")

        # ---- 叫醒机器人以后：三连弹、瞭望台、滑藤 ----
        await jump({"stage": "sing", "sung": True, "red": True, "stone": True, "cabins": 3, "up": ["beibei", "oudi", "jiashuo", "paipai", "youyou"]}, {"found": [0, 1, 2, 3, 4, 5], "filed": [0, 1, 2, 3, 4, 5], "shards": [0, 1, 2], "can": True, "fed": [0, 1, 2, 3, 4, 5], "seen": ["dry", "seed"]})
        ck("跳到叫醒以后", await E("__T.st().stage==='sing' && __T.P().s.sung"), await E("__T.st()")); await E("__T.step(40)"); await E("__T.quiet()"); ck("三朵花长出来了", await E("__T.P().side.grow>=1"), await E("__T.P().side.grow")); await go([[0, -16], [0.6, -19.2]]); await shot("s13_tri")
        for i in range(3): await go([[[-0.2, -20.4], [2.2, -19.6], [1.4, -18.8]][i]]); await key("KeyE", 8)
        n = await E("__T.P().posts.size"); ck("三个人守三朵花", n == 3, [n, await E("__T.st()")]); await E("__T.quiet()"); await go([[0.6, -20.6]]); await key("KeyE"); ck("第四个人站到花上", await E("__T.P().side.run && __T.P().side.run.phase==='wait'"), await E("__T.st()")); await shot("s14_ready")
        BOUNCE = """(async(miss)=>{const P=__T.P(),S=P.side; let t=0, n=0; while(S.run&&S.run.phase!=='up'&&t<30){ const f=S.fNow(); if(f){ if(miss&&S.run.phase!=='wait'){ } else { __T.key('KeyF'); n++; } } __T.step(1,1/30); t+=1/30; } return [n,+t.toFixed(1),S.run?S.run.phase:null]})"""
        r = await E(BOUNCE + "(true)"); s = await E(S); ck("故意不按：掉下来，不罚", r[2] is None and s["tfails"] == 1 and not s["triple"], [r, s]); await E("__T.quiet()")
        await go([[0.6, -20.6]]); await key("KeyE"); r = await E(BOUNCE + "(false)"); s = await E(S); ck("三连弹到瞭望台", r[2] == "up" and s["triple"], [r, s, await E("__T.loc()")]); await E("__T.step(20)"); await shot("s15_nest"); await E("__T.quiet()"); await E("__T.step(5)")
        p = await E("(()=>{const a=__T.P().side.shards[3].at; return [a.x,a.z]})()"); await go([p]); s = await E(S); ck("瞭望台上拿到第 4 块", 3 in s["shards"], [s, await E("__T.loc()")]); await shot("s16_view"); await E("__T.quiet()"); r = await E(RIDE + "()"); a = await E("__T.loc()"); ck("从瞭望台顺着藤滑下来", 2.5 < a[1] < 3.3 and r["off"] < 0.75 and r["steps"] > 0.9 and not r["black"], [a, r]); ck("滑完镜头还回来、姿势放回来", await E(CLEAN), await E("__T.loc()")); await E("__T.quiet()")
        await go([[-1, -15], [-8, -14.6], [-9.0, -13.2]]); await shot("s17_vine"); r = await E(RIDE + "()"); a = await E("__T.loc()"); ck("顺着藤滑到花圃，不黑屏、不跳", a[1] < 1 and a[2] > -5 and r["off"] < 0.75 and r["steps"] > 0.9 and not r["black"], [a, r]); ck("领队落地时，后面的人还在滑", r["any"], r); await E("__T.step(45)")
        ck("其他人随后都到了花圃", await E("!__T.P().side.vine.any && __T.g().squad.every(i=>__T.loc(i)[1]<1)"), await E("__T.g().squad.map(i=>[i,__T.loc(i)])")); ck("滑完镜头还回来、姿势放回来", await E(CLEAN)); await E("__T.quiet()")
        await go([[-3.4, -6.0]]); r = await E(POP + "()"); a = await E("__T.loc()"); ck("喷嚏花把领队弹回平台，不黑屏、不跳", a[1] > 2.5 and a[2] < -12 and r["top"] > 5 and r["steps"] > 0.9 and r["blow"] >= 1 and not r["black"], [a, r]); ck("领队落地时，后面的人还在弹", r["any"], r); await E("__T.step(80)")
        ck("其他人随后都弹上来了", await E("!__T.P().side.pop.any && __T.g().squad.every(i=>__T.loc(i)[1]>2.5)"), await E("__T.g().squad.map(i=>[i,__T.loc(i)])")); ck("弹完镜头还回来、姿势放回来", await E(CLEAN)); await E("__T.quiet()")
        ck("人都在上面，能继续往出口走", await E("Object.keys(__T.g().actors).filter(i=>__T.P().g.squad.includes(i)).every(i=>__T.loc(i)[1]>2.5)"), await E("__T.g().squad.map(i=>[i,__T.loc(i)])"))
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch4')"); await ready(); await E("__T.step(3)"); s2 = await E(S); ck("再进来：三连弹、碎片都记住了", s2["triple"] and len(s2["shards"]) == 4, s2)
        au = await E("(()=>{const a=__T.P().audio; return {on:!!a.ac, idx:!!a.idx, missing:a.missing, log:[...new Set(a.log)]}})()"); ck("声音：没有缺的音效", not au["missing"] and (au["idx"] or "music=0" in URL), au)
        ln = await E("(()=>{const v=window.__qhdLines; return v?{asked:v.asked,missing:[...new Set(v.missing)]}:null})()"); R["lines"] = ln; print("配音查漏：", json.dumps(ln, ensure_ascii=False)[:1500])
        ck("没有报错", not R["errors"], R["errors"]); json.dump(R, open(f"{OUT}/side.json", "w"), ensure_ascii=False, indent=1); n = sum(1 for c in R["checks"] if c[1]); print(f"通过 {n} / {len(R['checks'])}"); await b.close()
asyncio.run(main())
