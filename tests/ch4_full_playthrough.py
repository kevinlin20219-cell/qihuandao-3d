"""第四章整章自动通关：像孩子一样走路、按键、点面板，从温室门口玩到出口小路尽头。
途中故意犯错（挠花早按 / 不按、换错人、口令早按 / 不按、水引错地方、实验选错、选错花盆、站在花上自己挠、机器人换气时乱跑、拔错水管、拔管按错拍子），确认都不惩罚、不卡死。
同时检查：中途离开再进能接上、离开后碰撞体和角色全部释放、提示会升级、别的章节存档不受影响。
用法：python3 tests/ch4_full_playthrough.py <网址> <输出目录> [shots]    网址带 ?intro=0&quality=low&warm=0&env_manifest=&music=0"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
H = r"""
window.__T = {
  g(){ return __qhd.game }, P(){ return __qhd.game.ch4Play }, O(){ return __qhd.game.ch4.world(0,0,0) },
  loc(id){ const O=this.O(), p=(id?this.g().actors[id]:this.g().leader).pos; return [+(p.x-O.x).toFixed(2), +p.y.toFixed(2), +(p.z-O.z).toFixed(2)] },
  step(n=1,dt=0.1){ window.__qhdFixedDt=dt; for(let i=0;i<n;i++) __qhdStep(); window.__qhdFixedDt=1/30; },
  key(c){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(1,1/30); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1,1/30); },
  hold(c,t){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(Math.ceil(t*10)); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1); },
  walk(x,z,maxT=40,near=0.4){ const O=this.O(); let t=0; while(t<maxT){ const p=this.g().leader.pos, dx=O.x+x-p.x, dz=O.z+z-p.z, d=Math.hypot(dx,dz); if(d<near) break; window.__qhdTestWish={x:dx/d,z:dz/d}; this.step(1,0.05); t+=0.05; if(this.P()&&this.P().busy) break; } window.__qhdTestWish=null; this.step(2,0.1); return +t.toFixed(1); },
  route(ps){ let t=0; for(const [x,z] of ps) t+=this.walk(x,z); return +t.toFixed(1); },
  who(id){ const i=this.g().squad.indexOf(id); if(i<0) return 'no-'+id; this.key('Digit'+(i+1)); return this.g().active; },
  team(t){ if(this.P().team!==t) this.key('KeyG'); return this.P().team; },
  click(a){ const b=document.querySelector(`#ch4panel button[data-a="${a}"]`); if(!b) return 'none:'+a; if(b.disabled) return 'disabled:'+a; b.click(); this.step(1); return 'ok'; },
  txt(){ const p=document.getElementById('ch4panel'); return p?p.innerText.replace(/\s+/g,' '):'' },
  quiet(max=80){ let t=0; while((this.g().ui.busy()||this.P().busy)&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  // 口令：how = ok / early / none
  shout(how){ const P=this.P(); this.key('KeyF'); if(!P.shout) return 'no-shout'; let t=0; while(P.shout&&t<6){ if(how==='early'&&P.shout.t>0.5&&P.shout.t<1){ this.key('KeyF'); break; } if(how==='ok'&&P.shout.t>=1.75){ this.key('KeyF'); break; } this.step(1,1/30); t+=1/30; } this.step(2); return P.shout?'stuck':'done'; },
  // 挠花：等到花的某个时刻按 F
  tickle(fl,easy,how){ let t=0; const pk=fl.peak(easy); while(t<12){ if(how==='early'?(fl.t>0.4&&fl.t<0.9):(Math.abs(fl.t-pk)<0.1)) break; this.step(1,1/30); t+=1/30; } this.key('KeyF'); return +t.toFixed(1); },
  // 队伍站得怎么样：离主角最远多少米、两个人最近多少米
  crowd(){ const ids=this.g().squad, L=this.loc(), p=ids.map(i=>this.loc(i)); let far=0, near=9; p.forEach((a,i)=>{ far=Math.max(far,Math.hypot(a[0]-L[0],a[2]-L[2])); p.forEach((b,j)=>{ if(j>i) near=Math.min(near,Math.hypot(a[0]-b[0],a[2]-b[2])); }); }); return [+far.toFixed(2),+near.toFixed(2)]; },
  st(){ const P=this.P(); if(!P) return null; const s=P.s; return {stage:s.stage, step:P.part().step(), team:P.team, active:this.g().active, squad:this.g().squad.join(), at:this.loc(), up:s.up.join(), pipe:s.pipe, pond:s.pond, round:s.round, cabins:s.cabins, time:+s.time.toFixed(1), hint:P.lastHint, say:document.getElementById('say').hidden?'':document.getElementById('say').innerText.replace(/\s+/g,' '), obj:document.getElementById('objective').innerText.replace(/\s+/g,' ')} },
};"""
async def main():
    URL, OUT = sys.argv[1], sys.argv[2]; SHOTS = len(sys.argv) > 3; os.makedirs(OUT, exist_ok=True)
    R = {"checks": [], "marks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info"])
        pg = await b.new_page(viewport={"width": 960, "height": 540}, device_scale_factor=float(os.environ.get("SCALE", "1"))); pg.set_default_timeout(600000)
        pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached")
        await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        async def art(): await E("(async()=>{for(let i=0;i<360;i++){const p=__qhd.game.ch4Play;if(p&&(!p.art||p.art.loaded))return;await new Promise(r=>setTimeout(r,250))}})()"); await asyncio.sleep(1.2) # 等正式美术和人物模型到齐、幕布揭开
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok else json.dumps(info, ensure_ascii=False)[:500], flush=True)
        async def mark(n):
            s = await E("__T.st()"); R["marks"].append([n, s["time"]]); print(f"-- {n} {s['time']}s", flush=True)
        async def shot(n):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(3,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); await E("window.__qhdNoRender=true")
        st = lambda: E("__T.st()")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(30)")
        base = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length})")
        await E("__qhdChapter('ch4')"); await art(); await E("__T.step(3)"); s = await st(); ck("进入第四章", s and s["stage"] == "gate" and s["squad"].count(",") == 5, s); await shot("01_yard")

        # ---- 门口的喷嚏花 ----
        await E("__T.quiet()"); t = await E("(()=>{__T.walk(-4,37,20); __T.walk(-4,33,4); return __T.loc()})()"); ck("门没开，穿不过玻璃墙", t[2] > 36, t)
        await E("__T.walk(2.6,40.6)"); await E("__T.step(5)"); await E("__T.quiet()"); ck("足球被花喷上天", await E("__T.P().s.demo"), await st()); await shot("02_flower")
        await E("__T.walk(2.6,40.2)"); await E("__T.tickle(__T.P().gate.flower,false,'early')"); await E("__T.step(12)"); ck("挠早了，只颠一下", (await st())["stage"] == "gate"); await shot("03_early")
        await E("__T.tickle(__T.P().gate.flower,false,'ok')"); await E("__T.step(14)"); s = await st(); ck("球砸开门闩", s["stage"] == "flood", s); await mark("门开了"); await E("__T.quiet()")
        await E("__T.route([[0,38],[0,33],[-3,28.2]])"); await shot("04_hall"); await E("__T.walk(-8,28,12)"); await E("__T.step(14)"); await shot("05_flood"); await E("__T.step(30)"); s = await st(); ck("水冲断楼梯，分成两队", s["stage"] == "drain" and s["team"] == "down" and s["squad"] == "beibei,oudi,jiashuo", s)
        hs = await E("Object.fromEntries(['tangtuan','hanhan','jiaxun','beibei','oudi','jiashuo'].map(id=>[id,__T.loc(id)]))"); ck("三个在上层、三个在下层", all(hs[i][1] > 2.9 for i in ("tangtuan", "hanhan", "jiaxun")) and all(-0.1 < hs[i][1] < 0.3 for i in ("beibei", "oudi", "jiashuo")), hs); await mark("分成两队"); await shot("06_split"); await E("__T.quiet()")

        # ---- 疏通刷 ----
        await E("__T.who('oudi')"); await E("__T.route([[2,20],[6,18.6]])"); await E("__T.walk(6,14,4)"); p = await E("__T.loc()"); ck("欧弟钻不进花台", p[2] > 16.8, p); await E("__T.key('KeyE')"); ck("只提示", "钻不进" in (await st())["say"], await st())
        await E("__T.route([[9.8,17.6],[9.8,10.6]])"); await E("__T.key('KeyE')"); ck("没有工具捅不开", (await st())["stage"] == "drain" and await E("__T.P().s.pokes===0"))
        await E("__T.who('jiashuo')"); await E("__T.route([[2,19],[4.6,18.2],[4.6,15.9]])"); p = await E("__T.loc()"); ck("甲溯钻得进去", 15 < p[2] < 16.5, p); await shot("07_bed")
        for x, z in [(4.6, 15.8), (6.4, 13.8), (8.1, 15.4)]: await E(f"__T.walk({x},{z},12)"); await E("__T.key('KeyE')")
        await E("__T.walk(8.2,13.6,8)"); await E("__T.key('KeyE')"); ck("清完落叶、拿到刷头", await E("__T.P().s.piles.length===3 && __T.P().s.head"), await st())
        ck("另一队小牌有字", "铁架子" in await E("document.querySelector('#objective .sd2')?.innerText||''"), await E("document.querySelector('#objective .sd2')?.innerText"))
        await E("__T.team('up')"); s = await st(); ck("按 G 换到上面", s["team"] == "up" and s["at"][1] > 2.9, s); await E("__T.who('hanhan')"); await E("__T.route([[-14.9,20],[-14.9,13]])"); await E("__T.hold('KeyE',2)"); ck("涵涵抬不动架子", await E("__T.P().s.pipe===0")); await shot("08_rack")
        await E("__T.who('tangtuan')"); await E("__T.route([[-14.9,19],[-14.9,12.4]])"); await E("__T.hold('KeyE',1.9)"); ck("汤团抽出长铁管", await E("__T.P().s.pipe===1"), await st()); await E("__T.walk(-14.6,6)"); await shot("09_pass"); await E("__T.key('KeyE')"); ck("递下去", await E("__T.P().s.pipe===2"), await st())
        # 中途离开再回来
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); mid = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, cp:__qhd.game.cp, sv:JSON.parse(localStorage.qhd3d_save_v2)})")
        ck("离开后碰撞体、角色全部释放", mid["c"] == base["c"] and mid["a"] == base["a"], {"base": base, "now": [mid["c"], mid["a"]]}); ck("第一章存档没动，第四章存住了", mid["cp"] == "north" and mid["sv"]["chapters"]["ch1"]["cp"] == "north" and mid["sv"]["chapters"]["ch4"]["pipe"] == 2)
        await E("__qhdChapter('ch4')"); await art(); await E("__T.step(3)"); s = await st(); ck("再进第四章接上", s["stage"] == "drain" and s["pipe"] == 2 and await E("__T.P().s.head"), s)
        await E("__T.team('down')"); await E("__T.route([[-7,12],[-9.6,6]])"); await E("__T.key('KeyE')"); ck("下面接住，合成疏通刷", await E("__T.P().s.pipe===3"), await st())
        await E("__T.route([[-4,10],[2,10.8],[8.4,10.8]])"); await shot("10_brush")
        for _ in range(3): await E("__T.key('KeyE')"); await E("__T.step(6)")
        s = await st(); ck("捅开排水口", s["stage"] == "level", s); await mark("排水口通了"); await E("__T.quiet()")

        # ---- 实验一 ----
        await E("__T.walk(2,9.6)"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('{a}')") for a in ["g1", "t0"]]; await shot("11_test1"); r.append(await E("__T.click('next')")); ck("没试完不能下一步", r[-1].startswith("disabled"), r)
        for a in ["t1", "t2", "next"]: r.append(await E(f"__T.click('{a}')"))
        await shot("12_compare"); r += [await E(f"__T.click('{a}')") for a in ["next", "c0", "next", "c1"]]; s = await st(); ck("实验一：选错再看一次，最后完成", s["stage"] == "valves" and all(x == "ok" for i, x in enumerate(r) if i != 2), r); await mark("实验一做完"); await E("__T.quiet()")
        # ---- 水阀 ----
        await E("__T.who('jiashuo')"); await E("__T.route([[6,6],[8.6,2]])"); await E("__T.key('KeyE')"); ck("甲溯转不动阀门", await E("__T.P().posts.size===0"))
        await E("__T.who('beibei')"); await E("__T.route([[6,6],[8.2,2]])"); await E("__T.key('KeyE')"); await E("__T.who('oudi')"); await E("__T.route([[6,6],[9.8,2]])"); await E("__T.key('KeyE')"); await E("__T.step(12)")
        await E("__T.key('KeyF')"); ck("下面的人不能喊口令", not await E("!!__T.P().shout")); await E("__T.team('up')"); await E("__T.who('hanhan')"); await E("__T.key('KeyF')"); ck("汤团没站好不能喊", not await E("!!__T.P().shout"))
        await E("__T.who('tangtuan')"); await E("__T.walk(-15.2,-0.6)"); await E("__T.key('KeyE')"); await E("__T.step(12)"); await E("__T.who('hanhan')"); await E("__T.quiet()"); ck("三个人都站好", await E("['tangtuan','beibei','oudi'].every(id=>__T.P().manned(id))"), await E("[...__T.P().posts].map(([id,p])=>[id,p.at,__T.loc(id)])")); await shot("13_valve")
        r1 = await E("__T.shout('early')"); r2 = await E("(__T.quiet(),__T.shout('none'))"); s = await st(); ck("口令早按、不按：重来", s["round"] == 0 and await E("__T.P().s.vfails===2") and r1 == r2 == "done", [r1, r2, s]); await E("__T.quiet()")
        await E("__T.shout('ok')"); s = await st(); ck("第一轮一起转成功", s["round"] == 1, s); await mark("第一轮阀门"); await E("__T.quiet()")
        await E("__T.shout('ok')"); await E("__T.step(5)"); s = await st(); ck("引到门前水池：不动，只提示", s["stage"] == "valves" and s["pond"] == 1, s); await E("__T.quiet()")
        await E("__T.who('jiaxun')"); await E("__T.walk(-15.5,-6)"); await E("__T.key('KeyE')"); ck("看水位尺", "绿线" in await E("__T.txt()")); await shot("14_gauge"); await E("__T.click('close')")
        await E("__T.team('down')"); await E("__T.who('jiashuo')"); await E("__T.route([[12,1.5],[12.6,-1]])"); await E("__T.key('KeyE')"); await E("__T.key('KeyE')"); s = await st(); ck("转盘转到高水塔", s["pond"] == 0, s); await shot("15_dial"); await E("__T.team('up')"); await E("__T.who('hanhan')"); await E("__T.quiet()"); w0 = await E("__qhd.game.ch4.waterY"); await E("__T.shout('ok')"); await E("__T.step(8)"); w1 = await E("__qhd.game.ch4.waterY"); ck("引到高水塔：水倒流一点再退回", w1 > w0 + 0.03 and w1 < 0.25, [w0, w1]); await E("__T.quiet()")
        await E("__T.team('down')"); await E("__T.who('jiashuo')"); await E("__T.walk(12.6,-1)"); await E("__T.key('KeyE')"); await E("__T.key('KeyE')"); await E("__T.team('up')"); await E("__T.who('hanhan')"); await E("__T.quiet()"); await E("__T.shout('ok')"); await E("__T.step(8)"); s = await st(); ck("引到地下水窖：全排走，种子库开门", s["stage"] == "seed" and await E("__qhd.game.ch4.gates.seed.open"), s); await mark("水排完了"); await E("__T.quiet()"); ck("水退干净", await E("__qhd.game.ch4.waterY<0"))

        # ---- 种子 ----
        await E("__T.team('down')"); await E("__T.who('jiashuo')"); await E("__T.route([[12,3.2],[13,2],[16,1.8],[17,-1.6]])"); await E("__T.key('KeyE')"); ck("甲溯看不出来", not await E("__T.P().s.felt.length")); c = await E("(__T.step(60),__T.crowd())"); ck("伙伴跟进种子库", c[0] < 5 and c[1] > 0.4, c); await E("__T.who('beibei')"); await E("__T.route([[12,3.2],[13,2],[16,1.8],[17,-1.6]])"); await E("__T.key('KeyQ')"); await shot("16_seed")
        for x in (19.5, 22): await E(f"__T.walk({x},-1.6)"); await E("__T.key('KeyQ')")
        ck("北北摸出活种子", await E("__T.P().s.felt.includes(2)"), await st()); await E("__T.quiet()"); await E("__T.walk(20,4.9)"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('{a}')") for a in ["g1", "t0", "t1", "t2", "t3"]]; await shot("17_test2"); r.append(await E("__T.click('next')")); await shot("18_compare"); r += [await E(f"__T.click('{a}')") for a in ["next", "c1", "next", "c2"]]; s = await st(); ck("实验二完成", s["stage"] == "plant" and all(x == "ok" for x in r), [r, s]); await mark("实验二做完"); await E("__T.quiet()")
        await E("__T.route([[16,2],[12.5,2],[4.8,0.6]])"); await E("__T.key('KeyE')"); await E("__T.click('p2')"); ck("选错花盆只问一句", await E("__T.P().panelOpen") and "哪一杯" in await E("__T.txt()")); await shot("19_pots"); await E("__T.click('p1')"); await E("__T.quiet()"); await E("__T.key('KeyE')"); await E("__T.step(25)"); ck("发芽了，黄黄的", await E("__T.P().s.bell")); await shot("20_sprout"); await E("__T.quiet()")
        await E("__T.team('up')"); await E("__T.walk(-15.6,1.9)"); await E("__T.key('KeyE')"); await E("__T.step(30)"); await shot("21_light"); s = await st(); ck("拉开遮光帘，幼苗变绿", s["stage"] == "flower", s); await mark("旅行幼苗"); await E("__T.quiet()")

        # ---- 喷嚏花会合 ----
        await E("__T.team('down')"); await E("__T.route([[0,1],[-3.5,-2.2]])"); await E("__T.step(26)"); await shot("22_fling"); await E("__T.step(40)"); s = await st(); ck("欧弟被弹上去", s["up"] == "oudi" and s["squad"] == "beibei,jiashuo", s); p = await E("__T.loc('oudi')"); ck("落在北平台上", p[1] > 2.9 and -16 < p[2] < -12, p); await E("__T.quiet()")
        await E("__T.who('beibei')"); await E("__T.walk(-5.2,-3.4)"); await E("__T.key('KeyF')"); ck("没人站花上，只提示", (await st())["up"] == "oudi"); await E("__T.key('KeyE')"); await E("__T.key('KeyF')"); ck("站在花上自己挠不到", await E("!!__T.P().pins.size") and (await st())["up"] == "oudi", await st())
        await E("__T.who('jiashuo')"); await E("__T.walk(-5.2,-3.2)"); await shot("23_ride"); ck("北北站在花上等着", await E("!!__T.P().flower.rider"), [await st(), await E("__T.loc('beibei')"), await E("[...__T.P().pins.keys()]")]); k = await E("__T.P().flower.rider.k"); 
        for _ in range(3): await E(f"__T.tickle(__T.P().flower.flowers[{k}],__T.P().s.ffails>=3,'early')"); await E("__T.step(8)")
        ck("挠错 3 次后放宽", await E("__T.P().s.ffails===3") and (await st())["up"] == "oudi", await st()); await E("__T.quiet()"); await E(f"__T.tickle(__T.P().flower.flowers[{k}],true,'ok')"); await E("__T.step(26)"); s = await st(); ck("北北弹上去", s["up"] == "oudi,beibei" and s["squad"] == "jiashuo", s); await E("__T.quiet()")
        await E("__T.walk(-5.2,-3.4)"); await E("__T.key('KeyE')"); await E("__T.key('KeyF')"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); await E("__T.key('KeyH')"); ck("三级提示直接说做法", "欧弟按Q" in (await st())["say"].replace(" ",""), await st()); await E("__T.team('up')"); s = await st(); ck("上面这队有五个人", s["squad"].count(",") == 4, s); await E("__T.who('oudi')"); await shot("24_last"); await E("__T.key('KeyQ')"); await E("__T.step(40)"); s = await st(); ck("欧弟踢球救上最后一个人，会合", s["stage"] == "robot" and s["squad"].count(",") == 5 and s["team"] is None, s); hs = await E("['tangtuan','hanhan','jiaxun','beibei','oudi','jiashuo','paipai','youyou'].map(id=>[id,...__T.loc(id)])"); ck("八个人都在上层", all(h[2] > 2.9 for h in hs), hs); await mark("会合"); await E("__T.quiet()"); c = await E("(__T.step(40),__T.crowd())"); ck("大家走过来，不叠在一起", c[0] < 6 and c[1] > 0.4, c); await shot("25_robot"); await E("__T.who('oudi')"); await E("__T.route([[-15.4,-13],[-15.4,8]])"); c = await E("(__T.step(50),__T.crowd())"); ck("跟着走上西栈桥", c[0] < 6.5 and c[1] > 0.4, c); await shot("25b_bridge"); await E("__T.route([[-15.4,-13],[-4,-14]])"); c = await E("(__T.step(50),__T.crowd())"); ck("再跟回北平台", c[0] < 6.5 and c[1] > 0.4, c)

        # ---- 机器人 ----
        t = await E("(()=>{__T.who('hanhan'); __T.route([[-8,-14],[-8,-18.5]]); return __T.loc()})()"); ck("水枪没停过不去", t[2] > -16.6, t); await E("__T.who('oudi')"); await E("__T.walk(0,-14)"); await E("__T.key('KeyQ')"); await E("__T.step(14)"); s = await st(); ck("踢中红按钮，水枪停", await E("__T.P().s.red") and s["step"] == "posts", s); await E("__T.quiet()")
        await E("__T.who('jiashuo')"); await E("__T.walk(-5,-16.8)"); await E("__T.key('KeyE')"); ck("没站好不让进", not await E("__T.P().s.posted")); await E("__T.who('oudi')"); await E("__T.walk(-4,-16.6)"); await E("__T.key('KeyE')"); ck("欧弟顶不住盖子", await E("__T.P().posts.size===0"))
        for id, x in (("beibei", -9.6), ("tangtuan", -4), ("jiaxun", -1.6)): await E(f"__T.who('{id}')"); await E(f"__T.route([[{x},-15],[{x},-16.8]])"); await E("__T.key('KeyE')"); await E("__T.step(6)")
        s = await st(); ck("三个人站好", s["step"] == "enter", s); await E("__T.quiet()"); await E("__T.who('jiashuo')"); await E("__T.route([[-5.6,-15.4],[-5.2,-16.8]])"); await shot("26_posts"); await E("__T.key('KeyE')"); await E("__T.step(6)"); s = await st(); ck("甲溯的口头禅", "哼，你们太坏了" in s["say"], s["say"]); await shot("26b_koutou"); await E("__T.step(38)"); await shot("26c_hanhan"); s = await st(); ck("涵涵哄他", "你是最棒的" in s["say"], s["say"]); await E("__T.step(160)"); s = await st(); ck("进到机器人肚子里", await E("__T.P().robot.inside") and s["squad"] == "jiashuo", s); await mark("进机器人"); await shot("27_belly")
        rel = "(x=>+(x-600-__T.P().s.cabins*7.6).toFixed(2))(__T.loc()[0])"
        # 爬到本舱的某个位置：只在歌声响、时间够的时候走；bad = 换气时故意乱跑
        crawl = lambda x, bad="false": E("""((X,bad)=>{ const R=__T.P().robot, bx=()=>__T.loc()[0]-600-__T.P().s.cabins*7.6; let t=0; const stops=[2.2,4.4,X].filter(v=>v<=X+1e-3&&v>bx()+0.1);
          for(const to of stops){ let n=0; while(!(R.songT>0.05&&R.songT<R.hum-2.4)&&n++<300&&!bad) {__T.step(1,1/30);t+=1/30;} n=0; while(bx()<to-0.06&&n++<900){ window.__qhdTestWish={x:1,z:0}; __T.step(1,1/30); t+=1/30; if(bad&&R.pushes>0) break; } window.__qhdTestWish=null; __T.step(1); if(bad&&R.pushes>0) break; } return [+bx().toFixed(2),+t.toFixed(1),R.pushes]; })(%s,%s)""" % (x, bad))
        await E("(()=>{const R=__T.P().robot; let n=0; while(!(R.songT>R.hum-0.6)&&n++<300) __T.step(1,1/30);})()"); r = await crawl(4.4, "true"); ck("换气时乱跑，被轻轻推回", r[2] == 1 and await E("__T.P().robot.inside"), r)
        r = await crawl(6.5); ck("爬到第 1 舱尾", r[0] > 6.2, r); await E("__T.key('KeyE')"); ck("拔错水管只喷水汽", await E("__T.P().s.cabins===0")); await E("__T.key('KeyG')"); ck("G 看检修图", "修水管的图" in await E("__T.txt()")); await shot("28_map1"); await E("__T.click('in')")
        await E("__T.walk(605.85,600,6,0.12)"); await E("__T.key('KeyE')"); ck("第 1 舱：三角形那根", await E("__T.P().s.cabins===1"), await E(rel)); await E("__T.step(10)")
        # 机器人做到一半：离开再回来，从第 2 舱开头接着
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch4')"); await art(); await E("__T.step(5)"); s = await st(); ck("中途退出再进：三个人还在岗位", s["step"] == "enter" and s["cabins"] == 1, s); ck("镜头还原", await E("!__qhd.camOverride")); await E("__T.who('jiashuo')"); await E("__T.route([[-5.6,-15.4],[-5.2,-16.8]])"); await E("__T.key('KeyE')"); await E("__T.step(14)"); p = await E(rel); ck("从第 2 舱开头接着", await E("__T.P().robot.inside") and -0.2 < p < 1, p)
        r = await crawl(5.2); await E("__T.key('KeyG')"); ck("第 2 舱的图是从背后画的", "背后" in await E("__T.txt()")); await shot("29_map2"); await E("__T.click('in')"); await E("__T.key('KeyE')"); ck("照图上的左边拔：拔错", await E("__T.P().s.cabins===1"), r); await E("__T.walk(600+7.6+6.5,600,6,0.12)"); await shot("30_pipes"); await E("__T.key('KeyE')"); ck("左右反过来才对", await E("__T.P().s.cabins===2"), await E(rel)); await E("__T.step(10)")
        r = await crawl(5.2); await E("__T.key('KeyG')"); await shot("31_map3"); await E("__T.click('in')"); await E("__T.key('KeyE')"); ck("第 3 舱：通到水枪的那根，开始拔", await E("!!__T.P().robot.pulling"), [r, await st()]); await E("(()=>{const L=__T.P().robot.pulling; while(Math.abs((L.t%1.2)-0.6)>0.05) __T.step(1,1/30);})()"); await E("__T.key('KeyE')"); ck("按错拍子只是没拔动", await E("__T.P().robot.pulling.n===0"))
        await E("(()=>{const R=__T.P().robot; for(let k=0;k<3;k++){ let n=0; while(R.pulling&&n++<200){ const c=R.pulling.t%1.2, near=Math.min(c,1.2-c); if(near<0.08&&R.pulling.t>0.5) break; __T.step(1,1/30);} __T.key('KeyE'); }})()"); await shot("32_pull"); await E("__T.step(30)"); s = await st(); ck("拔出来，回到外面", s["stage"] == "sing" and not await E("__T.P().robot.inside") and s["squad"].count(",") == 5, s); await mark("水管拔掉"); await E("__T.quiet()")
        # ---- 唱歌、结尾 ----
        await E("__T.key('KeyF')"); ck("没看石头叫不醒", not await E("__T.P().s.sung")); await E("__T.walk(4.6,-14.6)"); await E("__T.key('KeyE')"); ck("笔记石", await E("__T.P().s.stone")); await E("__T.quiet()"); await E("__T.key('KeyF')"); await E("__T.step(45)"); await shot("33_sing"); await E("__T.step(30)"); ck("机器人醒来，得到徽章，出口打开", await E("__T.P().s.sung && __qhd.game.ch4.gates.exit.open"), await st()); await E("__T.quiet()"); await shot("34_awake")
        await E("__T.route([[6.5,-17.5],[16.2,-18]])"); s = await st(); ck("整章通关", s["stage"] == "done" and "完成" in await E("__T.txt()"), s); await mark("通关"); await shot("35_done")
        await E("__T.click('notes')"); a = await E("__T.txt()"); await shot("36_note1"); await E("__T.click('p1')"); c = await E("__T.txt()"); await shot("37_note2"); ck("两页笔记都有结论", "流到低的一边" in a and "没有光也能发芽" in c, [a, c]); await E("__T.click('close')")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); end = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, p:!!document.getElementById('ch4panel'), h:!!document.getElementById('ch4hud')||!!document.getElementById('ch4team')})"); ck("回第一章：全部释放", end["c"] == base["c"] and end["a"] == base["a"] and not end["p"] and not end["h"], [base, end])
        ck("页面没有报错", not R["errors"], R["errors"][:5]); await b.close()
    bad = [c for c in R["checks"] if not c[1]]; R["passed"] = f"{len(R['checks'])-len(bad)}/{len(R['checks'])}"; json.dump(R, open(OUT + "/report.json", "w"), ensure_ascii=False, indent=1); print("结果", R["passed"], "用时", R["marks"][-1] if R["marks"] else None); sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
