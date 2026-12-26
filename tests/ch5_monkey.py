"""第五章乱按测试：从每个跳段开始，随机走、随机按键、随机点面板按钮，找报错、卡死、掉出地图。
每段结束后检查：没有报错；演出会结束（不会一直锁住）；八个人都站在地面上；还能走动。用法：python3 tests/ch5_monkey.py <网址> [每段多少步]"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch5_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
MONKEY = r"""((seed,N)=>{ let s=seed; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }, K=['KeyE','KeyE','KeyE','KeyF','KeyF','KeyQ','KeyJ','KeyK','KeyL','Digit1','Digit2','Digit3','Digit4','Space','KeyH','KeyN','Enter']; const P=()=>__T.P(), seen=new Set();
  const spots=[[0,45],[3,41],[-1,36],[2.5,32],[-7,29],[9.9,24.9],[-3,17.4],[14,20],[0,12],[0,11.4],[3.5,14.7],[1.6,.7],[0,5],[-11,-3.4],[-17.2,.6],[-14,-5],[10.8,0],[17,-2],[-1,-11.4],[-3.6,-16.6],[2.9,-23],[6,-28],[9.5,-32.4],[11.8,-34.4],[10.6,-36],[9.3,-34.4],[7.6,-35.6],[2,-39],[-4,-43.4],[-9.2,-45],[-6.5,-46.7],[-6.7,-49.4],[-4,-56],[-2,-62.6],[0,-69],[3.6,-68.8],[5.1,-72],[-7,-70.4],[7.4,-70.5],[10.6,-72.8],[11,-66],[-11,-66],[10.8,-82]];
  for(let i=0;i<N;i++){ seen.add(P().s.stage+'/'+P().part().step()); const b=[...document.querySelectorAll('#ch5panel button')].filter(x=>!x.disabled&&!/^j/.test(x.dataset.a||'')&&!['ch1','again'].includes(x.dataset.a)); if(b.length){ b[Math.floor(rnd()*b.length)].click(); __T.step(1); continue; }
    const r=rnd(); if(r<0.4){ { const p=__T.loc(), near=spots.map(q=>[q,Math.hypot(q[0]-p[0],q[1]-p[2])]).sort((a,b)=>a[1]-b[1]).slice(0,9), q=near[Math.floor(rnd()*near.length)][0]; __T.walk(q[0],q[1],6); } }
    else if(r<0.5) __T.hold('KeyE',2); else { __T.key(K[Math.floor(rnd()*K.length)]); __T.step(1+Math.floor(rnd()*6)); } }
  P().closePanel(); let t=0; while((P().busy||P().shout)&&t<40){ __T.step(1); t+=.1; } const a=__T.loc(); window.__qhdTestWish={x:0.7,z:0.7}; __T.step(5); window.__qhdTestWish={x:-0.7,z:-0.7}; __T.step(10); window.__qhdTestWish=null; const c=__T.loc();
  return {stage:P().s.stage, busy:P().busy, moved:Math.hypot(a[0]-c[0],a[2]-c[2])>0.05, ys:Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)]), seen:[...seen], why:[!!P().script,[...P().flights.keys()],!!__qhd.game.cinematic,!!P().shout,__qhd.game.active]}; })"""
async def main():
    bad = []; N = int(sys.argv[2]) if len(sys.argv) > 2 else 260
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)"); await E("__qhdChapter('ch5')"); saves = await E("__qhd.game.ch5Play.jumps()"); allseen = set()
        for i, (name, sv) in enumerate(saves):
            for seed in (11 + i, 977 + i * 31):
                await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch5={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch5')"); await E("__T.step(10)"); r = await E(f"{MONKEY}({seed},{N})"); allseen |= set(r["seen"])
                off = [y for y in r["ys"] if not -0.7 < y[2] < 1.6]; ok = not errs and not r["busy"] and r["moved"] and not off
                print("OK  " if ok else "FAIL", name, "→", r["stage"], len(r["seen"]), "种目标", "" if ok else json.dumps([errs[:2], r["busy"], r["moved"], off, r["why"]], ensure_ascii=False), flush=True); ok or bad.append(name); errs.clear()
        print("走到过的目标", len(allseen), sorted({x.split('/')[1] for x in allseen})); await b.close()
    sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
