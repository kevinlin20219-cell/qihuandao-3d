"""第六章乱按测试：从每个跳段开始，随机走、随机按键、随机点面板按钮，找报错、卡死、掉出地图。
每段结束后检查：没有报错；演出会结束（不会一直锁住）；八个人都没掉下去；还能走动。用法：python3 tests/ch6_monkey.py <网址> [每段多少步] [只跑名字里有这几个字的跳段]"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
src = pathlib.Path(__file__).with_name("ch6_full_playthrough.py").read_text(); H = re.search(r'H = r"""(.*?)"""', src, re.S).group(1)
MONKEY = r"""((seed,N)=>{ let s=seed; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }, K=['KeyR','KeyE','KeyE','KeyE','KeyF','KeyF','KeyQ','KeyA','KeyD','KeyW','Backspace','Digit1','Digit2','Digit3','Digit4','Space','KeyH','KeyN','Enter']; const P=()=>__T.P(), seen=new Set();
  const spots=[[8.2,-12.9],[7.6,-16.8],[-10.2,-9.3],[11.4,-5.2],[1.2,-2.9],[-6.6,-62.2],[1.35,8.0],[-1.2,8.0],[-2.5,10.3],[2.7,10.9],[0,46],[-3.4,41.3],[6.6,42.6],[0,35],[-7.8,27.4],[-4.6,24],[6,29.2],[3.4,31.8],[10,25],[12.9,22],[7.2,25],[7.4,22],[3.2,22.2],[-7.4,25.8],[-9.2,23.1],[0,18],[0,13],[0,9.9],[0,7.7],[-2.2,9.9],[2.2,5.5],[2.2,1.1],[3.9,1],[0,-4],[0,-5.5],[-12.4,-6.4],[2.2,-12],[12.2,-6.4],[0,-19],[0,-24],[1.2,-32],[-1.2,-32],[-1.2,-41],[1.2,-41],[1.2,-50],[0,-58.8],[0,-69.2],[-3.4,-72.6],[4.4,-72.4],[8.2,-72.9],[-7.4,-71.6],[-7.5,-74],[-4.4,-68.6],[10.4,-62.2],[0,-77],[0,-80]];
  for(let i=0;i<N;i++){ seen.add(P().s.stage+'/'+P().part().step()); { const q=P().side.cur(); if(q) seen.add('支线/'+q.step()); } const b=[...document.querySelectorAll('#ch6panel button')].filter(x=>!x.disabled&&!/^j/.test(x.dataset.a||'')&&!['ch1','again'].includes(x.dataset.a)&&!x.dataset.h); if(b.length){ b[Math.floor(rnd()*b.length)].click(); __T.step(1); continue; }
    const r=rnd(); if(r<0.4){ { const p=__T.loc(), near=spots.map(q=>[q,Math.hypot(q[0]-p[0],q[1]-p[2])]).sort((a,b)=>a[1]-b[1]).slice(0,9), q=near[Math.floor(rnd()*near.length)][0]; __T.walk(q[0],q[1],6); } }
    else if(r<0.5) __T.hold('KeyE',2); else if(r<0.6&&P().part().locked&&P().part().locked()) __T.hold('KeyW',3); else { __T.key(K[Math.floor(rnd()*K.length)]); __T.step(1+Math.floor(rnd()*6)); } }
  P().closePanel(); let t=0; while((P().busy||P().shout)&&t<40){ __T.step(1); t+=.1; } const a=__T.loc(); P().side.store.key&&P().side.store.cab>=0&&__T.key('KeyQ'); window.__qhdTestWish={x:0.7,z:0.7}; __T.step(5); const m=__T.loc(); window.__qhdTestWish={x:-0.7,z:-0.7}; __T.step(10); window.__qhdTestWish=null; const c=__T.loc(), go=(p,q)=>Math.hypot(p[0]-q[0],p[2]-q[2])>0.05;
  return {stage:P().s.stage, busy:P().busy, moved:go(a,m)||go(m,c)||!!P().part().locked?.()||P().side.locked()||P().pins.has(__qhd.game.active), ys:Object.keys(__qhd.game.actors).map(id=>[id,...__T.loc(id)]), seen:[...seen], why:[a,m,c,!!P().script,[...P().flights.keys()],!!__qhd.game.cinematic,!!P().shout,__qhd.game.active]}; })"""
async def main():
    bad = []; N = int(sys.argv[2]) if len(sys.argv) > 2 else 260
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(600000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", timeout=600000, state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); E = lambda s: pg.evaluate(s); await E("__T.step(10)"); await E("__qhdChapter('ch6')"); saves = await E("__qhd.game.ch6Play.jumps()"); allseen = set()
        for i, (name, sv, *more) in enumerate(saves):
            if len(sys.argv) > 3 and sys.argv[3] not in name: continue
            if len(sys.argv) > 3 and sys.argv[3] not in name: continue
            for seed in (11 + i, 977 + i * 31):
                await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters.ch6={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f); const d={json.dumps(more[0] if more else None)}; if(d) localStorage.qhd3d_ch6_side_v1=JSON.stringify(Object.assign({{v:1,shards:[],seen:[],toy:false,dug:[],fails:0,pulled:[],lift:false,room:0,lamps:[]}},d)); else delete localStorage.qhd3d_ch6_side_v1;}})()"); await E("__qhdChapter('ch6')"); await E("__T.step(10)"); r = await E(f"{MONKEY}({seed},{N})"); allseen |= set(r["seen"])
                off = [y for y in r["ys"] if not (-0.7 < y[2] < 8 or 59.5 < y[2] < 64)]; ok = not errs and not r["busy"] and r["moved"] and not off
                print("OK  " if ok else "FAIL", name, "→", r["stage"], len(r["seen"]), "种目标", "" if ok else json.dumps([errs[:2], r["busy"], r["moved"], off, r["why"]], ensure_ascii=False), flush=True); ok or bad.append(name); errs.clear()
        print("走到过的目标", len(allseen), sorted({x.split('/')[1] for x in allseen})); await b.close()
    sys.exit(1 if bad else 0)
if __name__ == "__main__": asyncio.run(main())
