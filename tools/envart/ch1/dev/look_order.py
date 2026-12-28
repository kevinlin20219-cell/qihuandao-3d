"""查「从别的章走进来」和「直接进来」画面数值是不是一样（调色、灯光、雾、曝光、泛光）。
用法：python3 look_order.py http://localhost:8812/?intro=0&quality=low&warm=0&music=0&voice=0  [路线…]，路线写 1-2、1-2-3；每条都和直接进最后那一章比"""
import asyncio, sys, json, glob, os
from playwright.async_api import async_playwright
URL = sys.argv[1]; R = sys.argv[2:] or ['1-2', '1-2-1', '1-3', '1-2-3']
CH = (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') or [None])[0]
DUMP = """(()=>{const Q=__qhd,o={},r=v=>typeof v==='number'?+v.toFixed(3):v&&v.isColor?[v.r,v.g,v.b].map(x=>+x.toFixed(3)).join():v&&v.toArray&&v.elements===undefined?v.toArray().map(x=>+x.toFixed(3)).join():undefined;
(Q.composer?.passes??[]).forEach((p,i)=>{ for(const k in p.uniforms??{}){ if(/time|uT$|SunUV|SunAmt|Aspect|resolution|uFocus/i.test(k)) continue; const v=r(p.uniforms[k].value); if(v!==undefined) o['后期'+i+'.'+k]=v; } if('threshold' in p&&'strength' in p) o['泛光'+i]=p.threshold+'/'+p.strength; });
let n=0; Q.scene.traverse(l=>{ if(!l.isLight) return; for(let q=l;q;q=q.parent) if(!q.visible) return; if(l.isPointLight||l.isSpotLight) return; o['灯'+(n++)+' '+l.type+(l.castShadow?'影':'')]=r(l.intensity)+' '+l.color.getHexString()+(l.groundColor?' '+l.groundColor.getHexString():'')+(l.castShadow?' '+l.shadow.normalBias+' '+l.shadow.radius:''); });
const f=Q.scene.fog; if(f) o['雾']=r(f.color)+' '+r(f.near)+' '+r(f.far); o['曝光']=r(Q.renderer.toneMappingExposure); o['太阳偏移']=JSON.stringify(Q.sunOff); o['太阳光晕']=r(window.__qhdSunGlow?.value); o['多重采样']=!!window.__qhdMsaa; return o;})()"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CH, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        async def run(route):
            print('…', route, flush=True); pg = await b.new_page(viewport={'width': 320, 'height': 200}); pg.set_default_timeout(300000); c = route.split('-')
            await pg.goto(URL + ('' if c[0] == '1' else '&chapter=' + c[0])); await pg.wait_for_selector('#start:not([disabled])', timeout=300000); await pg.click('#start'); await pg.evaluate('window.__qhdManual=true;window.__qhdFixedDt=1/30')
            for _ in range(900):
                if await pg.evaluate("!!__qhd.manifest && __qhd.manifest.some(r=>r.id==='wind'||r.id==='legacy_instances')"): break
                await asyncio.sleep(.3)
            step = lambda n: pg.evaluate(f'(()=>{{for(let i=0;i<{n};i++)__qhdStep()}})()')
            await asyncio.sleep(3); await step(3)
            for _ in range(60 if c[0] == '1' else 0):   # 第一章的画面上好色才算进来
                if await pg.evaluate("__qhd.scene.getObjectByName('ch1w_grass')&&(__qhd.composer?.passes??[]).some(p=>p.uniforms?.gold&&Math.abs(p.uniforms.gold.value.x-1.12)<1e-3)"): break
                await asyncio.sleep(2); await step(1)
            else:
                if c[0] == '1': print('   第一章没等到上色', flush=True)
            for k in c[1:]: 
                live = os.environ.get('LIVE')
                if live: await pg.evaluate('window.__qhdManual=false;window.__qhdFixedDt=undefined'); await asyncio.sleep(3)
                await pg.evaluate(f"__qhdChapter('ch{k}')")
                if not live and not os.environ.get('LATE'): await step(3)   # LATE=1：备好以前一帧都不画（最坏的先后）；LIVE=1：让游戏自己跑
                await asyncio.sleep(40 if live else 14)
                if live: await pg.evaluate('window.__qhdManual=true;window.__qhdFixedDt=1/30')
                await step(5)
            d = await pg.evaluate(DUMP); d['章'] = await pg.evaluate('__qhd.game.chapter'); await pg.screenshot(path=f'/tmp/look_{route}.png'); await pg.close(); return d
        ref = {}
        for x in R:
            e = x.split('-')[-1]
            if e not in ref: ref[e] = await run(e); print('  直接进：', {k: v for k, v in ref[e].items() if any(t in k for t in ('gold', 'warmDark', '.sat', 'uContrast'))}, flush=True)
            d = await run(x); print('  走进来：', {k: v for k, v in d.items() if any(t in k for t in ('gold', 'warmDark', '.sat', 'uContrast'))}, flush=True); bad = {k: (ref[e].get(k), d.get(k)) for k in {**ref[e], **d} if ref[e].get(k) != d.get(k)}
            print(x, '和直接进第', e, '章', '一样' if not bad else '不一样（直接进 → 走进来）：'); [print('   ', k, a, '→', c) for k, (a, c) in bad.items()]; sys.stdout.flush()
        await b.close()
asyncio.run(main())
