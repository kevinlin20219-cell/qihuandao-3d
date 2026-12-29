// 各章共用的界面件：右下按钮、四步实验、跳段页、笔记小节、名牌、按键高亮、进章的幕。样式都在 ui2.css。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Actor } from '../actor';
import { ico, menuTool, option, rich, tool, type PanelActs } from './ui2';

/** 试玩用的「跳段」按钮：只在试玩页（构建时 VITE_TRIAL=1）或网址带 ?jump 时出现，正式版不显示 */
export const TRIAL = (import.meta as any).env?.VITE_TRIAL === '1' || new URLSearchParams(location.search).has('jump');
/** 第三、四章现在让不让进（和开始画面的入口同一个开关），结算页「去下一章」用 */
export const chapterOpen = (n: 2 | 3 | 4 | 5 | 6 | 7) => n === 2 || (import.meta as any).env?.['VITE_CH' + n] === '1';

/** 右下角一排：声音、笔记、提示、跳段 */
export function buildTools(id: string, on: { notes(): void; hint(): void; jump(): void }) {
  const d = document.createElement('div'); d.id = id; d.className = 'qtools'; d.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:25;display:flex;gap:10px';
  d.innerHTML = menuTool() + tool('data-h="notes"', 'book', '笔记', 'N') + tool('data-h="hint"', 'bulb', '提示', 'H') + (TRIAL ? tool('data-h="jump" title="试玩用：直接跳到某一段"', 'skip', '跳段').replace('class="tb"', 'class="tb sm"') : '');
  d.addEventListener('mousedown', (e) => e.stopPropagation());
  d.addEventListener('click', (e) => { const h = (e.target as HTMLElement).closest('button')?.dataset.h; if (!h) return; e.stopPropagation(); if (h === 'hint') on.hint(); else if (h === 'notes') on.notes(); else on.jump(); });
  document.body.appendChild(d); const sb = document.getElementById('sndBtn'); if (sb) d.prepend(sb); return d;
}
/** 拆掉右下按钮前，把喇叭还给页面 */
export function dropTools(d: HTMLElement) { const sb = d.querySelector('#sndBtn'); if (sb) document.body.appendChild(sb); d.remove(); }

export const jumpHtml = (chapter: string, names: string[]) => `<p>会盖掉${chapter}现在的进度。</p><p>点了以后页面会刷新，再点「${chapter}」进来。</p><div class="jp">${names.map((n, i) => (i < 9 ? option('j' + i, i + 1, n) : `<button class="opt" data-a="j${i}">${n}</button>`)).join('')}</div><div class="row end"><button data-a="close" class="alt">取消</button></div>`;
/** 笔记里的一小节 */
export const phrases = (t: string) => t.replace(/[^，。！？：]+[，。！？：]*/g, '<i class="ph">$&</i>');
export const note = (icon: string, title: string, body: string) => `<div class="nt"><b>${ico(icon)}${title}</b>${body.includes('<') ? body : phrases(body)}</div>`;
export const tabs = (names: string[], page: number) => `<div class="row" style="margin:0 0 14px">${names.map((n, i) => `<button data-a="p${i}" class="${page === i ? 'on' : 'alt'}">${n}</button>`).join('')}</div>`;
export const seen = (t: string) => `<p class="seen">${ico('eye')}<span>${t}</span></p>`;
/** 小字换行只在标点后面断 */
/** 画实验图用的：水（上亮下深）、纸筒一样有厚边的容器壁。class="nf" 的块不加纸片影子（光、雾） */
export const DEFS = '<defs><linearGradient id="wtr" x2="0" y2="1"><stop stop-color="#b5e6f4"/><stop offset=".1" stop-color="#7cc3e0"/><stop offset="1" stop-color="#3b86b2"/></linearGradient><linearGradient id="sol" x2="0" y2="1"><stop stop-color="#94694a"/><stop offset="1" stop-color="#5f4029"/></linearGradient><linearGradient id="gls" x2="1" y2="0"><stop stop-color="#fff" stop-opacity=".85"/><stop offset=".3" stop-color="#e6f3f5" stop-opacity=".5"/><stop offset="1" stop-color="#c3dde2" stop-opacity=".75"/></linearGradient><linearGradient id="bem" x2="1" y2="0"><stop stop-color="#fff1b0" stop-opacity=".95"/><stop offset="1" stop-color="#ffd873" stop-opacity=".38"/></linearGradient></defs>';
export const vessel = (d: string) => `<path d="${d}" fill="none" stroke="#5b7680" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><path class="nf" d="${d}" fill="none" stroke="#c4d6db" stroke-width="2.600" stroke-linejoin="round" stroke-linecap="round" transform="translate(-1 -1)"/>`;
export const trio = (l: [string, string][]) => `<div class="trio" style="--n:${l.length}">${l.map(([svg, n]) => `<div>${svg}${n}</div>`).join('')}</div>`;

