"""第七章截图。用法：python3 shot7.py 网址 机位.json 输出目录 [只拍哪几张，逗号隔开] [宽x高]
机位：{"n":名字, "save":跳段编号, "patch":{存档里改几项}, "js":拍之前跑的脚本, "step":推几个 0.1 秒, "walk":[[x,z],…], "pos":[x,y,z], "look":[x,y,z]}；没有 pos 就是玩家平时的镜头；"on":[谁, 前, 左, 高, 看多高] 绕着这个人拍；"burst":几张连拍, "wish":[往哪走 x, z]"""
import asyncio, json, re, sys, pathlib, os
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parents[3]; H = re.search(r'H = r"""(.*?)"""', (R / 'tests/ch7_full_playthrough.py').read_text(), re.S).group(1)
async def main():
    url, cams, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; pick = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else None; W, HH = (int(v) for v in (sys.argv[5] if len(sys.argv) > 5 else '1280x800').split('x')); os.makedirs(out, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); pg = await b.new_page(viewport={"width": W, "height": HH}); pg.set_default_timeout(600000); pg.on("pageerror", lambda e: print('ERR', str(e)[:500], flush=True)); pg.on("console", lambda m: m.type == 'error' and 'favicon' not in m.text and print('LOG', m.text[:900], flush=True))
        await pg.goto(url); await pg.wait_for_selector("#start:not([disabled])", state="attached"); E = pg.evaluate; await E("localStorage.clear()"); await E("document.getElementById('start').click()"); await asyncio.sleep(2); await E("window.__qhdManual=true; window.__qhdNoRender=true"); await E(H); await E("__T.step(5)"); await E("__qhdChapter('ch7')"); await asyncio.sleep(2); await E("new Promise(r=>{const f=()=>{const P=__qhd.game.ch7Play; (!P.art||P.art.loaded)?r():setTimeout(f,200)};f()})"); await asyncio.sleep(6); last = None
        for c in cams:
            if pick and c['n'] not in pick: continue
            key = json.dumps([c.get('save'), c.get('patch'), c.get('js'), c.get('walk'), c.get('wish')]) if any(k in c for k in ('save', 'patch', 'js', 'walk', 'wish')) else last
            if key != last:
                last = key; await E("delete __qhd.camOverride"); sv = await E(f"__qhd.game.ch7Play.jumps()[{c.get('save', 0)}][1]"); sv.update(c.get('patch', {})); await E("__qhdChapter('ch1')"); await E(f"(()=>{{const f=JSON.parse(localStorage.qhd3d_save_v2); f.chapters=f.chapters||{{}}; f.chapters.ch7={json.dumps(sv)}; localStorage.qhd3d_save_v2=JSON.stringify(f);}})()"); await E("__qhdChapter('ch7')"); await asyncio.sleep(2); await E("new Promise(r=>{const f=()=>{const P=__qhd.game.ch7Play; (!P.art||P.art.loaded)?r():setTimeout(f,200)};f()})"); await E("__T.step(8)")
                if 'js' in c: await E(c['js'])
                if 'walk' in c: await E(f"__T.route({json.dumps(c['walk'])})")
                if 'wish' in c: await E(f"window.__qhdTestWish={{x:{c['wish'][0]},z:{c['wish'][1]}}}; __T.step(16,0.05)")
                await E(f"__T.step({c.get('step', 6)})" if 'wish' not in c else "__T.step(1,0.05)")
            if 'pos' in c: await E(f"(()=>{{const P=__qhd.game.ch7Play,O=P.O; __qhd.camOverride={{pos:[{c['pos'][0]}+O.x,{c['pos'][1]},{c['pos'][2]}+O.z],look:[{c['look'][0]}+O.x,{c['look'][1]},{c['look'][2]}+O.z]}}}})()")
            elif 'on' in c: await E(f"(()=>{{const P=__qhd.game.ch7Play,a=P.g.actors['{c['on'][0]}'],[f,r,h,l]={c['on'][1:]},s=Math.sin(a.yaw),k=Math.cos(a.yaw),p=a.pos; __qhd.camOverride={{pos:[p.x+s*f+k*r,p.y+h,p.z+k*f-s*r],look:[p.x,p.y+l,p.z]}}}})()")
            else: await E("delete __qhd.camOverride")
            await E("document.getElementById('noui')?.remove()"); c.get('ui') or await E("(()=>{let s=document.getElementById('noui');if(!s){s=document.createElement('style');s.id='noui';s.textContent='body>*:not(canvas):not(script):not(style){visibility:hidden!important} canvas{visibility:visible!important}';document.head.appendChild(s)}})()"); await E("window.__qhdNoRender=false; __T.step(2,1/30)"); await pg.screenshot(path=f"{out}/{c['n']}.png", type='png'); f = await E("__qhd.frameStats"); cam = await E("(()=>{const c=__qhd.camera,O=__qhd.game.ch7Play.O,e=c.matrixWorld.elements; return [c.position.x-O.x,c.position.y,c.position.z-O.z,Math.atan2(-e[8],-e[10])*57.2958,Math.asin(-e[9])*57.2958].map(v=>Math.round(v*10)/10)})()"); print(c['n'], f['calls'], f['triangles'], '镜头', cam[:3], '朝', cam[3], '俯仰', cam[4], flush=True);
            for i in range(1, c.get('burst', 1)): await E(f"window.__qhdNoRender=true; window.__qhdTestWish={{x:{c['wish'][0]},z:{c['wish'][1]}}}; __T.step(3,0.05); window.__qhdNoRender=false; __T.step(1,0.05)"); await pg.screenshot(path=f"{out}/{c['n']}_{i + 1}.png", type='png')
            await E("window.__qhdTestWish=null"); await E("window.__qhdNoRender=true")
        await b.close()
asyncio.run(main())
