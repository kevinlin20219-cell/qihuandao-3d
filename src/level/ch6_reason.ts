// 汤团的推理本：两种面板。order = 把卡片排好先后；pick = 一个个排除。想错了不扣东西，只告诉你哪条线索对不上。
// 样式全用 src/ui2 现成的（卡片、选项、「看到」条），这里只画图形。
import type { Ch6Play } from './chapter6_play';
import { seen } from '../ui2/chapter_ui';
import { rich } from '../ui2/ui2';

export interface Card { svg: string; name: string }
const slotCss = 'min-height:3em;display:grid;place-items:center;align-content:center;padding-block:.2em';
/** 排先后。why(placed) 说出哪里对不上 */
export function orderPanel(P: Ch6Play, D: { name: string; ask: string; clues?: string[]; cards: Card[]; slots: string[]; right: number[]; why: (p: number[]) => string; done: () => void }) {
  let put: number[] = [], msg = '';
  const n = D.slots.length, pic = (s: string) => ((D.clues?.length ?? 0) > 2 ? s.replace('<svg ', '<svg style="height:calc(54px*var(--u))" ') : s), draw = () => P.panel(D.name, `<p class="q">${msg || rich(D.ask)}</p>${(D.clues ?? []).map(seen).join('')}`
    + `<div class="trio" style="--n:${n}">${D.slots.map((t, i) => `<div style="${slotCss}"><b>${t}</b>${put[i] === undefined ? '？' : D.cards[put[i]].name}</div>`).join('')}</div>`
    + `<div class="cards" style="grid-template-columns:repeat(${n},1fr)">${D.cards.map((c, i) => `<button data-a="c${i}" ${put.includes(i) ? 'disabled style="opacity:.35"' : ''}><kbd class="kn">${i + 1}</kbd>${pic(c.svg)}${c.name}</button>`).join('')}</div>`
    + `<div class="row end">${put.length ? '<button class="alt" data-a="back">拿回来</button>' : '<button class="alt" data-a="close">再想想</button>'}<button data-a="ok" ${put.length === n ? '' : 'disabled'}>${put.length === n ? '就是这样' : '先把卡片排好'}</button></div>`, {
    ...Object.fromEntries(D.cards.map((_, i) => ['c' + i, () => { if (!put.includes(i) && put.length < n) { put.push(i); msg = ''; P.snd.tick(); draw(); } }])),
    back: () => { put = []; msg = ''; draw(); }, close: () => P.closePanel(),
    ok: () => { if (put.every((v, i) => v === D.right[i])) { P.closePanel(); P.sfx('good'); P.progress(); D.done(); } else { msg = '可是……' + D.why(put); P.err(); P.snd.soft(); put = []; draw(); } },
  });
  draw();
}
/** 一个个排除。bad[i] = 选了 i 以后，哪条线索（第几条）对不上、怎么说 */
export function pickPanel(P: Ch6Play, D: { name: string; ask: string; clues: string[]; opts: Card[]; tried: number[]; right: number; bad: Record<number, [number, string]>; done: () => void }) {
  let hit = -1, msg = '';
  const draw = () => P.panel(D.name, `<p class="q">${msg || rich(D.ask)}</p>${D.clues.map((c, i) => seen(i === hit ? `<b>对不上：</b>${c}` : c)).join('')}`
    + `<div class="cards" style="grid-template-columns:repeat(${D.opts.length},1fr)">${D.opts.map((o, i) => `<button data-a="o${i}" class="${D.tried.includes(i) ? 'tried' : ''}" ${D.tried.includes(i) ? 'disabled' : ''}><kbd class="kn">${i + 1}</kbd>${o.svg}${o.name}</button>`).join('')}</div><div class="row end"><button class="alt" data-a="close">再想想</button></div>`, {
    close: () => P.closePanel(), ...Object.fromEntries(D.opts.map((_, i) => ['o' + i, () => {
      if (i === D.right) { P.closePanel(); P.sfx('good'); P.progress(); D.done(); return; }
      if (!D.tried.includes(i)) D.tried.push(i); [hit, msg] = D.bad[i]; msg = '可是……' + msg; P.err(); P.snd.soft(); P.save(); draw();
    }])),
  });
  draw();
}

