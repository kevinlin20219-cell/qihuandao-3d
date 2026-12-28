#!/usr/bin/env python3
"""第一章新内容的试跑工具：连到 shot1.py 开着的浏览器，执行一段 JS，截图。
  p.py js '代码'（g=game x=g.x1 Q=__qhd T=THREE 向量类 step(n) key(code,down) tap(code) face(x,z)）
  p.py shot 文件 [w h]      整页（带界面）
  p.py go                    重新载入并跳到第 4 阶段桥头"""
import asyncio, sys, json, os, base64, time
from playwright.async_api import async_playwright
PORT = int(os.environ.get('SPORT', '9341')); URL = os.environ.get('URL1', 'http://127.0.0.1:8812/?intro=0')
PRE = """window.__h = window.__h || {}; { const Q=__qhd,g=Q.game; Object.assign(window,{ step:(n=1,render=false)=>{ const o=window.__qhdNoRender; window.__qhdNoRender=true; for(let i=0;i<n-(render?1:0);i++)__qhdStep(); window.__qhdNoRender=false; if(render)__qhdStep(); window.__qhdNoRender=o; },
 key:(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})), tap:(c)=>{ dispatchEvent(new KeyboardEvent('keydown',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})); step(1); dispatchEvent(new KeyboardEvent('keyup',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})); step(1); },
 put:(id,x,z,yaw=0,y=1.55)=>{ const V=g.leader.pos.constructor; g.actors[id].teleport(new V(x,y,z),yaw); g.crumbs=[]; } }); }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.connect_over_cdp(f'http://127.0.0.1:{PORT}', timeout=600000); pg = b.contexts[0].pages[0]; pg.set_default_timeout(900000); c = sys.argv[1]
        if c == 'go':
            w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1280, 760); await pg.set_viewport_size({'width': w, 'height': h}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:400])); pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
            await pg.goto(URL); await pg.evaluate('localStorage.clear()'); await pg.add_init_script('window.__qhdManual=true; window.__qhdFixedDt=1/30;'); await pg.reload(); t = time.time()
            await pg.wait_for_function('()=>window.__qhd&&__qhd.manifest&&__qhd.ch1env', timeout=900000); await asyncio.sleep(3); await pg.wait_for_selector('#start:not([disabled])', state='attached'); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.2)
            await pg.evaluate("()=>{" + PRE + "const g=__qhd.game; g.noSave=true; g.openGate(true); g.removeVines(true); step(60); g.applyStage(4,true); g.cp='bridgehead'; g.respawnAll(); step(30); g.ui.clearLines(); }"); print('ok %.0fs' % (time.time() - t), errs[:6]); return
        if os.path.exists('/tmp/p_wh'): w, h = map(int, open('/tmp/p_wh').read().split())
        else: w, h = 1280, 760
        await pg.set_viewport_size({'width': w, 'height': h})
        if c == 'js':
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:400])); r = await pg.evaluate("s=>{" + PRE + "const Q=__qhd,g=Q.game,x=g.x1; return (new Function('g','x','Q','T',s))(g,x,Q,g.leader.pos.constructor)}", sys.argv[2]); print(json.dumps(r, ensure_ascii=False)); 
            if errs: print('ERR', errs)
        elif c == 'run':   # p.py run 文件.js '{参数}'
            src = open('bot.js').read() + '\n' + open(sys.argv[2]).read(); r = await pg.evaluate("a=>{" + PRE + "const Q=__qhd,g=Q.game,x=g.x1; return (new Function('g','x','Q','T','ARG',a[0]))(g,x,Q,g.leader.pos.constructor,a[1])}", [src, json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}])
            if isinstance(r, list): [print(json.dumps(q, ensure_ascii=False)) for q in r]
            else: print(json.dumps(r, ensure_ascii=False))
        elif c == 'shot':
            await pg.evaluate("()=>{" + PRE + "step(1,true); const c=document.getElementById('__cap')||document.createElement('img'); c.id='__cap'; c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:1;pointer-events:none'; c.src=__qhd.renderer.domElement.toDataURL('image/jpeg',.92); if(!c.parentNode)document.body.appendChild(c); return new Promise(r=>{c.onload=()=>r(1); if(c.complete)r(1)}) }")
            await pg.screenshot(path=sys.argv[2], type='jpeg', quality=88, timeout=900000); await pg.evaluate("document.getElementById('__cap')?.remove()")
asyncio.run(main())
