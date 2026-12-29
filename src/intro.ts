// 开始页的简介卡、各章按钮和加载进度。平时盖在开场动画和地图（src/film/）下面，地图点岛就是替玩家按这里的按钮；?film=0 能直接看到它。
import { ava } from './ui2/ui2';
import { readChapter } from './runtime/chapter_save';

type StartOpts = { start: (resume: boolean) => void; clearSave: () => void };
const TITLE_CSS = `
#title .intro-chars{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
#title .intro-chars div{background:#ece2c4;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.55;color:var(--ink-soft)}
#title .intro-chars b{display:block;color:var(--ink);font-size:15px;margin-bottom:2px}
#title details summary{cursor:pointer;color:var(--ink-soft);font-size:14px}
#title .ld{font-size:12px;color:var(--ink-soft);letter-spacing:.06em}
@media (max-width:520px){#title .intro-chars{grid-template-columns:1fr}}
`;

export function setupIntro() {
  const params = new URLSearchParams(location.search);
  const style = document.createElement('style'); style.textContent = TITLE_CSS; document.head.appendChild(style);
  const card = document.querySelector('#title .card') as HTMLElement;
  const startBtn = document.getElementById('start') as HTMLButtonElement;
  const keylist = card.querySelector('.keylist');
  // 简介卡：标题、故事、三个人、操作说明（折叠）、开始按钮 + 加载进度
  card.querySelector('.tag')!.textContent = '3D 冒险 · 八个人的奇幻岛';
  card.querySelector('h1')!.textContent = '奇幻岛'; card.querySelector('h1')!.dataset.t = '奇幻岛';
  card.querySelector('p')!.innerHTML = '岛中央的大树，一天比一天暗。八个好朋友来到岛上，<span style="white-space:nowrap">要点亮八片光之叶</span>。<br><b>一个人打不开的门，是留给朋友的。</b>';
  const chars = document.createElement('div'); chars.className = 'intro-chars';
  chars.innerHTML = ([['tangtuan', '汤团', '力气大，推得动巨石'], ['hanhan', '涵涵', '会安排，喊口令'], ['paipai', '派派', '眼睛尖，有放大镜']] as const).map(([k, n, t]) => `<div>${ava(k)}<b>${n}</b><span>${t}</span></div>`).join('');
  card.querySelector('p')!.after(chars);
  if (keylist) { const d = document.createElement('details'); d.innerHTML = '<summary>怎么玩</summary>'; keylist.replaceWith(d); d.appendChild(keylist); }
  const ld = document.createElement('div'); ld.className = 'ld'; ld.textContent = '正在准备森林…';
  startBtn.disabled = false; startBtn.textContent = '开始冒险';
  const hasSave = !!readChapter('ch1');
  let fresh: HTMLButtonElement | null = null;
  if (hasSave) {
    startBtn.textContent = '继续冒险';
    fresh = document.createElement('button'); fresh.className = 'ghost'; fresh.textContent = '从头开始';
    fresh.style.cssText = 'background:#e4dabd;color:#24382b';
    startBtn.after(fresh);
  }
  (fresh ?? startBtn).after(ld);

  let progress = 0, label = '正在准备森林';
  let opts: StartOpts | null = null, envOk = false, choice: boolean | null = null;
  const paint = () => {
    const pct = Math.round(progress * 100);
    ld.style.setProperty('--p', opts && envOk ? '100%' : pct + '%'); ld.classList.toggle('ok', !!opts && envOk); ld.textContent = opts && envOk ? '森林准备好了' : `${label}… ${pct}%`;
  };
  const tryEnter = () => {
    if (choice === null || !opts || !envOk) return;
    const o = opts; const resume = choice; choice = null;
    if (!resume) o.clearSave();
    o.start(resume);
  };

  // 点了就进游戏；还没加载完，留在原来的画面上显示进度，好了自动进。
  // 旧的剪纸开场动画和旁白（intro_paper.js、audio/intro）12-29 起不再放：用户 20:37 说「从头开始」还在放旧的，新的开场动画在 src/film/
  const go = (resume: boolean) => { choice = resume; for (const x of [startBtn, fresh]) if (x) x.disabled = true; tryEnter(); };
  // 私有试玩页：开始画面右侧「第二章 · 灰盒试玩」（用户 11-10）。不放开场动画、不清第一章存档，加载好直接进第二章（main.ts 看 #chapter-2）
  const ch2Btn = document.createElement('button'); ch2Btn.id = 'startCh2'; ch2Btn.textContent = '第二章 ›'; // 11-22 第二章已有完整场景，去掉「灰盒试玩」
  const ch2Base = 'z-index:40;padding:14px 18px;border-radius:14px;border:2px solid rgba(122,90,50,.8);background:rgba(246,239,220,.95);color:#24382b;font-size:17px;font-weight:600;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.18)';
  // 各章入口：在卡片里「开始冒险」下面排成一排（样式在 ui2.css 的 #chBtns）
  const chBox = document.createElement('div'); chBox.id = 'chBtns'; ch2Btn.style.cssText = ch2Base; chBox.appendChild(ch2Btn);
  const placeCh2 = () => {
    if (chBox.previousElementSibling !== (fresh ?? startBtn)) (fresh ?? startBtn).after(chBox);
  };
  placeCh2(); requestAnimationFrame(placeCh2);
  { // 11-22 版本号：卡片右下角小字，用户一眼看出公网是不是最新
    const ver = document.createElement('div'); ver.id = 'qhdVer'; ver.textContent = 'v179 · 12-30';
    ver.style.cssText = 'position:absolute;right:16px;bottom:10px;font-size:12px;color:rgba(36,56,43,.45);pointer-events:none';
    if (getComputedStyle(card).position === 'static') card.style.position = 'relative'; card.appendChild(ver); }
  // 第三章灰盒试玩入口：平时不显示；网址末尾带 #chapter-3，或构建时设 VITE_CH3=1（只给第三章的私有试玩页）才出现
  const ch3Btn = location.hash === '#chapter-3' || (import.meta as any).env?.VITE_CH3 === '1' ? document.createElement('button') : null;
  if (ch3Btn) {
    ch3Btn.id = 'startCh3'; ch3Btn.textContent = '第三章 ›';
    ch3Btn.style.cssText = ch2Base; chBox.appendChild(ch3Btn);
    ch3Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(3); });
  }
  // 第四章灰盒试玩入口：同第三章，网址末尾带 #chapter-4，或构建时设 VITE_CH4=1 才出现
  const ch4Btn = location.hash === '#chapter-4' || (import.meta as any).env?.VITE_CH4 === '1' ? document.createElement('button') : null;
  if (ch4Btn) {
    ch4Btn.id = 'startCh4'; ch4Btn.textContent = '第四章 ›';
    ch4Btn.style.cssText = ch2Base; chBox.appendChild(ch4Btn);
    ch4Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(4); });
  }
  // 第五章灰盒试玩入口：同第四章，网址末尾带 #chapter-5，或构建时设 VITE_CH5=1 才出现
  const ch5Btn = location.hash === '#chapter-5' || (import.meta as any).env?.VITE_CH5 === '1' ? document.createElement('button') : null;
  if (ch5Btn) {
    ch5Btn.id = 'startCh5'; ch5Btn.textContent = '第五章 ›';
    ch5Btn.style.cssText = ch2Base; chBox.appendChild(ch5Btn);
    ch5Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(5); });
  }
  // 第六章灰盒试玩入口：同第四章，网址末尾带 #chapter-6，或构建时设 VITE_CH6=1 才出现
  const ch6Btn = location.hash === '#chapter-6' || (import.meta as any).env?.VITE_CH6 === '1' ? document.createElement('button') : null;
  if (ch6Btn) {
    ch6Btn.id = 'startCh6'; ch6Btn.textContent = '第六章 ›';
    ch6Btn.style.cssText = ch2Base; chBox.appendChild(ch6Btn);
    ch6Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(6); });
  }
  // 第七章灰盒试玩入口：同第四章，网址末尾带 #chapter-7，或构建时设 VITE_CH7=1 才出现
  const ch7Btn = location.hash === '#chapter-7' || (import.meta as any).env?.VITE_CH7 === '1' ? document.createElement('button') : null;
  if (ch7Btn) {
    ch7Btn.id = 'startCh7'; ch7Btn.textContent = '第七章 ›';
    ch7Btn.style.cssText = ch2Base; chBox.appendChild(ch7Btn);
    ch7Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(7); });
  }
  // 进第二章不放剪纸动画（用户 11-10）：还没加载完就留在简介卡上显示进度，加载好直接进
  let ch2Chosen = false;
  const goCh2 = (n: 2 | 3 | 4 | 5 | 6 | 7 = 2) => {
    ch2Chosen = true;
    try { history.replaceState(null, '', '#chapter-' + n); } catch { location.hash = 'chapter-' + n; }
    choice = true; label = `正在准备第${'二三四五六七'[n - 2]}章`;
    for (const x of [startBtn, fresh, ch2Btn, ch3Btn, ch4Btn, ch5Btn, ch6Btn, ch7Btn]) if (x) x.disabled = true;
    ((n === 3 && ch3Btn) || (n === 4 && ch4Btn) || (n === 5 && ch5Btn) || (n === 6 && ch6Btn) || (n === 7 && ch7Btn) || ch2Btn).textContent = label + '…'; paint(); tryEnter();
  };
  ch2Btn.addEventListener('click', (e) => { e.stopPropagation(); goCh2(); });
  startBtn.addEventListener('click', () => (location.hash === '#chapter-2' ? goCh2() : location.hash === '#chapter-3' ? goCh2(3) : location.hash === '#chapter-4' ? goCh2(4) : location.hash === '#chapter-5' ? goCh2(5) : location.hash === '#chapter-6' ? goCh2(6) : location.hash === '#chapter-7' ? goCh2(7) : go(hasSave)));
  fresh?.addEventListener('click', () => go(false));

  return {
    /** 加载进度 0–1 */
    setProgress(p: number, text?: string) { progress = Math.max(progress, Math.min(1, p)); if (text && !ch2Chosen) label = text; paint(); },
    /** 角色和关卡都好了（boot 走到最后） */
    ready(o: StartOpts) { opts = o; paint(); tryEnter(); setTimeout(() => { if (!envOk) { envOk = true; console.warn('森林加载超过 3 分钟，先进入游戏，剩下的边走边加载'); tryEnter(); } }, 180000); },
    /** 森林场景（清单）全部加载好 */
    envReady() { envOk = true; progress = 1; paint(); tryEnter(); },
    hasSave,
  };
}
