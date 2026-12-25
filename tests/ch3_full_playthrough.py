"""第三章整章自动通关：像孩子一样走路、按键、点面板，从营火玩到星光路尽头。
途中故意犯错（没网先捉虫、踩空、换错人、实验选错、座位排歪、停桨早按 / 不按、迷宫走死路、先点错灯、传球早按 / 不按），确认都不惩罚、不卡死。
同时检查：中途离开再进能接上、离开后碰撞体和角色全部释放、提示会升级、第一二章存档不受影响。
用法：python3 tests/ch3_full_playthrough.py <网址> <输出目录> [shots]    网址带 ?intro=0&quality=low&warm=0&env_manifest=&music=0"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL, OUT = sys.argv[1], sys.argv[2]; SHOTS = len(sys.argv) > 3; os.makedirs(OUT, exist_ok=True)
H = r"""
window.__T = {
  g(){ return __qhd.game }, P(){ return __qhd.game.ch3Play }, O(){ return __qhd.game.ch3.world(0,0,0) },
  loc(id){ const O=this.O(), p=(id?this.g().actors[id]:this.g().leader).pos; return [+(p.x-O.x).toFixed(2), +p.y.toFixed(2), +(p.z-O.z).toFixed(2)] },
  step(n=1,dt=0.1){ window.__qhdFixedDt=dt; for(let i=0;i<n;i++) __qhdStep(); window.__qhdFixedDt=1/30; },
  key(c){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(1,1/30); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1,1/30); },
  hold(c,t){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(Math.ceil(t*10)); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1); },
  walk(x,z,maxT=40,near=0.4){ const O=this.O(); let t=0; while(t<maxT){ const p=this.g().leader.pos, dx=O.x+x-p.x, dz=O.z+z-p.z, d=Math.hypot(dx,dz); if(d<near) break; window.__qhdTestWish={x:dx/d,z:dz/d}; this.step(1,0.05); t+=0.05; } window.__qhdTestWish=null; this.step(2,0.1); return +t.toFixed(1); },
  route(ps){ let t=0; for(const [x,z] of ps) t+=this.walk(x,z); return +t.toFixed(1); },
  who(id){ const i=this.g().squad.indexOf(id); if(i<0) return 'no-'+id; this.key('Digit'+(i+1)); return this.g().active; },
  click(a){ const b=document.querySelector(`#ch3panel button[data-a="${a}"]`); if(!b) return 'none:'+a; if(b.disabled) return 'disabled:'+a; b.click(); this.step(1); return 'ok'; },
  txt(){ const p=document.getElementById('ch3panel'); return p?p.innerText.replace(/\s+/g,' '):'' },
  quiet(max=80){ let t=0; while(this.g().ui.busy()&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  keys(){ this.step(1,1/30); return document.getElementById('keys').innerText.replace(/\s+/g,' ') },
  st(){ const P=this.P(); if(!P) return null; const s=P.s; return {stage:s.stage, step:P.part().step(), active:this.g().active, squad:this.g().squad.join(), at:this.loc(), segs:s.segs, fails:s.fails, relaxed:s.relaxed, gears:s.gears, leaves:s.leaves.join(), time:+s.time.toFixed(1), hint:P.lastHint, say:document.getElementById('say').hidden?'':document.getElementById('say').innerText.replace(/\s+/g,' '), obj:document.getElementById('objective').innerText.replace(/\s+/g,' ')} },
};"""
async def main():
    R = {"checks": [], "marks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info"])
        pg = await b.new_page(viewport={"width": int(os.environ.get("W",960)), "height": int(os.environ.get("H",540))}); pg.set_default_timeout(600000)
        pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached")
        await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok and info is None else json.dumps(info, ensure_ascii=False)[:400], flush=True)
        async def mark(n):
            s = await E("__T.st()"); R["marks"].append([n, s["time"]]); print(f"-- {n} {s['time']}s", flush=True)
        AU = {"log": set(), "sfx": set(), "line": set()}
        async def aud():   # 声音：收集放过的音效和曲子、缺的音效、没有配音的台词（网址不带 music=0 时才有）
            a = await E("(()=>{const P=__T.P(), a=P&&P.audio, v=window.__qhdLines; return {log:a?[...new Set(a.log)]:[], sfx:a?a.missing:[], line:v?[...new Set(v.missing)]:[], own:!!window.__qhdOwnMusic, voice:!!v, asked:v?v.asked:0}})()")
            AU["log"] |= set(a["log"]); AU["sfx"] |= set(a["sfx"]); AU["line"] |= set(a["line"]); AU["voice"] = a["voice"]; AU["asked"] = a["asked"]
        async def shot(n):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(3,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); await E("window.__qhdNoRender=true")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(30)")
        base = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length})")
        await E("__qhdChapter('ch3')"); await pg.wait_for_function("!__qhd.game.ch3Play?.art||__qhd.game.ch3Play.art.ready",polling=300); await E("__T.step(3)"); s = await E("__T.st()"); ck("进入第三章", s and s["stage"] == "lantern", s); await shot("01_camp")

        k = await E("__T.keys()"); ck("左下角按键提示在", "走" in k and "换人" in k and await E("!!document.querySelector('#ch3hud')?.textContent.includes('提示')"), k)
        # ---- 萤火灯 ----
        await E("__T.walk(-7.2,34.5)"); await E("__T.key('KeyE')"); ck("没网捉不到，只提示", await E("__T.P().s.flies.length===0"), None)
        t = await E("(()=>{const z=__T.walk(0,26,12); return __T.loc()})()"); ck("灯没亮不能去湖边", t[2] > 28, t)
        await E("__T.walk(4.4,38.6)"); await E("__T.key('KeyE')"); ck("拿到瓶和网", await E("__T.P().s.kit"))
        for i, (x, z) in enumerate([(7.6, 35.3), (-2.6, 30.5), (-7.4, 34)]): await E(f"__T.walk({x},{z})"); await E("__T.key('KeyE')")
        s = await E("__T.st()"); ck("3 团萤火虫，进入下一段", s["stage"] == "meet", s); await mark("提灯亮了"); await E("__T.quiet()")
        k = await E("__T.keys()"); ck("过一会儿按键提示还在", "走" in k, k)
        # ---- 足球带路 ----
        await E("__T.walk(0.1,34.9)"); await shot("02_ball"); await E("__T.walk(1,33.8)"); await E("__T.key('KeyE')"); ck("看了纸条", await E("__T.P().s.note"))
        for _ in range(12):
            await E("(()=>{const p=__T.P().ball.pos; __T.walk(p.x-0.6,p.z+0.5,8,0.9); __T.step(10)})()")
            if await E("__T.g().squad.includes('oudi')"): break
        s = await E("__T.st()"); ck("跟着球找到欧弟", "oudi" in s["squad"], s); await shot("03_oudi"); await E("__T.quiet()")
        await E("__T.route([[10,23],[-8,22.5],[-13,20.4]])"); await E("__T.who('tangtuan')"); await E("__T.key('KeyE')"); ck("够不着只提示", await E("__T.st().stage") == "meet")
        await E("__T.who('oudi')"); await E("__T.walk(-10,23)"); await E("__T.key('KeyQ')"); await E("__T.step(20)"); s = await E("__T.st()"); ck("欧弟踢开盖子", s["stage"] == "leaf", s); await mark("水泵开了"); await E("__T.quiet()")
        # ---- 分队 ----
        await E("__T.key('KeyG')"); await E("__T.walk(-20,-10.6)"); await E("__T.walk(-20,-8,1.6)"); await E("__T.step(12)"); s = await E("__T.st()"); ck("没压泵就下去：回到岛上，不算失败", s["fails"] == 0 and s["at"][2] < -10 and s["at"][1] > -0.1, s)
        await E("__T.key('KeyG')"); await E("__T.who('hanhan')"); await E("__T.walk(-12.7,19.2)"); await E("__T.key('KeyE')"); await E("__T.who('tangtuan')"); await E("__T.walk(-15.3,19.2)"); await E("__T.key('KeyE')"); await E("__T.step(20)")
        ck("两个人都在压泵", await E("__T.P().posts.size===2 && !!__T.P().leaves.shift() && [...__T.P().posts].every(([id,p])=>__T.P().dist(p.at,__T.g().actors[id])<0.3)"), await E("[...__T.P().posts].map(([id,p])=>[id,p.at,__T.loc(id)])")); await shot("04_pump")
        await E("__T.key('KeyG')"); await E("__T.key('KeyQ')")
        # 中途存档：离开再回来
        await aud(); await E("__qhdChapter('ch1')"); await E("__T.step(3)"); mid = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, cp:__qhd.game.cp, sv:JSON.parse(localStorage.qhd3d_save_v2)})")
        ck("离开后碰撞体、角色全部释放", mid["c"] == base["c"] and mid["a"] == base["a"], {"base": base, "now": [mid["c"], mid["a"]]}); ck("第一章存档没动", mid["cp"] == "north" and mid["sv"]["chapters"]["ch1"]["cp"] == "north" and mid["sv"]["chapters"]["ch3"]["stage"] == "leaf")
        await E("__qhdChapter('ch3')"); await pg.wait_for_function("!__qhd.game.ch3Play?.art||__qhd.game.ch3Play.art.ready",polling=300); await E("__T.step(3)"); s = await E("__T.st()"); ck("再进第三章接上浮叶段", s["stage"] == "leaf" and s["fails"] == 0, s)
        await E("__T.who('tangtuan')"); await E("__T.walk(-15.3,19.2)"); await E("__T.key('KeyE')"); await E("__T.who('paipai')"); await E("__T.walk(-12.7,19.2)"); await E("__T.key('KeyE')"); await E("__T.step(20)"); await E("__T.key('KeyG')"); await E("__T.key('KeyQ')")
        # 故意晚走两次，第三次以后放宽
        for k in range(8):
            if await E("__T.P().s.relaxed"): break
            await E("__T.walk(-20,-10.7)"); await E("(()=>{let n=0; while(!(__T.P().leaves.leaves[0].y<-0.8)&&n++<200) __T.step(1);})()"); await E("__T.walk(-20,-8,1.6)"); await E("__T.step(12)")
        s = await E("__T.st()"); ck("湿脚 3 次后放宽", s["fails"] == 3 and s["relaxed"], s)
        for seg, (z0, z1) in enumerate([(-10.6, -0.7), (0.4, 9.9)]):
            for tries in range(6):
                await E(f"__T.walk(-20,{z0})"); await E("(()=>{let n=0; while(!__T.P().leaves.goodStart()&&n++<200) __T.step(1);})()")
                if seg == 0 and tries == 0: await shot("05_leaves")
                await E(f"__T.walk(-20,{z1},12)"); a = await E("__T.loc()")
                if a[2] > z1 - 0.6: break
            j = await E("__T.loc('jiashuo')"); await E(f"__T.walk(-19.7,{z1 + (0.05 if seg == 0 else 0.1)})"); await E("__T.key('KeyE')"); ck(f"第 {seg+1} 段走过并扣住（试了 {tries+1} 次）", await E(f"__T.P().s.segs==={seg+1}"), {"甲溯": j})
        s = await E("__T.st()"); ck("到码头，修连接扣", s["stage"] == "latch", s); await mark("兄弟俩到码头"); await E("__T.quiet()")
        await E("__T.who('jiashuo')"); await E("__T.walk(-19.4,10.6)"); await E("__T.hold('KeyE',1)"); ck("没人顶板子修不了", await E("__T.st().stage") == "latch")
        await E("__T.who('jiaxun')"); await E("__T.walk(-20.6,10.6)"); await E("__T.key('KeyE')"); await E("__T.who('jiashuo')"); await E("__T.walk(-19.4,10.7)"); await E("__T.step(14)"); await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE'})); __T.step(12)"); await shot("06_latch"); await E("dispatchEvent(new KeyboardEvent('keyup',{code:'KeyE'})); __T.step(2)"); await E("__T.hold('KeyE',3.4)"); s = await E("__T.st()"); ck("连接扣修好，会合", s["stage"] == "seat" and s["squad"].count(",") == 5, s); await mark("会合"); await E("__T.quiet()")
        # ---- 排座位 ----
        await E("__T.route([[0,21],[12,19],[14,16]])"); await E("__T.step(5)"); ck("道歉剧情开始", await E("__T.P().s.sorry")); await shot("07_sorry"); q = await E("__T.quiet()"); ck("道歉约 30–45 秒", 30 < q < 48, q)
        await E("__T.walk(14,11.4)"); await E("__T.key('KeyE')"); ck("没做实验不排座位", not await E("__T.P().panelOpen")); await E("__T.route([[14,17.5],[10,20.3],[8.2,20.4]])"); await E("__T.key('KeyE')"); r = []
        for a in ["g0", "t0"]: r.append(await E(f"__T.click('{a}')"))
        await shot("08_test1"); r.append(await E("__T.click('next')")); ck("只试一种不能下一步", r[-1].startswith("disabled"), r)
        for a in ["t2", "next", "next", "c0", "next", "c1"]: r.append(await E(f"__T.click('{a}')"))
        ck("实验一：选错再看一次，最后完成", await E("__T.P().s.balance.done") and all(x == "ok" for i, x in enumerate(r) if i != 2), r); await E("__T.quiet()")
        await E("__T.who('tangtuan')"); await E("__T.route([[12,19],[14,17],[14,11.4]])"); await E("__T.key('KeyE')"); k = await E("__T.keys()"); ck("只有涵涵能排座位，别人只提示换人", await E("!document.getElementById('ch3panel')") and "换涵涵" in await E("document.getElementById('objective').textContent") and "排座位" not in k, k); await E("__T.who('hanhan')"); await E("__T.walk(14,11.4)"); ck("换成涵涵就能排", "排座位" in await E("__T.keys()")); await E("__T.key('KeyE')"); r = []
        for a in ["p_tangtuan", "s_left", "p_paipai", "s_right", "p_hanhan", "s_front", "p_jiaxun", "s_back", "go"]: r.append(await E(f"__T.click('{a}')"))
        ck("排歪了不能出发，只提示", await E("__T.P().s.stage") == "seat" and "翻" in await E("__T.txt()"), [r, await E("__T.txt()")]); await shot("09_seats")
        for a in ["p_jiaxun", "s_front", "p_tangtuan", "s_back", "p_paipai", "s_left", "p_hanhan", "s_right"]: await E(f"__T.click('{a}')")
        ck("按大家的愿望坐，差 8 公斤以内", abs(await E("__T.P().boat.tilt()")) <= 8, await E("__T.P().s.seats")); await E("__T.click('go')"); s = await E("__T.st()"); ck("出发", s["stage"] == "cross", s); await mark("上船")
        # ---- 过湖：第一次早按，第二次不按，其余对 ----
        res = await E("""(()=>{ const B=__T.P().boat; let t=0, early=false, missed=false, pushes=0, last='', minGap=9; window.__qhdTestRow=true;
          while(B.riding && t<200){ const R=B.riding, tg=R.d>20&&R.d<26?-0.9:R.d>38&&R.d<44?0.9:0; window.__qhdTestSteer=Math.abs(tg-R.u)>0.1?Math.sign(tg-R.u):0;
            if(R.phase==='push'&&last!=='push') pushes++; last=R.phase;
            if(R.phase==='call'){ if(!early&&R.t>0.9){ early=true; __T.key('KeyF'); } else if(R.k===1&&!missed){ if(R.t>2.7) missed=true; } else if(R.t>=1.85) __T.key('KeyF'); }
            __T.step(1,0.1); t+=0.1; } window.__qhdTestRow=false; window.__qhdTestSteer=0; return {t:+t.toFixed(1),pushes,landed:!B.riding}; })()""") if not SHOTS else None
        if SHOTS:
            await E("(()=>{window.__qhdTestRow=true; const B=__T.P().boat; let n=0; while(B.riding&&B.riding.phase!=='call'&&n++<300) __T.step(1); __T.step(12)})()"); await shot("10_fish")
            res = await E("(()=>{const B=__T.P().boat; let t=0; while(B.riding&&t<200){const R=B.riding,tg=R.d>20&&R.d<26?-0.9:R.d>38&&R.d<44?0.9:0; window.__qhdTestSteer=Math.abs(tg-R.u)>0.1?Math.sign(tg-R.u):0; if(R.phase==='call'&&R.t>=1.85) __T.key('KeyF'); __T.step(1); t+=.1;} window.__qhdTestRow=false; window.__qhdTestSteer=0; return {t,landed:!B.riding,pushes:1}})()")
        s = await E("__T.st()"); ck("过湖上岸（早按、不按都能继续）", res["landed"] and res["pushes"] >= 1 and s["stage"] == "maze" and "jiaxun" in s["leaves"], [res, s]); await mark("到灯塔岛"); await E("__T.quiet()")
        # ---- 迷宫 ----
        await E("__T.who('hanhan')"); await E("__T.route([[8,-48],[8,-51.8]])"); await E("__T.key('KeyE')"); ck("涵涵看不懂图，只提示", not await E("__T.P().panelOpen")); await E("__T.who('jiaxun')"); await E("__T.walk(8,-51.8)"); await E("__T.key('KeyE')"); ck("甲寻看图", await E("__T.P().panelOpen"))
        for a in ["a0L", "a1L"]: await E(f"__T.click('{a}')")
        await shot("11_map"); await E("__T.click('in')"); C = "((c,r)=>[600+(c-6)*1.1,600+(r-5)*1.1])"
        go = lambda pts: E(f"(()=>{{const f={C}; for(const [c,r] of {json.dumps(pts)}){{const p=f(c,r); __T.walk(p[0],p[1],9,0.18);}} const l=__T.loc(); return [+((l[0]-600)/1.1+6).toFixed(1),+((l[2]-600)/1.1+5).toFixed(1)]}})()")
        await go([[5,7],[3,7],[1,7],[1,9]]); s = await E("__T.st()"); ck("走进死路只说退回来", "不通" in s["say"], s); await shot("12_maze")
        p = await go([[1,7],[7,7],[7,5]]); ck("转门没转：去不了第二处齿轮", p[1] > 6.2, p)
        await go([[7,7],[3,7],[3,5],[1,5],[1,3.4]]); await E("__T.hold('KeyE',2.4)"); ck("修好第一处齿轮", await E("__T.P().s.gears[0]"), await E("__T.st()"))
        await E("__T.key('KeyG')"); ck("G 换回甲寻改箭头", await E("__T.P().panelOpen")); await E("__T.click('a0R')"); await E("__T.click('in')"); p = await go([]); ck("甲溯还在原来的地方", abs(p[0]-1) < 1 and abs(p[1]-3) < 1, p)
        await go([[1,5],[3,5],[3,7]]); p = await go([[7,7],[9,7]]); ck("转门转过来，挡住右边", p[0] < 7.7, p)
        await go([[7,7],[7,5],[5,5],[5,3],[3.4,3]]); await E("__T.step(3)"); ck("没修完小门不开", await E("__T.st().stage") == "maze"); await go([[5,3],[5,5],[7,5],[11,5],[11,6.6]]); await E("__T.hold('KeyE',2.4)"); ck("修好第二处", await E("__T.P().s.gears[1]"))
        await go([[11,5],[7,5],[7,1],[1.4,1]]); await E("__T.hold('KeyE',2.4)"); ck("修好第三处", await E("__T.P().s.gears[2]"))
        await E("__T.P().maze.help()"); ck("第三级提示画的箭头对", await E("__T.P().s.arrows[3]==='L'")); await shot("12b_maze"); await E("(()=>{const P=__T.P(),f=%s; for(const [c,r] of [[7,1],[7,5],[5,5],[5,3],[3.2,3]]){ if(!P.maze.inside) break; const p=f(c,r); __T.walk(p[0],p[1],9,0.18);} })()" % C); s = await E("__T.st()"); ck("三处修好，从小门出来", s["stage"] == "lamps" and "jiashuo" in s["leaves"] and s["squad"].count(",") == 5, s); ck("镜头还原", await E("!__qhd.camOverride")); await mark("迷宫走完"); await E("__T.quiet()")
        # ---- 实验二、点灯 ----
        await E("__T.who('hanhan')"); await E("__T.key('KeyF')"); ck("没装反光碗不能喊", not await E("!!__T.P().tower.relay")); await E("__T.route([[12,-50],[14.4,-45.9]])"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('{a}')") for a in ["g0", "t0", "t1", "t2"]]; await shot("13_test2"); r += [await E(f"__T.click('{a}')") for a in ["next", "next", "c0", "next", "next", "c1"]]
        ck("实验二完成", await E("__T.P().s.beam.done"), r); await E("__T.quiet()"); await E("__T.route([[8,-45],[4.6,-44.8]])"); await E("__T.key('KeyE')"); await E("__T.click('b0')"); ck("挡板选错可以马上换", await E("__T.P().panelOpen")); await E("__T.click('b2')"); await E("__T.quiet()")
        await E("__T.key('KeyF')"); await E("__T.click('o2')"); ck("先点错灯只提示", "太远" in await E("__T.txt()")); await E("__T.click('o0')"); await E("__T.quiet()"); await E("__T.step(60)")
        relay = lambda how: E("""(how=>{ const W=__T.P().tower; __T.who('hanhan'); let n=0; while(!W.relay&&n++<40){ __T.key('KeyF'); __T.step(3); } let t=0, k=-1; while(W.relay&&t<20){ const R=W.relay; if(R.phase==='leg'&&R.k!==k&&!R.pressed){ const D=__T.P().s.lampFails>=3?1.7:1.2; if(how==='early'&&R.t>0.2){__T.key('KeyF');k=R.k;} else if(how==='ok'&&R.t>D-0.25){__T.key('KeyF');k=R.k;} } __T.step(1,1/30); t+=1/30; } return {t:+t.toFixed(1),took:+W.took.toFixed(2),fails:__T.P().s.lampFails,stage:__T.P().s.stage}; })('%s')""" % how)
        r1 = await relay("early"); await E("__T.step(25)"); r2 = await relay("none"); await E("__T.step(25)"); ck("传球早按、不按：重来，不惩罚", r1["fails"] == 1 and r2["fails"] == 2 and r2["stage"] == "lamps", [r1, r2])
        if SHOTS: await E("(()=>{const W=__T.P().tower; let n=0; __T.who('hanhan'); while(!W.relay&&n++<40){__T.key('KeyF');__T.step(3)} while(W.relay&&W.relay.phase!=='leg') __T.step(1,1/30); __T.step(12,1/30)})()"); await shot("14_relay"); await E("(()=>{const W=__T.P().tower; while(W.relay) __T.step(1); __T.step(25)})()")
        r3 = await relay("ok"); ck("三盏灯 5 秒内点亮", r3["stage"] == "spirit" and 0 < r3["took"] < (8 if r3["fails"] >= 3 else 5), r3); await mark("灯塔亮了"); await E("__T.step(35)"); await shot("15_spirit"); await E("__T.quiet()"); await E("__T.step(60)"); s = await E("__T.st()"); ck("八片叶子（本章三片）、星光路通", s["leaves"] == "jiaxun,jiashuo,oudi" and s["step"] == "exit", s)
        await E("__T.who('tangtuan')"); await E("__T.route([[13,-52],[13,-60],[10.4,-64.7]])"); await E("__T.key('KeyE')"); ck("笔记石", await E("__T.P().s.stone")); await shot("16_road"); await E("__T.route([[7.5,-65.2],[7.5,-74.5]])"); s = await E("__T.st()"); ck("整章通关", s["stage"] == "done" and "完成" in await E("__T.txt()"), s); await mark("通关"); await shot("17_done")
        await E("__T.click('notes')"); a = await E("__T.txt()"); await shot("18_note1"); await E("__T.click('p1')"); c = await E("__T.txt()"); ck("两页笔记都有结论", "最重的坐中间" in a and "收成一束" in c, [a, c]); await E("__T.click('close')")
        await aud(); await E("__qhdChapter('ch1')"); await E("__T.step(3)"); end = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, p:!!document.getElementById('ch3panel'), h:!!document.getElementById('ch3hud')})"); ck("回第一章：全部释放", end["c"] == base["c"] and end["a"] == base["a"] and not end["p"] and not end["h"], [base, end])
        if "music=0" not in URL: ck("音效一个不缺，曲子都换过", not AU["sfx"] and len([x for x in AU["log"] if x[0] == "♪"]) >= 6, {k: sorted(v) if isinstance(v, set) else v for k, v in AU.items() if k != "line"}); ck("台词都有配音", not AU["line"], sorted(AU["line"]))
        ck("页面没有报错", not R["errors"], R["errors"][:5]); await b.close()
    bad = [c for c in R["checks"] if not c[1]]; R["passed"] = f"{len(R['checks'])-len(bad)}/{len(R['checks'])}"; json.dump(R, open(OUT + "/report.json", "w"), ensure_ascii=False, indent=1); print("结果", R["passed"], "用时", R["marks"][-1] if R["marks"] else None); sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
