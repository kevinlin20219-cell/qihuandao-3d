"""第一、二章背景音乐专项：每个剧情段放对曲子、没有缺文件；没下到时原来那首照旧；阵风风声变大；说话压低；M 键和喇叭；切到别的网页停声；
章节来回切声音不叠、不漏；?music=old 用回原来那首。用法：python3 tests/ch12_music_test.py <网址根，如 http://localhost:8812/>
真实时间跑（声音走的是真实时间），约 4 分钟。机器只查「有没有声音、响不响、放的是哪首」，好不好听要人听。"""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1]; Q = "?intro=0&quality=low&warm=0&voice=0"   # 关掉配音，只数音乐这几路
INIT = r"""window.__qhdNoRender=true; window.__acs=[]; { const AC=window.AudioContext, C=AudioNode.prototype.connect;
window.AudioContext=class extends AC{ constructor(...a){ super(...a); const an=super.createAnalyser(); an.fftSize=16384; C.call(an,this.destination); this.__an=an; __acs.push(this); } };
AudioNode.prototype.connect=function(d,...r){ const an=this.context.__an; return an && d===this.context.destination && this!==an ? (C.call(this, an, ...r), d) : C.call(this, d, ...r); }; }
window.__db=(c)=>{ if(c.state!=='running') return -120; const a=new Float32Array(16384); c.__an.getFloatTimeDomainData(a); let s=0; for(const x of a) s+=x*x; return Math.round(10*Math.log10(s/16384+1e-12)); };
window.__snd=()=>({ctx:__acs.filter((c)=>c.state!=='closed').map((c)=>[c===window.__qhdTune?.ac?'新':c===window.__qhdLines?.ac||c===window.__qhdLines?.ctx?'配音':'别的',__db(c),c.state]), tune:window.__qhdTune?{on:__qhdTune.playing,...__qhdTune.levels,log:__qhdTune.log,missing:__qhdTune.missing}:null, own:!!window.__qhdOwnMusic});"""
bad = []
def ck(n, ok, i=None): print("OK  " if ok else "FAIL", n, json.dumps(i, ensure_ascii=False)[:360] if i is not None else "", flush=True); ok or bad.append(n)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required"])
        async def open_(q="", block=None):
            c = await b.new_context(viewport={"width": 640, "height": 360}); pg = await c.new_page(); pg.set_default_timeout(600000); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)[:200])); pg.reqs = []; pg.on("request", lambda r: "/audio/ch" in r.url and pg.reqs.append(r.url.split("/audio/")[1])); await pg.add_init_script(INIT)
            if block: await pg.route(block, lambda r: r.abort())
            await pg.goto(ROOT + Q + q); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("document.getElementById('start').click()"); return pg
        async def until(pg, js, sec=40):
            for _ in range(int(sec * 4)):
                if await pg.evaluate(js): return True
                await asyncio.sleep(.25)
            return False
        pg = await open_(); E = pg.evaluate
        ck("一开始就有声音（原来那首）", await until(pg, "__snd().ctx.some(c=>c[1]>-60)", 25), await E("__snd()"))
        ok = await until(pg, "window.__qhdTune&&__qhdTune.playing==='gate'", 60); await asyncio.sleep(4); s = await E("__snd()"); ck("第一章换成自己的「gate」，原来那首收声", ok and s["own"] and sorted(c[1] > -70 for c in s["ctx"]) == [False, True], s)
        ck("一开始只下第一首", [r for r in pg.reqs if r.endswith("mp3")] in (["ch1/gate.mp3"], ["ch1/gate.mp3", "ch1/boulder.mp3"]), pg.reqs)
        for st, z, w in ((2, -8, "boulder"), (4, -43, "bridge"), (5, -50, "bridge"), (6, -70, "deer"), (7, -72, "finale")):
            await E(f"(()=>{{const g=__qhd.game; g.stage={st}; for(const id of g.squad){{const a=g.actors[id]; a.teleport(a.pos.clone().set(0,3,{z}),0);}} g.ui.clearLines();}})()")
            ok = await until(pg, f"__qhdTune.playing==='{w}'", 15); await asyncio.sleep(1.2 if st == 5 else 3.5); s = await E("__snd()"); ck(f"第一章 阶段{st} → {w}", ok and max(c[1] for c in s["ctx"]) > -55, [s["tune"]["on"], s["ctx"]])
            if st == 5:
                await E("__qhd.game.updateWind=()=>{}; __qhd.game.wind.phase='calm'"); await asyncio.sleep(3); a = await E("__snd().tune"); await E("__qhd.game.wind.phase='gust'"); await asyncio.sleep(1.6); g = await E("__snd().tune"); await E("__qhd.game.wind.phase='calm'"); await asyncio.sleep(5); c = await E("__snd().tune")
                ck("阵风：风声变大、音乐让开，过后还原", g["wind"] > a["wind"] * 1.9 and g["wind"] > .19 and g["music"] < a["music"] * .7 and c["wind"] < g["wind"] * .6, [a["wind"], g["wind"], c["wind"], a["music"], g["music"], c["music"]])
        ck("第一章没有缺文件，放过的次序对", not s["tune"]["missing"] and s["tune"]["log"] == ["gate", "boulder", "bridge", "deer", "finale"], s["tune"]); ck("解码的曲子放完就丢，不堆在内存里", s["tune"]["songs"] <= 2, s["tune"]["songs"])
        await E("__qhd.game.ui.say('hanhan','我们先把路看清楚，再一起往前走。',6,undefined,true)"); await asyncio.sleep(1.5); s = await E("__snd().tune.music"); ck("有人说话：音乐压低", s < .33, s); await E("__qhd.game.ui.clearLines(); __qhd.game.ui.busy=()=>false"); await asyncio.sleep(3)
        await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyM'}))"); await asyncio.sleep(3); s = await E("__snd().tune"); ck("M 键关音乐，风声还在", s["music"] < .02 and s["wind"] > .008, s); await E("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyM'}))"); await asyncio.sleep(3); ck("M 键再按打开", (await E("__snd().tune.music")) > .5)
        await E("document.getElementById('sndBtn').click()"); await asyncio.sleep(6); s = await E("__snd()"); ck("喇叭：全部静音", all(c[1] < -65 for c in s["ctx"]), s); await E("document.getElementById('sndBtn').click()"); await asyncio.sleep(2.5)
        await E("Object.defineProperty(document,'hidden',{value:true,configurable:true}); document.dispatchEvent(new Event('visibilitychange'))"); await asyncio.sleep(.6); a = await E("__snd().tune.state"); await E("Object.defineProperty(document,'hidden',{value:false,configurable:true}); document.dispatchEvent(new Event('visibilitychange'))"); await asyncio.sleep(.6); c = await E("__snd().tune.state"); ck("切到别的网页就停，回来接着放", a == "suspended" and c == "running", [a, c])
        ck('没有报错（第一章）', not pg.errs, pg.errs[:3]); await pg.context.close(); pg = await open_(); E = pg.evaluate; await until(pg, "window.__qhdTune&&__qhdTune.playing==='gate'", 60)   # 换新页：上面那页停在过关面板上，游戏是暂停的
        # 第二章：每一段
        await E("__qhdChapter('ch2')"); ok = await until(pg, "window.__qhdTune&&__qhdTune.playing==='trail'", 90); s = await E("__snd()"); ck("进第二章：第一章的声音关掉，换「trail」", ok and len(s["ctx"]) == 2, s)
        for st, w in (("spotted", "rescue"), ("reunited", "craft"), ("raft", "rapids"), ("turtle", "turtle"), ("done", "finale")):
            await E(f"(()=>{{const P=__qhd.game.ch2Play; P.s.stage='{st}'; P.update=()=>{{}}; }})()"); ok = await until(pg, f"__qhdTune.playing==='{w}'", 15); await asyncio.sleep(3.5); s = await E("__snd()"); ck(f"第二章 {st} → {w}", ok and max(c[1] for c in s["ctx"]) > -50, [s["tune"]["on"], s["ctx"]])
        ck("第二章没有缺文件", not s["tune"]["missing"], s["tune"]["log"])
        # 来回切：不叠、不漏
        for r in range(3):
            for ch in ("ch3", "ch2", "ch4", "ch1"):
                await E(f"__qhdChapter('{ch}')"); await asyncio.sleep(1.2 if r == 0 else .15)
        await until(pg, "window.__qhdTune&&!!__qhdTune.playing", 30); await asyncio.sleep(4); s = await E("__snd()"); ck("来回切 12 次（含很快地切）：只剩一处在响，用完的都关了", len(s["ctx"]) == 2 and sum(c[1] > -70 for c in s["ctx"]) == 1 and s["own"], s)
        for ch in ("ch3", "ch4"): await E(f"__qhdChapter('{ch}')"); await asyncio.sleep(9); s = await E("__snd()"); ck(f"{ch} 照旧放自己的，前两章的已关", len(s["ctx"]) == 2 and s["own"] and s["tune"] is None and sum(c[1] > -70 for c in s["ctx"]) == 1, s)
        ck("没有报错", not pg.errs, pg.errs[:3]); await pg.context.close()
        pg = await open_("&music=old"); await until(pg, "window.__qhd&&__qhd.playing", 30); await asyncio.sleep(12); s = await pg.evaluate("__snd()"); ck("?music=old：用回原来那首，不下新曲子", s["tune"] is None and not s["own"] and s["ctx"][0][1] > -60 and not pg.reqs, [s, pg.reqs]); await pg.context.close()
        pg = await open_("", "**/audio/ch1/*.mp3"); await until(pg, "window.__qhdTune&&__qhdTune.missing.length>0", 60); await asyncio.sleep(3); s = await pg.evaluate("__snd()"); ck("曲子下不到：原来那首照常放，不会没声音", not s["own"] and max(c[1] for c in s["ctx"]) > -60, s)
        await pg.unroute("**/audio/ch1/*.mp3"); ok = await until(pg, "__qhdTune.playing==='gate'", 30); ck("网络恢复后自己补上", ok); ck("没有报错（断网那页）", not pg.errs, pg.errs[:3]); await b.close()
    print("全部通过" if not bad else f"没过：{bad}"); sys.exit(1 if bad else 0)
asyncio.run(main())
