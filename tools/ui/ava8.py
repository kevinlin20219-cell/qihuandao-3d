"""八个人的头像一次拍完（自己开浏览器，进第三章，八个人都在；灯光自带，不受章节夜景影响）。
用法：python3 tools/ui/ava8.py "http://localhost:端口/?intro=0&quality=high&warm=0&env_manifest=&music=0" 输出目录 —— 得到 raw_<id>.png，再用 ava_card.py 排版。
12-26 用的排版参数：tangtuan:5b7f4a:1.16:-4:8 hanhan:8a63c9:1.18:0:4 paipai:e08aa6:1.10:0:2 youyou:d9573f:1.20:0:14 beibei:6aa8d8:1.10:0:6 oudi:58b36b:1.18:0:14 jiaxun:e0a83c:1.16:0:6 jiashuo:4f9ea0:1.16:0:0"""
import asyncio,base64,io,os,re,sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ava.py')).read(); JS=re.search(r'JS="""(.*?)"""',src,re.S).group(1)
D=sys.argv[2]; os.makedirs(D,exist_ok=True)
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"]); pg=await b.new_page(viewport={'width':1280,'height':760}); pg.set_default_timeout(400000)
    await pg.add_init_script("window.__qhdMsaaOff=true"); await pg.goto(sys.argv[1]); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1)
    await pg.evaluate("window.__qhdManual=true;window.__qhdNoRender=true;__qhdChapter('ch3')"); await pg.wait_for_function("__qhd.game.ch3Play?.art?.ready",polling=400); await asyncio.sleep(2); await pg.evaluate("window.__qhdNoRender=false;for(let i=0;i<4;i++)__qhdStep()")
    print(await pg.evaluate("[__qhd.scene.environmentIntensity,!!__qhd.scene.environment]")); JS2=JS.replace('sc.environment=G.scene.environment;','sc.environment=G.scene.environment;sc.environmentIntensity=window.__ei||1;sc.traverse(o=>{if(o.isLight)if(o.isHemisphereLight){o.intensity=2.3;o.color.set(0xfff3e2);o.groundColor.set(0xffd9b0)}else{o.intensity*=2.35;if(o.position.z>2.5)o.color.set(0xffe2bd)}});'); await pg.evaluate('window.__ei=2.6;window.__lk=1.7'); o=await pg.evaluate(JS2); ims=[]
    for k,v in o.items():
      if isinstance(v,str): print(k,v); continue
      a=np.frombuffer(base64.b64decode(v['px']),np.uint8).reshape(384,384,4)[::-1].astype(np.float32)/255; al=a[...,3:]; rgb=np.clip(a[...,:3]/np.maximum(al,1e-3),0,1); rgb=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)
      im=Image.fromarray((np.concatenate([rgb,al],-1)*255).round().clip(0,255).astype(np.uint8),'RGBA'); im.save(f'{D}/raw_{k}.png'); ims.append(im); print(k,v['hy'],float(rgb[al[...,0]>.5].mean()))
    W=Image.new('RGB',(384*len(ims),384),(90,140,100))
    for i,im in enumerate(ims): W.paste(im,(384*i,0),im)
    W.resize((192*len(ims),192)).save(f'{D}/ava8.jpg'); await b.close()
asyncio.run(m())
