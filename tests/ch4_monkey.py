"""第四章乱按测试：从每个跳段开始，随机走、随机按键、随机点面板按钮，找报错、卡死、掉出地图。
每段结束后检查：没有报错；演出会结束（不会一直锁住）；八个人都站在上层或下层的地面上；还能走动。用法：python3 tests/ch4_monkey.py <网址> [每段多少步]"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch4_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
MONKEY = r"""((seed,N)=>{ let s=seed; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }, K=['KeyE','KeyE','KeyE','KeyF','KeyF','KeyQ','KeyG','Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Space','KeyH','KeyN','Enter']; const P=()=>__T.P(), seen=new Set();
  const spots=[[0,45],[4,41],[-8,28],[0,33],[-6,20],[6,17],[4.6,15.8],[8.2,13.6],[9,11],[2,9.6],[-10.3,6],[8.2,1.5],[9.8,1.5],[12.6,-1],[16,2],[17,-1.6],[22,-1.6],[20,4.8],[4.8,0.6],[-5.2,-3.4],[-2,-4],[-15,12],[-14.6,6],[-15.2,-0.8],[-15.5,-6],[-15.6,1.9],[-9.8,-16.8],[-4,-16.8],[-5,-16.8],[-1.6,-16.8],[5.5,-14.5],[3,-22],[12,-18]];
  for(let i=0;i<N;i++){ seen.add(P().s.stage+'/'+P().part().step()); const b=[...document.querySelectorAll('#ch4panel button')].filter(x=>!x.disabled&&!/^j/.test(x.dataset.a||'')&&!['ch1','again'].includes(x.dataset.a)); if(b.length){ b[Math.floor(rnd()*b.length)].click(); __T.step(1); continue; }
    const r=rnd(); if(r<0.4){ if(P().robot.inside){ window.__qhdTestWish={x:rnd()<0.8?1:-1,z:0}; __T.step(6+Math.floor(rnd()*20)); window.__qhdTestWish=null; } else { const p=__T.loc(), near=spots.map(q=>[q,Math.hypot(q[0]-p[0],q[1]-p[2])]).sort((a,b)=>a[1]-b[1]).slice(0,9), q=near[Math.floor(rnd()*near.length)][0]; __T.walk(q[0],q[1],6); } }
    else if(r<0.5) __T.hold('KeyE',2); else { __T.key(K[Math.floor(rnd()*K.length)]); __T.step(1+Math.floor(rnd()*6)); } }
  P().closePanel(); let t=0; while((P().busy||P().shout)&&t<40){ __T.step(1); t+=.1; } let mv=0; for(const [x,z] of [[1,0],[-1,0],[0,1],[0,-1]]){ const a=__T.loc(); window.__qhdTestWish={x,z}; __T.step(5); window.__qhdTestWish=null; const c=__T.loc(); mv=Math.max(mv,Math.hypot(a[0]-c[0],a[2]-c[2])); }
  return {stage:P().s.stage, busy:P().busy, moved:mv>0.05, ys:Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)]), seen:[...seen]}; })"""
async def main():
    bad = []; N = int(sys.argv[2]) if len(sys.argv) > 2 else 260
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)"); await E("__qhdChapter('ch4')"); saves = await E("__qhd.game.ch4Play.jumps()"); allseen = set()
        for i, (name, sv) in enumerate(saves):
            for seed in (11 + i, 977 + i * 31):
                await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch4={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch4')"); await E("__T.step(10)"); r = await E(f"{MONKEY}({seed},{N})"); allseen |= set(r["seen"])
                off = [y for y in r["ys"] if not (-0.7 < y[2] < 1.6 or 2.8 < y[2] < 4.6)]; ok = not errs and not r["busy"] and r["moved"] and not off
                print("OK  " if ok else "FAIL", name, "→", r["stage"], len(r["seen"]), "种目标", "" if ok else json.dumps([errs[:2], r["busy"], r["moved"], off], ensure_ascii=False), flush=True); ok or bad.append(name); errs.clear()
        print("走到过的目标", len(allseen), sorted({x.split('/')[1] for x in allseen})); await b.close()
    sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
