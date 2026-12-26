"""第五章整章自动通关：像孩子一样走路、按键、点面板，从樱花小路玩到树枝桥。
途中故意犯错（跑步吵醒小兽、走错路、换错人、鼓敲早、鼓声停了没赶上、球踢早、竹管挂错、石琴敲错、花瓣路没走完、合奏错拍、数拍子早按 / 不按、实验选错），确认都不惩罚、不卡死。
同时检查：中途离开再进能接上、离开后碰撞体和角色全部释放、提示会升级、别的章节存档不受影响。
用法：python3 tests/ch5_full_playthrough.py <网址> <输出目录> [shots]    网址带 ?intro=0&quality=low&warm=0&env_manifest="""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
H = r"""
window.__T = {
  g(){ return __qhd.game }, P(){ return __qhd.game.ch5Play }, O(){ return __qhd.game.ch5.world(0,0,0) },
  loc(id){ const O=this.O(), p=(id?this.g().actors[id]:this.g().leader).pos; return [+(p.x-O.x).toFixed(2), +p.y.toFixed(2), +(p.z-O.z).toFixed(2)] },
  step(n=1,dt=0.1){ window.__qhdFixedDt=dt; for(let i=0;i<n;i++) __qhdStep(); window.__qhdFixedDt=1/30; },
  key(c){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(1,1/30); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1,1/30); },
  hold(c,t){ dispatchEvent(new KeyboardEvent('keydown',{code:c})); this.step(Math.ceil(t*10)); dispatchEvent(new KeyboardEvent('keyup',{code:c})); this.step(1); },
  walk(x,z,maxT=40,near=0.4,run=false){ const O=this.O(); let t=0; window.__qhdTestRun=run; while(t<maxT){ const p=this.g().leader.pos, dx=O.x+x-p.x, dz=O.z+z-p.z, d=Math.hypot(dx,dz); if(d<near) break; window.__qhdTestWish={x:dx/d,z:dz/d}; this.step(1,0.05); t+=0.05; if(this.P()&&this.P().busy) break; } window.__qhdTestWish=null; window.__qhdTestRun=false; this.step(2,0.1); return +t.toFixed(1); },
  route(ps,run=false){ let t=0; for(const [x,z] of ps) t+=this.walk(x,z,40,0.45,run); return +t.toFixed(1); },
  who(id){ const i=this.g().squad.indexOf(id); if(i<0) return 'no-'+id; if(this.g().active!==id) this.key('Digit'+(i+1)); return this.g().active; },
  click(a){ const b=document.querySelector(`#ch5panel button[data-a="${a}"]`); if(!b) return 'none:'+a; if(b.disabled) return 'disabled:'+a; b.click(); this.step(1); return 'ok'; },
  txt(){ const p=document.getElementById('ch5panel'); return p?p.innerText.replace(/\s+/g,' '):'' },
  quiet(max=80){ let t=0; while((this.g().ui.busy()||this.P().busy)&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  idle(max=60){ let t=0; while(this.P().busy&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  until(f,max=60,dt=1/30){ let t=0; while(!f()&&t<max){ this.step(1,dt); t+=dt } return +t.toFixed(1) },
  // 照着敲石琴：bad = 先故意敲错一下
  bar(bad){ const h=this.P().harp; this.until(()=>h.seq&&h.seq.mode==='input',14); if(!h.seq) return 'no-seq'; if(bad){ this.key(['KeyL','KeyL','KeyK'][h.seq.bar[0]]); this.until(()=>h.seq&&h.seq.mode==='input',10); } const n=h.seq.bar.slice(); for(const i of n){ this.key(['KeyJ','KeyK','KeyL'][i]); this.step(2); } this.step(12); return 'ok'; },
  // 数拍子：how = ok / early / none
  shout(how){ const P=this.P(); this.key('KeyF'); if(!P.shout) return 'no-shout'; let t=0; while(P.shout&&t<7){ if(how==='early'&&P.shout.t>0.5&&P.shout.t<1){ this.key('KeyF'); break; } if(how==='ok'&&P.shout.t>=1.85){ this.key('KeyF'); break; } this.step(1,1/30); t+=1/30; } this.step(2); return P.shout?'stuck':'done'; },
  crowd(){ const ids=this.g().squad.filter(i=>!this.P().posts.has(i)), L=this.loc(), p=ids.map(i=>this.loc(i)); let far=0, near=9; p.forEach((a,i)=>{ far=Math.max(far,Math.hypot(a[0]-L[0],a[2]-L[2])); p.forEach((b,j)=>{ if(j>i) near=Math.min(near,Math.hypot(a[0]-b[0],a[2]-b[2])); }); }); return [+far.toFixed(2),+near.toFixed(2)]; },
  st(){ const P=this.P(); if(!P) return null; const s=P.s; return {stage:s.stage, step:P.part().step(), active:this.g().active, squad:this.g().squad.join(), at:this.loc(), bells:s.bells, pipes:s.pipes.join(), bars:s.bars, roads:s.roads, mirror:s.mirror, voices:s.voices.join(), time:+s.time.toFixed(1), hint:P.lastHint, busy:P.busy, say:document.getElementById('say').hidden?'':document.getElementById('say').innerText.replace(/\s+/g,' '), obj:document.getElementById('objective').innerText.replace(/\s+/g,' ')} },
};"""
async def main():
    URL, OUT = sys.argv[1], sys.argv[2]; SHOTS = len(sys.argv) > 3; os.makedirs(OUT, exist_ok=True)
    R = {"checks": [], "marks": [], "errors": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 960, "height": 540}); pg.set_default_timeout(600000)
        pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached")
        await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok else json.dumps(info, ensure_ascii=False)[:600], flush=True)
        async def mark(n):
            s = await E("__T.st()"); R["marks"].append([n, s["time"]]); print(f"-- {n} {s['time']}s", flush=True)
        async def shot(n):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(3,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); f = await E("__qhd.frameStats"); R.setdefault("frames", {})[n] = [f["calls"], f["triangles"]]; await E("window.__qhdNoRender=true")
        st = lambda: E("__T.st()"); say = lambda s: s["say"].replace(" ", "")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(30)")
        base = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length})")
        await E("__qhdChapter('ch5')"); await asyncio.sleep(4); await E("__T.step(3)"); s = await st(); ck("进入第五章，四个人一队", s and s["stage"] == "arrive" and s["squad"] == "beibei,hanhan,oudi,paipai", s); await shot("01_path")

        # ---- 樱花小路 ----
        await E("__T.walk(0,43.8)"); await E("__T.step(24)"); await shot("02_wake"); await E("__T.step(22)"); await shot("03_gust"); await E("__T.idle()"); s = await st(); ck("甲溯吵醒小兽，花瓣风把大家吹回来，四人出发", await E("__T.P().s.woke") and s["step"] == "quiet" and s["at"][2] > 41, s)
        hs = await E("['tangtuan','youyou','jiaxun','jiashuo'].map(id=>[id,...__T.loc(id)])"); ck("四个人守在茶亭", all(-1 < h[1] < 6 and 36 < h[3] < 44 for h in hs), hs); await E("__T.quiet()")
        await E("__T.walk(-1,38.5,20,.4,true)"); await E("__T.step(5)"); ck("跑过去会吵醒它，被吹回来，不扣东西", await E("__T.P().wakes>=1") and (await st())["stage"] == "arrive", await st()); await E("__T.quiet()"); s = await st(); ck("回到这一小段的起点", 42 < s["at"][2] < 45, s)
        await E("__T.route([[2.5,40],[3,36],[2.5,32.6]])"); s = await st(); ck("慢慢走过去，没吵醒", s["stage"] == "bells" and await E("__T.P().wakes===1"), s); await mark("樱花小路"); await E("__T.quiet()"); await shot("04_mist")

        # ---- 雾林 ----
        await E("__T.step(30)"); ck("雾里看不远", await E("__T.P().look5.sight<30"), await E("__T.P().look5.sight")); await E("__T.route([[12,30.5],[16.5,26],[16.5,20]])"); await E("__T.step(30)"); await E("__T.idle()"); p = await E("__T.loc()"); ck("走错路：雾一卷，绕回起点", abs(p[0]) < 3 and p[2] > 29, p); await E("__T.quiet()")
        n0 = await E("__T.P().fx.count"); await E("__T.step(35)"); ck("风铃响时有花瓣从那边飘来", await E("__T.P().fx.count") > n0 and "bell" in await E("__T.P().snd.log.join()"), n0)
        for i, (x, z) in enumerate([(-8, 30), (9, 24), (-4, 16.5)]):
            await E(f"__T.walk({x}+0.9,{z}+0.9)"); await E("__T.key('KeyE')"); await E("__T.step(8)"); ck(f"敲响第 {i+1} 只风铃", await E(f"__T.P().s.bells==={i+1}"), await st()); await shot(f"05_bell{i+1}"); await E("__T.quiet()")
        await E("__T.step(40)"); ck("雾散了", await E("__T.P().look5.sight>100") and (await st())["stage"] == "gate"); await mark("三只风铃")

        # ---- 羊皮书和木门 ----
        await E("__T.who('beibei')"); await E("__T.route([[-1,13.6],[0,11.6]])"); await E("__T.quiet()"); await E("__T.key('KeyE')"); s = await st(); ck("没读羊皮书，门推不开", "书架" in say(s) and s["stage"] == "gate", s); await E("__T.walk(0,7,4)"); p = await E("__T.loc()"); ck("走不过木门", p[2] > 10, p); await E("__T.quiet()")
        await E("__T.route([[1.5,13.8],[3.3,14.7]])"); await E("__T.key('KeyE')"); ck("别人看不懂英文，要换欧弟", not await E("__T.P().panelOpen") and "欧弟" in say(await st()), await st()); await E("__T.quiet()"); await E("__T.who('oudi')"); await E("__T.walk(3.3,14.7)"); await E("__T.key('KeyE')"); await asyncio.sleep(1); await shot("05_book"); r = [await E(f"__T.click('w{i}')") for i in (3, 3, 0)]; a = await E("__T.txt()"); ck("选错：告诉你这个词的意思，不扣东西", r == ["ok", "disabled:w3", "ok"] and "银色的" in a and await E("__T.P().s.words===0"), [r, a]); r = [await E(f"__T.click('w{i}')") for i in (5, 1)]; ck("补好两个洞", r == ["ok", "ok"] and await E("__T.P().s.words===2"), r); await E("__T.click('close')")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch5')"); await asyncio.sleep(3); await E("__T.step(4)"); s = await st(); ck("读到一半退出再进：补好的洞还在", s["stage"] == "gate" and await E("__T.P().s.words===2"), s); await E("__T.quiet()")
        await E("__T.who('oudi')"); await E("__T.walk(3.3,14.7)"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('w{i}')") for i in (6, 4, 0, 6, 2)]; await shot("05_book2"); a = await E("__T.txt()"); r.append(await E("__T.click('go')")); ck("五个洞都补好，读出整封信的中文", all(x == "ok" for x in r) and "敲三下，安静地等" in a, [r, a]); await E("__T.quiet()")
        G = "__T.P().gate.n"; kn = "(()=>{__T.key('KeyE');__T.step(4)})()"
        await E("__T.route([[1.5,13.8],[0,11.6]])"); await E(kn); await E(kn); await E("__T.step(40)"); ck("只敲两下：从头再敲", await E(G + "===0") and "两下" in say(await st()), await st()); await E("__T.quiet()")
        for _ in range(4): await E(kn)
        ck("多敲一下：没有声音", await E(G + "===0") and "多敲" in say(await st()), await st()); await E("__T.quiet()")
        for _ in range(3): await E(kn)
        await E("__T.step(5)"); await E("__T.walk(0.9,12.6,3)"); ck("敲完就走开：没听见", await E(G + "===0") and (await st())["stage"] == "gate", await st()); await E("__T.quiet()"); await E("__T.walk(0,11.6)")
        for _ in range(3): await E(kn)
        await E("__T.step(8)"); await shot("05_knock"); await E("__T.step(20)"); await E("__T.idle()"); await E("__T.step(12)"); s = await st(); ck("敲三下、安静地等，门开了", s["stage"] == "pipes", s); await shot("05_open"); await mark("羊皮书和木门")
        await E("__T.route([[0,10],[0,5.5]])"); await E("__T.quiet()"); c = await E("(__T.step(40),__T.crowd())"); ck("伙伴跟上来，不叠在一起", c[0] < 5 and c[1] > 0.4, c); await shot("06_glade")

        # ---- 叶管 ----
        await E("__T.who('oudi')"); await E("__T.route([[-4,2],[-9.6,-1],[-11,-3.4]])"); await E("__T.step(3)"); await E("__T.key('KeyE')"); ck("欧弟不会敲鼓，让涵涵来", "涵涵" in (await st())["say"], await st()); await E("__T.quiet()"); await E("__T.who('hanhan')"); await E("__T.walk(-11,-3.4)"); await E("__T.key('KeyE')"); s = await st(); ck("涵涵站到大鼓前", s["step"] == "beat", s); await shot("07_drum")
        await E("__T.until(()=>{const c=__T.P().pipes.tapT%0.8;return c>0.3&&c<0.45},3)"); await E("__T.key('KeyF')"); ck("敲早了不算，也没关系", await E("__T.P().pipes.taps===0"), await E("__T.P().pipes.taps"))
        tap = "(()=>{for(let k=0;k<3&&__T.P().pipes.taps>=0;k++){__T.until(()=>__T.P().pipes.tapNow,3); __T.key('KeyF'); __T.step(3);}})()"
        await E(tap); await E("__T.step(12)"); ck("小兽跟着鼓声跑过来", await E("__T.P().pipes.drumT>0 && __T.P().pipes.west.every(b=>b.mode==='dance'||b.mode==='walk')"), await E("__T.P().pipes.west.map(b=>b.mode)")); await shot("08_dance")
        await E("__T.step(110)"); await E("__T.idle()"); ck("没赶上：小兽回来，可以马上再来", await E("__T.P().s.lfails===1 && !__T.P().s.pipes.length"), await st()); await E("__T.quiet()"); await E("__T.step(40)")
        await E("__T.who('hanhan')"); await E("__T.walk(-11,-3.4)"); await E("__T.key('KeyE')"); await E(tap); await E("__T.who('oudi')"); await E("__T.walk(-16.4,0.2)"); await E("__T.step(3)"); ck("脚步重的人踩到树枝，重来", await E("__T.P().s.lfails===2"), await st()); await E("__T.idle()"); await E("__T.quiet()"); await E("__T.step(40)")
        await E("__T.who('beibei')"); await E("__T.walk(-9.8,-1.4)"); await E("__T.who('hanhan')"); await E("__T.walk(-11,-3.4)"); await E("__T.key('KeyE')"); await E(tap); await E("__T.who('beibei')"); t = await E("__T.walk(-17.2,0.6)"); await E("__T.hold('KeyE',2.3)"); s = await st(); ck("北北悄悄进去，打开叶管", "leaf" in s["pipes"], [t, s]); await shot("09_leaf"); await mark("叶管"); await E("__T.quiet()"); await E("__T.step(30)")
        # ---- 中途离开再回来 ----
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); mid = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, cp:__qhd.game.cp, sv:JSON.parse(localStorage.qhd3d_save_v2)})"); ck("离开后碰撞体、角色全部释放", mid["c"] == base["c"] and mid["a"] == base["a"], {"base": base, "now": [mid["c"], mid["a"]]}); ck("第一章存档没动，第五章存住了", mid["cp"] == "north" and mid["sv"]["chapters"]["ch1"]["cp"] == "north" and mid["sv"]["chapters"]["ch5"]["pipes"] == ["leaf"])
        await E("__qhdChapter('ch5')"); await asyncio.sleep(3); await E("__T.step(3)"); s = await st(); ck("再进第五章接上", s["stage"] == "pipes" and s["pipes"] == "leaf" and await E("__qhd.game.ch5.blooms[4]===1"), s)
        # ---- 月管 ----
        await E("__T.who('beibei')"); await E("__T.route([[4,1],[9.6,0.4]])"); await E("__T.walk(17,-2,6,.4,true)"); await E("__T.step(4)"); await E("__T.idle()"); p = await E("__T.loc()"); ck("在月管树下跑，被吹回来", 8 < p[0] < 12, p); await E("__T.quiet()")
        await E("__T.who('oudi')"); await E("__T.walk(10.8,0)"); await E("__T.step(5)"); await E("__T.until(()=>__T.P().pipes.snoreT%3.2>0.8&&__T.P().pipes.snoreT%3.2<1.2,6)"); await E("__T.key('KeyQ')"); await E("__T.step(12)"); ck("没等呼噜就踢：只是翻个身", await E("__T.P().s.mfails===1 && !__T.P().s.pipes.includes('moon')"), await st()); await E("__T.quiet()"); await E("__T.step(12)"); await E("__T.until(()=>__T.P().pipes.snoreNow,6)"); await shot("10_moon"); await E("__T.key('KeyQ')"); await E("__T.step(12)"); ck("呼噜最响时踢开盖子", await E("__T.P().s.pipes.includes('moon')"), await st()); await mark("月管"); await E("__T.quiet()")
        # ---- 星管 ----
        await E("__T.who('paipai')"); await E("__T.route([[5,1.5],[4,-6],[-4,-13.4],[-3.6,-16.6]])"); await E("__T.key('KeyE')"); ck("没做实验不能挂", not await E("__T.P().panelOpen") and "架子" in (await st())["say"], await st()); await E("__T.quiet()"); await E("__T.route([[-3.4,-13],[-1,-11.4]])"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('{a}')") for a in ["g0", "t0"]]; await shot("11_test1"); r.append(await E("__T.click('next')")); ck("没试完不能下一步", r[-1].startswith("disabled"), r)
        for a in ["t1", "t2", "next"]: r.append(await E(f"__T.click('{a}')"))
        await shot("12_compare"); r += [await E(f"__T.click('{a}')") for a in ["next", "c2", "next", "c0"]]; ck("实验一：选错再看一次，最后完成", await E("__T.P().s.pitch.done") and all(x == "ok" for i, x in enumerate(r) if i != 2), r); await E("__T.quiet()")
        await E("__T.route([[-3.4,-13],[-3.6,-16.6]])"); await E("__T.key('KeyE')"); await shot("13_hang"); await E("__T.click('h2')"); ck("挂错只说「呜？」", "声音不对" in await E("__T.txt()"), await E("__T.txt()")); await E("__T.click('h0')"); await E("__T.click('h1')"); s = await st(); ck("三根都挂回去，三页谱子齐了", s["stage"] == "play", s); await mark("星管"); await E("__T.quiet()"); await shot("14_star")

        # ---- 北北独奏 ----
        await E("__T.who('oudi')"); await E("__T.route([[-3,-10],[3,-5],[2,0.6]])"); await E("__T.key('KeyE')"); ck("欧弟不会弹琴", "北北会" in say(await st()), await st()); await E("__T.who('beibei')"); await E("__T.route([[-3,-10],[0,-4.5],[0,-2.5]])"); await E("__T.key('KeyE')"); await E("__T.step(20)"); await shot("15_sit"); await E("__T.idle()"); r = await E("__T.bar(true)"); ck("敲错一下只重来这一句，第一句弹成", await E("__T.P().s.bars===1"), [r, await st()]); await shot("16_play"); await E("__T.idle()"); await E("__T.bar(false)"); ck("第二句", await E("__T.P().s.bars===2"), await st()); await E("__T.idle()"); await E("__T.bar(false)"); await E("__T.idle()"); s = await st(); ck("三句弹完，巨树接上第四句，花瓣路亮起来", s["stage"] == "path1" and s["active"] == "paipai" and await E("__T.P().manned('beibei')"), s); await mark("独奏"); await E("__T.quiet()")

        # ---- 花瓣路 ----
        await E("__T.route([[2.4,-6],[2.6,-20],[2.9,-23.2]])"); ck("北北自己一直弹", await E("__T.P().harp.clock>0") and await E("__T.P().posts.has('beibei')"))
        await E("__T.until(()=>__T.P().harp.on&&__T.P().harp.left<3,20)"); await E("__T.walk(6,-28.3,1.6)"); await E("__T.step(40)"); await E("__T.idle()"); s = await st(); ck("走到一半琴声停了：花瓣把人漂回岸边", s["roads"] == 0 and s["at"][2] > -24 and s["at"][1] > -0.1, s); await E("__T.quiet()")
        await E("__T.walk(2.9,-23.2)"); await E("__T.until(()=>__T.P().harp.on&&__T.P().harp.clock>1&&__T.P().harp.clock<2,20)"); await shot("17_road"); await E("__T.walk(9.2,-33)"); s = await st(); ck("琴声里走过第一段，树根固定", s["roads"] == 1 and s["stage"] == "mirror" and await E("__qhd.game.ch5.roadState(0)==='root'"), s); await mark("第一段花瓣路"); await E("__T.step(60)"); c = await E("__T.crowd()"); ck("涵涵和欧弟跟过来了", c[0] < 5, c); await E("__T.quiet()"); await shot("18_isle1")
        # 北北走开，琴声停
        await E("__T.who('beibei')"); await E("__T.walk(3,3)"); await E("__T.step(60)"); s = await st(); ck("北北走开，任务提醒回去弹", s["step"] == "back", s); hs = await E("['paipai','hanhan','oudi'].map(id=>__T.loc(id))"); ck("伙伴在岛上等，不跟着跑回来", all(h[2] < -28 for h in hs), hs); await E("__T.walk(1.6,0.7)"); await E("__T.key('KeyE')"); await E("__T.step(10)"); ck("坐回去接着弹", await E("__T.P().manned('beibei')"), await st())
        # ---- 镜子 ----
        await E("__T.who('oudi')"); await E("__T.key('KeyQ')"); ck("镜子没弄好不能踢", not await E("__T.P().s.lantern")); await E("__T.who('paipai')"); await E("__T.key('KeyQ')"); await E("__T.step(3)"); ck("派派看见三处反光", await E("__T.P().s.spied")); await shot("19_spy")
        for x, z in [(9.5, -32.4), (11.8, -34.4), (10.6, -36)]: await E(f"__T.walk({x},{z},12)"); await E("__T.key('KeyE')")
        ck("捡齐三块", await E("__T.P().s.shards.length===3"), await E("__T.P().s.shards")); await E("__T.walk(9.3,-34.4)"); await E("__T.key('KeyE')"); ck("拼好镜子", await E("__T.P().s.mirror===1"), await st()); await E("__T.key('KeyE')"); ck("转一下，照到别处", await E("__T.P().s.mirror===1")); await E("__T.key('KeyE')"); await E("__T.step(8)"); ck("照到对面灯笼", await E("__T.P().s.mirror===2"), await st()); await shot("20_mirror"); await E("__T.quiet()"); await E("__T.who('oudi')"); await E("__T.key('KeyQ')"); await E("__T.step(14)"); s = await st(); ck("踢开灯笼盖", s["stage"] == "path2", s); await mark("镜子和灯笼"); await E("__T.quiet()")
        await E("__T.who('paipai')"); await E("__T.walk(7.6,-35.6)"); await E("__T.until(()=>__T.P().harp.on&&__T.P().harp.clock>1&&__T.P().harp.clock<2,20)"); await E("__T.walk(-4,-43.4)"); await shot("21_drown"); await E("__T.idle()"); s = await st(); ck("第二段：咚咚声盖住琴声，漂到小岛二", s["stage"] == "drum" and s["roads"] == 2 and await E("__T.P().harp.covered"), s); hs = await E("['paipai','hanhan','oudi'].map(id=>__T.loc(id))"); ck("三个人都上了小岛", all(abs(h[0] + 8) < 4.6 and abs(h[2] + 46) < 4.6 and h[1] > -0.1 for h in hs), hs); await mark("第二段花瓣路"); await E("__T.quiet()"); await shot("22_big")
        # ---- 大鼓肚兽 ----
        await E("__T.who('paipai')"); await E("__T.walk(-6.6,-46.6)"); await E("__T.hold('KeyE',1)"); ck("没做实验先看小鼓", "小鼓" in (await st())["say"] and not await E("__T.P().s.calm"), await st()); await E("__T.walk(-9.2,-45)"); await E("__T.key('KeyE')"); r = [await E(f"__T.click('{a}')") for a in ["g1", "t0", "t1", "t2"]]; await shot("23_test2"); r += [await E(f"__T.click('{a}')") for a in ["next", "next", "c1", "next", "c0"]]; ck("实验二完成", await E("__T.P().s.skin.done") and all(x == "ok" for x in r), r); await mark("实验二"); await E("__T.quiet()")
        await E("__T.who('oudi')"); await E("__T.walk(-6.6,-46.6)"); await E("__T.hold('KeyE',1)"); ck("欧弟让派派来", not await E("__T.P().s.calm")); await E("__T.who('paipai')"); await E("__T.walk(-6.5,-46.7)"); await E("__T.hold('KeyE',1.5)"); await E("__T.step(5)"); ck("松手早了，条会退", await E("!__T.P().s.calm && __T.P().isle.hold<1.6")); await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE'}))"); await E("__T.step(28)"); await shot("24_hug"); await E("__T.step(6)"); await E("dispatchEvent(new KeyboardEvent('keyup',{code:'KeyE'}))"); await E("__T.idle()"); s = await st(); ck("派派让它安静下来", s["stage"] == "path3" and await E("!__T.P().harp.covered"), s); await mark("大鼓肚兽"); await E("__T.quiet()")
        await E("__T.walk(-6.7,-49.4)"); await E("__T.until(()=>__T.P().harp.on&&__T.P().harp.clock>1&&__T.P().harp.clock<2,20)"); await E("__T.walk(-2,-62.6)"); await E("__T.step(4)"); await E("__T.idle()"); s = await st(); ck("第三段，八个人在巨树下会合", s["stage"] == "chorus" and s["roads"] == 3, s); hs = await E("Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)])"); ck("八个人都到了", len(hs) == 8 and all(h[3] < -61 for h in hs), hs); await mark("第三段花瓣路"); await E("__T.quiet()"); await shot("25_tree")

        # ---- 合奏 ----
        await E("__T.walk(0,-70.4)"); await E("__T.key('KeyE')"); ck("这条树根没动静", not await E("__T.P().s.root") and "一动也不动" in say(await st()), await st()); await E("__T.route([[3,-69.5],[5.1,-72.1]])"); await E("__T.key('KeyE')"); await E("__T.step(5)"); await shot("26_root"); await E("__T.idle()"); ck("花瓣会跳的那条", await E("__T.P().s.root"), await st()); await E("__T.quiet()")
        await E("__T.route([[5.4,-69],[3.4,-68.8]])"); await E("__T.key('KeyE')"); ck("还没轮到北北", await E("__T.P().s.voices.length===0"))
        play = "(()=>{for(let k=0;k<2;k++){const G=__T.P().tree; __T.until(()=>!G.game||G.off(G.game.who)<0.1,8); if(!G.game) break; __T.key('KeyF'); __T.step(6);}})()"
        await E("__T.who('hanhan')"); await E("__T.route([[1.6,-67],[0,-69]])"); await E("__T.key('KeyE')"); await E("__T.until(()=>__T.P().tree.off('hanhan')>0.6,5)"); await E("__T.key('KeyF')"); ck("敲错一拍，只补这一下", await E("__T.P().tree.game && __T.P().tree.game.n===0 && __T.P().tree.game.fails===1")); await shot("27_voice"); await E(play); ck("涵涵的鼓加进来", await E("__T.P().s.voices.join()==='hanhan'"), await st()); await E("__T.quiet()")
        await E("__T.who('beibei')"); await E("__T.route([[-1,-66.4],[2.6,-66.4],[3.6,-68.8]])"); await E("__T.key('KeyE')"); await E("__T.bar(true)"); ck("北北的石琴加进来", await E("__T.P().s.voices.length===2"), await st()); await E("__T.quiet()")
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); await E("__qhdChapter('ch5')"); await asyncio.sleep(3); await E("__T.step(4)"); s = await st(); ck("合奏到一半退出再进：两个声部还在", s["stage"] == "chorus" and s["voices"] == "hanhan,beibei" and await E("__T.P().manned('hanhan')&&__T.P().manned('beibei')"), s)
        await E("__T.who('oudi')"); await E("__T.route([[-3,-65],[-6.4,-69.6]])"); await E("__T.key('KeyE')"); await E(play); await E("__T.who('paipai')"); await E("__T.route([[2.4,-64.6],[8.4,-66],[7.8,-69.8]])"); await E("__T.key('KeyE')"); await E(play); s = await st(); ck("四个声部都有了", s["voices"].count(",") == 3 and s["step"] == "count", s); await E("__T.quiet()"); await shot("28_four")
        await E("__T.key('KeyF')"); ck("派派不能数拍子", not await E("!!__T.P().shout")); await E("__T.who('beibei')"); r1 = await E("__T.shout('early')"); await E("__T.quiet()"); r2 = await E("__T.shout('none')"); ck("早按、不按：重来", r1 == r2 == "done" and await E("__T.P().s.cfails===2 && !__T.P().s.sung"), [r1, r2]); await E("__T.quiet()"); await E("__T.shout('ok')"); await E("__T.step(40)"); await shot("29_bloom"); await E("__T.step(50)"); await shot("30_all"); await E("__T.idle()"); ck("一起唱，花全开了", await E("__T.P().s.sung && __qhd.game.ch5.blooms.every(b=>b>0.9)"), await E("__qhd.game.ch5.blooms")); await mark("合奏"); await E("__T.quiet()"); await shot("31_after")
        await E("__T.route([[4,-64.6],[9.4,-67],[10.6,-72.8]])"); await E("__T.key('KeyE')"); await E("__T.step(5)"); ck("笔记石", await E("__T.P().s.stone"), await st()); await E("__T.quiet()"); await E("__T.route([[11,-79],[10.8,-82.8],[14,-84.2]])"); s = await st(); ck("走上树枝桥，整章通关", s["stage"] == "done" and "完成" in await E("__T.txt()"), s); await mark("通关"); await shot("32_done")
        await E("__T.click('notes')"); a = await E("__T.txt()"); await shot("33_note1"); await E("__T.click('p1')"); c = await E("__T.txt()"); await shot("34_note2"); await E("__T.click('p2')"); d = await E("__T.txt()"); await shot("35_note3"); ck("两页实验有结论，羊皮书那页有中文", "声音越高" in a and "不动就停了" in c and "listen 听" in d and "安静地等" in d, [a, c, d]); await E("__T.click('close')")
        miss = await E("[...new Set((window.__qhdLines?.missing??['没加载到']).filter(x=>!x.startsWith('null')))]"); ck("没有漏配的台词", not miss, miss)
        ck("没有不会响的声音", len(await E("[...new Set(__T.P().snd.log)]")) > 0, None)
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); end = await E("({c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length, p:!!document.getElementById('ch5panel'), h:!!document.getElementById('ch5hud')})"); ck("回第一章：全部释放", end["c"] == base["c"] and end["a"] == base["a"] and not end["p"] and not end["h"], [base, end])
        ck("页面没有报错", not R["errors"], R["errors"][:5]); await b.close()
    bad = [c for c in R["checks"] if not c[1]]; R["passed"] = f"{len(R['checks'])-len(bad)}/{len(R['checks'])}"; json.dump(R, open(OUT + "/report.json", "w"), ensure_ascii=False, indent=1); print("结果", R["passed"], "用时", R["marks"][-1] if R["marks"] else None, R.get("frames") and ("每帧最多", max(f[0] for f in R["frames"].values()), "次，三角面最多", max(f[1] for f in R["frames"].values()))); sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
