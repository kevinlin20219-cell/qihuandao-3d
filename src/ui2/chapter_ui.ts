// 各章共用的界面件：右下按钮、四步实验、跳段页、笔记小节、名牌、按键高亮、进章的幕。样式都在 ui2.css。
import type * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Actor } from '../actor';
import { fontReady, ico, option, rich, tool, type PanelActs } from './ui2';

/** 右下角一排：声音、笔记、提示、跳段 */
export function buildTools(id: string, on: { notes(): void; hint(): void; jump(): void }) {
  const d = document.createElement('div'); d.id = id; d.className = 'qtools'; d.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:25;display:flex;gap:10px';
  d.innerHTML = tool('data-h="notes"', 'book', '笔记', 'N') + tool('data-h="hint"', 'bulb', '提示', 'H') + tool('data-h="jump" title="试玩用：直接跳到某一段"', 'skip', '跳段').replace('class="tb"', 'class="tb sm"');
  d.addEventListener('mousedown', (e) => e.stopPropagation());
  d.addEventListener('click', (e) => { const h = (e.target as HTMLElement).closest('button')?.dataset.h; if (!h) return; e.stopPropagation(); if (h === 'hint') on.hint(); else if (h === 'notes') on.notes(); else on.jump(); });
  document.body.appendChild(d); const sb = document.getElementById('sndBtn'); if (sb) d.prepend(sb); return d;
}
/** 拆掉右下按钮前，把喇叭还给页面 */
export function dropTools(d: HTMLElement) { const sb = d.querySelector('#sndBtn'); if (sb) document.body.appendChild(sb); d.remove(); }

export const jumpHtml = (chapter: string, names: string[]) => `<p>会盖掉${chapter}现在的进度。点了以后页面会刷新，再点「${chapter}」进来。</p><div class="jp">${names.map((n, i) => option('j' + i, i + 1, n)).join('')}</div><div class="row end"><button data-a="close" class="alt">取消</button></div>`;
/** 笔记里的一小节 */
export const note = (icon: string, title: string, body: string) => `<div class="nt"><b>${ico(icon)}${title}</b>${body}</div>`;
export const tabs = (names: string[], page: number) => `<div class="row" style="margin:0 0 14px">${names.map((n, i) => `<button data-a="p${i}" class="${page === i ? 'on' : 'alt'}">${n}</button>`).join('')}</div>`;
export const seen = (t: string) => `<p class="seen">${ico('eye')}<span>${t}</span></p>`;
export const trio = (l: [string, string][]) => `<div class="trio" style="--n:${l.length}">${l.map(([svg, n]) => `<div>${svg}${n}</div>`).join('')}</div>`;

