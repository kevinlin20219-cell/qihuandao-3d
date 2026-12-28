#!/usr/bin/env python3
"""第二章试跑工具（同 p.py）：g=game P=ch2Play Q=__qhd；x2=P.x2（新内容）
  p2.py go '{存档}' [w h]   写进第二章存档、刷新、直接进第二章
  p2.py js '代码' / run 文件.js '{参数}' / shot 图.jpg"""
import asyncio, sys, json, os, time
from playwright.async_api import async_playwright
PORT = int(os.environ.get('SPORT', '9341')); URL = os.environ.get('URL2', 'http://127.0.0.1:8812/?intro=0&chapter=2')
PRE = r"""{ const Q=__qhd,g=Q.game; const O=()=>g.ch2.world(0,0,0); Object.assign(window,{ step:(n=1,render=false)=>{ const o=window.__qhdNoRender; window.__qhdNoRender=true; for(let i=0;i<n-(render?1:0);i++)__qhdStep(); window.__qhdNoRender=false; if(render)__qhdStep(); window.__qhdNoRender=o; },
 key:(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})), tap:(c)=>{ dispatchEvent(new KeyboardEvent('keydown',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})); step(1); dispatchEvent(new KeyboardEvent('keyup',{code:c,key:c.replace(/^Key|^Digit/,'').toLowerCase()})); step(1); },
 loc:(a)=>{ const o=O(),p=(a||g.leader).pos; return [+(p.x-o.x).toFixed(2),+p.y.toFixed(2),+(p.z-o.z).toFixed(2)]; },
 put:(id,x,z,yaw=0,y=.05)=>{ const V=g.leader.pos.constructor,o=O(); g.actors[id].teleport(new V(o.x+x,o.y+y,o.z+z),yaw); g.crumbs=[]; },
 cam:(px,py,pz,lx,ly,lz)=>{ const o=O(); Q.camOverride={pos:[o.x+px,o.y+py,o.z+pz],look:[o.x+lx,o.y+ly,o.z+lz]}; },
 say:()=>{ const e=document.getElementById('say'); return e.hidden?'':e.innerText.replace(/\s+/g,' '); }, task:()=>document.getElementById('objective').innerText.replace(/\n/g,'|') }); }"""
BOT = """const K={}; const press=(c,d)=>{ if(!!K[c]===d) return; K[c]=d; key(c,d); };
const go=(X,Z,tol=.4,run=false,max=600)=>{ let n=0; for(;n<max;n++){ const p=loc(),dx=X-p[0],dz=Z-p[2],d=Math.hypot(dx,dz); if(d<tol) break; const y=Q.cam.yaw,f=[-Math.sin(y),-Math.cos(y)],r=[Math.cos(y),-Math.sin(y)],a=(dx*f[0]+dz*f[1])/d,b=(dx*r[0]+dz*r[1])/d; press('KeyW',a>.38); press('KeyS',a<-.38); press('KeyD',b>.38); press('KeyA',b<-.38); press('ShiftLeft',run&&d>1.5); step(1);} for(const k of ['KeyW','KeyS','KeyA','KeyD','ShiftLeft']) press(k,false); step(2); return n; };
"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.connect_over_cdp(f'http://127.0.0.1:{PORT}', timeout=600000); pg = b.contexts[0].pages[0]; pg.set_default_timeout(900000); c = sys.argv[1]
        WH = lambda i: {'width': int(sys.argv[i]), 'height': int(sys.argv[i + 1])} if len(sys.argv) > i + 1 else {'width': 1280, 'height': 760}
        if c == 'go':
            sv = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else None; await pg.set_viewport_size(WH(3)); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:400])); pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
            await pg.goto(URL); await pg.evaluate("s=>{ if(window.__qhd) __qhd.game.noSave=true; localStorage.clear(); if(s) localStorage.setItem('qhd3d_save_v2',JSON.stringify({v:2,current:'ch2',chapters:{ch2:s},migrated:true,updated:1})); }", sv); await pg.add_init_script('window.__qhdManual=true; window.__qhdFixedDt=1/30;'); await pg.reload(); t = time.time()
            await pg.wait_for_function('()=>window.__qhd&&__qhd.manifest&&__qhd.ch1env', timeout=900000); await asyncio.sleep(1); await pg.wait_for_selector('#start:not([disabled])', state='attached'); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1)
            await pg.evaluate("()=>{ window.__qhdNoRender=true; if(__qhd.game.chapter!=='ch2') __qhdChapter('ch2'); }")
            await pg.wait_for_function("()=>{ window.__qhdNoRender=true; __qhdStep(); const P=__qhd.game.ch2Play; window.__n=(window.__n||0)+1; return P&&P.world&&P.world.ready&&(P.art||window.__n>400); }", timeout=900000); await pg.evaluate("()=>{" + PRE + "step(20); __qhd.game.ui.clearLines(); document.getElementById('ch2veil')?.remove(); }"); print('ok %.0fs' % (time.time() - t), errs[:6]); return
        await pg.set_viewport_size({'width': 1280, 'height': 760})
        if c in ('js', 'run'):
            src = sys.argv[2] if c == 'js' else open(sys.argv[2]).read(); arg = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}; errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
            r = await pg.evaluate("a=>{" + PRE + "const Q=__qhd,g=Q.game,P=g.ch2Play,x2=P&&P.x2; return (new Function('g','P','x2','Q','ARG',a[0]))(g,P,x2,Q,a[1])}", [BOT + '\n' + src, arg])
            if isinstance(r, list): [print(json.dumps(q, ensure_ascii=False)) for q in r]
            else: print(json.dumps(r, ensure_ascii=False))
            if errs: print('ERR', errs)
        elif c == 'shot':
            ui = '--noui' not in sys.argv
            await pg.evaluate("()=>{" + PRE + "step(1,true); const c=document.getElementById('__cap')||document.createElement('img'); c.id='__cap'; c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:" + ('1' if ui else '999') + ";pointer-events:none'; c.src=__qhd.renderer.domElement.toDataURL('image/jpeg',.92); if(!c.parentNode)document.body.appendChild(c); return new Promise(r=>{c.onload=()=>r(1); if(c.complete)r(1)}) }")
            await pg.screenshot(path=sys.argv[2], type='jpeg', quality=88, timeout=900000); await pg.evaluate("document.getElementById('__cap')?.remove()")
asyncio.run(main())
