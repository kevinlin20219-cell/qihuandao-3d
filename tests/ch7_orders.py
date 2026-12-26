"""第七章：四座岛不管先后都不会卡住。把「前一半 / 后一半」所有做得到的先后顺序走一遍（真的用游戏里的判断），每一步都检查：
按 G 一定去得到有事可做的岛；等东西的岛会说缺什么；最后四座桥都开。用法：python3 tests/ch7_orders.py <网址>"""
import asyncio, json, sys, re, pathlib
from playwright.async_api import async_playwright
H = re.search(r'H = r"""(.*?)"""', pathlib.Path(__file__).with_name("ch7_full_playthrough.py").read_text(), re.S).group(1)
RUN = r"""(()=>{ const P=__T.P(), T=P.teams, I=['glass','wheel','cherry','gear'], bad=[]; let n=0, steps=0;
  const go=(path)=>{ const open=I.filter(k=>T.todo(k)); if(!open.length){ n++; if(I.some(k=>P.s.half[k]<2)) bad.push(['卡住',path.join()]); return; }
    for(const cur of I){ P.s.isle=cur; const to=T.nextId(); steps++; if(!open.includes(to)&&!(open.length===1&&open[0]===cur)) bad.push(['按 G 去了没事做的岛',path.join(),cur,to]); const idle=T.idle(cur); if(P.s.half[cur]===1&&!T.got(cur)&&idle!=='wait') bad.push(['没说在等',path.join(),cur]); }
    for(const k of open){ P.s.half[k]++; go([...path,k+P.s.half[k]]); P.s.half[k]--; } };
  P.g.noSave=true; go([]); return {n,steps,bad:bad.slice(0,6),nb:bad.length}; })()"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg = await b.new_page(viewport={"width": 640, "height": 360}); pg.set_default_timeout(300000)
        await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])", state="attached"); await pg.evaluate("localStorage.clear()"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(2)
        await pg.evaluate("window.__qhdManual=true; window.__qhdNoRender=true"); await pg.evaluate(H); await pg.evaluate("__T.step(5)"); await pg.evaluate("__qhdChapter('ch7')"); await asyncio.sleep(1); await pg.evaluate("__T.P().s.stage='isles'"); r = await pg.evaluate(RUN); print(f"先后顺序 {r['n']} 种，检查 {r['steps']} 次，问题 {r['nb']} 个", json.dumps(r["bad"], ensure_ascii=False)); await b.close(); sys.exit(1 if r["nb"] or r["n"] < 100 else 0)
asyncio.run(main())
