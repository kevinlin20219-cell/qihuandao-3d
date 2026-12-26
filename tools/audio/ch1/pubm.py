#!/usr/bin/env python3
"""第一、二章音乐私有试玩页：只带这两章的文件，右上角多一个「跳段听音乐」面板（只在这个页面里有，不进游戏）。
VITE_TRIAL=1 tools/cloud/mk.sh /tmp/bm && python3 tools/audio/ch1/pubm.py /tmp/bm /tmp/pubm && python3 tools/cloud/pack4.py /tmp/pubm /tmp/pubmp   → 按 /tmp/pubmp.json 分批上传"""
import sys,os,re,shutil,json
S,O=sys.argv[1:3]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); R=os.path.dirname(os.path.abspath(__file__))+'/../../envart/ch1/pub1_files.txt'
KEEP=['assets','audio/intro','audio/ch1','audio/ch2','basis']+['voice/'+d for d in os.listdir(S+'/voice') if not re.search('ch[34]',d)]+['models/'+x for x in 'life_v1 grip_v001 ch1_env ch2_art_c12 env_common v2'.split()]+open(R).read().split(); F=set()
for k in KEEP:
    if os.path.isdir(f'{S}/{k}'): F|={os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(f'{S}/{k}',followlinks=True) for f in fs}
    elif os.path.exists(f'{S}/{k}'): F.add(k)
    else: print('没有',k)
