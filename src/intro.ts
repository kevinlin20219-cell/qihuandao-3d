// 入口简介 + 整个游戏的开场动画（用户 11-08：讲的是整个游戏故事的背景，不是第一章简介；选「程序动画做精细」）。
// 进页面立刻显示游戏简介，「开始冒险」按钮不必等加载；点下去先放开场动画，动画放着的同时后台加载角色和森林。
// 动画放完（或点「跳过」）如果还没加载完，就停在片名上显示进度，等加载好再进游戏。?intro=0 或自动测试时跳过动画。
import { ava } from './ui2/ui2';
import { readChapter } from './runtime/chapter_save';
import { mountPaperIntro, prefetchIntroVoice, type PaperIntro } from './intro_paper.js';

const PAPER_CSS = `
#intro{position:fixed;inset:0;z-index:60;background:#050b08;color:#fff6df;overflow:hidden}
#intro canvas{position:absolute;inset:0;width:100%;height:100%;display:block;filter:saturate(1.08) contrast(1.04)}
#intro .pi-grain{position:absolute;inset:0;pointer-events:none;z-index:1;opacity:.32;mix-blend-mode:multiply;background-size:256px 256px}
#intro .pi-vig{position:absolute;inset:0;pointer-events:none;z-index:2;background:radial-gradient(ellipse 78% 72% at 50% 48%,transparent 58%,rgba(0,0,0,.5))}
#intro .pi-bar{position:absolute;left:0;right:0;height:var(--bar,0px);background:#000;z-index:3}
#intro .pi-bar.t{top:0}#intro .pi-bar.b{bottom:0}
#intro .pi-cap{position:absolute;left:50%;bottom:calc(var(--bar,0px) + 22px);transform:translateX(-50%);width:min(940px,90vw);text-align:center;font-family:"Kaiti SC","STKaiti","KaiTi","BiauKai",serif;font-size:clamp(16px,2.25vw,26px);line-height:1.75;letter-spacing:.08em;text-shadow:0 2px 12px rgba(0,0,0,.95),0 0 3px #000;opacity:0;transition:opacity .8s;z-index:4}
#intro .pi-cap.on{opacity:1}#intro .pi-cap.top{bottom:auto;top:calc(var(--bar,0px) + 22px)}
#intro .pi-btn{position:absolute;z-index:6;appearance:none;border:1px solid rgba(246,239,220,.5);background:rgba(0,0,0,.35);color:#fff6df;border-radius:999px;padding:8px 18px;font:15px inherit;cursor:pointer}
#intro .pi-btn:hover{background:rgba(0,0,0,.55)}
#intro .pi-skip{right:16px;top:calc(var(--bar,0px) + 12px)}
#intro .pi-snd{right:16px;bottom:calc(var(--bar,0px) + 12px);width:42px;height:42px;padding:0;font-size:18px}
#intro .pi-load{position:absolute;left:50%;bottom:max(10px,calc(var(--bar,0px) - 30px));transform:translateX(-50%);z-index:5;display:flex;align-items:center;gap:10px;font-size:12px;color:rgba(255,246,223,.75);opacity:.55;transition:opacity .6s}
#intro .pi-load .bar{width:160px;height:4px;border-radius:2px;background:rgba(255,255,255,.18);overflow:hidden}
#intro .pi-load .bar i{display:block;height:100%;width:0;background:#e2b45a;transition:width .3s}
#intro.ended .pi-load{opacity:1;bottom:calc(var(--bar,0px) + 26px)}
`;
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
  const skipAnim = params.get('intro') === '0' || (navigator.webdriver && params.get('intro') !== '1');
  if (!skipAnim && params.get('introvoice') !== '0') prefetchIntroVoice('audio/intro/');
  const style = document.createElement('style'); style.textContent = PAPER_CSS + TITLE_CSS; document.head.appendChild(style);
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

  let onBegin: (() => void) | null = null;
  let progress = 0, label = '正在准备森林';
  let opts: StartOpts | null = null, envOk = false, choice: boolean | null = null, animDone = false;
  let overlay: HTMLDivElement | null = null, barEl: HTMLElement | null = null, loadText: HTMLElement | null = null, player: PaperIntro | null = null;
  const paint = () => {
    const pct = Math.round(progress * 100);
    ld.style.setProperty('--p', opts && envOk ? '100%' : pct + '%'); ld.classList.toggle('ok', !!opts && envOk); ld.textContent = opts && envOk ? '森林准备好了' : `${label}… ${pct}%`;
    if (barEl) barEl.style.width = pct + '%';
    if (loadText) loadText.textContent = opts && envOk ? '' : `${label}… ${pct}%`;
  };
  const tryEnter = () => {
    if (choice === null || !animDone || !opts || !envOk) return;
    const o = opts; const resume = choice; choice = null;
    if (overlay) { overlay.style.transition = 'opacity .8s'; overlay.style.opacity = '0'; const ov = overlay, pl = player; setTimeout(() => { pl?.stop(); ov.remove(); }, 850); overlay = null; player = null; }
    if (!resume) o.clearSave();
    o.start(resume);
  };

  // 剪纸开场动画（intro_paper.js，由预览页同一份代码生成）+ 旁白（Codex 20261108_intro_narration_selected_v001）
  function mount(play: boolean) {
    overlay = document.createElement('div'); overlay.id = 'intro';
    overlay.innerHTML = '<canvas class="pi-c"></canvas><div class="pi-grain"></div><div class="pi-vig"></div><div class="pi-bar t"></div><div class="pi-bar b"></div><div class="pi-cap"></div>'
      + '<button class="pi-btn pi-skip">跳过 ›</button><button class="pi-btn pi-snd" title="声音"></button><div class="pi-load"><span></span><div class="bar"><i></i></div></div>';
    document.body.appendChild(overlay);
    barEl = overlay.querySelector('.pi-load .bar i'); loadText = overlay.querySelector('.pi-load span'); paint();
    let muted = false; try { muted = localStorage.getItem('qhd_mute') === '1'; } catch { /* */ }
    const ov = overlay;
    const p = player = mountPaperIntro(ov, {
      audioBase: 'audio/intro/', muted, voice: params.get('introvoice') !== '0',
      onMute: (m) => { try { localStorage.setItem('qhd_mute', m ? '1' : '0'); } catch { /* */ } },
      onEnd: () => { ov.classList.add('ended'); (ov.querySelector('.pi-skip') as HTMLElement).hidden = true; animDone = true; tryEnter(); },
    });
    (ov.querySelector('.pi-skip') as HTMLElement).onclick = (e) => { e.stopPropagation(); p.skip(); };
    if (play) { try { onBegin?.(); } catch { /* */ } p.start(0); } else p.skip();
  }
  const playIntro = () => mount(true);
  const waitScreen = () => mount(false); // 继续冒险：不放动画，停在章名卡上显示进度
  const go = (resume: boolean) => {
    choice = resume;
    (document.getElementById('title') as HTMLElement).hidden = true;
    if (skipAnim) { animDone = true; if (!(opts && envOk)) waitScreen(); tryEnter(); return; }
    if (resume) waitScreen(); else playIntro();
    tryEnter();
  };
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
    const ver = document.createElement('div'); ver.id = 'qhdVer'; ver.textContent = 'v167 · 12-29';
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
    choice = true; animDone = true; label = `正在准备第${'二三四五六七'[n - 2]}章`;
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
    /** 开场动画开始时调用（用户点了按钮，可以开声音） */
    onBegin(f: () => void) { onBegin = f; },
  };
}
