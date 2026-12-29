// 主界面：奇幻岛地图（用户 12-28 22:07 要的，参考 littleprince.dev 的「选一颗星球」）。大树在正中是第七章，前六章是六座小岛，金色光路从第一章连到大树。
// 盖在原来的开始页 #title 上面，不改它：点哪座岛，就替玩家按原来卡片上对应的按钮（#start、#startCh2–7），存档、加载、进章都照旧。
// 图在 site/film/map/，由 tools/film/sc_isles.py 和 sc_hill.py 渲出来。先显示静态图，动态画布（isles_live.ts）画好了再盖上。
import { readChapter, readFile } from '../runtime/chapter_save';
import { startLive } from './isles_live';
import { startMusic, stopMusic, toggleMusic, musicOff } from './menu_music';
import { WHEEL } from './isles_wheel';
export const DIR = 'film/';
interface Isle { n: number; name: string; line: string; go: string; x: number; y: number; w: number }
const ISLES: Isle[] = [
  { n: 1, name: '幽林虹桥', line: '森林里的吊桥断了。三个好朋友，要一起把它接上。', go: '走进森林', x: 11, y: 66, w: 20.5 },
  { n: 2, name: '激流飞筏', line: '河水冲断了路。扎一只木筏，漂过急流。', go: '走到河边', x: 25.3, y: 38.5, w: 19 },
  { n: 3, name: '星湖点灯', line: '湖上的灯塔，一直没有亮。', go: '去看灯塔', x: 34.5, y: 66, w: 19.5 },
  { n: 4, name: '琉璃花语', line: '老机器人不停地浇水，温室里的水越涨越高。', go: '推开温室的门', x: 65.5, y: 66, w: 19.5 },
  { n: 5, name: '樱海和鸣', line: '一棵大树忘了自己的歌。听一听，再弹给它听。', go: '走进樱花林', x: 89, y: 66, w: 20.5 },
  { n: 6, name: '雪境寻源', line: '水被锁在云上了。爬上雪山，打开两道锁。', go: '爬上雪山', x: 78, y: 37.5, w: 19.5 },
  { n: 7, name: '万叶重光', line: '八个人都到齐了。把光，还给大树。', go: '走到大树下', x: 50, y: 31, w: 36 },
];
const NUM = '一二三四五六七';
// 「适合几年级」的文案由主对话定（项目文档 claude/适合几年级_文案交接_给开场动画_20261229.md），要改先改那边
const GRADES = [['一、二年级', '请大人陪着玩', '台词有配音，听得懂故事。键盘和鼠标，要大人帮一帮。'], ['三年级', '大多能自己玩', '先在第一章练一练操作。卡住了，就看提示。'], ['四、五年级', '最合适', '难度刚刚好。种子怎么发芽，科学课上也会学到。'], ['六年级', '也能玩', '会觉得谜题容易一些。']];
const CSS = `
@font-face{font-family:"QHD Song";font-weight:600;font-display:swap;src:url(${DIR}song.woff2) format("woff2")}
@font-face{font-family:"QHD Kai";font-weight:500;font-display:swap;src:url(${DIR}kai.woff2) format("woff2")}
#qmap{--s:min(1vw,1.7778vh);--k:1;--song:"QHD Song","Songti SC",serif;--kai:"QHD Kai","Kaiti SC",var(--f,serif);--gold:#ffd98a;--ink:0 1px 2px rgba(36,22,8,.9),0 2px 10px rgba(36,22,8,.75),0 0 26px rgba(36,22,8,.5);position:fixed;inset:0;z-index:70;overflow:hidden;color:#fffaec;background:#cdb9a4 url(${DIR}map/map.jpg) center 60%/cover no-repeat;font-family:var(--kai);opacity:0;transition:opacity .7s;user-select:none}
#qmap.on{opacity:1}#qmap.out{opacity:0;pointer-events:none}
#qmap::before{content:"";position:absolute;inset:0;background:radial-gradient(33% 36% at 0 4%,rgba(38,24,34,.82),rgba(38,24,34,.66) 55%,transparent),linear-gradient(0deg,rgba(18,26,8,.5),rgba(18,26,8,0) 19%);pointer-events:none}
#qmap canvas.live{position:absolute;inset:0;width:100%;height:100%;z-index:-1;opacity:0;transition:opacity .9s}#qmap.live canvas.live{opacity:1}#qmap.live .qi img,#qmap.live svg.way,#qmap.live .qi::before{visibility:hidden}
#qmap .star{display:inline-block;width:.8em;height:.8em;background:var(--gold);clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);flex:none}
#qmap h1{position:absolute;left:3.4%;top:4.4%;margin:0;font:600 max(40px,calc(var(--s)*4.5))/1 var(--song);letter-spacing:.2em;text-shadow:var(--ink)}
#qmap h1 .rule{display:flex;align-items:center;gap:.6em;width:calc(var(--s)*24);min-width:300px;margin:.36em 0 .3em;font-size:max(13px,calc(var(--s)*1))}
#qmap h1 .rule::before,#qmap h1 .rule::after{content:"";height:1px;flex:1;background:linear-gradient(90deg,var(--gold),rgba(255,217,138,.55))}#qmap h1 .rule::after{flex:2.4;background:linear-gradient(90deg,var(--gold),transparent)}
#qmap h1 small{display:block;font:500 max(18px,calc(var(--s)*1.42))/1.45 var(--kai);letter-spacing:.08em;color:#fff6dc}
#qmap .tools{position:absolute;z-index:2;right:2.6%;top:4.2%;display:flex;gap:12px}
#qmap .tools button,#qmap .sub{min-height:42px;padding:0 1.25em;border:1px solid rgba(255,217,138,.7);border-radius:999px;background:rgba(58,40,28,.86);color:#fff3d6;font:500 max(16px,calc(var(--s)*1.2))/1 var(--kai);letter-spacing:.08em;cursor:pointer;transition:background .2s}
#qmap .tools button:hover,#qmap .sub:hover{background:rgba(92,62,34,.95)}
#qmap svg.way{position:absolute;inset:0;transform:translateY(calc(var(--up,0)*-.8px));width:100%;height:100%;pointer-events:none;overflow:visible}
#qmap .way path{fill:none;stroke-linecap:round;vector-effect:non-scaling-stroke}
#qmap .way .g{stroke:rgba(255,222,150,.30);stroke-width:7}#qmap .way .d{stroke:#fff3cf;stroke-width:3.4;stroke-dasharray:.1 12;animation:qi-way 1.6s linear infinite}
#qmap .qi{position:absolute;transform:translate(-50%,-50%);width:calc(var(--w)*var(--k)*1%);aspect-ratio:1;max-width:calc(var(--w)*var(--k)*1.7778vh);margin-top:calc(var(--up,0)*-.45px);padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}#qmap .qi.low{margin-top:calc(var(--up,0)*-1px)}
#qmap .qi img{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 12px 16px rgba(50,34,20,.38));transition:filter .3s,transform .35s cubic-bezier(.2,1.3,.4,1);animation:qi-bob 6s ease-in-out infinite;animation-delay:calc(var(--n)*-.9s)}
#qmap .qi::before{content:"";position:absolute;left:50%;top:47%;width:124%;height:108%;transform:translate(-50%,-50%) scale(.8);border-radius:50%;background:radial-gradient(closest-side,rgba(255,240,180,.85),rgba(255,220,130,.36) 55%,transparent);opacity:0;transition:opacity .35s,transform .35s}
#qmap .qi.sel::before{opacity:1;transform:translate(-50%,-50%)}
#qmap .qi:hover img,#qmap .qi.sel img{filter:drop-shadow(0 0 10px rgba(255,226,140,.95)) brightness(1.06)}
#qmap .qi.sel img{transform:translateY(-10px) scale(1.08)}
#qmap .qi .no{position:absolute;left:50%;top:93%;transform:translate(-50%,-50%);display:block;padding:.5em 1.5em .45em;isolation:isolate;white-space:nowrap;text-align:center}
#qmap .qi .no i{display:block;width:max-content;margin:0 auto;padding:.3em .8em .34em .92em;border-radius:999px;background:rgba(50,34,22,.86);border:1px solid rgba(255,217,138,.55);font:500 max(16px,calc(var(--s)*1.14))/1 var(--kai);letter-spacing:.12em;color:#ffe9b0;transition:background .25s,color .25s}
#qmap .qi.sel .no i{background:linear-gradient(#ffe08a,#f0b030);border-color:#fff3c8;color:#3f2a0c}
#qmap .qi .no b{position:relative;display:block;margin-top:.26em;padding-left:.16em;font:600 max(21px,calc(var(--s)*1.9))/1.15 var(--song);letter-spacing:.16em;text-shadow:var(--ink)}#qmap .qi .no b::before{content:"";position:absolute;inset:-.16em -.5em -.2em;z-index:-1;border-radius:999px;background:rgba(40,26,16,.62);filter:blur(9px)}
#qmap .qi.sel .no b{color:#fffdf2}
#qmap .qi:focus-visible{outline:none}#qmap .qi:focus-visible .no{outline:2px solid var(--gold);outline-offset:0;border-radius:12px}
#qmap .qi[disabled]{cursor:default}#qmap .qi[disabled] .no{opacity:.6}#qmap .qi[disabled] img{filter:grayscale(.8) brightness(.8);opacity:.6}
#qmap .tree{aspect-ratio:1.25}#qmap .tree .no{top:92%}
#qmap .tip{position:absolute;left:38%;bottom:97%;transform:translateX(-50%);padding:.42em 1em .48em;border:1.5px solid #fff3c8;border-radius:999px;background:linear-gradient(#ffe08a,#f0b030);color:#3f2a0c;font:500 max(18px,calc(var(--s)*1.38))/1.1 var(--kai);letter-spacing:.08em;white-space:nowrap;box-shadow:0 5px 16px rgba(50,30,10,.4);animation:qi-tip 1.6s ease-in-out infinite}
#qmap .tip::after{content:"";position:absolute;left:62%;bottom:-6px;width:10px;height:10px;transform:rotate(45deg);border:solid #fff3c8;border-width:0 1.5px 1.5px 0;background:#f0b030}
#qmap .info{position:absolute;left:50%;bottom:3.2%;transform:translateX(-50%);width:min(95%,max(880px,calc(var(--s)*68)));display:grid;grid-template-columns:max(190px,calc(var(--s)*15.5)) 1fr max(276px,calc(var(--s)*21));align-items:center;gap:max(18px,calc(var(--s)*1.8));text-shadow:var(--ink)}
#qmap .info b{font:600 max(28px,calc(var(--s)*2.7))/1.1 var(--song);letter-spacing:.12em;white-space:nowrap}#qmap .info b i{display:block;margin-bottom:.4em;font:500 max(16px,calc(var(--s)*1.14))/1 var(--kai);letter-spacing:.2em;color:var(--gold)}
#qmap .info p{margin:0;padding-left:max(18px,calc(var(--s)*1.8));border-left:1px solid rgba(255,217,138,.6);white-space:pre-line;font-size:max(18px,calc(var(--s)*1.55));line-height:1.6;letter-spacing:.05em}
#qmap .info .row{position:relative}#qmap .info .sub{position:absolute;left:50%;top:calc(100% + 6px);transform:translateX(-50%);min-height:30px;font-size:16px;white-space:nowrap}#qmap .info.two{bottom:calc(3.2% + 26px)}
#qmap .go{display:flex;align-items:center;justify-content:center;gap:.7em;width:100%;min-height:max(56px,calc(var(--s)*4.2));padding:0 .8em .1em;border:2px solid #fff3c8;border-radius:999px;box-shadow:0 5px 0 #a8701a,0 10px 24px rgba(20,14,4,.45),0 0 0 0 rgba(255,214,110,.7);background:linear-gradient(#ffe591,#f2b233);color:#3f2a0c;font:600 max(23px,calc(var(--s)*1.8))/1 var(--song);letter-spacing:.12em;text-shadow:0 1px 0 rgba(255,246,210,.7);white-space:nowrap;cursor:pointer;transition:transform .12s,filter .2s;animation:qi-go 2.2s ease-in-out infinite}
#qmap .go::before,#qmap .go::after{content:"";width:.66em;height:.66em;background:#a8701a;clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%)}
#qmap .go:hover{filter:brightness(1.06)}#qmap .go:active{transform:translateY(4px)}#qmap .go:focus-visible{outline:3px solid #fffdf2;outline-offset:4px}#qmap .go[disabled]{cursor:default;font-size:max(18px,calc(var(--s)*1.3));letter-spacing:.04em;animation:none}#qmap .go[disabled]::before,#qmap .go[disabled]::after{display:none}
#qmap .help{position:absolute;inset:0;z-index:3;display:grid;place-items:center;background:rgba(24,16,10,.55)}#qmap .help[hidden]{display:none}
#qmap .help>div{width:min(760px,94vw);box-sizing:border-box;padding:26px 34px 24px;border-radius:22px;background:rgba(54,37,26,.97);border:1.5px solid var(--gold);box-shadow:inset 0 0 0 5px rgba(54,37,26,.97),inset 0 0 0 6px rgba(255,217,138,.35),0 20px 60px rgba(0,0,0,.5)}
#qmap .help h2{margin:0 0 16px;text-align:center;font:600 30px/1.1 var(--song);letter-spacing:.2em;color:#fff3d0}
#qmap .help ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:auto auto;justify-content:center;gap:13px 64px}#qmap .help li{display:flex;align-items:center;gap:14px;font-size:20px;line-height:1.25}#qmap .help li span{flex:none;display:flex;gap:4px;justify-content:flex-end;min-width:64px}#qmap .help li:nth-child(odd) span{width:148px}
#qmap .help kbd{display:inline-grid;place-items:center;min-width:32px;height:34px;box-sizing:border-box;padding:0 8px 2px;border-radius:8px;background:#fff6e0;color:#3a2716;box-shadow:0 3px 0 #b99b6c;font:700 16px/1 var(--f,sans-serif)}
#qmap .help p{display:flex;justify-content:center;align-items:center;gap:8px 10px;margin:18px 0 16px;padding-top:14px;border-top:1px solid rgba(255,217,138,.35);font-size:18px;color:#f3dfb8}#qmap .help p kbd{height:28px;min-width:28px;font-size:14px;margin-left:12px}
#qmap .help button{display:block;margin:0 auto;min-width:9em;min-height:50px;border:2px solid #fff3c8;border-radius:999px;background:linear-gradient(#ffe591,#f2b233);box-shadow:0 4px 0 #a8701a;color:#3f2a0c;font:600 21px/1 var(--song);letter-spacing:.14em;cursor:pointer}
#qmap .grade>div{width:min(800px,94vw);padding:24px 34px 22px}#qmap .grade h2{margin-bottom:10px}
#qmap .grade p.top{margin:0 0 14px;padding:0;border:0;font-size:20px;color:#fff3d0;text-align:center}#qmap .grade p.end{display:block;margin:14px 0;padding:0;border:0;text-align:center;line-height:1.55}
#qmap .grade dl{margin:0;display:grid;gap:8px}#qmap .grade dl>div{display:grid;grid-template-columns:148px 1fr;align-items:center;gap:16px;padding:9px 18px 10px;border-radius:14px;background:rgba(255,236,196,.08);border:1px solid rgba(255,217,138,.2)}
#qmap .grade dt{white-space:nowrap;font:600 22px/1.2 var(--song);letter-spacing:.06em;color:#fff3d0}#qmap .grade dd{margin:0;font-size:18px;line-height:1.4;color:#f3e6cb}#qmap .grade dd b{display:block;font-weight:500;font-size:21px;color:var(--gold)}
#qmap .grade .best{background:linear-gradient(#ffe591,#f2b233);border:2px solid #fff3c8}#qmap .grade .best dt,#qmap .grade .best dd,#qmap .grade .best dd b{color:#3f2a0c}
@media (max-height:660px){#qmap .help>div{padding:14px 28px 14px}#qmap .help h2{margin-bottom:8px;font-size:26px}#qmap .grade dl{gap:6px}#qmap .grade dl>div{padding:5px 16px 6px}#qmap .grade p.top{margin-bottom:8px;font-size:18px}#qmap .grade p.end{margin:8px 0;font-size:16px;line-height:1.45}#qmap .grade dd{font-size:16px}#qmap .grade dd b{font-size:18px}}
@keyframes qi-bob{50%{translate:0 -2.2%}}@keyframes qi-way{to{stroke-dashoffset:-12.1}}@keyframes qi-tip{50%{translate:0 -7px}}@keyframes qi-go{50%{box-shadow:0 5px 0 #a8701a,0 10px 24px rgba(20,14,4,.45),0 0 26px 5px rgba(255,214,110,.75)}}
@media (max-height:660px){#qmap{--k:.93}#qmap h1{top:3%}#qmap .info b i{display:none}#qmap .info b{font-size:26px}#qmap .info{bottom:2.6%;padding-left:3%;box-sizing:border-box}}
@media (prefers-reduced-motion:reduce){#qmap *{animation:none!important;transition:none!important}}`;
const btn = (n: number) => String((window as any).__qhdNoCh ?? '').includes(String(n)) ? null : document.getElementById(n === 1 ? 'start' : 'startCh' + n) as HTMLButtonElement | null;

