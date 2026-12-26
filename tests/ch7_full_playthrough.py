"""第七章整章自动通关：像孩子一样走路、按键、点面板，从大圆坑玩到合影和片尾。
途中故意犯错（挑错人、踢错藤、踢早、没上看台就推石头、弹错石琴、敲错花枝、鼓敲早、齿轮转的时候硬走、门合上、没问就喊、口令喊早 / 不按、水浇多了），确认都不惩罚、不卡死。
同时检查：中途离开再进能接上、离开后碰撞体和角色全部释放、提示会升级、别的章节存档不受影响。
用法：python3 tests/ch7_full_playthrough.py <网址> <输出目录> [shots] [先后顺序，如 gcwr]    网址带 ?intro=0&quality=low&warm=0&env_manifest="""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
H = r"""
window.__T = {
  g(){ return __qhd.game }, P(){ return __qhd.game.ch7Play }, O(){ return __qhd.game.ch7.world(0,0,0) },
  loc(id){ const O=this.O(), p=(id?this.g().actors[id]:this.g().leader).pos; return [+(p.x-O.x).toFixed(2), +p.y.toFixed(2), +(p.z-O.z).toFixed(2)] },
  step(n=1,dt=0.1){ window.__qhdFixedDt=dt; for(let i=0;i<n;i++) __qhdStep(); window.__qhdFixedDt=1/30; },
  dn(c){ dispatchEvent(new KeyboardEvent('keydown',{code:c})) }, up(c){ dispatchEvent(new KeyboardEvent('keyup',{code:c})) },
  key(c){ this.dn(c); this.step(1,1/30); this.up(c); this.step(1,1/30); },
  hold(c,t){ this.dn(c); this.step(Math.ceil(t*20),0.05); this.up(c); this.step(1,0.05); },
  walk(x,z,maxT=40,near=0.4,run=true){ const O=this.O(); let t=0; window.__qhdTestRun=run; while(t<maxT){ const p=this.g().leader.pos, dx=O.x+x-p.x, dz=O.z+z-p.z, d=Math.hypot(dx,dz); if(d<near) break; window.__qhdTestWish={x:dx/d,z:dz/d}; this.step(1,0.05); t+=0.05; if(this.P()&&this.P().busy) break; } window.__qhdTestWish=null; window.__qhdTestRun=false; this.step(2,0.1); return +t.toFixed(1); },
  route(ps,run=true){ let t=0; for(const [x,z] of ps) t+=this.walk(x,z,40,0.45,run); return +t.toFixed(1); },
  who(id){ const i=this.g().squad.indexOf(id); if(i<0) return 'no-'+id; if(this.g().active!==id) this.key('Digit'+(i+1)); return this.g().active; },
  isle(k){ for(let i=0;i<5&&this.P().s.isle!==k;i++){ this.key('KeyG'); this.step(2) } return this.P().s.isle===k },
  click(a){ const b=document.querySelector(`#ch7panel button[data-a="${a}"]`); if(!b) return 'none:'+a; if(b.disabled) return 'disabled:'+a; b.click(); this.step(1); return 'ok'; },
  clicks(l){ return l.map(a=>this.click(a)); },
  txt(){ const p=document.getElementById('ch7panel'); return p?p.innerText.replace(/\s+/g,' '):'' },
  quiet(max=80){ let t=0; while((this.g().ui.busy()||this.P().busy)&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  idle(max=60){ let t=0; while(this.P().busy&&t<max){ this.step(1); t+=.1 } return +t.toFixed(1) },
  until(f,max=60,dt=1/30){ let t=0; const ok=()=>{try{return f()}catch(e){return false}}; while(!ok()&&t<max){ this.step(1,dt); t+=dt } return +t.toFixed(1) },
  shout(how){ const P=this.P(); if(!P.shout) return 'no-shout'; let t=0; while(P.shout&&t<7){ if(how==='early'&&P.shout.t>0.5&&P.shout.t<1){ this.key('KeyF'); break; } if(how==='ok'&&P.shout.t>=1.85){ this.key('KeyF'); break; } this.step(1,1/30); t+=1/30; } this.step(2); return P.shout?'stuck':'done'; },
  // 照着三级提示推石水槽：每次推亮起来的那块
  slabs(max=30){ const P=this.P(), w=P.isle.wheel, S={0:2,3:0,4:2,7:0,8:2}; let n=0; for(const k of [0,3,4,7,8]) while(P.s.rot[k]%4!==S[k]&&n<max&&!P.busy){ const q=[-18.6+((k%3)-1)*1.6, -51.2+(((k/3)|0)-1)*1.6]; const c=[[q[0],q[1]+0.8],[q[0]+0.8,q[1]],[q[0],q[1]-0.8],[q[0]-0.8,q[1]]]; const O=this.O(); P.place('tangtuan', k===0?[q[0],q[1]+0.8]:k===3?[q[0]-0.8,q[1]]:k===4?[q[0],q[1]+0.8]:k===7?[q[0],q[1]-0.8]:[q[0]+0.8,q[1]]); this.step(1); const a=P.g.actors.tangtuan; a.faceTo(P.W(q[0],q[1])); this.step(3); a.faceTo(P.W(q[0],q[1])); this.key('KeyE'); this.step(6); n++; } return n; },
  crowd(){ const ids=this.g().squad.filter(i=>!this.P().posts.has(i)), L=this.loc(), p=ids.map(i=>this.loc(i)); let far=0, near=9; p.forEach((a,i)=>{ far=Math.max(far,Math.hypot(a[0]-L[0],a[2]-L[2])); p.forEach((b,j)=>{ if(j>i) near=Math.min(near,Math.hypot(a[0]-b[0],a[2]-b[2])); }); }); return [+far.toFixed(2),+near.toFixed(2)]; },
  res(){ return {c:__qhd.ph.world.colliders.len(), a:Object.keys(__qhd.game.actors).length}; },
  st(){ const P=this.P(); if(!P) return null; const s=P.s; return {stage:s.stage, step:P.part().step(), isle:s.isle, half:Object.values(s.half).join(''), active:this.g().active, squad:this.g().squad.join(), at:this.loc(), time:+s.time.toFixed(1), hint:P.lastHint, busy:P.busy, say:document.getElementById('say').hidden?'':document.getElementById('say').innerText.replace(/\s+/g,' '), obj:document.getElementById('objective').innerText.replace(/\s+/g,' ')} },
};"""
async def main():
    URL, OUT = sys.argv[1], sys.argv[2]; SHOTS = 'shots' in sys.argv; os.makedirs(OUT, exist_ok=True); SEQ = next((a for a in sys.argv[3:] if sorted(a) == sorted('gwcr')), 'gwcr')
    R = {"checks": [], "marks": [], "errors": [], "order": SEQ}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720} if SHOTS else {"width": 960, "height": 540}); pg.set_default_timeout(600000)
        pg.on("pageerror", lambda e: R["errors"].append(str(e)[:400]))
        await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached")
        await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s)
        def ck(name, ok, info=None): R["checks"].append([name, bool(ok), info]); print(("OK  " if ok else "FAIL"), name, "" if ok else json.dumps(info, ensure_ascii=False)[:700], flush=True)
        async def mark(n):
            s = await E("__T.st()"); R["marks"].append([n, s["time"]]); print(f"-- {n} {s['time']}s", flush=True)
        async def shot(n):
            if not SHOTS: return
            await E("window.__qhdNoRender=false; __T.step(2,1/30)"); await pg.screenshot(path=f"{OUT}/{n}.png"); f = await E("__qhd.frameStats"); R.setdefault("frames", {})[n] = [f["calls"], f["triangles"]]; o = await E("(()=>{const b=document.querySelector('#ch7panel .bd');return b?b.scrollHeight-b.clientHeight:0})()"); o > 2 and R.setdefault("over", {}).update({n: o}); await E("window.__qhdNoRender=true")
        st = lambda: E("__T.st()"); say = lambda s: s["say"].replace(" ", ""); S = lambda k: E(f"__T.P().s.{k}")
        async def heard(): R["snd"] = sorted(set(R.get("snd", [])) | set(await E("[...new Set(__T.P().snd.log)]")))
        async def again(name, cond):
            await heard(); await E("__qhdChapter('ch1')"); await E("__T.step(3)"); c = await E("__T.res()"); await E("__qhdChapter('ch7')"); await asyncio.sleep(3); await E("__T.step(4)"); s = await st(); ck(name, c == base and await E(cond), [base, c, s]); await E("__T.quiet()")
        await E("__T.step(10,1/30)"); await E("(()=>{const g=__qhd.game; g.cp='north'; g.openGate(true); g.save();})()"); await E("__T.step(30)")
        base = await E("__T.res()")
        await E("__qhdChapter('ch7')"); await asyncio.sleep(4); await E("__T.step(3)"); s = await st(); ck("进入第七章，八个人都在", s and s["stage"] == "pit" and await E("Object.keys(__T.g().actors).length") == 8, s); await shot("01_pit")

        # ---- 大圆坑 ----
        await E("__T.quiet()"); await E("__T.walk(5.2,77.6)"); await E("__T.key('KeyE')"); ck("石碑上的字", "石碑" in say(await st()), await st()); await E("__T.quiet()"); await E("__T.walk(0,74)"); await E("__T.step(20)"); await shot("02_meet"); await E("__T.step(26)"); await shot("02_up"); await E("__T.idle()"); s = await st(); ck("发现大树在天上", s["step"] == "root0", s); await E("__T.quiet()")
        await again("开头退出再进", "__T.P().s.met && __T.P().s.stage==='pit'"); await E("__T.walk(0,64,4)"); p = await E("__T.loc()"); ck("掉不进大圆坑", p[2] > 67.6, p); await E("__T.walk(0,69.8)"); await E("__T.key('KeyE')"); await E("__T.step(45)"); await shot("03_chain"); await E("__T.idle()"); s = await st(); ck("乱拉一气，八个人被带上天", s["stage"] == "pairs", s); await mark("大圆坑")

        # ---- 分组 ----
        await E("__T.step(5)"); await shot("04_mist"); await E("__T.idle()"); ck("涵涵不安排，先问大家", await S("told")); await shot("05_ask"); await E("__T.quiet()"); SG = await E("(()=>{const o={};for(const k of ['glass','wheel','cherry','gear']){const p=__T.P();p.s.picked;o[k]=null}return o})()")
        pos = {"glass": [-5.2, -21.4], "cherry": [5.2, -21.4], "wheel": [-5.6, -36.6], "gear": [5.6, -36.6]}
        await E("__T.walk(-4.6,-21.6)"); await E("__T.key('KeyE')"); await shot("06_sign"); r = await E("__T.click('a0')"); a = await E("__T.txt()"); ck("挑错人：自己说不太会，马上再挑", "不太会" in a and r == "ok", a); await E("__T.click('close')")
        PICK = {"glass": ["佑佑", "欧弟"], "cherry": ["派派", "北北"], "wheel": ["汤团", "甲寻"], "gear": ["甲溯", "涵涵"]}
        for k, way in (("glass", []), ("wheel", [[-6.4, -27], [-6.2, -33.5]]), ("gear", [[-3, -36.6], [3, -36.8]]), ("cherry", [[6.4, -33], [6.6, -26.5]])):
            if way: await E(f"__T.route({way})")
            sg = await E(f"(()=>{{const u={{glass:[-.743,.669],wheel:[-.743,-.669],cherry:[.743,.669],gear:[.743,-.669]}}['{k}'],s=u[0]<0?1:-1;return [u[0]*9.3+u[1]*1.9*s,-30+u[1]*9.3-u[0]*1.9*s]}})()"); await E(f"__T.walk({sg[0]},{sg[1]},12,1.4)"); await E("__T.key('KeyE')")
            r = await E("(names)=>names.map(n=>{const b=[...document.querySelectorAll('#ch7panel .cards button')].find(b=>b.textContent.includes(n)); if(!b) return 'none'; b.click(); __T.step(1); return 'ok'})".replace("(names)=>", "(()=>{const names=" + json.dumps(PICK[k], ensure_ascii=False) + "; return ") + "})()"); ck("分好一组：" + k, await E(f"__T.P().s.picked.includes('{k}')"), [r, await st()])
            if k == "wheel": await again("分组到一半退出再进", "__T.P().s.picked.length===2")
        await E("__T.step(48)"); await shot("07_yawn"); await E("__T.idle()"); s = await st(); ck("雾打哈欠，把四组送到岛上", s["stage"] == "isles" and s["squad"] == "youyou,oudi", s); await E("__T.quiet()"); await mark("分组")
        p = await E("Object.fromEntries(Object.keys(__T.g().actors).map(i=>[i,__T.loc(i)]))"); ck("八个人各在自己的岛上", all(abs(v[1]) < 0.3 for v in p.values()) and p["tangtuan"][0] < -12 and p["tangtuan"][2] < -40 and p["hanhan"][0] > 12 and p["beibei"][2] > -20, p)
        await E("__T.walk(-13.4,-18,6)"); p = await E("__T.loc()"); ck("桥松着，走不上去", p[0] < -14.0, p)
        L = []
        for _ in range(4): await E("__T.key('KeyG')"); await E("__T.step(2)"); L.append(await S("isle"))
        ck("按 G 能走遍四座岛", sorted(L) == sorted(["glass", "wheel", "cherry", "gear"]), L)

        # ---- 四座岛：每座岛一个「前一半」「后一半」 ----
        async def g1():
            await E("__T.isle('glass')"); await E("__T.who('oudi')"); await E("__T.route([[-20,-14],[-19,-15.6]])"); await E("__T.key('KeyQ')"); await E("__T.step(30)"); ck("踢错藤：一拉就断，让佑佑看书", not await S("vine"), await st()); await E("__T.quiet()"); await E("__T.who('youyou')"); await E("__T.key('KeyQ')"); await shot("10_book"); a = await E("__T.txt()"); ck("植物图鉴", "三片叶子一组" in a, a); await E("__T.click('close')"); await E("__T.quiet()")
            await E("__T.who('oudi')"); await E("__T.walk(-20.6,-15.6)"); await E("__T.step(3)"); await shot("11_rack"); await E("__T.key('KeyQ')"); await E("__T.step(12)"); ck("踢下葛藤", await S("vine"), await st()); await E("__T.quiet()"); await E("__T.key('KeyQ')"); ck("没站好不能踢", await S("half.glass") == 0); await E("__T.walk(-18.6,-14.8,12,0.3)"); await E("__T.until(()=>__T.P().mist.phase>0.2&&__T.P().mist.phase<0.6,8)"); await shot("12_exhale"); await E("__T.key('KeyQ')"); await E("__T.step(24)"); ck("踢早了：球被吹回来，藤还在", await S("half.glass") == 0 and await S("kfails") == 1 and await S("vine"), await st()); await E("__T.quiet()")
            await E("__T.walk(-18.6,-14.8,12,0.3)"); await E("__T.until(()=>__T.P().mist.phase>1.1&&__T.P().mist.phase<1.5,9)"); await shot("13_inhale"); await E("__T.key('KeyQ')"); await E("__T.step(14)"); await shot("14_fly"); await E("__T.idle()"); ck("吸气时踢：长藤送到雪地水车", await S("half.glass") == 1, await st()); await E("__T.quiet()")
        async def w1():
            await E("__T.isle('wheel')"); await E("__T.who('tangtuan')"); await E("__T.route([[-18.6,-48.4]])"); await E("__T.P().g.actors.tangtuan.faceTo(__T.P().W(-18.6,-49.6))"); await E("__T.key('KeyE')"); r = await S("rot.join()"); ck("没人看水路，先不推", r == "0,1,2,2,0,0,1,3,1", [r, await st()]); await E("__T.quiet()"); await E("__T.who('jiaxun')"); await E("__T.walk(-15.6,-47.8)"); await E("__T.key('KeyE')"); await E("__T.idle()"); await E("__T.step(5)"); ck("甲寻站上看台", await S("up") and (await E("__T.loc('jiaxun')"))[1] > 1.2, await E("__T.loc('jiaxun')")); await shot("15_tower"); await E("__T.quiet()")
            await E("__T.who('tangtuan')"); await E("__T.walk(-19.4,-49.6)"); await E("__T.step(20)"); await shot("16_slabs"); await E("__T.key('KeyE')"); r = await S("rot.join()"); ck("汤团推一下转 90 度", r != "0,1,2,2,0,0,1,3,1", r); await again("推到一半退出再进：石头还在原样", f"__T.P().s.rot.join()==='{r}' && __T.P().manned('jiaxun')")
            await E("__T.isle('wheel')"); await E("__T.who('tangtuan')"); await E("(()=>{for(let i=0;i<3;i++)__T.key('KeyH')})()"); ck("石水槽提示升到第三级，亮出下一块", (await st())["hint"]["tier"] == 3 and await E("__T.P().isle.wheel.hintT>0"), await st()); n = await E("__T.slabs()"); await E("__T.step(12)"); await shot("17_flow"); await E("__T.idle()"); ck("水路接通，流向小温室", await S("half.wheel") == 1, [n, await S("rot"), await st()]); await E("__T.quiet()")
        async def c1():
            await E("__T.isle('cherry')"); await E("__T.who('beibei')"); await E("__T.walk(17,-10.9)"); await E("__T.key('KeyJ')"); ck("还不知道怎么弹", await S("note") == 0 and "不知道" in say(await st()), await st()); await E("__T.who('paipai')"); await E("__T.walk(20,-15)"); await E("__T.key('KeyQ')"); await E("__T.step(4)"); await shot("18_petals"); ck("派派看出先后", await S("seen")); await E("__T.quiet()"); await E("__T.who('beibei')"); await E("__T.walk(21.6,-8.7)"); await E("__T.key('KeyE')"); await E("__T.step(18)"); await shot("19_pulse"); await E("__T.idle()"); ck("北北听出几下", await S("heard")); await E("__T.quiet()")
            await E("__T.walk(17,-10.9)"); await E("__T.step(3)"); await shot("20_harp"); await E("__T.key('KeyK')"); ck("第一个对了", await S("note") == 1); await E("__T.key('KeyJ')"); await E("__T.key('KeyL')"); ck("弹错只重来这一个", await S("note") == 1, await S("note")); await E("__T.key('KeyJ')"); await E("__T.key('KeyJ')"); ck("叶叶", await S("note") == 2); await again("弹到一半退出再进", "__T.P().s.note===2 && __T.P().s.isle==='cherry'"); await E("__T.isle('cherry')"); await E("__T.who('beibei')"); await E("__T.walk(17,-10.9)"); await E("__T.key('KeyL')"); await E("__T.key('KeyK')"); await E("__T.key('KeyK')"); await E("__T.step(14)"); await shot("21_song"); await E("__T.idle()"); ck("大树的歌飘向齿轮小门", await S("half.cherry") == 1, await st()); await E("__T.quiet()")
        async def r1():
            await E("__T.isle('gear')"); await E("__T.who('jiashuo')"); await E("__T.walk(20.4,-47.6)"); await E("__T.key('KeyE')"); ck("没有鼓声，先不进洞", await E("!__T.P().isle.gear.inside")); await E("__T.who('hanhan')"); await E("__T.walk(16.6,-45.2)"); await E("__T.key('KeyF')"); await E("__T.quiet()"); await E("__T.until(()=>{const u=__T.P().isle.gear.drumT%1;return u>0.15&&u<0.4},6)"); await E("__T.key('KeyF')"); ck("鼓敲早了，不算", await E("__T.P().isle.gear.hits") == 0); 
            for i in range(3):
                await E("__T.until(()=>{const u=__T.P().isle.gear.drumT%1;return u>0.7&&u<0.95},9)"); i == 1 and await shot("22_drum"); await E("__T.key('KeyF')")
            ck("三下定好鼓点", await S("drum"), await st()); await E("__T.quiet()"); await E("__T.walk(20.4,-47.6)"); await E("__T.key('KeyE')"); ck("涵涵太高，进不去", await E("!__T.P().isle.gear.inside")); await E("__T.who('jiashuo')"); await E("__T.walk(20.4,-47.6)"); await E("__T.key('KeyE')"); await E("__T.step(4)"); ck("甲溯钻进齿轮房", await E("__T.P().isle.gear.inside")=="cave", await st()); await shot("23_cogs")
            await E("__T.until(()=>{const c=__T.P().isle.gear.clock%3.61;return c<0.2},9)"); await E("__T.walk(304,0,3)"); await E("__T.step(8)"); p = await E("__T.loc()"); ck("转的时候走：推回上一格", p[0] < 303 and await S("gate") == 0, p); await E("__T.quiet()")
            for i, x in enumerate((306, 310, 314)):
                await E("__T.until(()=>{const c=__T.P().isle.gear.clock%3.61;return c>1.9&&c<2.1},9)"); await E(f"__T.walk({x},0,1.6,0.3)"); await E("__T.idle()"); await E("__T.step(2)"); ck(f"过第 {i+1} 个齿轮", await S("gate") == i + 1, [await E("__T.loc()"), await S("gate")])
                if i == 0: await E("__T.who('hanhan')"); await E("__T.step(4)"); ck("换到涵涵，镜头回到岛上", not await E("!!__qhd.camOverride")); await E("__T.who('jiashuo')"); await E("__T.step(2)")
            await E("__T.walk(315.3,0,5)"); await E("__T.key('KeyE')"); await E("__T.step(32)"); await shot("24_lamp"); await E("__T.idle()"); ck("大灯亮了，照向樱花石琴", await S("half.gear") == 1, await st()); await E("__T.quiet()")
        async def g2():
            await E("__T.isle('glass')"); await E("__T.who('youyou')"); await E("__T.walk(-16.6,-8.6)"); await E("__T.key('KeyE')"); r = await E("__T.clicks(['g1','t0'])"); await shot("30_root"); r += await E("__T.clicks(['next'])"); ck("没试完不能下一步", r[-1].startswith("disabled"), r); r = await E("__T.clicks(['t1'])"); await shot("31_root2"); r += await E("__T.clicks(['next'])"); await shot("32_compare"); r += await E("__T.clicks(['next','c1','next','c2','next','c0'])"); ck("实验一：两个错结论都让再看一眼", all(x == "ok" for x in r) and await S("root.done"), r); await E("__T.quiet()")
            await E("__T.who('oudi')"); await E("__T.walk(-20.4,-8.9)"); await E("__T.key('KeyE')"); ck("浇水让佑佑来", await S("half.glass") == 1); await E("__T.who('youyou')"); await E("__T.walk(-20.4,-8.9)"); await E("__T.key('KeyE')"); await E("__T.step(40)"); await shot("33_bridge"); await E("__T.idle()"); ck("小温室修好，桥绷紧", await S("half.glass") == 2 and await E("__qhd.game.ch7.isOpen('glass')"), await st()); await E("__T.quiet()")
        async def w2():
            await E("__T.isle('wheel')"); await E("__T.who('jiaxun')"); await E("__T.walk(-16.4,-44)"); await E("__T.key('KeyE')"); r = await E("__T.clicks(['g1','t0','t1','t2'])"); await shot("34_strand"); r += await E("__T.clicks(['next','next','c2','next','c1','next','c0'])"); ck("实验二", all(x == "ok" for x in r) and await S("strand.done"), r); await E("__T.quiet()"); await E("__T.route([[-19,-45],[-24,-45.8]])"); await E("__T.walk(-26.1,-46.3,8,0.25)"); await E("__T.key('KeyE')"); ck("紧的那根不用拉", await S("tight.length") == 0); await shot("35_strands")
            for i, k in enumerate((1, 4, 6)): await E(f"__T.walk({-26.1 + k * 0.42},-46.4,6,0.16,false)"); await E("__T.key('KeyE')"); ck(f"拉紧第 {i+1} 根", await S("tight.length") == i + 1, [await S("tight"), await E("__T.loc()")])
            await E("__T.walk(-24.6,-45.4)"); await E("__T.hold('KeyE',1)"); ck("水车太重，甲寻拉不动", await S("half.wheel") == 1); await E("__T.who('tangtuan')"); await E("__T.route([[-20,-45.4],[-24.4,-45.6]])"); await E("__T.hold('KeyE',1.2)"); await E("__T.step(3)"); ck("松手只退一点", await S("half.wheel") == 1); await E("__T.dn('KeyE')"); await E("__T.step(20)"); await shot("36_haul"); await E("__T.until(()=>__T.P().s.half.wheel===2,8)"); await E("__T.up('KeyE')"); await E("__T.idle()"); ck("水车转起来", await S("half.wheel") == 2, await st()); await E("__T.quiet()")
        async def c2():
            await E("__T.isle('cherry')"); await E("__T.who('paipai')"); await E("__T.walk(21.2,-11.6)"); await E("__T.key('KeyQ')"); await E("__T.step(4)"); await E("__T.who('beibei')"); await E("__T.walk(17,-10.9)"); await E("__T.until(()=>__T.P().isle.cherry.showT<0,20)"); await E("__T.step(2)"); await shot("37_twig"); await E("__T.key('KeyL')"); ck("敲错了：派派再喊一次", await S("round") == 0)
            K = ["KeyJ", "KeyK", "KeyL"]
            for i, rr in enumerate(([0], [2, 1], [1, 0, 2])):
                await E("__T.until(()=>__T.P().isle.cherry.showT>=0,20)"); await E("__T.until(()=>__T.P().isle.cherry.showT<0,30)"); await E("__T.step(1)")
                if i == 1: await E("(()=>{for(let i=0;i<3;i++)__T.key('KeyH')})()"); ck("花枝提示：石头亮起来", await E("__T.P().isle.cherry.hintT>0"))
                for k in rr: await E(f"__T.key('{K[k]}')"); await E("__T.step(2)")
                ck(f"第 {i+1} 轮", await S("round") == i + 1, [await S("round"), await st()])
            await E("__T.step(12)"); await shot("38_bloom"); await E("__T.idle()"); ck("樱花全开", await S("half.cherry") == 2, await st()); await E("__T.quiet()")
        async def r2():
            await E("__T.isle('gear')"); await E("__T.who('jiashuo')"); await E("__T.walk(20.4,-47.4)"); await E("__T.key('KeyE')"); ck("甲溯推不动门", await E("!__T.P().isle.gear.inside")); await E("__T.who('hanhan')"); await E("__T.walk(20.6,-47.5)"); await E("__T.hold('KeyE',1.2)"); await E("__T.step(3)"); ck("涵涵顶住门", await E("__T.P().isle.gear.hold>8"), await st()); await shot("39_hold"); await E("__T.who('jiashuo')"); await E("__T.walk(20.4,-47.4,4)"); await E("__T.key('KeyE')"); await E("__T.step(2)"); await E("__T.walk(332,0.3,4)"); await E("__T.key('KeyE')"); await E("__T.step(5)"); await shot("40_dials"); d = await S("dials.join()"); ck("转了一下左边", d == "3,4", d)
            await E("__T.until(()=>__T.P().isle.gear.hold<=0,16)"); await E("__T.step(5)"); s = await st(); p = await E("__T.loc('jiashuo')"); ck("时间到：甲溯出来，转好的还在", p[0] < 25 and await S("dials.join()") == "3,4", [p, s]); await E("__T.quiet()"); await E("__T.who('hanhan')"); await E("__T.walk(20.6,-47.5)"); await E("__T.hold('KeyE',1.2)"); await E("__T.who('jiashuo')"); await E("__T.walk(20.4,-47.4,4)"); await E("__T.key('KeyE')"); await E("__T.walk(332,0.3,4)"); await E("__T.key('KeyE')"); await E("__T.step(2)"); await E("__T.key('KeyE')"); await E("__T.walk(335,0.3,4)"); await E("__T.key('KeyE')"); await E("__T.step(2)"); await E("__T.key('KeyE')"); await E("__T.idle()"); ck("两个转盘转好，八块石座升起", await S("half.gear") == 2, [await S("dials"), await st()]); await E("__T.quiet()")
        F = {"g": (g1, g2), "w": (w1, w2), "c": (c1, c2), "r": (r1, r2)}; PAIR = {"g": "w", "w": "g", "c": "r", "r": "c"}; NM = {"g": "小温室", "w": "雪地水车", "c": "樱花石琴", "r": "齿轮小门"}; did, half = [], set()
        for k in SEQ:
            await F[k][0](); half.add(k)
            if PAIR[k] not in half:
                s = await st(); ck(f"{NM[k]}：后一半在等东西", s["step"] == "wait" and "G" in s["obj"], s); await mark(NM[k] + "前半")
            else:
                await mark(NM[k] + "前半"); j = PAIR[k]; await F[j][1](); did.append(j); await mark(NM[j] + "后半"); ck("修好的岛提示去下一座", (await st())["step"] in ("fin", "watch", "f_wheel") or len(did) == 4, await st())
                await F[k][1](); did.append(k); await mark(NM[k] + "后半")
        # ---- 雾醒了 ----
        await E("__T.idle()"); await E("__T.until(()=>__T.P().fogPart.dark==='wheel'&&!__T.P().busy,30)"); s = await st(); ck("四座岛都亮，雾醒了，吹暗雪地水车", s["stage"] == "fog" and s["step"] == "f_wheel", s); await shot("50_dark"); await again("雾吹到一半退出再进", "__T.P().s.stage==='fog' && __T.P().s.fround===0"); await E("__T.until(()=>__T.P().fogPart.dark==='wheel'&&!__T.P().busy,30)")
        await E("__T.isle('wheel')"); await E("__T.who('tangtuan')"); await E("__T.route([[-22,-45.4],[-24.4,-45.6]])"); await E("__T.dn('KeyE')"); await E("__T.until(()=>__T.P().s.fround===1,8)"); await E("__T.up('KeyE')"); ck("水车再转起来，灯亮了", await S("fround") == 1, await st()); await E("__T.step(56)"); await shot("51_blow"); await E("__T.until(()=>__T.P().fogPart.dark==='cherry'&&!__T.P().busy,30)"); await E("__T.key('KeyG')"); await E("__T.step(2)"); ck("按 G 直接去变暗的岛", await S("isle") == "cherry"); await E("__T.who('beibei')"); await E("__T.walk(17,-10.9)"); await E("(()=>{for(let i=0;i<3;i++){__T.key('KeyJ');__T.step(3)}})()"); ck("敲三下，花醒了", await S("fround") == 2, await st()); await E("__T.idle()"); await E("__T.step(4)"); s = await st(); ck("雾变得很大，只操作派派", s["stage"] == "walk" and s["squad"] == "paipai", s); await mark("雾醒了")
        # ---- 走进雾里 ----
        await E("__T.quiet()"); await shot("52_white"); t0 = await S("time"); await E("__T.look; __T.dn('KeyW')"); await E("__T.step(60)"); await shot("53_walk"); await E("__T.until(()=>__T.P().part().step()==='p_sit',30)"); await E("__T.up('KeyW')"); t1 = await S("time"); ck("按住 W 就走得到，约 10 秒", 6 < t1 - t0 < 16 and (await st())["step"] == "p_sit", [t1 - t0, await st()]); await E("__T.key('KeyE')"); await E("__T.step(25)"); await shot("54_sit"); await E("__T.idle()"); ck("坐下来了", await S("sat")); await again("坐下以后退出再进", "__T.P().s.sat && __T.P().part().step()==='p_call'"); await E("__T.key('KeyE')"); await E("__T.step(62)"); await shot("55_all"); await E("__T.idle()"); await E("__T.step(5)"); s = await st(); ck("七个人都进来，雾缩成小云", s["stage"] == "plant" and await E("__T.P().mist.mode") == "cloud", s); await shot("56_cloud"); await mark("走进雾里"); await E("__T.quiet()")
        # ---- 种幼苗 ----
        await E("__T.walk(0,-21)"); await E("__T.key('KeyE')"); await E("__T.step(40)"); await shot("57_count"); await E("__T.idle()"); s = await st(); ck("数到七，少了甲溯", s["step"] == "y_fetch", s); await E("__T.quiet()"); await E("__T.key('KeyE')"); ck("人没到齐不种", await S("pstep") == 1); await E("__T.route([[5.4,-24.6],[7.2,-30],[7.4,-35]])"); await E("__T.step(3)"); s = await st(); ck("接到甲溯", s["step"] == "y_back", s); await shot("58_fetch"); await E("__T.quiet()"); await E("__T.route([[7,-30],[5.2,-24.6],[1.4,-21.4]],false)"); await E("__T.until(()=>__T.P().busy,20)"); await E("__T.step(24)"); await shot("59_eight"); await E("__T.idle()"); ck("八个人到齐，第八片叶子", await S("pstep") == 3 and await E("__T.P().sprout.n") == 8, await st()); await E("__T.quiet()")
        await E("__T.hold('KeyE',2)"); ck("挖好坑", await S("pstep") == 4, await st()); await E("__T.key('KeyE')"); ck("放进小苗", await S("pstep") == 5); await E("__T.quiet()")
        for i in range(8):
            await E("__T.key('KeyE')"); await E("__T.step(8)"); i == 2 and await shot("60_soil"); await E("__T.idle()")
            if i == 3: await again("放土到一半退出再进：放过的不用再放", "__T.P().s.soil===4 && __T.P().s.pstep===5")
        ck("一人一捧土", await S("soil") == 8 and await S("pstep") == 6, [await S("soil"), await S("pstep")]); await E("__T.quiet()"); await E("__T.hold('KeyE',3.6)"); await E("__T.step(1)"); ck("水浇多了，等它喝一会儿", await S("stage") == "plant", await st()); await E("__T.until(()=>!__T.P().plant.full,10)"); await E("__T.quiet()"); ck("等一会儿，还能接着浇", await S("stage") == "plant" and await S("pstep") == 6, await st()); await E("__T.dn('KeyE')"); await E("__T.until(()=>__T.P().plant.wet>0.66,5)"); await shot("61_water"); await E("__T.up('KeyE')"); await E("__T.step(35)"); await shot("62_glow"); await E("__T.idle()"); s = await st(); ck("种好了，大树动了一下", s["stage"] == "ring", s); await mark("种幼苗"); await E("__T.quiet()")
        # ---- 八叶环 ----
        await E("__T.walk(3.2,-20.8)"); await E("__T.step(3)"); await shot("63_slide0"); await E("__T.key('KeyE')"); await E("__T.step(22)"); await shot("63_slide"); await E("__T.idle()"); s = await st(); ck("滑回地面", s["step"] == "s_place", s); await E("__T.quiet()"); await shot("64_ring")
        for i in range(8):
            q = await E("__T.P().ring.target('s_place')"); import math; a0 = await E("__T.loc()"); n = 0
            ang = lambda p: math.atan2(p[0], p[1] - 62)
            while n < 14:
                me = await E("__T.loc()"); d = math.hypot(me[0] - q[0], me[2] - q[1])
                if d < 1.9: break
                x, y = ang([me[0], me[2]]), ang(q); dd = math.atan2(math.sin(y - x), math.cos(y - x)); nx = x + max(-0.5, min(0.5, dd)); await E(f"__T.walk({11 * math.sin(nx)},{62 + 11 * math.cos(nx)},4)"); n += 1
            await E("__T.key('KeyE')"); await E("__T.step(16)"); i == 2 and await shot("65_put"); await E("__T.idle()"); ck(f"放好第 {i+1} 件", (await S("seats.length")) == i + 1, [q, await st()])
            if i == 4: await again("放到一半退出再进", "__T.P().s.seats.length===5 && __T.P().s.slid")
            await E("__T.quiet()")
        s = await st(); ck("八块都亮了", s["stage"] == "pull", s); await mark("八叶环")
        # ---- 一起拉 ----
        await shot("66_pull0"); await E("__T.key('KeyF')"); ck("没问大家，先不喊", not await E("!!__T.P().shout")); await E("__T.quiet()"); await E("__T.key('KeyE')"); await E("__T.idle()"); ck("涵涵先问，七个人都答了", await S("asked")); await E("__T.quiet()"); await E("__T.key('KeyF')"); r1_ = await E("__T.shout('early')"); await E("__T.quiet()"); await E("__T.key('KeyF')"); r2_ = await E("__T.shout('none')"); ck("早按、不按：没关系，再来", r1_ == r2_ == "done" and await S("pfails") == 2 and await S("pulls") == 0, [r1_, r2_, await S("pfails"), await S("pulls")]); await E("__T.quiet()")
        for i in range(3):
            await E("__T.key('KeyF')"); i == 0 and (await E("__T.step(26)"), await shot("67_shout")); await E("__T.shout('ok')"); ck(f"拉动第 {i+1} 次", await S("pulls") == i + 1); await E("__T.step(14)"); await shot(f"68_pull{i+1}"); await E("__T.idle()" if i < 2 else "__T.until(()=>__T.P().s.stage==='done',12)")
            if i == 1: await again("拉到一半退出再进", "__T.P().s.pulls===2 && __T.P().s.asked"); 
            if i < 2: await E("__T.quiet()")
        await E("__T.step(3)"); s = await st(); ck("大树回到圆坑", s["stage"] == "done", s); await mark("一起拉")
        # ---- 天亮 ----
        await E("__T.step(30)"); await shot("70_leaves"); await E("__T.step(55)"); await shot("71_far"); await E("__T.idle()"); await E("__T.step(5)"); s = await st(); ck("天亮了，能走动", s["step"] == "d_stone", s); await E("__T.quiet()"); await shot("72_day"); await E("__T.route([[2,53],[1.4,51.4]])"); await E("__T.key('KeyE')"); a = await E("__T.txt()"); ck("笔记石上的字", "一起来的" in a, a); await shot("73_stone"); await E("__T.click('turn')"); await shot("74_old"); await E("__T.click('ok')"); ck("甲溯说像爸爸", await S("stone")); await E("__T.quiet()"); await again("合影前退出再进", "__T.P().s.stone && __T.P().s.dawn && __T.P().s.stage==='done'")
        await E("__T.route([[4,49.6],[8.4,47.6]])"); await E("__T.key('KeyE')"); await shot("75_pose"); await E("__T.click('p0')"); await E("__T.step(3)"); await shot("76_ready"); await E("__T.quiet()"); await E("window.__qhdNoRender=false"); await E("__T.key('KeyF')"); await E("__T.idle()"); await E("__T.step(4)"); await E("window.__qhdNoRender=true"); a = await E("__T.txt()"); img = await E("(document.querySelector('#ch7panel img')||{}).src||''"); ck("拍好了，有照片", "拍好了" in a and img.startswith("data:image/jpeg") and len(img) > 20000, [a, len(img)]); await shot("77_album")
        if img: import base64; open(OUT + "/photo.jpg", "wb").write(base64.b64decode(img.split(",")[1]))
        await E("__T.click('again')"); r = await E("__T.clicks(['p1'])"); await E("__T.quiet()"); await E("__T.key('KeyF')"); await E("__T.idle()"); await E("__T.step(4)"); ck("能重拍", "拍好了" in await E("__T.txt()"), r); r = await E("__T.clicks(['ok'])"); await shot("78_cards"); a = await E("__T.txt()"); r += await E("__T.clicks(['next'])"); b2 = await E("__T.txt()"); ck("八张片尾卡片", all(n in a + b2 for n in ("汤团", "涵涵", "派派", "佑佑", "北北", "欧弟", "甲寻", "甲溯")), [a, b2]); await E("__T.click('next')"); a = await E("__T.txt()"); ck("整章通关", "第七章完成" in a and await S("over"), a); await shot("79_done"); await mark("通关")
        await E("__T.click('notes')"); a = await E("__T.txt()"); await shot("80_note1"); await E("__T.click('p1')"); c = await E("__T.txt()"); await shot("81_note2"); ck("两页实验笔记有结论", "根把土抓住了" in a and "一起使劲" in c, [a, c]); await E("__T.click('close')"); await E("__T.click('stay')"); await E("__T.step(3)"); s = await st(); ck("通关后可以逛", s["step"] == "d_free" and not await E("__T.P().panelOpen"), s); await E("__T.walk(3,53.6)"); await E("__T.key('KeyE')"); await E("__T.idle()"); await E("__T.step(4)"); ck("回到天上", await E("__qhd.game.ch7.place") == "sky", await st()); await E("__T.quiet()"); await E("__T.route([[-6,-24.4],[-9,-22],[-14,-17.6],[-17,-14.6]])"); p = await E("__T.loc()"); await E("__T.step(40)"); ck("桥都能走，伙伴跟得上", p[0] < -15 and (await E("__T.crowd()"))[0] < 6, [p, await E("__T.crowd()")]); await shot("82_tour"); await E("__T.route([[-14,-17.6],[-8,-23],[-2,-20.6],[3,-20.8]])"); await E("__T.key('KeyE')"); await E("__T.idle()"); await E("__T.step(4)"); ck("再滑下来", await E("__qhd.game.ch7.place") == "ground", await st())
        await heard(); ck("放过的声音", len(R["snd"]) >= 20, R["snd"])
        await E("__qhdChapter('ch1')"); await E("__T.step(3)"); end = await E("({r:__T.res(), p:!!document.getElementById('ch7panel'), h:!!document.getElementById('ch7hud'), o:!!__qhd.camOverride, cp:__qhd.game.cp})"); ck("回第一章：全部释放，第一章存档没动", end["r"] == base and not end["p"] and not end["h"] and not end["o"] and end["cp"] == "north", [base, end])
        ck("页面没有报错", not R["errors"], R["errors"][:5]); await b.close()
    bad = [c for c in R["checks"] if not c[1]]; R["passed"] = f"{len(R['checks'])-len(bad)}/{len(R['checks'])}"; json.dump(R, open(OUT + "/report.json", "w"), ensure_ascii=False, indent=1); print("面板装不下", R.get("over")); print("结果", R["passed"], "用时", R["marks"][-1] if R["marks"] else None, R.get("frames") and ("每帧最多", max(f[0] for f in R["frames"].values()), "次，三角面最多", max(f[1] for f in R["frames"].values()))); [print("  没过:", c[0]) for c in bad]
if __name__ == "__main__": asyncio.run(main())
