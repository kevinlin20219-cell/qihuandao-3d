#!/usr/bin/env python3
"""一次连好，连着跑几段代码、每段拍一张，拼成一张图。 seq.py 步骤.js 出图 列数 [宽]
步骤.js 用 //# 名字 [noui] 隔开；每段可以 return 东西（会打印）"""
import asyncio, sys, json, re, io, importlib.util
from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright
sp = importlib.util.spec_from_file_location('p2', '/home/claude/w12/p.py'); src = open('/home/claude/w12/p.py').read().replace('asyncio.run(main())', ''); ns = {}; exec(compile(src, 'p2', 'exec'), ns); PRE, BOT = ns['PRE'], open('bot.js').read()
W = int(sys.argv[4]) if len(sys.argv) > 4 else 800
async def main():
    parts = re.split(r'^//# ?(.*)$', open(sys.argv[1]).read(), flags=re.M); head = parts[0]; it = [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]; ims = []
    async with async_playwright() as pw:
        b = await pw.chromium.connect_over_cdp('http://127.0.0.1:9341', timeout=600000); pg = b.contexts[0].pages[0]; pg.set_default_timeout(900000); await pg.set_viewport_size({'width': 1280, 'height': 760}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
        for name, code in it:
            r = await pg.evaluate("a=>{" + PRE + "const Q=__qhd,g=Q.game,x=g.x1; return (new Function('g','x','Q','T',a))(g,x,Q,g.leader.pos.constructor)}", BOT + '\n' + head + '\n' + code)
            if r is not None: print(name, json.dumps(r, ensure_ascii=False)[:1500])
            if 'noshot' in name: continue
            ui = 'noui' not in name
            await pg.evaluate("()=>{" + PRE + "step(1,true); const c=document.getElementById('__cap')||document.createElement('img'); c.id='__cap'; c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:" + ('1' if ui else '999') + ";pointer-events:none'; c.src=__qhd.renderer.domElement.toDataURL('image/jpeg',.92); if(!c.parentNode)document.body.appendChild(c); return new Promise(r=>{c.onload=()=>r(1); if(c.complete)r(1)}) }")
            im = Image.open(io.BytesIO(await pg.screenshot(type='jpeg', quality=88))).convert('RGB'); await pg.evaluate("document.getElementById('__cap')?.remove()"); (__import__('os').environ.get('SAVE') and im.save(__import__('os').environ['SAVE'] + name.split()[0] + '.jpg', quality=90)); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, im.height - 18), name, fill=(255, 0, 80)); ims.append(im)
        if errs: print('ERR', errs[:4])
    n = int(sys.argv[3]); 
    if not ims: return
    w, h = ims[0].size; rows = (len(ims) + n - 1) // n; M = Image.new('RGB', (w * n, h * rows)); [M.paste(im, ((i % n) * w, (i // n) * h)) for i, im in enumerate(ims)]; M.save(sys.argv[2], quality=86)
asyncio.run(main())