for k in {f for f in F if not re.match(r'assets/viewer-',f)}: os.makedirs(os.path.dirname(f'{O}/{k}'),exist_ok=True); shutil.copy(f'{S}/{k}',f'{O}/{k}')
h=open(S+'/index.html',encoding='utf-8').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});</script>',h,re.S); d=json.loads(m.group(1)); [d.pop(k,None) for k in('ch3art','ch4art')]; h=h[:m.start(1)]+json.dumps(d,ensure_ascii=False)+h[m.end(1):]
h=re.sub(r'<title>.*?</title>','<title>奇幻岛 第一二章新音乐试玩</title>\n<meta name="claude:search" content="奇幻岛 3D 儿童冒险游戏第一、二章的私有试玩页，用来听新做的背景音乐。可以从头玩，也可以打开「跳段听音乐」直接跳到石门、巨石、吊桥、苔鹿、水痕、救人、木筏、急流、石龟各段，还能切回原来的音乐对比。">',h,count=1,flags=re.S)
BAR=r'''<style>
#mj{position:fixed;right:14px;top:66px;z-index:60;font:600 15px/1.45 "Noto Sans SC","PingFang SC","Hiragino Sans GB",sans-serif;color:#3b2c1c;display:none;text-align:right}
#mj button{font:inherit;color:inherit;cursor:pointer;border-radius:12px;border:1.5px solid #c8a872;background:#fbf3df;min-height:40px;padding:7px 14px;box-shadow:0 3px 0 #c8a872}
#mj button:focus-visible{outline:3px solid #14506a;outline-offset:2px}
#mjp{margin-top:8px;width:min(350px,calc(100vw - 28px));max-height:calc(100vh - 140px);overflow:auto;background:#fff6df;border:1.5px solid #c8a872;border-radius:16px;padding:12px 14px;box-shadow:0 10px 26px rgba(40,25,10,.4);text-align:left}
#mjp p{margin:0 0 8px;font-weight:400;font-size:14px}#mjp h4{margin:8px 0 5px;font-size:15px}
#mjp .r{display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;text-align:left;margin:0 0 5px;box-shadow:none;min-height:36px;padding:4px 12px}#mjp .r.on{background:#d8472f;border-color:#98291a;color:#fff}
#mjp .r small{font-weight:400;font-size:13px;opacity:.85;text-align:right}
#mjo{width:100%;margin:2px 0 6px}
</style>
<div id="mj"><button id="mjb">跳段听音乐</button><div id="mjp" hidden><p>点一段就跳过去，音乐跟着换。红色的是正在放的。</p><button id="mjo">切回原来的音乐</button><h4>第一章</h4><div id="mj1"></div><h4>第二章</h4><div id="mj2"></div></div></div>
<script>{
const $=(i)=>document.getElementById(i),A=[['gate','石门和林间空地','轻快，老旋律',0],['boulder','推巨石','低音，一步一顿',2],['bridge','吊桥和起风','走上桥会起风',5],['deer','苔鹿林间','神秘，八音盒',6],['finale','过关','温暖，弦乐全进来',7]],
B=[['trail','跟着水痕找人','钢琴往前流','tracks',0],['rescue','分两队救人','隔着河一问一答','spotted',[-9,-5]],['craft','找材料、做木筏','轻快','reunited',[-10,9]],['rapids','漂急流','按 E 上木筏才响','dock',[-7,4.5]],['turtle','帮石龟','很慢，大提琴','turtle',0],['finale','过关','两件乐器走到一起','done',0]];
const Q=()=>window.__qhd,T=()=>window.__qhdTune,rows=[]; let old=false;
const row=(box,ch,x,f)=>{const b=document.createElement('button');b.className='r';b.innerHTML=x[1]+'<small>'+x[2]+'</small>';b.onclick=(e)=>{e.stopPropagation();f(x);b.blur();};$(box).append(b);rows.push([b,ch,x[0]])};
const put=(p,z)=>{const g=Q().game;g.squad.forEach((id,i)=>{const a=g.actors[id];a.teleport(a.pos.clone().set((i-1)*1.2,p,z+(id===g.active?0:1.5)),Math.PI)});Q().cam.yaw=0};
const go1=(x)=>{const g=Q().game;if(g.chapter!=='ch1')__qhdChapter('ch1');g.noSave=true;if(x[3]<g.stage){try{sessionStorage.setItem('mj',x[0])}catch{}location.reload();return}
 g.ui.clearLines();g.openGate(true);if(x[3]>=5)g.fixRopeclip(true);if(x[3]>g.stage)g.applyStage(x[3],true);if(x[0]==='gate')__qhdJump('crossroads');else if(x[0]==='boulder')put(g.leader.pos.y+.6,g.level.boulder.start.z+5);else __qhdJump(x[0]==='bridge'?'bridge':'deer')};
const all=['tracks'],go2=(x)=>{__qhdChapter('ch1');const f=JSON.parse(localStorage.getItem('qhd3d_save_v2')||'{"v":2,"current":"ch1","chapters":{},"migrated":true}'),c={v:2,stage:x[3]==='dock'?'reunited':x[3],clues:['twig','prints','water'],segs:3,leaves:[]};
 if(x[3]==='tracks'){c.clues=[];c.segs=0}if(x[3]==='spotted')c.segs=0;
 if(['dock','turtle','done'].includes(x[3]))Object.assign(c,{taken:MATS,carry:x[3]==='dock'?{dry:4,soaked:2,rope:true,oar:true}:{dry:0,soaked:0,rope:false,oar:false},boathouse:true,crafted:true,float:{guess:null,concl:null,tries:0,done:true}});
 if(x[3]==='turtle')c.raftSec=3;if(x[3]==='done')Object.assign(c,{raftSec:3,lever:{guess:null,tried:[],concl:null,done:true},fulcrum:true,turtle:true});
 f.chapters.ch2=c;localStorage.setItem('qhd3d_save_v2',JSON.stringify(f));try{x[4]?sessionStorage.setItem('qhd_ch2_at',JSON.stringify(x[4])):sessionStorage.removeItem('qhd_ch2_at')}catch{}__qhdChapter('ch2')};
const MATS=__MATS__;
A.forEach(x=>row('mj1','ch1',x,go1));B.forEach(x=>row('mj2','ch2',x,go2));
$('mjb').onclick=(e)=>{e.stopPropagation();$('mjp').hidden=!$('mjp').hidden;if(!$('mjp').hidden)document.exitPointerLock?.()};$('mjp').onclick=(e)=>e.stopPropagation();
$('mjo').onclick=()=>{old=!old;$('mjo').textContent=old?'换成新做的音乐':'切回原来的音乐'};
setInterval(()=>{const q=Q(),on=!!(q&&q.playing&&q.game&&$('title')?.hidden!==false);$('mj').style.display=on?'block':'none';if(!on)return;
 let j=null;try{j=sessionStorage.getItem('mj');if(j)sessionStorage.removeItem('mj')}catch{}if(j){const x=A.find(a=>a[0]===j);if(x&&x[3])setTimeout(()=>go1(x),600)}
 const t=T();if(t?.ac){if(old&&!t.__off){t.mus.disconnect();t.windG.disconnect();t.__off=1}else if(!old&&t.__off){t.mus.connect(t.ac.destination);t.windG.connect(t.ac.destination);t.__off=0;if(t.playing)window.__qhdOwnMusic=t}if(old&&window.__qhdOwnMusic===t)window.__qhdOwnMusic=false}
 for(const[b,ch,k]of rows)b.classList.toggle('on',!old&&q.game.chapter===ch&&t?.playing===k)},120);
}</script>
'''
src=open(os.path.dirname(os.path.abspath(__file__))+'/../../../src/level/chapter2_play.ts',encoding='utf-8').read(); a=src.index('const MATS'); ids=re.findall(r"id: '([^']+)'",src[a:src.index('];',a)]); assert len(ids)>=5,ids
i=h.rindex('</body>'); h=h[:i]+BAR.replace('__MATS__',json.dumps(ids))+h[i:]; open(O+'/index.html','w',encoding='utf-8').write(h); print(len(F),'个文件；材料',ids)