export const chapterName = (n: number) => `第${NUM[n - 1]}章 ${ISLES[n - 1]?.name ?? ''}`;
/** 打开地图。replay：再看开场动画；want：先选中哪一章（从游戏里回来时用）。没指定就选上次玩、有存档的那一章 */
export function openMap(replay: () => void, want = 0) {
  const title = document.getElementById('title'); if (!title || title.hidden || document.getElementById('qmap')) return;
  if (!document.getElementById('qmapCss')) { const st = document.createElement('style'); st.id = 'qmapCss'; st.textContent = CSS; document.head.appendChild(st); }
  const saved = ISLES.map((q) => { try { return !!readChapter(('ch' + q.n) as Parameters<typeof readChapter>[0]); } catch { return false; } });
  const box = document.createElement('div'); box.id = 'qmap'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', '奇幻岛地图');
  // 光路：一座岛接一座岛，最后从第六座岛绕上大树
  const at = (i: number, dy = 2) => [ISLES[i].x, ISLES[i].y + dy]; let d = ''; for (let i = 0; i < 6; i++) { const [x, y] = at(i); if (!i) d = `M${x} ${y}`; else { const [a, b] = at(i - 1), m = (a + x) / 2; d += i === 3 || i === 4 ? `C${a + 7} ${b + 8} ${x - 7} ${y + 8} ${x} ${y}` : `C${m} ${b} ${m} ${y} ${x} ${y}`; } }
  d += 'C74 22 68 17 60 22';
  box.innerHTML = `<svg class="way" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="g" d="${d}"/><path class="d" d="${d}"/></svg>`
    + '<h1>奇幻岛<span class="rule"><span class="star"></span></span><small>先点一座岛，再按金色按钮。<br>第一次玩，从第一章开始。</small></h1>'
    + '<div class="tools"><button type="button" class="how">怎么玩</button><button type="button" class="age">适合几年级</button><button type="button" class="mus"></button><button type="button" class="film">再看开场动画</button></div><div class="help keys" hidden><div role="dialog" aria-modal="true" aria-label="怎么玩"><h2>怎么玩</h2><ul>'
    + [['W A S D', '走路'], ['鼠标', '转镜头'], ['Shift', '按住就跑'], ['数字键', '换伙伴'], ['空格', '跳'], ['Q', '用本领'], ['E', '做动作'], ['H', '看提示']].map(([k, t]) => `<li><span>${(k.length > 1 && k.includes(' ') ? k.split(' ') : [k]).map((x) => `<kbd>${x}</kbd>`).join('')}</span>${t}</li>`).join('')
    + '</ul><p><kbd>M</kbd>音乐<kbd>V</kbd>配音<kbd>Esc</kbd>暂停</p><button type="button" class="ok">知道了</button></div></div>'
    + '<div class="help grade" hidden><div role="dialog" aria-modal="true" aria-label="适合几年级"><h2>适合几年级</h2><p class="top">8 到 12 岁的孩子都能玩，三到五年级最适合</p><dl>'
    + GRADES.map(([g, a, b], i) => `<div${i === 2 ? ' class="best"' : ''}><dt>${g}</dt><dd><b>${a}</b>${b}</dd></div>`).join('')
    + '</dl><p class="end">一章大约 30 分钟，玩到一半可以存档。<br>答错了不要紧，再试一次就好。</p><button type="button" class="ok">知道了</button></div></div>'
    + ISLES.map((q) => `<button type="button" class="qi${q.n === 7 ? ' tree' : q.y > 60 ? ' low' : ''}" data-n="${q.n}" style="left:${q.x}%;top:${q.y}%;--w:${q.w};--n:${q.n}" aria-label="第${NUM[q.n - 1]}章 ${q.name}"><img src="${DIR}map/${q.n}.webp" alt="" draggable="false"><span class="no"><i>第${NUM[q.n - 1]}章</i><b>${q.name}</b></span></button>`).join('')
    + '<div class="info" aria-live="polite"><b></b><p></p><div class="row"><button type="button" class="go"></button><button type="button" class="sub">从头开始</button></div></div>';
  document.body.appendChild(box);
  const $ = <T extends HTMLElement>(s: string) => box.querySelector(s) as T, go = $<HTMLButtonElement>('.go'), sub = $<HTMLButtonElement>('.sub'), isles = [...box.querySelectorAll<HTMLButtonElement>('.qi')];
  const fresh = () => [...document.querySelectorAll<HTMLButtonElement>('#title .card button.ghost')].find((b) => b.textContent === '从头开始') ?? null;
  let sel = 0, chosen = 0, timer = 0;
  const live = startLive(box, DIR + 'map/', ISLES, WHEEL), fit = () => { // 下排岛的章名不能碰到底部的按钮和文字：量一下，差多少就把岛往上挪多少
    box.style.setProperty('--up', '0'); const top = $('.info').getBoundingClientRect().top - (fresh() && !$('.info').classList.contains('two') ? 26 : 0), low = Math.max(...isles.filter((b) => b.classList.contains('low')).map((b) => b.querySelector('.no b')!.getBoundingClientRect().bottom));
    box.style.setProperty('--up', String(Math.round(Math.min(90, Math.max(0, low + Math.max(20, innerHeight * .046) - top))))); live?.lay(); }; addEventListener('resize', fit); let mv = 0;
  box.addEventListener('pointermove', (e) => { const t = e.timeStamp; if (t - mv < 50) return; mv = t; live?.set({ aim: [e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1] }); });
  const mus = $<HTMLButtonElement>('.mus'), say = () => { mus.textContent = musicOff() ? '打开音乐' : '关掉音乐'; }; mus.onclick = () => { toggleMusic(); say(); }; say(); startMusic();
  const pick = (n: number, focus = false) => {
    if (chosen || !btn(n)) return; sel = n; live?.set({ sel: n }); const q = ISLES[n - 1];
    isles.forEach((b) => { const on = +b.dataset.n! === n; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', String(on)); if (on && focus) b.focus(); });
    $('.info b').innerHTML = `<i>第${NUM[n - 1]}章</i>${q.name}`; $('.info p').textContent = q.line.replace(/。(?=.)/, '。\n').replace(/^([^\n]{8,}?，)(?=[^\n]{7,}$)/, '$1\n'); go.textContent = saved[n - 1] ? '接着玩' : q.go; sub.hidden = !(n === 1 && fresh()); sub.style.display = sub.hidden ? 'none' : ''; $('.info').classList.toggle('two', !sub.hidden);
  };
  const close = () => { clearInterval(timer); stopMusic(); removeEventListener('resize', fit); setTimeout(() => live?.stop(), 700); removeEventListener('keydown', onKey, true); box.classList.add('out'); setTimeout(() => box.remove(), 720); };
  // 按下以后：还没加载完，就把原来卡片上的进度显示在按钮上；开始页一收起来，地图跟着收
  const enter = (b: HTMLButtonElement | null) => {
    if (chosen || !b) return; chosen = sel; go.disabled = sub.disabled = true; if (sel === 1 && /^#chapter-/.test(location.hash)) { try { history.replaceState(null, '', location.pathname + location.search); } catch { location.hash = ''; } } b.click();
    const tick = () => { if (title.hidden) { close(); return; } go.textContent = document.querySelector('#title .ld')?.textContent || '正在准备…'; }; tick(); timer = window.setInterval(tick, 120);
  };
  isles.forEach((b) => { const n = +b.dataset.n!; if (!btn(n)) { b.disabled = true; b.title = '还没开放'; if ((window as any).__qhdNoCh) { b.title = '在另一个试玩页'; const i = b.querySelector('.no i'); if (i) i.textContent += ' · 在另一页'; } } b.onclick = () => { if (sel === n) enter(btn(n)); else pick(n); }; b.onpointerenter = () => live?.set({ hov: n }); b.onpointerleave = () => live?.set({ hov: 0 }); });
  if (!saved.some(Boolean)) { const t = document.createElement('span'); t.className = 'tip'; t.textContent = '从这里开始'; isles[0].appendChild(t); }
  go.onclick = () => enter(btn(sel)); sub.onclick = () => enter(fresh());
  $('.film').onclick = () => { if (chosen) return; close(); replay(); };
  let card: HTMLElement | null = null, from: HTMLElement | null = null; // 开着的说明卡（怎么玩 / 适合几年级），一次只开一张
  const shut = () => { if (!card) return; card.hidden = true; card = null; from?.focus({ preventScroll: true }); };
  for (const [b, c] of [['.how', '.help.keys'], ['.age', '.help.grade']]) { const o = $(b), h = $(c), ok = h.querySelector<HTMLElement>('.ok')!; o.onclick = () => { shut(); card = h; from = o; h.hidden = false; ok.focus({ preventScroll: true }); }; ok.onclick = shut; h.onclick = (e) => { if (e.target === h) shut(); }; }
  const onKey = (e: KeyboardEvent) => {
    if (card) { e.stopPropagation(); if (e.code === 'Tab') e.preventDefault(); if (e.code === 'Escape') shut(); return; }
    const s = e.code === 'ArrowRight' || e.code === 'ArrowUp' ? 1 : e.code === 'ArrowLeft' || e.code === 'ArrowDown' ? -1 : 0;
    if (s) { e.preventDefault(); e.stopPropagation(); for (let n = sel + s; n >= 1 && n <= 7; n += s) if (btn(n)) { pick(n); break; } go.focus({ preventScroll: true }); }
    else if (/^(Digit|Numpad)[1-7]$/.test(e.code)) { e.stopPropagation(); pick(+e.code.slice(-1)); }
  };
  addEventListener('keydown', onKey, true);
  const h = /^#chapter-([2-7])$/.exec(location.hash); pick(1); const last = +(readFile()?.current ?? 'ch1').slice(2); if (want) pick(want); else if (h) pick(+h[1]); else if (saved[last - 1]) pick(last);
  fit(); document.fonts?.ready.then(() => { if (box.isConnected) fit(); });
  requestAnimationFrame(() => { box.classList.add('on'); go.focus({ preventScroll: true }); });
}
/** 趁片子在放，先把地图的图下好 */
export function preloadMap() { for (const u of ['map.jpg', ...ISLES.map((q) => q.n + '.webp')]) new Image().src = DIR + 'map/' + u; }
