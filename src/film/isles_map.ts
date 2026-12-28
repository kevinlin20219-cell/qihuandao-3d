// 主界面：奇幻岛地图（用户 12-28 22:07 要的，参考 littleprince.dev 的「选一颗星球」）。大树在正中是第七章，前六章是六座小岛，金色光路从第一章连到大树。
// 盖在原来的开始页 #title 上面，不改它：点哪座岛，就替玩家按原来卡片上对应的按钮（#start、#startCh2–7），存档、加载、进章都照旧。
// 图在 site/film/map/，由 tools/film/sc_isles.py 和 MAP=1 sc_sky.py 渲出来。
import { readChapter } from '../runtime/chapter_save';
export const DIR = 'film/';
interface Isle { n: number; name: string; line: string; go: string; x: number; y: number; w: number }
const ISLES: Isle[] = [
  { n: 1, name: '幽林虹桥', line: '森林里的吊桥断了。三个好朋友，要一起把它接上。', go: '走进森林', x: 11, y: 66, w: 20.5 },
  { n: 2, name: '激流飞筏', line: '河水冲断了路。扎一只木筏，漂过急流。', go: '走到河边', x: 22, y: 37.5, w: 19 },
  { n: 3, name: '星湖点灯', line: '湖上的灯塔，一直没有亮。', go: '去看灯塔', x: 34.5, y: 66, w: 19.5 },
  { n: 4, name: '琉璃花语', line: '老机器人不停地浇水，温室里的水越涨越高。', go: '推开温室的门', x: 65.5, y: 66, w: 19.5 },
  { n: 5, name: '樱海和鸣', line: '一棵大树忘了自己的歌。听一听，再弹给它听。', go: '走进樱花林', x: 78, y: 37.5, w: 19 },
  { n: 6, name: '雪境寻源', line: '水被锁在云上了。爬上雪山，打开两道锁。', go: '爬上雪山', x: 89, y: 66, w: 20.5 },
  { n: 7, name: '万叶重光', line: '八个人都到齐了。把光，还给大树。', go: '走到大树下', x: 50, y: 31, w: 36 },
];
const NUM = '一二三四五六七';
const CSS = `
@font-face{font-family:"QHD Song";font-weight:600;font-display:swap;src:url(${DIR}song.woff2) format("woff2")}
@font-face{font-family:"QHD Kai";font-weight:500;font-display:swap;src:url(${DIR}kai.woff2) format("woff2")}
#qmap{--s:min(1vw,1.7778vh);--song:"QHD Song","Songti SC",serif;--kai:"QHD Kai","Kaiti SC",var(--f,serif);--gold:#ffd98a;--ink:0 1px 2px rgba(36,22,8,.9),0 2px 10px rgba(36,22,8,.75),0 0 26px rgba(36,22,8,.5);position:fixed;inset:0;z-index:70;overflow:hidden;color:#fffaec;background:#cdb9a4 url(${DIR}map/map.jpg) center 60%/cover no-repeat;font-family:var(--kai);opacity:0;transition:opacity .7s;user-select:none}
#qmap.on{opacity:1}#qmap.out{opacity:0;pointer-events:none}
#qmap::before{content:"";position:absolute;inset:0;background:radial-gradient(60% 46% at 0 0,rgba(44,30,52,.38),transparent),linear-gradient(0deg,rgba(18,26,8,.5),rgba(18,26,8,0) 19%);pointer-events:none}
#qmap .star{display:inline-block;width:.8em;height:.8em;background:var(--gold);clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);flex:none}
#qmap h1{position:absolute;left:3.4%;top:4.4%;margin:0;font:600 max(40px,calc(var(--s)*4.5))/1 var(--song);letter-spacing:.2em;text-shadow:var(--ink)}
#qmap h1 .rule{display:flex;align-items:center;gap:.6em;width:calc(var(--s)*24);min-width:300px;margin:.36em 0 .3em;font-size:max(13px,calc(var(--s)*1))}
#qmap h1 .rule::before,#qmap h1 .rule::after{content:"";height:1px;flex:1;background:linear-gradient(90deg,var(--gold),rgba(255,217,138,.55))}#qmap h1 .rule::after{flex:2.4;background:linear-gradient(90deg,var(--gold),transparent)}
#qmap h1 small{display:block;font:500 max(17px,calc(var(--s)*1.42))/1.5 var(--kai);letter-spacing:.1em}
#qmap .tools{position:absolute;right:2.6%;top:4.2%;display:flex;gap:12px}
#qmap .tools button,#qmap .sub{min-height:42px;padding:0 1.25em;border:1px solid rgba(255,217,138,.7);border-radius:999px;background:rgba(46,30,22,.5);color:#fff3d6;font:500 max(16px,calc(var(--s)*1.2))/1 var(--kai);letter-spacing:.08em;cursor:pointer;transition:background .2s}
#qmap .tools button:hover,#qmap .sub:hover{background:rgba(46,30,22,.82)}
#qmap svg.way{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
#qmap .way path{fill:none;stroke-linecap:round;vector-effect:non-scaling-stroke}
#qmap .way .g{stroke:rgba(255,222,150,.30);stroke-width:7}#qmap .way .d{stroke:#fff3cf;stroke-width:3.4;stroke-dasharray:.1 12;animation:qi-way 1.6s linear infinite}
#qmap .qi{position:absolute;transform:translate(-50%,-50%);width:calc(var(--w)*1%);aspect-ratio:1;max-width:calc(var(--w)*1.7778vh);padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
#qmap .qi img{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 12px 16px rgba(50,34,20,.38));transition:filter .3s,transform .35s cubic-bezier(.2,1.3,.4,1);animation:qi-bob 6s ease-in-out infinite;animation-delay:calc(var(--n)*-.9s)}
#qmap .qi::before{content:"";position:absolute;left:50%;top:47%;width:124%;height:108%;transform:translate(-50%,-50%) scale(.8);border-radius:50%;background:radial-gradient(closest-side,rgba(255,240,180,.85),rgba(255,220,130,.36) 55%,transparent);opacity:0;transition:opacity .35s,transform .35s}
#qmap .qi.sel::before{opacity:1;transform:translate(-50%,-50%)}
#qmap .qi:hover img,#qmap .qi.sel img{filter:drop-shadow(0 0 10px rgba(255,226,140,.95)) brightness(1.06)}
#qmap .qi.sel img{transform:scale(1.07)}
#qmap .qi .no{position:absolute;left:50%;top:89%;transform:translate(-50%,-50%);display:block;padding:.5em 1.5em .45em;white-space:nowrap;text-align:center;background:radial-gradient(closest-side,rgba(40,26,12,.66),rgba(40,26,12,.34) 62%,transparent)}
#qmap .qi .no i{display:flex;align-items:center;justify-content:center;gap:.55em;font:500 max(14px,calc(var(--s)*1.08))/1 var(--kai);letter-spacing:.16em;color:var(--gold);text-shadow:var(--ink)}
#qmap .qi .no i::before,#qmap .qi .no i::after{content:"";width:1.7em;height:1px;background:linear-gradient(90deg,transparent,var(--gold))}#qmap .qi .no i::after{transform:scaleX(-1)}
#qmap .qi .no b{display:block;margin-top:.26em;padding-left:.16em;font:600 max(21px,calc(var(--s)*1.9))/1.15 var(--song);letter-spacing:.16em;text-shadow:var(--ink);transition:color .25s}
#qmap .qi.sel .no b{color:#ffe39c}
#qmap .qi:focus-visible{outline:none}#qmap .qi:focus-visible .no{outline:2px solid var(--gold);outline-offset:0;border-radius:12px}
#qmap .qi[disabled]{cursor:default}#qmap .qi[disabled] img{filter:grayscale(.8) brightness(.8);opacity:.6}
#qmap .tree{aspect-ratio:1.25}#qmap .tree .no{top:92%}
#qmap .tip{position:absolute;left:50%;bottom:97%;transform:translateX(-50%);padding:.45em 1em .5em;border:1px solid rgba(255,217,138,.75);border-radius:999px;background:rgba(46,30,22,.62);color:#ffe9b8;font:500 max(15px,calc(var(--s)*1.12))/1.1 var(--kai);letter-spacing:.1em;white-space:nowrap;animation:qi-tip 1.8s ease-in-out infinite}
#qmap .tip::after{content:"";position:absolute;left:50%;bottom:-5px;width:8px;height:8px;margin-left:-5px;transform:rotate(45deg);border:solid rgba(255,217,138,.75);border-width:0 1px 1px 0;background:rgba(46,30,22,.9)}
#qmap .info{position:absolute;left:4%;right:4%;bottom:3.6%;display:flex;align-items:center;justify-content:center;gap:calc(var(--s)*2);text-shadow:var(--ink)}
#qmap .info b{flex:none;font:600 max(28px,calc(var(--s)*2.7))/1.1 var(--song);letter-spacing:.14em}#qmap .info b i{display:block;margin-bottom:.4em;font:500 max(14px,calc(var(--s)*1.08))/1 var(--kai);letter-spacing:.2em;color:var(--gold)}
#qmap .info p{margin:0;padding-left:calc(var(--s)*2);border-left:1px solid rgba(255,217,138,.6);white-space:pre-line;font-size:max(18px,calc(var(--s)*1.55));line-height:1.6;letter-spacing:.06em}
#qmap .info .row{flex:none;display:flex;align-items:center;gap:12px}
#qmap .go{display:flex;align-items:center;justify-content:center;gap:.8em;min-width:11em;min-height:max(50px,calc(var(--s)*3.7));padding:0 1.5em;border:1.5px solid var(--gold);border-radius:999px;box-shadow:inset 0 0 0 4px rgba(46,30,22,.55),inset 0 0 0 5px rgba(255,217,138,.55),0 8px 24px rgba(20,14,4,.4);background:rgba(58,38,24,.78);color:#fff6dd;font:600 max(20px,calc(var(--s)*1.6))/1 var(--song);letter-spacing:.14em;cursor:pointer;transition:background .2s,transform .12s}
#qmap .go::before,#qmap .go::after{content:"";width:.72em;height:.72em;background:var(--gold);clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%)}
#qmap .go:hover{background:rgba(96,62,28,.9)}#qmap .go:active{transform:translateY(2px)}#qmap .go:focus-visible{outline:2px solid #fff6dd;outline-offset:4px}#qmap .go[disabled]{cursor:default;opacity:.85}
#qmap .help{position:absolute;right:2.6%;top:calc(4.2% + 56px);z-index:3;width:min(460px,92vw);padding:18px 22px;border-radius:16px;background:rgba(46,30,22,.93);border:1px solid rgba(255,217,138,.6);font-size:17px;line-height:1.9}#qmap .help[hidden]{display:none}#qmap .help .keylist{display:grid;grid-template-columns:auto 1fr;gap:4px 14px}
#qmap .help kbd{background:#fff4de;color:#2c1f45;border-radius:6px;padding:1px 7px;font:700 14px/1.5 var(--f,sans-serif)}
@keyframes qi-bob{50%{translate:0 -2.2%}}@keyframes qi-way{to{stroke-dashoffset:-12.1}}@keyframes qi-tip{50%{translate:0 -5px}}
@media (prefers-reduced-motion:reduce){#qmap *{animation:none!important;transition:none!important}}`;
const btn = (n: number) => document.getElementById(n === 1 ? 'start' : 'startCh' + n) as HTMLButtonElement | null;

