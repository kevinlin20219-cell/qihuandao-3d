#!/usr/bin/env python3
"""第一章截图器（tools/cloud/shotd.py 的第一章版：不跳第二章，坐标就是世界坐标）。
  shot1.py start URL [w h] | shots 机位.json 目录 [名字,名字] | eval 'js'（可用 g=game Q=__qhd T=THREE 类） | reload | stop
机位两种：{"n","p":[xyz],"l":[xyz],"at":[x,y,z]} 固定镜头（at=领队站哪，影子和分区跟着他）；{"n","at":[x,y,z],"yaw":弧度,"pitch":0.24,"play":1} 玩家真实视角（带人物）"""
import asyncio, json, sys, subprocess, time, os, base64
from playwright.async_api import async_playwright
PORT=int(os.environ.get('SPORT','9341')); URLF=f'/tmp/shot1_url_{PORT}'
FL=["--headless=new","--disable-http-cache","--disk-cache-size=1","--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required",f"--remote-debugging-port={PORT}",f"--user-data-dir=/tmp/shot1_prof_{PORT}","--js-flags=--expose-gc","--hide-scrollbars"]
async def conn(pw):
  b=await pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}",timeout=600000); pg=b.contexts[0].pages[0]; pg.set_default_timeout(1500000); return b,pg
async def load(pg,url):
  t=time.time(); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)[:300])); pg.on("console",lambda m: errs.append(m.text[:300]) if m.type=="error" else None)
  await pg.goto(url); await pg.evaluate("localStorage.clear()")
  await pg.add_init_script("window.__qhdManual=true; window.__qhdFixedDt=1/30;"); await pg.reload()
  await pg.wait_for_function("()=>window.__qhd&&__qhd.manifest&&(/ch1env=old|env_manifest=/.test(location.search)||__qhd.ch1env)",timeout=1500000); print("manifest %.0fs"%(time.time()-t),flush=True)
  await asyncio.sleep(4); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1)
  await pg.evaluate("__qhd.game.noSave=true; __qhd.game.openGate(true); window.__qhdNoRender=true; for(let i=0;i<60;i++)__qhdStep(); window.__qhdNoRender=false")
  await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}")
  print("loaded %.0fs"%(time.time()-t),"errs",errs[:6])
CAM="""c=>{const Q=__qhd,g=Q.game; if(c.pre) (new Function('g','Q',c.pre))(g,Q); const V=g.leader.pos.constructor; const a=c.at||[0,.05,21];
 if(!c.stay) Object.values(g.actors).forEach((x,i)=>{ let ox=c.line?[0,-.42,.45][i]||0:c.play||c.who?[0,-1.1,1.2][i]||0:(i-1)*.8, oz=x===g.leader?0:c.line?i*1.1:c.play||c.who?1.0:.8; const w=c.yaw||0, X=ox*Math.cos(w)+oz*Math.sin(w), Z=-ox*Math.sin(w)+oz*Math.cos(w); x.teleport(new V(a[0]+X,a[1]+.1,a[2]+Z),w+Math.PI) });
 Q.cam.yaw=c.yaw||0; Q.cam.pitch=c.pitch??.24; Q.cam.dist=c.dist||3.9; Q.cam.target.copy(g.leader.pos); Q.cam.target.y+=1.3;
 Q.camOverride=c.play?undefined:{pos:c.p,look:c.l}; Object.values(g.actors).forEach(x=>{x.root.visible=!!(c.play||c.who); if(x.label)x.label.layers.set(c.who?9:0)});
 if(c.walk) dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW',key:'w'}));
 window.__qhdNoRender=true; for(let i=0;i<(c.steps||24);i++)__qhdStep(); window.__qhdNoRender=false; if(c.walk===2) dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW',key:'w'}));}"""
STAT="""N=>{const R=__qhd.renderer,i=R.info,gl=R.getContext(),px=new Uint8Array(4),ts=[]; let c=0,t=0; for(let k=0;k<N;k++){const s=performance.now(); __qhdStep(); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); if(k||N<2)ts.push(performance.now()-s); c=i.render.calls;t=i.render.triangles;} return {calls:c,tris:t,tex:i.memory.textures,geo:i.memory.geometries,prog:i.programs.length,ms:Math.round(Math.min(...ts))}}"""
async def main():
  cmd=sys.argv[1]
  if cmd=="stop": subprocess.run(["pkill","-f",f"remote-debugging-port={PORT}"]); return
  async with async_playwright() as pw:
    if cmd=="start":
      w,h=(sys.argv[3:5]+["960","540"])[:2] if len(sys.argv)>4 else ("960","540")
      subprocess.run(["pkill","-f",f"remote-debugging-port={PORT}"]); time.sleep(1)
      subprocess.Popen([pw.chromium.executable_path]+FL+[f"--window-size={w},{h}","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); time.sleep(4)
    b,pg=await conn(pw)
    # 画面大小每次连上都要重设（只对当前连接有效），不然会按窗口高度截出扁图
    if cmd=="start": open(URLF,"w").write(sys.argv[2]); open(URLF+"_wh","w").write(f"{w} {h}")
    w,h=map(int,open(URLF+"_wh").read().split()); await pg.set_viewport_size({"width":w,"height":h})
    if cmd=="start": await load(pg,sys.argv[2])
    elif cmd=="reload": await load(pg,open(URLF).read() if len(sys.argv)<3 else sys.argv[2])
    elif cmd=="eval": print(json.dumps(await pg.evaluate("s=>{const Q=__qhd,g=Q.game; return (new Function('g','Q',s))(g,Q)}",sys.argv[2]),ensure_ascii=False))
    elif cmd=="shots":
      cams=json.load(open(sys.argv[2])); sel=set(sys.argv[4].split(",")) if len(sys.argv)>4 else None; os.makedirs(sys.argv[3],exist_ok=True)
      for c in cams:
        if sel and c["n"] not in sel: continue
        t=time.time(); await pg.evaluate(CAM,c); await pg.evaluate('()=>__qhdStep()') if not os.environ.get('FAST') else None
        d=await pg.evaluate("()=>{__qhdStep(); return __qhd.renderer.domElement.toDataURL('image/jpeg',0.92)}"); open(f"{sys.argv[3]}/{c['n']}.jpg","wb").write(base64.b64decode(d.split(",")[1]))
        print(c["n"],await pg.evaluate(STAT,int(os.environ.get('NST','2'))),"%.0fs"%(time.time()-t),flush=True)
asyncio.run(main())
