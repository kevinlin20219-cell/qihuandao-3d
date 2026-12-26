#!/usr/bin/env python3
"""第一章界面逐个状态截图（真的游戏画面）：uishot.py 输出目录 [宽 高] [状态,状态…]。先 mk1.sh ts 构建好、8812 开着。"""
import asyncio,sys,glob,os
from playwright.async_api import async_playwright
OUT=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1280,760); SEL=sys.argv[4].split(',') if len(sys.argv)>4 else None; os.makedirs(OUT,exist_ok=True)
URL=os.environ.get('URL','http://localhost:8812/?quality=mid&warm=0&music=0&voice=0')
H0="""window.U=(()=>{const Q=()=>window.__qhd,g=()=>Q().game; const V=(x,y,z)=>{const v=g().leader.pos.clone();v.set(x,y,z);return v};
 const st=(n,dr=2)=>{for(let i=0;i<n;i++){window.__qhdNoRender=i<n-dr;__qhdStep()}window.__qhdNoRender=false};
 const at=(who,x,z,yaw=0,y=0,o=[[-1.3,1.1],[1.25,.9]])=>{const G=g();if(G.active!==who)G.switchTo(who);G.ui.clearLines();const f=G.squad.filter(i=>i!==who);G.actors[who].teleport(V(x,y+.05,z),yaw+Math.PI);f.forEach((i,k)=>{const a=G.actors[i];a.goal=null;a.holding=false;a.teleport(V(x+o[k][0],y+.05,z+o[k][1]),yaw+Math.PI)});Q().cam.yaw=yaw;Q().cam.pitch=.2;Q().cam.target.copy(G.leader.pos);Q().cam.target.y+=1.3};
 const put=(who,x,y,z,yaw=0)=>{const a=g().actors[who];a.teleport(V(x,y+.05,z),yaw);a.goal=a.pos.clone();a.holding=true};
 const say=(w,t)=>g().ui.say(w,t,9,undefined,true); return {Q,g,V,st,at,put,say}})()"""