/** 四步实验：猜一猜 → 试一试 → 比一比 → 说结论。选错只是「再看一眼」 */
export interface QuizNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface QuizHost { panel(title: string, html: string, acts: PanelActs, kind?: 'leaf' | 'water' | 'fine'): void; closePanel(): void; save(): void; progress(): void; err(): void; sfx?(n: string): void }
export interface Quiz { /** 比一比那一页的小字 */ foot?: string; note: QuizNote; name: string; kind?: 'leaf' | 'water'; ask: string; /** 猜之前先看的图 */ pic?: string; guess: string[]; lead: string; tries: string[]; svg: (i: number) => string; see: readonly string[]; min: number; enough: (t: number[]) => boolean; more: string; compare: string; concl: string[]; right: number; wrong: Record<number, string>; onTry?: (i: number) => void; done: () => void }
export function quiz(P: QuizHost, D: Quiz) {
  const N = D.note, k = D.kind ?? 'leaf';
  const guess = () => P.panel(`${D.name} · 1/4 猜一猜`, `<p class="q">${D.ask}</p>${D.pic ? `<div class="fig ask">${D.pic}</div>` : ''}` + D.guess.map((g, i) => option('g' + i, i + 1, g)).join(''), Object.fromEntries(D.guess.map((_, i) => ['g' + i, () => { N.guess = i; tryIt(null); }])), k);
  const tryIt = (now: number | null) => {
    if (now !== null) { if (!N.tried.includes(now)) N.tried.push(now); P.sfx?.('try'); D.onTry?.(now); P.progress(); }
    const ok = N.tried.length >= D.min && D.enough(N.tried);
    P.panel(`${D.name} · 2/4 试一试`, (now === null ? `<p class="q">${D.lead}</p>` : `<div class="fig big">${D.svg(now)}</div>${seen(D.see[now])}`)
      + `<div class="cards tx" style="--n:${D.tries.length > 3 ? 2 : D.tries.length}">${D.tries.map((t, i) => `<button data-a="t${i}" class="${i === now ? 'on' : N.tried.includes(i) ? 'tried' : ''}"><kbd class="kn">${i + 1}</kbd>${N.tried.includes(i) ? '<span class="tk1">试过了</span>' : ''}${t}</button>`).join('')}</div>`
      + `<div class="row end"><button data-a="next" ${ok ? '' : 'disabled'}>${ok ? '放在一起比一比' : D.more}</button></div>`, { ...Object.fromEntries(D.tries.map((_, i) => ['t' + i, () => tryIt(i)])), next: compare }, k);
  };
  const compare = () => P.panel(`${D.name} · 3/4 比一比`, `<p class="q">${D.compare}</p>${D.foot ? seen(D.foot) : ''}${trio(N.tried.slice().sort().map((i) => [D.svg(i), D.tries[i]]))}<div class="row end"><button data-a="next">我知道为什么了</button></div>`, { next: concl }, k);
  const concl = () => P.panel(`${D.name} · 4/4 说结论`, '<p class="q">哪句话说得对？</p>' + D.concl.map((t, i) => option('c' + i, i + 1, t)).join(''), Object.fromEntries(D.concl.map((_, i) => ['c' + i, () => {
    N.concl = i; if (i === D.right) { N.done = true; P.closePanel(); P.save(); P.progress(); D.done(); return; }
    P.err(); P.panel(`${D.name} · 4/4 再看一眼`, `<p class="q">${D.wrong[i]}</p>${trio(N.tried.slice().sort().map((q) => [D.svg(q), D.tries[q]]))}<div class="row end"><button data-a="next">再说一次</button></div>`, { next: concl }, k);
  }])), k);
  guess();
}

/** 头顶名牌：直接画在网页上（夜里、雾里都一样清楚），始终一样大。
 *  不显示的时候：自己正在操作的人、正在说话的人（气泡上有名字）、离得远的、贴着镜头的、被别的名牌或界面压住的。离开章节时 off() */
