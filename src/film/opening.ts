// 开场动画《等你，一起出发》（32 秒成片，site/film/）。放在开始页前面：
// 第一次打开：黑底「点一下，开始」（浏览器要有一次点按才许出声）→ 放片 → 停在片名那一帧，「点一下 · 开始旅程」→ 奇幻岛地图（isles_map.ts），选一章进去玩。
// 看过一次以后，一打开就是片名那一帧；地图上有「再看开场动画」。后台照常加载游戏。原来的开始页卡片还在下面，不改。
// 网址带 #chapter-N：不放片，直接开地图、选好那一章。
// 不放的情况：?film=0、自动测试、系统开了「减少动态效果」。?film=1 强制放。接入只要在 main.ts 里 import './film/opening' 一行
import { openMap, preloadMap } from './isles_map';
import { startMusic, preloadMusic } from './menu_music';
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
#film.hold{background:#2b2036 url(${DIR}title.jpg) center/cover no-repeat}#film.hold video{opacity:0;transition:opacity .5s}
#film .trip{position:absolute;inset:0;width:100%;border:0;padding:0;background:none;color:inherit;font:inherit;cursor:pointer;opacity:0;pointer-events:none;transition:opacity .8s}#film.hold .trip{opacity:1;pointer-events:auto}
#film .trip span{position:absolute;left:7.6%;bottom:13%;display:flex;align-items:center;gap:.7em;padding:.62em 1.5em .68em;border-radius:999px;background:rgba(40,24,52,.42);border:1px solid rgba(255,232,180,.65);font-weight:700;font-size:clamp(20px,2vw,32px);letter-spacing:.16em;white-space:nowrap;color:#fff1cc;text-shadow:0 1px 8px rgba(30,14,40,.7);animation:film-trip 2.6s ease-in-out infinite}
#film .trip span::before,#film .trip span::after{content:"✦";color:#ffd56b;font-size:.72em;letter-spacing:0}
#film .trip:hover span{background:rgba(40,24,52,.7)}#film .trip:focus-visible span{outline:3px solid #fff1cc;outline-offset:5px}
#film.hold .gate,#film.hold .skip,#film.hold .snd{opacity:0;pointer-events:none}
@media (max-aspect-ratio:3/2){#film video{object-fit:contain}#film.hold{background-size:contain;background-color:#1a1424}}
@keyframes film-trip{50%{box-shadow:0 0 34px rgba(255,214,120,.55);border-color:#ffe9b0}}
@keyframes film-breathe{50%{filter:drop-shadow(0 0 34px rgba(255,200,100,1));transform:translateY(-5px)}}
@media (prefers-reduced-motion:reduce){#film .gate svg,#film .trip span{animation:none}}`;
const LEAF = '<svg viewBox="0 0 76 112" aria-hidden="true"><defs><linearGradient id="fl" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffeaa0"/><stop offset=".55" stop-color="#ffbf4a"/><stop offset="1" stop-color="#e8811c"/></linearGradient></defs><path d="M38 2C64 24 66 62 38 94 10 62 12 24 38 2Z" fill="url(#fl)"/><g stroke="#fff6cf" fill="none" stroke-linecap="round"><path d="M38 8V110" stroke-width="2.4"/><path d="M38 34 54 22M38 34 22 22M38 50 58 36M38 50 18 36M38 66 56 52M38 66 20 52M38 80 48 70M38 80 28 70" stroke-width="1.4"/></g></svg>';

function play(mode: 'gate' | 'now' | 'hold') {
  if (document.getElementById('film')) return;
  const box = document.createElement('div'); box.id = 'film';
  box.innerHTML = `${mode === 'hold' ? '' : `<video playsinline preload="auto" src="${DIR}opening.mp4"></video>`}<button class="gate" type="button">${LEAF}<span>点一下，开始</span></button><button class="fb snd" type="button"></button><button class="fb skip" type="button">跳过</button><button class="trip" type="button"><span>点一下 · 开始旅程</span></button>`;
  document.body.appendChild(box);
  const v = box.querySelector('video'), snd = box.querySelector('.snd') as HTMLButtonElement, trip = box.querySelector('.trip') as HTMLButtonElement; let held = false, gone = false;
  // 停在片名那一帧，等玩家点「开始旅程」
  const hold = () => { if (held) return; held = true; try { localStorage.setItem(KEY, '1'); } catch { /* */ } box.classList.add('hold'); trip.tabIndex = 0; preloadMap(); startMusic(); if (v) { const v0 = v.volume; let k = 1; const t = setInterval(() => { k -= .1; if (k <= 0) { clearInterval(t); v.pause(); v.removeAttribute('src'); v.load(); } else v.volume = v0 * k; }, 60); } };
  const leave = () => { if (gone) return; gone = true; removeEventListener('keydown', onKey, true); openMap(() => play('now')); setTimeout(() => box.classList.add('out'), 120); setTimeout(() => box.remove(), 1150); };
  const label = () => { snd.textContent = v?.muted ? '打开声音' : '关掉声音'; };
  const start = () => { if (!v || held) return; box.classList.add('on'); preloadMap(); preloadMusic(); v.play().catch(() => { v.muted = true; label(); v.play().catch(hold); }); };
  const onKey = (e: KeyboardEvent) => {
    e.stopPropagation(); const ok = e.code === 'Enter' || e.code === 'Space';
    if (held) { if (ok) { e.preventDefault(); leave(); } } else if (e.code === 'Escape') { e.preventDefault(); hold(); } else if (ok && !box.classList.contains('on')) { e.preventDefault(); start(); }
  };
  addEventListener('keydown', onKey, true); trip.tabIndex = -1; trip.onclick = () => { if (held) leave(); };
  if (v) {
    try { v.muted = localStorage.getItem('qhd_mute') === '1'; } catch { /* */ } label();
    (box.querySelector('.gate') as HTMLButtonElement).onclick = start; (box.querySelector('.skip') as HTMLButtonElement).onclick = hold;
    snd.onclick = () => { v.muted = !v.muted; label(); try { localStorage.setItem('qhd_mute', v.muted ? '1' : '0'); } catch { /* */ } };
    v.onended = hold; v.onerror = () => { if (v.getAttribute('src')) hold(); }; // 片子没下载到，就直接停在片名那一帧
  }
  if (mode === 'now') start(); else if (mode === 'hold') hold();
}
if (Q.get('film') !== '0' && (!navigator.webdriver || Q.get('film') === '1')) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); document.body.classList.add('film-bg');
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, go = () => {
    let back = 0; try { back = +(sessionStorage.getItem('qhd_map') ?? 0); sessionStorage.removeItem('qhd_map'); } catch { /* */ }
    if (!back && /^#chapter-[2-7]$/.test(location.hash)) openMap(() => play('now')); // 刷新或从链接进来：直接开地图，选好那一章
    else if (back) openMap(() => play('now'), back); // 从暂停面板「回到地图」
    else play(!calm && (Q.get('film') === '1' || !seen()) ? 'gate' : 'hold');
  };
  if (Q.get('intro') !== '0' || Q.get('film') === '1') { if (document.getElementById('startCh2')) go(); else setTimeout(go, 0); } // 等 intro.ts 把各章按钮放好
}