/** 打开地图。replay：再看开场动画 */
export function openMap(replay: () => void) {
  const title = document.getElementById('title'); if (!title || title.hidden || document.getElementById('qmap')) return;
  if (!document.getElementById('qmapCss')) { const st = document.createElement('style'); st.id = 'qmapCss'; st.textContent = CSS; document.head.appendChild(st); }
  const saved = ISLES.map((q) => { try { return !!readChapter(('ch' + q.n) as Parameters<typeof readChapter>[0]); } catch { return false; } });
  const box = document.createElement('div'); box.id = 'qmap'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', '奇幻岛地图');
  // 光路：一座岛接一座岛，最后从第六座岛绕上大树
  const at = (i: number, dy = 2) => [ISLES[i].x, ISLES[i].y + dy]; let d = ''; for (let i = 0; i < 6; i++) { const [x, y] = at(i); if (!i) d = `M${x} ${y}`; else { const [a, b] = at(i - 1), m = (a + x) / 2; d += i === 3 ? `C${a + 7} ${b + 8} ${x - 7} ${y + 8} ${x} ${y}` : `C${m} ${b} ${m} ${y} ${x} ${y}`; } }
  d += 'C100 42 98 6 62 13';
  box.innerHTML = `<svg class="way" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="g" d="${d}"/><path class="d" d="${d}"/></svg>`
    + '<h1>奇幻岛<span class="rule"><span class="star"></span></span><small>建议从第一章开始，也可以点任意一座岛</small></h1>'
    + '<div class="tools"><button type="button" class="how">怎么玩</button><button type="button" class="film">再看开场动画</button></div><div class="help" hidden></div>'
    + ISLES.map((q) => `<button type="button" class="qi${q.n === 7 ? ' tree' : ''}" data-n="${q.n}" style="left:${q.x}%;top:${q.y}%;--w:${q.w};--n:${q.n}" aria-label="第${NUM[q.n - 1]}章 ${q.name}"><img src="${DIR}map/${q.n}.webp" alt="" draggable="false"><span class="no"><i>第${NUM[q.n - 1]}章</i><b>${q.name}</b></span></button>`).join('')
    + '<div class="info" aria-live="polite"><b></b><p></p><div class="row"><button type="button" class="go"></button><button type="button" class="sub">从头开始</button></div></div>';
  document.body.appendChild(box);
  const $ = <T extends HTMLElement>(s: string) => box.querySelector(s) as T, go = $<HTMLButtonElement>('.go'), sub = $<HTMLButtonElement>('.sub'), isles = [...box.querySelectorAll<HTMLButtonElement>('.qi')];
  const fresh = () => [...document.querySelectorAll<HTMLButtonElement>('#title .card button.ghost')].find((b) => b.textContent === '从头开始') ?? null;
  let sel = 0, chosen = 0, timer = 0;
  const pick = (n: number, focus = false) => {
    if (chosen || !btn(n)) return; sel = n; const q = ISLES[n - 1];
    isles.forEach((b) => { const on = +b.dataset.n! === n; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', String(on)); if (on && focus) b.focus(); });
    $('.info b').innerHTML = `<i>第${NUM[n - 1]}章</i>${q.name}`; $('.info p').textContent = q.line.replace(/。(?=.)/, '。\n').replace(/^([^\n]{8,}?，)(?=[^\n]{7,}$)/, '$1\n'); go.textContent = saved[n - 1] ? '接着玩' : q.go; sub.hidden = !(n === 1 && fresh()); sub.style.display = sub.hidden ? 'none' : '';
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
export function preloadMap() { for (const u of ['map.jpg', ...ISLES.map((q) => q.n + '.webp')]) new Image().src = DIR + 'map/' + u; }