export class Tags {
  private el = new Map<Actor, HTMLElement>(); private box: HTMLElement | null = null; private ui: DOMRect[] = []; private n = 0; private v = new THREE.Vector3();
  constructor(private list: () => Actor[]) {}
  tick(speaker: CharId | null | undefined, show = true) {
    const cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined; if (!cam) return;
    if (!this.box) { this.box = document.createElement('div'); this.box.id = 'nmts'; this.box.setAttribute('aria-hidden', 'true'); document.body.appendChild(this.box); }
    if (this.n++ % 12 === 0) this.ui = [...document.querySelectorAll('#objective,#party,#leaves,#keys,.qtools,#bag,#hold2.on,#cd.on,#say')].map((e) => e.getBoundingClientRect()).filter((r) => r.width > 0);
    const lead = (window as any).__qhd?.game?.active, all = this.list(), u = parseFloat(document.body.style.getPropertyValue('--u')) || 1, W = 82 * u, H = 32 * u, put: number[][] = [], q = all.map((a) => ({ a, d: a.root.position.distanceTo(cam.position) })).sort((x, y) => x.d - y.d);
    for (const [a, e] of this.el) if (!all.includes(a)) { e.remove(); this.el.delete(a); }
    // 每个人的头在屏幕上的位置和大小（包括自己正在操作的人）
    const heads = q.map(({ a, d }) => { a.headTop(this.v); this.v.y -= a.def.height * 0.14; this.v.project(cam); const px = (0.3 * innerHeight) / (2 * Math.tan((cam.fov * Math.PI) / 360) * Math.max(0.6, d)); return { a, d, x: (this.v.x + 1) / 2 * innerWidth, y: (1 - this.v.y) / 2 * innerHeight, r: px, on: this.v.z < 1 && a.root.visible }; });
    for (const { a, d } of q) {
      a.noTag = true; let e = this.el.get(a); if (!e) { e = document.createElement('div'); e.className = 'nmt'; e.textContent = a.def.name; this.box.appendChild(e); this.el.set(a, e); }
      let ok = show && a.root.visible && a.def.id !== speaker && a.def.id !== lead && d > 3.2 && d < 17, x = 0, y = 0;
      if (ok) { a.headTop(this.v); this.v.y += 0.16; this.v.project(cam); x = (this.v.x + 1) / 2 * innerWidth; y = (1 - this.v.y) / 2 * innerHeight - H / 2 - 4; ok = this.v.z < 1 && x > W / 2 && x < innerWidth - W / 2 && y > H / 2 && y < innerHeight - H; }
      if (ok) ok = !put.some((p) => Math.abs(p[0] - x) < W * 0.94 && Math.abs(p[1] - y) < H * 0.9) && !this.ui.some((r) => x + W / 2 > r.left && x - W / 2 < r.right && y + H / 2 > r.top && y - H / 2 < r.bottom);
      if (ok) { const me = heads.find((o) => o.a === a)!; ok = !heads.some((o) => o.a !== a && o.on && ((o.d < d && Math.abs(o.x - me.x) < o.r * 0.9 && me.y > o.y - o.r) || (Math.abs(o.x - x) < o.r + W * 0.42 && Math.abs(o.y - y) < o.r + H * 0.4 && Math.abs(o.x - me.x) > 6))); }
      if (ok) { put.push([x, y]); e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`; } if (e.classList.contains('on') !== ok) e.classList.toggle('on', ok);
    }
  }
  off() { for (const a of this.el.keys()) a.noTag = false; this.el.clear(); this.box?.remove(); this.box = null; }
}

/** 任务卡里写的那个键（[E]、[3]……）在按键条上亮起来；E 只在旁边真有东西时才亮 */
export function hotKeys(k: [string, string][], tip: string | undefined, can: (key: string) => boolean): [string, string, string?][] {
  const hot = /\[(.+?)\]/.exec(tip ?? '')?.[1] ?? '', ok = hot && can(hot);   // 「看看…」只是看一眼，不是现在要做的事，不写出来（按了照样有反应）
  return k.filter(([, n]) => !n.startsWith('看看')).map(([a, n]) => [a, n, ok && (a === hot || (/^\d$/.test(hot) && /^\d/.test(a) && a.includes(hot))) ? hot : undefined]);
}

/** 进章的幕。look 写 'theme' 就用这一章自己的配色（ui2_theme.css） */
export function veil(id: string, text: string, look: 'night' | 'house' | 'theme') {
  const d = document.createElement('div'); d.id = id; d.className = 'qveil ' + look; d.style.cssText = 'position:fixed;inset:0;z-index:20;pointer-events:none;display:grid;place-items:center;transition:opacity .8s;text-align:center';
  d.innerHTML = `<div><div class="lf"><i></i><i></i><i></i></div>${rich(text)}</div>`; document.body.appendChild(d); return d;
}