// ---------- 卡片上的小图（120×84） ----------
const box = (s: string) => `<svg viewBox="0 0 120 84"><rect width="120" height="84" rx="10" fill="#e4eef7"/>${s}</svg>`;
const pit = (x: number, y: number, r = 20) => `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.72}" fill="#9db8d0"/><ellipse cx="${x}" cy="${y + r * 0.12}" rx="${r * 0.78}" ry="${r * 0.5}" fill="#7d9cb8"/>`;
const hoof = (x: number, y: number) => `<path d="M${x} ${y}q-7 5-4 14q5-2 4-14zM${x + 3} ${y}q7 5 4 14q-5-2-4-14z" fill="#7b5a3c"/>`;
const person = (x: number, c: string, h = 34) => `<circle cx="${x}" cy="${70 - h}" r="8" fill="#f2c9a5"/><path d="M${x - 9} ${78 - h}h18v${h - 10}h-18z" fill="${c}"/>`;
const giant = (arm: string) => `<path d="M40 78V44q0-20 20-20t20 20v34z" fill="#8f9a8b"/><circle cx="60" cy="24" r="13" fill="#9aa596"/><path d="M55 22h.1M65 22h.1" stroke="#2b3a34" stroke-width="4" stroke-linecap="round"/>${arm}`;
export const PIC = {
  sled: box('<path d="M8 66L112 18M8 76L112 28" stroke="#8a6a4a" stroke-width="5" stroke-linecap="round"/>'),
  pits: box(pit(28, 58, 18) + pit(60, 38, 18) + pit(94, 24, 16)),
  hoof: box(hoof(20, 52) + hoof(44, 42) + hoof(68, 32) + hoof(92, 20)),
  foot: box('<rect x="14" y="54" width="92" height="16" rx="8" fill="#6f8390"/>' + pit(60, 40, 22) + '<path d="M60 8v18M52 20l8 8 8-8" stroke="#c0392b" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
  snow: box('<rect x="14" y="54" width="92" height="16" rx="8" fill="#6f8390"/><path d="M16 52q10-30 44-30t44 30z" fill="#ffffff" stroke="#b9cbdb" stroke-width="3"/>'),
  ice: box('<rect x="14" y="32" width="92" height="22" rx="10" fill="#6f8390"/><path d="M48 32l8-14 4 10 6-12 6 16z" fill="#bfe6f7" stroke="#5a9cc0" stroke-width="2"/><path d="M48 54l8 14 5-9 6 11 5-16z" fill="#bfe6f7" stroke="#5a9cc0" stroke-width="2"/>'),
  deer: box('<rect x="46" y="34" width="28" height="42" fill="#d9a441"/><path d="M42 34h36L60 20z" fill="#7a5a40"/><path d="M60 20V8M60 12l-9-6M60 12l9-6" stroke="#7a5a40" stroke-width="4" stroke-linecap="round"/>'),
  bear: box('<rect x="46" y="34" width="28" height="42" fill="#a5372b"/><path d="M42 34h36L60 22z" fill="#7a5a40"/><circle cx="60" cy="13" r="9" fill="#6b4a34"/><circle cx="53" cy="6" r="4" fill="#6b4a34"/><circle cx="67" cy="6" r="4" fill="#6b4a34"/>'),
  fox: box('<rect x="46" y="34" width="28" height="42" fill="#4f7fa8"/><path d="M42 34h36L60 22z" fill="#7a5a40"/><path d="M50 4l4 6h12l4-6v10l-10 9-10-9z" fill="#e07b30"/>'),
  shoo: box(giant('<path d="M42 48L16 30M78 48l26-18" stroke="#8f9a8b" stroke-width="11" stroke-linecap="round"/>') + '<path d="M8 20l6 6M112 20l-6 6" stroke="#c0392b" stroke-width="4" stroke-linecap="round"/>'),
  gold: box(giant('<path d="M42 50L34 66M78 50l8 16" stroke="#8f9a8b" stroke-width="11" stroke-linecap="round"/>') + '<path d="M88 78V64h24v14z" fill="#d9a441"/><path d="M88 64q12-10 24 0z" fill="#b98324"/>'),
  brace: box('<rect x="82" y="4" width="12" height="76" fill="#76828c"/><path d="M44 78L56 40q4-14 18-12l8 2v48z" fill="#8f9a8b"/><circle cx="62" cy="24" r="12" fill="#9aa596"/><path d="M108 24l-10 8M112 42H99M108 60l-10-8" stroke="#2f87c0" stroke-width="5" stroke-linecap="round"/>'),
  cold: box('<path d="M60 12v60M34 27l52 30M86 27L34 57" stroke="#3f8fc4" stroke-width="7" stroke-linecap="round"/>'),
  burst: box('<rect x="10" y="34" width="100" height="20" rx="9" fill="#6f8390"/><path d="M50 34l6-14 5 9 6-12 5 17M50 54l6 14 5-9 6 12 5-17" fill="#bfe6f7" stroke="#5a9cc0" stroke-width="2"/>'),
  flood: box('<rect x="52" y="6" width="14" height="72" fill="#76828c"/><path d="M66 78V26q11-8 22 0t24 0v52z" fill="#3f8fc4"/><path d="M66 38q11-8 22 0t24 0" stroke="#cfe9f7" stroke-width="4" fill="none"/>'),
  hold: box('<rect x="70" y="4" width="12" height="76" fill="#76828c"/><path d="M34 78L46 42q4-14 18-12l6 2v46z" fill="#8f9a8b"/><circle cx="52" cy="26" r="12" fill="#9aa596"/>' + person(20, '#5b7f4a')),
};
