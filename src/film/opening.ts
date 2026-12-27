// 开场动画《等你，一起出发》（32 秒成片，site/film/）。放在开始页前面：
// 第一次打开：黑底「点一下，开始」（浏览器要有一次点按才许出声）→ 放片 → 停在最后一帧 → 淡到开始页，开始页的背景就是最后那一帧。
// 看过一次以后直接进开始页，卡片下面多一个「再看开场动画」。后台照常加载游戏。
// 不放的情况：?film=0、自动测试、网址带 #chapter-N、系统开了「减少动态效果」。?film=1 强制放。接入只要在 main.ts 里 import './film/opening' 一行
const Q = new URLSearchParams(location.search), KEY = 'qhd_film_seen', DIR = 'film/';
const seen = () => { try { return localStorage.getItem(KEY) === '1'; } catch { return false; } };
const CSS = `
#film{position:fixed;inset:0;z-index:80;background:#02060c;color:#fff4de;overflow:hidden;font-family:var(--f,var(--font,sans-serif));transition:opacity .9s}
#film.out{opacity:0;pointer-events:none}
#film video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .25s}
#film.on video{opacity:1}
#film .gate{position:absolute;inset:0;display:grid;place-items:center;align-content:center;gap:30px;width:100%;border:0;background:radial-gradient(ellipse at 50% 46%,#0d2140 0,#050c18 55%,#02060c 100%);color:inherit;cursor:pointer;transition:opacity .5s}
#film.on .gate{opacity:0;pointer-events:none}
#film .gate svg{width:76px;height:112px;filter:drop-shadow(0 0 18px rgba(255,190,80,.75));animation:film-breathe 2.6s ease-in-out infinite}
#film .gate span{font-size:clamp(20px,2.4vw,28px);letter-spacing:.24em;color:#f6cd78}
#film .gate:focus-visible span{outline:2px solid #f6cd78;outline-offset:10px;border-radius:6px}
#film .fb{position:absolute;right:20px;border:1px solid rgba(255,244,222,.55);background:rgba(4,12,24,.45);color:#fff4de;border-radius:999px;font:inherit;font-size:16px;padding:9px 20px;cursor:pointer;opacity:0;transition:opacity .4s}
#film.on .fb{opacity:.85}#film .fb:hover,#film .fb:focus-visible{background:rgba(4,12,24,.8);opacity:1}
#film .skip{top:20px}#film .snd{bottom:20px}
body.film-bg #title{background:linear-gradient(rgba(8,20,34,.06),rgba(8,20,34,.34)),url(${DIR}last.jpg) center/cover no-repeat #14253c!important}
#filmAgain{align-self:center;border:0;background:none;font:inherit;font-size:15px;color:var(--soft,#5b6b58);text-decoration:underline;text-underline-offset:4px;cursor:pointer;padding:6px 10px}
@keyframes film-breathe{50%{filter:drop-shadow(0 0 34px rgba(255,200,100,1));transform:translateY(-5px)}}
@media (prefers-reduced-motion:reduce){#film .gate svg{animation:none}}`;
const LEAF = '<svg viewBox="0 0 76 112" aria-hidden="true"><defs><linearGradient id="fl" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffeaa0"/><stop offset=".55" stop-color="#ffbf4a"/><stop offset="1" stop-color="#e8811c"/></linearGradient></defs><path d="M38 2C64 24 66 62 38 94 10 62 12 24 38 2Z" fill="url(#fl)"/><g stroke="#fff6cf" fill="none" stroke-linecap="round"><path d="M38 8V110" stroke-width="2.4"/><path d="M38 34 54 22M38 34 22 22M38 50 58 36M38 50 18 36M38 66 56 52M38 66 20 52M38 80 48 70M38 80 28 70" stroke-width="1.4"/></g></svg>';

function play(gate: boolean) {
  if (document.getElementById('film')) return;
  const box = document.createElement('div'); box.id = 'film';
  box.innerHTML = `<video playsinline preload="auto" src="${DIR}opening.mp4"></video><button class="gate" type="button">${LEAF}<span>点一下，开始</span></button><button class="fb snd" type="button"></button><button class="fb skip" type="button">跳过</button>`;
  document.body.appendChild(box);
  const v = box.querySelector('video')!, snd = box.querySelector('.snd') as HTMLButtonElement; let done = false;
  try { v.muted = localStorage.getItem('qhd_mute') === '1'; } catch { /* */ }
  const label = () => { snd.textContent = v.muted ? '打开声音' : '关掉声音'; }; label();
  const end = () => {
    if (done) return; done = true; removeEventListener('keydown', onKey, true);
    try { localStorage.setItem(KEY, '1'); } catch { /* */ }
    box.classList.add('out'); setTimeout(() => { v.pause(); v.removeAttribute('src'); v.load(); box.remove(); addAgain(); (document.getElementById('start') as HTMLElement | null)?.focus({ preventScroll: true }); }, 950); // 释放视频占的内存
  };
  const start = () => { box.classList.add('on'); v.play().catch(() => { v.muted = true; label(); v.play().catch(end); }); };
  const onKey = (e: KeyboardEvent) => { e.stopPropagation(); if (e.code === 'Escape') { e.preventDefault(); end(); } else if (!box.classList.contains('on') && (e.code === 'Enter' || e.code === 'Space')) { e.preventDefault(); start(); } };
  addEventListener('keydown', onKey, true);
  (box.querySelector('.gate') as HTMLButtonElement).onclick = start; (box.querySelector('.skip') as HTMLButtonElement).onclick = end;
  snd.onclick = () => { v.muted = !v.muted; label(); try { localStorage.setItem('qhd_mute', v.muted ? '1' : '0'); } catch { /* */ } };
  v.onended = () => setTimeout(end, 900); v.onerror = () => { if (!done && v.getAttribute('src')) end(); }; // 片子没下载到就直接进开始页
  if (!gate) start();
}
function addAgain() {
  const card = document.querySelector('#title .card'); if (!card || document.getElementById('filmAgain')) return;
  const b = document.createElement('button'); b.id = 'filmAgain'; b.type = 'button'; b.textContent = '再看开场动画'; b.onclick = () => play(false); card.appendChild(b);
}
if (Q.get('film') !== '0' && (!navigator.webdriver || Q.get('film') === '1')) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); document.body.classList.add('film-bg');
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  if (Q.get('film') === '1' || (!seen() && !calm && !/^#chapter-/.test(location.hash) && Q.get('intro') !== '0')) play(true); else addAgain();
}
export {};
