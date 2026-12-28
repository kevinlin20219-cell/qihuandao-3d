// 主界面：奇幻岛地图（用户 12-28 22:07 要的，参考 littleprince.dev 的「选一颗星球」）。大树在正中是第七章，前六章是六座小岛，金色光路从第一章连到大树。
// 盖在原来的开始页 #title 上面，不改它：点哪座岛，就替玩家按原来卡片上对应的按钮（#start、#startCh2–7），存档、加载、进章都照旧。
// 图在 site/film/map/，由 tools/film/sc_isles.py 和 MAP=1 sc_sky.py 渲出来。
import { readChapter } from '../runtime/chapter_save';
export const DIR = 'film/';
interface Isle { n: number; name: string; line: string; go: string; x: number; y: number; w: number }
const ISLES: Isle[] = [
  { n: 1, name: '幽林虹桥', line: '森林里的吊桥断了。三个好朋友，要一起把它接上。', go: '走进森林', x: 11, y: 66, w: 21 },
  { n: 2, name: '激流飞筏', line: '河水冲断了路。扎一只木筏，漂过急流。', go: '走到河边', x: 22, y: 37.5, w: 20.5 },
  { n: 3, name: '星湖点灯', line: '湖上的灯塔，一直没有亮。', go: '去看灯塔', x: 34, y: 66.5, w: 20.5 },
  { n: 4, name: '琉璃花语', line: '老机器人不停地浇水，温室里的水越涨越高。', go: '推开温室的门', x: 66, y: 66.5, w: 20.5 },
  { n: 5, name: '樱海和鸣', line: '一棵大树忘了自己的歌。听一听，再弹给它听。', go: '走进樱花林', x: 78, y: 37.5, w: 20.5 },
  { n: 6, name: '雪境寻源', line: '水被锁在云上了。爬上雪山，打开两道锁。', go: '爬上雪山', x: 89, y: 66, w: 21 },
  { n: 7, name: '万叶重光', line: '八个人都到齐了。把光，还给大树。', go: '走到大树下', x: 50, y: 27, w: 44 },
];
const NUM = '一二三四五六七';
const CSS = `
@font-face{font-family:"QHD Song";font-weight:600;font-display:swap;src:url(${DIR}song.woff2) format("woff2")}
#qmap{position:fixed;inset:0;z-index:70;overflow:hidden;color:#33294d;background:#cfe6f7 url(${DIR}map/map.jpg) center 42%/cover no-repeat;font-family:var(--f,var(--font,sans-serif));opacity:0;transition:opacity .7s;user-select:none;--s:min(1vw,1.7778vh)}
#qmap.on{opacity:1}#qmap.out{opacity:0;pointer-events:none}
#qmap::before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(255,250,238,.96),rgba(255,250,238,.80) 14%,rgba(255,250,238,0) 30%);pointer-events:none}
#qmap h1{position:absolute;left:3.2%;top:4.2%;margin:0;font:600 calc(var(--s)*3.5)/1.1 "QHD Song",serif;letter-spacing:.14em;color:#fffdf4;text-shadow:0 2px 3px rgba(20,60,120,.55),0 3px 18px rgba(20,60,120,.55)}
#qmap h1 small{display:block;margin-top:.55em;font:400 max(15px,calc(var(--s)*1.15))/1.4 var(--f,sans-serif);letter-spacing:.06em;color:#17375f;text-shadow:0 0 10px rgba(255,255,255,.85),0 0 3px rgba(255,255,255,.7)}
#qmap .tools{position:absolute;right:2.4%;top:3.6%;display:flex;gap:10px}
#qmap .tools button,#qmap .sub{min-height:40px;padding:0 18px;border:1.5px solid #e2b65a;border-radius:999px;background:rgba(255,250,236,.92);color:#4a3210;font:inherit;font-size:max(15px,calc(var(--s)*1.05));cursor:pointer}
#qmap .tools button:hover,#qmap .sub:hover{background:#fff1c9}
#qmap svg.way{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
#qmap .way path{fill:none;stroke-linecap:round;vector-effect:non-scaling-stroke}
#qmap .way .g{stroke:rgba(255,190,60,.72);stroke-width:10}#qmap .way .d{stroke:#fffbe8;stroke-width:4;stroke-dasharray:.1 13;animation:qi-way 1.6s linear infinite}
#qmap .qi{position:absolute;transform:translate(-50%,-50%);width:calc(var(--w)*1%);aspect-ratio:1;max-width:calc(var(--w)*1.7778vh);padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
#qmap .qi img{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 10px 14px rgba(60,80,130,.28)) brightness(1.1);transition:filter .3s,transform .35s cubic-bezier(.2,1.3,.4,1);animation:qi-bob 6s ease-in-out infinite;animation-delay:calc(var(--n)*-.9s)}
#qmap .qi::before{content:"";position:absolute;left:50%;top:47%;width:118%;height:104%;transform:translate(-50%,-50%) scale(.8);border-radius:50%;background:radial-gradient(closest-side,rgba(255,232,150,.95),rgba(255,214,110,.45) 55%,transparent);opacity:0;transition:opacity .35s,transform .35s}
#qmap .qi.sel::before{opacity:1;transform:translate(-50%,-50%)}
#qmap .qi:hover img,#qmap .qi.sel img{filter:drop-shadow(0 0 1px #fff3c4) drop-shadow(0 0 14px rgba(255,205,80,.95)) brightness(1.16)}
#qmap .qi.sel img{transform:scale(1.08)}
#qmap .qi .no{position:absolute;left:50%;top:84%;transform:translate(-50%,-50%);display:grid;grid-auto-flow:column;gap:.5em;place-items:center;height:2.05em;padding:0 .85em 0 .3em;border-radius:1.1em;background:#fff9e8;border:1.5px solid #e2b65a;color:#3d2a12;box-shadow:0 4px 12px rgba(50,60,110,.28);font:600 max(17px,calc(var(--s)*1.3))/1 "QHD Song",serif;letter-spacing:.04em;white-space:nowrap;transition:background .25s,color .25s}
#qmap .qi .no i{display:grid;place-items:center;width:1.75em;height:1.75em;border-radius:50%;background:#2f7a40;color:#fffdf0;font:700 .82em/1 "QHD Song",serif}
#qmap .qi.sel .no{background:#ffd45e;border-color:#fff6d8;color:#3a2407}
#qmap .qi:focus-visible{outline:none}#qmap .qi:focus-visible .no{outline:3px solid #fff;outline-offset:3px}
#qmap .qi[disabled]{cursor:default}#qmap .qi[disabled] img{filter:grayscale(.8) brightness(.8);opacity:.6}
#qmap .tree{aspect-ratio:2.5;max-width:none;border-radius:50%}#qmap .tree::before{top:50%;width:112%;height:150%;background:radial-gradient(closest-side,rgba(255,222,120,.55),rgba(255,206,110,.20) 60%,transparent);}#qmap .tree .no{top:104%}
#qmap .tip{position:absolute;left:50%;bottom:calc(100% - 8%);transform:translateX(-50%);padding:.38em .9em .42em;border-radius:999px;background:#fff6dd;color:#4a2c08;font:700 max(15px,calc(var(--s)*1.05))/1.2 var(--f,sans-serif);white-space:nowrap;box-shadow:0 5px 16px rgba(30,16,40,.35);animation:qi-tip 1.8s ease-in-out infinite}
#qmap .tip::after{content:"";position:absolute;left:50%;bottom:-7px;margin-left:-8px;border:8px solid transparent;border-top-color:#fff6dd;border-bottom:0}
#qmap .info{position:absolute;left:50%;bottom:3.4%;transform:translateX(-50%);width:min(92%,900px);text-align:center;text-shadow:0 0 12px #fffaf0,0 0 4px #fffaf0}
#qmap .info b{display:block;font:600 max(24px,calc(var(--s)*2.15))/1.25 "QHD Song",serif;letter-spacing:.08em}#qmap .info b i{font:400 max(15px,calc(var(--s)*1.1))/1 var(--f,sans-serif);color:#9a6410;letter-spacing:.1em;margin-right:.9em;vertical-align:.18em}
#qmap .info p{margin:.3em 0 .75em;font-size:max(16px,calc(var(--s)*1.22));line-height:1.5}
#qmap .info .row{display:flex;justify-content:center;align-items:center;gap:14px}
#qmap .go{min-width:12em;min-height:max(46px,calc(var(--s)*3.2));padding:0 2em;border:0;border-radius:999px;background:linear-gradient(#ffe08a,#ffc23f);color:#3c2305;font:700 max(18px,calc(var(--s)*1.45))/1 var(--f,sans-serif);letter-spacing:.06em;cursor:pointer;box-shadow:0 4px 0 #b9791a,0 10px 26px rgba(255,190,70,.35);transition:transform .12s,box-shadow .12s}
#qmap .go:hover{filter:brightness(1.06)}#qmap .go:active{transform:translateY(3px);box-shadow:0 1px 0 #b9791a}#qmap .go:focus-visible{outline:3px solid #fff;outline-offset:3px}#qmap .go[disabled]{cursor:default;filter:saturate(.5) brightness(.92)}
#qmap .help{position:absolute;right:2.4%;top:calc(3.6% + 52px);z-index:3;width:min(430px,92vw);padding:16px 20px;border-radius:18px;background:rgba(28,20,50,.92);border:1px solid rgba(255,232,180,.5);font-size:16px;line-height:1.9}#qmap .help[hidden]{display:none}#qmap .help .keylist{display:grid;grid-template-columns:auto 1fr;gap:4px 14px}
#qmap .help kbd{background:#fff4de;color:#2c1f45;border-radius:6px;padding:1px 7px;font:700 14px/1.5 var(--f,sans-serif)}
@keyframes qi-bob{50%{translate:0 -2.2%}}@keyframes qi-way{to{stroke-dashoffset:-13.1}}@keyframes qi-tip{50%{translate:0 -5px}}
@media (prefers-reduced-motion:reduce){#qmap *{animation:none!important;transition:none!important}}
@media (max-height:640px){#qmap .info p{margin:.15em 0 .5em}}`;
const btn = (n: number) => document.getElementById(n === 1 ? 'start' : 'startCh' + n) as HTMLButtonElement | null;

