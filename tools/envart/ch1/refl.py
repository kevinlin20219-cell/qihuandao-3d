#!/usr/bin/env python3
"""提前拍好河面倒影用的环境图 refl.webp：两个位置（ch1_world.ts 的 probes）各六面，每面 192²，横排六面、竖排两个位置；存的是 sqrt(亮度/4)。
树、石头、天空、光改动大了就重拍：先构建好、8812 开着，再跑本脚本，然后重新构建一次。"""
import asyncio,os,base64,glob,numpy as np,cv2
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+'/../../../site/models/ch1_env/refl.webp'
async def go():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg=await b.new_page(viewport={"width":480,"height":270}); pg.set_default_timeout(600000)
    await pg.add_init_script("window.__qhdManual=true;window.__qhdFixedDt=1/30;window.__qhdReflCap=true;"); await pg.goto("http://localhost:8812/?intro=0&quality=high&warm=0&music=0&voice=0"); await pg.wait_for_selector("#start:not([disabled])"); await pg.click("#start"); await asyncio.sleep(5)
    r=await pg.evaluate("""()=>{ let n=0; while(window.__qhdReflCap===true&&n++<60) __qhdStep(); const R=__qhd.renderer,S=192,o=[]; for(const rt of window.__qhdReflCap) for(let f=0;f<6;f++){ const a=new Uint16Array(S*S*4); R.readRenderTargetPixels(rt,0,0,S,S,a,f); const u=new Uint8Array(a.buffer); let s=''; for(let i=0;i<u.length;i+=32768) s+=String.fromCharCode.apply(null,u.subarray(i,i+32768)); o.push(btoa(s)); } return [n,o] }"""); await b.close()
  F=[np.frombuffer(base64.b64decode(x),np.float16).reshape(192,192,4)[...,:3].astype(np.float32) for x in r[1]]; print('步数',r[0],'最亮',max(f.max() for f in F),'平均',np.mean([f.mean() for f in F]).round(3))
  a=np.vstack([np.hstack(F[k*6:k*6+6]) for k in range(2)]); im=(np.sqrt(np.clip(a/4,0,1))*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(D,im,[cv2.IMWRITE_WEBP_QUALITY,94]); cv2.imwrite('/tmp/refl_prev.jpg',im); print(os.path.getsize(D))
asyncio.run(go())