S=[ # 名字、做什么、停多久
('gate1',"U.at('tangtuan',0,21.5);U.say('hanhan','地图上说，吊桥就在这片林子后面。');U.st(30)"),
('gate2',"U.at('hanhan',-1.7,18.2,.0,0,[[-1.5,2],[1.6,2.2]]);U.st(20)"),
('gate3',"U.at('hanhan',-1.7,18.2,0,0,[[2.4,2.6],[-1.2,2.4]]);U.g().ui.clearLines();U.st(20)"),
('gate4',"U.put('tangtuan',1.7,0,18.2,3.14);U.st(24)"),('shout0',"U.g().noSave=true;U.g().ui.clearLines();U.g().shout={t:-.05,beat:0,target:'gate'};U.st(10)"),
('shout1',"U.st(28)"),('shout2',"U.st(29)"),
('ok',"U.g().ui.countEnd('ok');U.st(4)"),
('miss',"U.g().shout=null;U.g().ui.clearLines();U.st(6);U.g().shout={t:1.98,beat:2,target:'gate'};U.st(3);U.g().shoutMiss('late');U.st(9)"),
('find',"U.g().shoutFails=0;U.g().ui.countEnd();U.g().openGate(true);U.at('tangtuan',-3,-2,-.3);U.st(30)"),
('vine1',"U.at('hanhan',.4,-7.5);U.st(20)"),('vine2',"U.at('paipai',.4,-8.2);U.st(20)"),
('observe',"U.g().useSkill(U.V(0,0,-1));U.st(40)"),
('vine3',"U.g().observing=false;U.g().ui.observe(false);U.at('tangtuan',0,-12.6);U.st(20)"),
('boulder1',"U.g().removeVines(true);U.g().applyStage(2);U.at('paipai',0,-24.5,0,1.2);U.st(20)"),
('boulder2',"U.at('tangtuan',0,-28.1,0,1.5);U.st(20)"),
('plate',"U.g().applyStage(3,true);U.at('tangtuan',0,-28.2,0,1.5);U.st(20)"),
('winch',"U.g().useSkill(U.V(0,0,-1));U.st(12)"),
('rope1',"U.g().hud1.closePanel();U.g().ui.clearLines();U.at('tangtuan',0,-37.6,.3,1.5);U.st(24)"),
('hook',"U.at('hanhan',-22.9,-7.6,1.4);U.st(24)"),
('rope2',"U.g().itemInteract();U.st(40)"),
('vinerope',"U.at('paipai',.6,-15.2,.1);U.st(20);U.g().itemInteract();U.st(30)"),
('bench',"U.at('tangtuan',-3.5,-41.1,.8,1.5,[[1.2,1.6],[2.2,.4]]);U.st(24)"),
('made',"U.g().itemInteract();U.st(34)"),
('clip',"U.at('tangtuan',2.6,-47.2,-.1,1.5);U.st(24)"),
('three1',"U.g().itemInteract();U.st(80);U.at('hanhan',-2.6,-43.4,.3,1.5);U.st(24)"),
('three2',"U.put('tangtuan',-5,1.5,-46);U.g().actors.hanhan.teleport(U.V(3.4,1.55,-44),3);U.st(24)"),
('three3',"U.put('tangtuan',-5,1.5,-46);U.put('paipai',5,1.5,-46);U.g().actors.hanhan.teleport(U.V(2.6,1.55,-48.6),3);U.st(30)"),
('shout3',"U.g().ui.clearLines();U.g().shout={t:1.9,beat:2,target:'bridge'};U.g().hud1.shout(0,.9);U.g().hud1.shout(1,.9);U.st(5)"),
('bridge1',"U.g().shout=null;U.g().ui.countEnd();U.g().applyStage(5,true);U.at('hanhan',0,-50.5,0,1.5);U.st(30)"),
('wind',"U.at('hanhan',0,-58,0,1.2);U.g().wind.phase='warn';U.g().wind.t=.9;U.st(14)"),
('wind2',"U.g().wind.phase='gust';U.g().wind.t=1.8;U.st(6)"),
('deer1',"U.g().wind.phase='calm';U.g().wind.t=9;U.g().applyStage(6,true);U.at('tangtuan',.4,-79.5,0,1.5);U.st(30)"),
('deer2',"U.at('hanhan',-3.2,-79.7,.2,1.5);U.st(24)"),
('deer3',"U.at('hanhan',.3,-82.6,0,1.5);U.put('tangtuan',-4.2,1.5,-81.5);U.put('paipai',-1.5,1.5,-82.9);U.st(40)"),
('deer4',"U.g().ui.clearLines();U.g().level.deerState.lureT=2.1;U.g().level.deerState.low=1;if(U.g().level.deerVis)U.g().level.deerVis.phase='hold';U.st(3)"),
('leaf',"U.g().level.deerState.low=1;U.g().tryFreeDeer();U.st(50)"),
('talk',"U.g().cinematic=null;U.g().ui.clearLines();U.at('hanhan',0,-79,2.4,1.5);U.st(6);U.g().ui.clearLines();U.g().ui.anchor=null;U.say('hanhan','它太高了够不着。地上那两丛苔花，它好像很想闻。');U.st(6)"),
('done',"U.g().ui.clearLines();U.g().leaves=['tangtuan','hanhan','paipai'];U.g().time=754;U.g().onDone();U.st(3)"),
('again',"document.querySelector('#ch1panel [data-a=again]').click();U.st(2)"),
]
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    p=await b.new_page(viewport={'width':W,'height':H}); p.set_default_timeout(200000); E=[]; p.on('pageerror',lambda e:E.append(str(e)[:200])); p.on('console',lambda c:E.append(c.text[:200]) if c.type=='error' or '补丁' in c.text else None)
    await p.add_init_script("window.__qhdManual=true;window.__qhdFixedDt=1/30;"); await p.goto(URL); await p.wait_for_function("()=>window.__qhd&&__qhd.ch1env"); await asyncio.sleep(3)
    if not SEL or 'title' in SEL: await p.screenshot(path=f'{OUT}/00_title.jpg',type='jpeg',quality=90)
    await p.goto(URL+'&intro=0'); await p.wait_for_function("()=>window.__qhd&&__qhd.ch1env"); await p.wait_for_selector('#start:not([disabled])'); await p.click('#start'); await asyncio.sleep(3); await p.evaluate(H0)
    for i,(n,js) in enumerate(S):
      try: await p.evaluate('()=>{'+js+'}')
      except Exception as e: print('出错',n,str(e)[:300]); continue
      if SEL and n not in SEL: continue
      if n.startswith(('shout','ok','miss')): await asyncio.sleep(.25)
      else: await asyncio.sleep(.5); await p.evaluate("document.getAnimations().forEach(a=>{try{a.finish()}catch{}})"); await asyncio.sleep(.15)
      await p.screenshot(path=f'{OUT}/{i+1:02d}_{n}.jpg',type='jpeg',quality=90)
    if not SEL or 'pause' in SEL: await p.evaluate("U.g().hud1.closePanel(); document.getElementById('pause').hidden=false"); await asyncio.sleep(.4); await p.screenshot(path=f'{OUT}/99_pause.jpg',type='jpeg',quality=90)
    print('报错',E[:6]); await b.close()
asyncio.run(m())