/** 打开地图。replay：再看开场动画 */
export function openMap(replay: () => void) {
  const title = document.getElementById('title'); if (!title || title.hidden || document.getElementById('qmap')) return;
  if (!document.getElementById('qmapCss')) { const st = document.createElement('style'); st.id = 'qmapCss'; st.textContent = CSS; document.head.appendChild(st); }
  const saved = ISLES.map((q) => { try { return !!readChapter(('ch' + q.n) as Parameters<typeof readChapter>[0]); } catch { return false; } });
  const box = document.createElement('div'); box.id = 'qmap'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', '奇幻岛地图');
  // 光路：一座岛接一座岛，最后从第六座岛绕上大树
  const at = (i: number, dy = 2) => [ISLES[i].x, ISLES[i].y + dy]; let d = ''; for (let i = 0; i < 6; i++) { const [x, y] = at(i); if (!i) d = `M${x} ${y}`; else { const [a, b] = at(i - 1), m = (a + x) / 2; d += i === 3 ? `C${a + 7} ${b + 8} ${x - 7} ${y + 8} ${x} ${y}` : `C${m} ${b} ${m} ${y} ${x} ${y}`; } }
  d += 'C100 40 94 10 64 17';
  box.innerHTML = `<svg class="way" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="g" d="${d}"/><path class="d" d="${d}"/></svg>`
    + '<h1>奇幻岛<small>建议从第一章开始，也可以点任意一座岛</small></h1>'
    + '<div class="tools"><button type="button" class="how">怎么玩</button><button type="button" class="film">再看开场动画</button></div><div class="help" hidden></div>'
    + ISLES.map((q) => `<button type="button" class="qi${q.n === 7 ? ' tree' : ''}" data-n="${q.n}" style="left:${q.x}%;top:${q.y}%;--w:${q.w};--n:${q.n}" aria-label="第${NUM[q.n - 1]}章 ${q.name}">${q.n < 7 ? `<img src="${DIR}map/${q.n}.webp" alt="" draggable="false">` : ''}<span class="no"><i>${NUM[q.n - 1]}</i>${q.name}</span></button>`).join('')
    + '<div class="info" aria-live="polite"><b></b><p></p><div class="row"><button type="button" class="go"></button><button type="button" class="sub">从头开始</button></div></div>';
  document.body.appendChild(box);
  const $ = <T extends HTMLElement>(s: string) => box.querySelector(s) as T, go = $<HTMLButtonElement>('.go'), sub = $<HTMLButtonElement>('.sub'), isles = [...box.querySelectorAll<HTMLButtonElement>('.qi')];
  const fresh = () => [...document.querySelectorAll<HTMLButtonElement>('#title .card button.ghost')].find((b) => b.textContent === '从头开始') ?? null;
  let sel = 0, chosen = 0, timer = 0;
  const pick = (n: number, focus = false) => {
    if (chosen || !btn(n)) return; sel = n; const q = ISLES[n - 1];
    isles.forEach((b) => { const on = +b.dataset.n! === n; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', String(on)); if (on && focus) b.focus(); });
    $('.info b').innerHTML = `<i>第${NUM[n - 1]}章</i>${q.name}`; $('.info p').textContent = q.line; go.textContent = saved[n - 1] ? '接着玩' : q.go; sub.hidden = !(n === 1 && fresh()); sub.style.display = sub.hidden ? 'none' : '';
  };
  const close = () => { clearInterval(timer); removeEventListener('keydown', onKey, true); box.classList.add('out'); setTimeout(() => box.remove(), 720); };
  // 按下以后：还没加载完，就把原来卡片上的进度显示在按钮上；开始页一收起来，地图跟着收
  const enter = (b: HTMLButtonElement | null) => {
    if (chosen || !b) return; chosen = sel; go.disabled = sub.disabled = true; if (sel === 1 && /^#chapter-/.test(location.hash)) { try { history.replaceState(null, '', location.pathname + location.search); } catch { location.hash = ''; } } b.click();
    const tick = () => { if (title.hidden) { close(); return; } go.textContent = document.querySelector('#title .ld')?.textContent || '正在准备…'; }; tick(); timer = window.setInterval(tick, 120);
  };
  isles.forEach((b) => { const n = +b.dataset.n!; if (!btn(n)) { b.disabled = true; b.title = '还没开放'; } b.onclick = () => { if (sel === n) enter(btn(n)); else pick(n); }; });
  if (!saved.some(Boolean)) { const t = document.createElement('span'); t.className = 'tip'; t.textContent = '从这里开始'; isles[0].appendChild(t); }
  go.onclick = () => enter(btn(sel)); sub.onclick = () => enter(fresh());
  $('.film').onclick = () => { if (chosen) return; close(); replay(); };
  const help = $('.help'); $('.how').onclick = () => { if (!help.firstChild) { const k = document.querySelector('#title .keylist'); if (k) help.appendChild(k.cloneNode(true)); } help.hidden = !help.hidden; };
  const onKey = (e: KeyboardEvent) => {
    if (e.code === 'Escape' && !help.hidden) { help.hidden = true; e.stopPropagation(); return; }
    const s = e.code === 'ArrowRight' || e.code === 'ArrowUp' ? 1 : e.code === 'ArrowLeft' || e.code === 'ArrowDown' ? -1 : 0;
    if (s) { e.preventDefault(); e.stopPropagation(); for (let n = sel + s; n >= 1 && n <= 7; n += s) if (btn(n)) { pick(n); break; } go.focus({ preventScroll: true }); }
    else if (/^(Digit|Numpad)[1-7]$/.test(e.code)) { e.stopPropagation(); pick(+e.code.slice(-1)); }
  };
  addEventListener('keydown', onKey, true);
  const h = /^#chapter-([2-7])$/.exec(location.hash); pick(1); if (h) pick(+h[1]);
  requestAnimationFrame(() => { box.classList.add('on'); go.focus({ preventScroll: true }); });
}
/** 趁片子在放，先把地图的图下好 */
export function preloadMap() { for (const u of ['map.jpg', ...ISLES.slice(0, 6).map((q) => q.n + '.webp')]) new Image().src = DIR + 'map/' + u; }
