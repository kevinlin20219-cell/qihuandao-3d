"""第七章乱按测试：从每个跳段开始，随机走、随机按键、随机点面板按钮，找报错、卡死、掉出地图。
每段结束后检查：没有报错；演出会结束（不会一直锁住）；八个人都没掉下去；还能走动。用法：python3 tests/ch7_monkey.py <网址> [每段多少步]"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch7_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
MONKEY = r"""((seed,N)=>{ let s=seed; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }, K=['KeyE','KeyE','KeyE','KeyF','KeyF','KeyQ','KeyQ','KeyG','KeyJ','KeyK','KeyL','KeyA','KeyD','KeyW','Backspace','Digit1','Digit2','Digit3','Digit4','Space','KeyH','KeyN','Enter']; const P=()=>__T.P(), seen=new Set();
  const spots=[[-22.6,-7.4],[-23.3,-45.2],[-24.6,-45.6],[-22,-45.2],[18.9,-13.4],[18.2,-12.2],[21,-6.2],[14.6,-11],[17.6,-51.5],[332.2,.5],[333.2,.5],[334.2,.5],[5.6,56.4],[0,53],[-1.7,64.3],[1.5,64.3],[0,62.4],[.8,59.1],[-.8,59.1],[2.2,59.9],[-2.2,59.9],[0,151],[0,140.5],[8.4,132.6],[-9,131],[-9.8,130.2],[-8,120],[-16,112.6],[1.5,111.6],[2.6,112],[2.9,101.6],[4.6,90],[12.9,96.5],[-5,93.4],[-6,93.4],[0,85],[0,81],[5.2,77.6],[0,74],[0,69.8],[-5.2,-21.4],[5.2,-21.4],[-5.6,-36.6],[5.6,-36.6],[0,-20.4],[0,-21],[8.2,-36],[3.6,-20.8],[-20.6,-15.6],[-18.6,-14.8],[-16.6,-8.6],[-20.4,-8.9],[-22,-13],[-15.6,-47.8],[-19.4,-49.6],[-17.8,-51.9],[-18.6,-54.2],[-16.4,-44],[-25.6,-46.4],[-24.4,-46.4],[-23.5,-46.4],[17,-10.9],[20,-15],[21.6,-8.7],[21.2,-11.6],[16.6,-45.2],[20.4,-47.6],[306,0],[310,0],[314,0],[315.5,0],[332,0.3],[335,0.3],[11,62],[-11,62],[7.8,69.8],[-7.8,69.8],[7.8,54.2],[-7.8,54.2],[1.4,51.4],[8.4,47.6],[0,46.5]];
  for(let i=0;i<N;i++){ seen.add(P().s.stage+'/'+P().part().step()); const b=[...document.querySelectorAll('#ch7panel button')].filter(x=>!x.disabled&&!/^j/.test(x.dataset.a||'')&&!['ch1','again','save'].includes(x.dataset.a)&&!x.dataset.h); if(b.length){ b[Math.floor(rnd()*b.length)].click(); __T.step(1); continue; }
    const r=rnd(); if(r<0.4){ const tg=P().part().target(P().part().step()); if(tg&&rnd()<0.55) __T.walk(tg[0]+(rnd()-.5)*1.6,tg[1]+(rnd()-.5)*1.6,8); else { const p=__T.loc(), near=spots.map(q=>[q,Math.hypot(q[0]-p[0],q[1]-p[2])]).sort((a,b)=>a[1]-b[1]).slice(0,9), q=near[Math.floor(rnd()*near.length)][0]; __T.walk(q[0],q[1],6); } }
    else if(r<0.5) __T.hold('KeyE',0.5+rnd()*2.5); else if(r<0.6&&P().part().locked&&P().part().locked()) __T.hold('KeyW',3); else { __T.key(K[Math.floor(rnd()*K.length)]); __T.step(1+Math.floor(rnd()*6)); } }
  P().closePanel(); let t=0; while((P().busy||P().shout||P().part().step()==='watch')&&t<150){ __T.step(1); t+=.1; const e=document.querySelector('#ch7end .r.s [data-a=stay]'); if(e) e.click(); } const a=__T.loc(); window.__qhdTestWish={x:0.7,z:0.7}; __T.step(5); const m=__T.loc(); window.__qhdTestWish={x:-0.7,z:-0.7}; __T.step(10); window.__qhdTestWish=null; const c=__T.loc(); { let q=0; while(P().busy&&q<60){ __T.step(1); q+=.1; } } /* 走这两步也可能刚好开演新的一段，等它演完再判断是不是锁死 */ const go=(p,q)=>Math.hypot(p[0]-q[0],p[2]-q[2])>0.05;
  return {stage:P().s.stage, busy:P().busy, moved:go(a,m)||go(m,c)||!!P().part().locked?.()||P().pins.has(__qhd.game.active), ys:Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)]), seen:[...seen], why:[a,m,c,!!P().script,[...P().flights.keys()],!!__qhd.game.cinematic,!!P().shout,__qhd.game.active]}; })"""
async def main():
    bad = []; N = int(sys.argv[2]) if len(sys.argv) > 2 else 260
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)"); await E("__qhdChapter('ch7')"); saves = await E("__qhd.game.ch7Play.jumps()"); allseen = set()
        for i, (name, sv) in enumerate(saves):
            if len(sys.argv) > 3 and sys.argv[3] not in name: continue
            runs = [(11 + i, ''), (977 + i * 31, '')] + ([(500 + k, f"(()=>{{const P=__T.P();P.side.start(P.side.quests[{k}]);__T.step(8)}})()") for k in range(4)] if '天上' in name else [])   # 支线四道题：直接站进去乱按
            for seed, js in runs:
                await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch7={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch7')"); await E("__T.step(10)"); js and await E(js); r = await E(f"{MONKEY}({seed},{N})"); allseen |= set(r["seen"])
                off = [y for y in r["ys"] if not (-0.7 < y[2] < 8 or 26.5 < y[2] < 30)]; ok = not errs and not r["busy"] and r["moved"] and not off
                print("OK  " if ok else "FAIL", name, "→", r["stage"], len(r["seen"]), "种目标", "" if ok else json.dumps([errs[:2], r["busy"], r["moved"], off, r["why"]], ensure_ascii=False), flush=True); ok or bad.append(name); errs.clear()
        print("走到过的目标", len(allseen), sorted({x.split('/')[1] for x in allseen})); await b.close()
    sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