/** 四步实验：猜一猜 → 试一试 → 比一比 → 说结论。选错只是「再看一眼」 */
export interface QuizNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface QuizHost { panel(title: string, html: string, acts: PanelActs, kind?: 'leaf' | 'water' | 'fine'): void; closePanel(): void; save(): void; progress(): void; err(): void; sfx?(n: string): void }
export interface Quiz { note: QuizNote; name: string; kind?: 'leaf' | 'water'; ask: string; /** 猜之前先看的图 */ pic?: string; guess: string[]; lead: string; tries: string[]; svg: (i: number) => string; see: readonly string[]; min: number; enough: (t: number[]) => boolean; more: string; compare: string; concl: string[]; right: number; wrong: Record<number, string>; onTry?: (i: number) => void; done: () => void }
export function quiz(P: QuizHost, D: Quiz) {
  const N = D.note, k = D.kind ?? 'leaf';
  const guess = () => P.panel(`${D.name} · 1/4 猜一猜`, `<p class="q">${D.ask}</p>${D.pic ? `<div class="fig ask">${D.pic}</div>` : ''}` + D.guess.map((g, i) => option('g' + i, i + 1, g)).join(''), Object.fromEntries(D.guess.map((_, i) => ['g' + i, () => { N.guess = i; tryIt(null); }])), k);
  const tryIt = (now: number | null) => {
    if (now !== null) { if (!N.tried.includes(now)) N.tried.push(now); P.sfx?.('try'); D.onTry?.(now); P.progress(); }
    const ok = N.tried.length >= D.min && D.enough(N.tried);
    P.panel(`${D.name} · 2/4 试一试`, (now === null ? `<p class="q">${D.lead}</p>` : `<div class="fig big">${D.svg(now)}</div>${seen(D.see[now])}`)
      + `<div class="cards tx" style="--n:${D.tries.length > 3 ? 2 : D.tries.length}">${D.tries.map((t, i) => `<button data-a="t${i}" class="${i === now ? 'on' : ''}"><kbd class="kn">${i + 1}</kbd>${N.tried.includes(i) ? `<span class="tk1">${ico('check')}</span>` : ''}${t}</button>`).join('')}</div>`
      + `<div class="row end"><button data-a="next" ${ok ? '' : 'disabled'}>${ok ? '放在一起比一比' : D.more}</button></div>`, { ...Object.fromEntries(D.tries.map((_, i) => ['t' + i, () => tryIt(i)])), next: compare }, k);
  };
  const compare = () => P.panel(`${D.name} · 3/4 比一比`, `<p class="q">${D.compare}</p>${trio(N.tried.slice().sort().map((i) => [D.svg(i), D.tries[i]]))}<div class="row end"><button data-a="next">我知道为什么了</button></div>`, { next: concl }, k);
  const concl = () => P.panel(`${D.name} · 4/4 说结论`, '<p class="q">哪句话说得对？</p>' + D.concl.map((t, i) => option('c' + i, i + 1, t)).join(''), Object.fromEntries(D.concl.map((_, i) => ['c' + i, () => {
    N.concl = i; if (i === D.right) { N.done = true; P.closePanel(); P.save(); P.progress(); D.done(); return; }
    P.err(); P.panel(`${D.name} · 4/4 再看一眼`, `<p class="q">${D.wrong[i]}</p>${trio(N.tried.slice().sort().map((q) => [D.svg(q), D.tries[q]]))}<div class="row end"><button data-a="next">再说一次</button></div>`, { next: concl }, k);
  }])), k);
  guess();
}

/** 头顶名牌：字体到了再画；每帧按镜头远近保持一样大。离开章节时 off() */
export class Tags {
  private on = false; private dead = false; private got = new Set<Actor>();
  constructor(private list: () => Actor[]) { void fontReady().then(() => { if (!this.dead) this.on = true; }); }
  tick(speaker: CharId | null | undefined, show = true) {
    const cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined; if (!this.on || !cam) return;
    for (const a of this.list()) { if (!this.got.has(a)) { this.got.add(a); a.nameTag(true); } a.tagSize(cam, show && a.def.id !== speaker); }
  }
  off() { this.dead = true; for (const a of this.got) a.nameTag(false); this.got.clear(); }
}

/** 任务卡里写的那个键（[E]、[3]……）在按键条上亮起来；E 只在旁边真有东西时才亮 */
export function hotKeys(k: [string, string][], tip: string | undefined, can: (key: string) => boolean): [string, string, string?][] {
  const hot = /\[(.+?)\]/.exec(tip ?? '')?.[1] ?? '', ok = hot && can(hot);   // 「看看…」只是看一眼，不是任务要做的事，不亮
  return k.map(([a, n]) => [a, n, ok && !n.startsWith('看看') && (a === hot || (/^\d$/.test(hot) && /^\d/.test(a) && a.includes(hot))) ? hot : undefined]);
}

/** 进章的幕 */
export function veil(id: string, text: string, look: 'night' | 'house') {
  const d = document.createElement('div'); d.id = id; d.className = 'qveil ' + look; d.style.cssText = 'position:fixed;inset:0;z-index:20;pointer-events:none;display:grid;place-items:center;transition:opacity .8s;text-align:center';
  d.innerHTML = `<div><div class="lf"><i></i><i></i><i></i></div>${rich(text)}</div>`; document.body.appendChild(d); return d;
}
