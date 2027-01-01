# act.py 站点端口 脚本.js：打开游戏（手动步进），跑一段 async JS，返回值打印；shot(名) 存图
import os,asyncio,sys,base64,io,json
from playwright.async_api import async_playwright
FL=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"]
port,js,q=sys.argv[1],open(sys.argv[2]).read(),(sys.argv[3] if len(sys.argv)>3 else 'chapter=1')
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=FL); pg=await b.new_page(viewport=dict(width=int(os.environ.get("VW",700)),height=int(os.environ.get("VH",700)))); pg.set_default_timeout(900000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)[:300])); pg.on('console',lambda m: errs.append(m.text[:300]) if m.type=='error' else None)
    async def shot(name,data): open(f'{os.environ.get("OUT","/tmp/s_")}{name}.jpg','wb').write(base64.b64decode(data.split(',')[1])); print('图',name,flush=True)
    async def log(x): print(x,flush=True)
    await pg.expose_function('pyshot',shot); await pg.expose_function('pylog',log)
    await pg.add_init_script("window.__qhdManual=true; window.__qhdFixedDt=1/30;")
    await pg.goto(f'http://127.0.0.1:{port}/?music=0&voice=0&{q}'); await pg.wait_for_selector('#start:not([disabled])',state='attached'); await pg.evaluate("document.getElementById('start').click()")
    if os.environ.get('J'):
      await pg.evaluate("async()=>{for(let i=0;i<60;i++){const g=window.__qhd&&__qhd.game,c=g&&g[g.chapter+'Play'];if(c&&c.openJump)break;__qhdStep&&__qhdStep();await new Promise(r=>setTimeout(r,500))}}")
      async with pg.expect_navigation(timeout=300000): await pg.evaluate("j=>{const g=__qhd.game,c=g[g.chapter+'Play'];c.openJump();document.querySelector(`[data-a=\"${j}\"]`).click()}",os.environ['J'])
      await pg.wait_for_selector('#start:not([disabled])',state='attached'); await pg.evaluate("document.getElementById('start').click()")
    r=await pg.evaluate("""async()=>{const G=()=>__qhd.game, wait=ms=>new Promise(r=>setTimeout(r,ms)), step=async(n=1)=>{const c=__qhd.composer,r=__qhd.renderer,a=c.render,b=r.render;c.render=()=>{};r.render=()=>{};for(let i=0;i<n;i++)__qhdStep();c.render=a;r.render=b};
      const cam=(id,az,d,pt,ly)=>{const A=G().actors[id],p=A.root.position,h=A.def.height,f=A.root.rotation.y+az,L=[p.x,p.y+h*ly,p.z];__qhd.camOverride={pos:[L[0]+Math.sin(f)*Math.cos(pt)*d,L[1]+Math.sin(pt)*d,L[2]+Math.cos(f)*Math.cos(pt)*d],look:L}};
      const shot=async n=>{__qhdStep();await pyshot(n,__qhd.renderer.domElement.toDataURL('image/jpeg',.9))};
      const log=async(...a)=>pylog(a.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '));
      for(let i=0;i<90;i++){const a=G()&&Object.keys(G().actors),m=Object.keys(__qhd.models||{}); if(i>10&&a.length&&a.every(k=>m.includes(k)))break; await step(1); await wait(200)} await wait(4000); await step(5);
      """+js+"}")
    print('返回',json.dumps(r,ensure_ascii=False)); print('错误',errs[:5]); await b.close()
asyncio.run(main())
