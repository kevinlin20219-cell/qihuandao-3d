// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：船怎样坐才稳（只比左右两边谁重）。实验二：灯怎样照得更远（灯和位置不变，只换灯后面的东西）。
import type { Ch3Play } from './chapter3_play';
import type { TestNote } from './ch3_state';

const btn = (a: string, t: string, on = false) => `<button data-a="${a}" ${on ? 'class="on"' : ''}>${t}</button>`;
/** 船尾看过去的小船模型：左右小人越重越往哪边歪 */
export function boatSvg(l: [string, number] | null, r: [string, number] | null, mid: string[], w = 250) {
  const d = (l?.[1] ?? 0) - (r?.[1] ?? 0), a = Math.max(-16, Math.min(16, -d * 0.75)), doll = (x: number, kg: number, n: string) => { const h = 16 + kg * 0.45; return `<rect x="${x - 9}" y="${70 - h}" width="18" height="${h}" rx="7" fill="#c98a5a"/><circle cx="${x}" cy="${64 - h}" r="8" fill="#e8bd98"/><text x="${x}" y="${52 - h}" font-size="11" text-anchor="middle" fill="#24382b">${n}</text>`; };
  return `<svg viewBox="0 0 220 120" width="${w}"><rect x="0" y="84" width="220" height="36" fill="#9cc6cf"/><g transform="rotate(${a} 110 84)"><path d="M24 70 H196 L172 98 H48Z" fill="#a87a48" stroke="#6a4a28" stroke-width="2"/>${mid.map((n, i) => doll(mid.length > 1 ? 92 + i * 36 : 110, 34, n)).join('')}${l ? doll(48, l[1], l[0]) : ''}${r ? doll(172, r[1], r[0]) : ''}<rect x="86" y="80" width="48" height="8" rx="4" fill="#eef7e0"/><circle cx="${110 - a * 1.2}" cy="84" r="4" fill="#4a9a5a"/></g></svg>`;
}
const LAY = [
  { t: '汤团坐左边，派派坐右边', l: ['汤团', 45], r: ['派派', 27], m: ['涵涵', '甲寻'], see: '船往左边歪了一大截，水平泡跑到右边。' },
  { t: '派派坐左边，汤团坐右边', l: ['派派', 27], r: ['汤团', 45], m: ['涵涵', '甲寻'], see: '这次往右边歪了一大截，水平泡跑到左边。' },
  { t: '汤团坐中间，涵涵和派派坐两边', l: ['涵涵', 35], r: ['派派', 27], m: ['汤团', '甲寻'], see: '船几乎是平的，水平泡差不多在正中间。' },
] as const;
export const balanceSvg = (i: number, w = 230) => { const L = LAY[i]; return boatSvg(L.l as unknown as [string, number], L.r as unknown as [string, number], [...L.m], w); };
export const BALANCE_GUESS = ['左边', '右边', '中间（船头或船尾）'], BALANCE_CONCL = ['左右两边差不多重，船就稳；最重的坐中间', '人坐得越靠边，船越稳', '重的人坐哪里都一样'];
export const BALANCE_TRY = LAY.map((x) => x.t);

export const BACKS = ['什么都不放', '平镜子', '弯的反光碗'], BEAM_CONCL = ['灯后面放什么都一样远', '弯的反光碗把散开的光收成一束，照得最远', '镜子越大越平，照得越远'];
const BEAM_SEE = ['光往四面八方散开，只照亮了最近的木牌。', '往后跑的光被挡回来一些，照到了中间的木牌，可是还是散的。', '光收成了一束，最远的木牌也亮了！'];
export function beamSvg(i: number, w = 300) {
  const n = [1, 2, 3][i], half = [34, 22, 7][i], len = [70, 130, 205][i];
  return `<svg viewBox="0 0 260 90" width="${w}"><rect width="260" height="90" rx="8" fill="#1c2f4c"/><path d="M34 45 L${34 + len} ${45 - half} V${45 + half}Z" fill="#ffe08a" opacity=".55"/>${i === 0 ? '<circle cx="34" cy="45" r="24" fill="#ffe08a" opacity=".3"/>' : i === 1 ? '<rect x="16" y="26" width="4" height="38" fill="#cfe6ee"/>' : '<path d="M30 22 Q8 45 30 68" fill="none" stroke="#cfe6ee" stroke-width="5"/>'}<circle cx="34" cy="45" r="7" fill="#fff4c0"/>${[95, 160, 228].map((x, k) => `<rect x="${x}" y="32" width="10" height="26" rx="2" fill="${k < n ? '#ffe9a0' : '#4a5a70'}"/><text x="${x + 5}" y="78" font-size="10" text-anchor="middle" fill="#dfe8f4">${['近', '中', '远'][k]}</text>`).join('')}</svg>`;
}

interface Def { note: TestNote; name: string; ask: string; guess: string[]; tries: string[]; svg: (i: number) => string; see: readonly string[]; min: number; enough: (t: number[]) => boolean; more: string; concl: string[]; right: number; wrong: Record<number, string>; onTry?: (i: number) => void; done: () => void }
function run(P: Ch3Play, D: Def) {
  const N = D.note;
  const guess = () => P.panel(`${D.name} · 1/4 猜一猜`, `<p>${D.ask}</p><p>${D.guess.map((g, i) => btn('g' + i, g)).join(' ')}</p>`, Object.fromEntries(D.guess.map((_, i) => ['g' + i, () => { N.guess = i; tryIt(null); }])));
  const tryIt = (now: number | null) => {
    if (now !== null) { if (!N.tried.includes(now)) N.tried.push(now); P.sfx('try'); D.onTry?.(now); P.progress(); } const ok = N.tried.length >= D.min && D.enough(N.tried);
    P.panel(`${D.name} · 2/4 试一试`, (now === null ? '<p>一个一个试，看看有什么不一样。</p>' : `<p style="text-align:center;margin:4px 0">${D.svg(now)}</p><p class="seen">${D.see[now]}</p>`) + D.tries.map((t, i) => `<p>${btn('t' + i, (N.tried.includes(i) ? '✓ ' : '') + t, i === now)}</p>`).join('') + `<p>${ok ? btn('next', '放在一起比一比 →') : `<span style="color:#8a7a5a">${D.more}</span>`}</p>`,
      { ...Object.fromEntries(D.tries.map((_, i) => ['t' + i, () => tryIt(i)])), next: compare });
  };
  const compare = () => P.panel(`${D.name} · 3/4 比一比`, `<div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center">${N.tried.slice().sort().map((i) => `<div style="text-align:center;font-size:13px">${D.svg(i)}<br>${D.tries[i]}</div>`).join('')}</div><p>${btn('next', '我知道为什么了')}</p>`, { next: concl });
  const concl = () => P.panel(`${D.name} · 4/4 说结论`, `<p>哪句话说得对？</p>` + D.concl.map((t, i) => `<p>${btn('c' + i, t)}</p>`).join(''), Object.fromEntries(D.concl.map((_, i) => ['c' + i, () => { N.concl = i; if (i === D.right) { N.done = true; P.closePanel(); P.save(); P.progress(); D.done(); } else { P.err(); P.panel('我们再看一眼', `<p>${D.wrong[i]}</p><p>${btn('next', '再看一次')}</p>`, { next: compare }); } }])));
  guess();
}
export function balanceTest(P: Ch3Play, done: () => void) {
  run(P, { note: P.s.balance, name: '小船模型', ask: '四个木头小人和你们一样重：汤团最重，派派最轻。<b>最重的汤团坐在哪里，船最稳？</b>', guess: BALANCE_GUESS, tries: BALANCE_TRY, svg: balanceSvg, see: LAY.map((x) => x.see), min: 2, enough: (t) => t.includes(2) && (t.includes(0) || t.includes(1)), more: '汤团坐边上、坐中间，都要试一次。',
    concl: BALANCE_CONCL, right: 0, wrong: { 1: '汤团坐到边上的时候，船是往哪边歪的？', 2: '汤团坐边上和坐中间，水平泡停的地方一样吗？' }, done });
}
export function beamTest(P: Ch3Play, onTry: (i: number) => void, done: () => void) {
  run(P, { note: P.s.beam, name: '让灯照得更远', ask: '同一盏灯，放在同一个地方，只换灯后面的东西。<b>哪一种能照到最远的木牌？</b>', guess: BACKS, tries: BACKS, svg: (i) => beamSvg(i, 230), see: BEAM_SEE, min: 3, enough: () => true, more: '三种都要试一次，才好比较。', concl: BEAM_CONCL, right: 1, wrong: { 0: '看看三块木牌：每次亮的块数一样多吗？', 2: '平镜子照到了哪一块？弯的反光碗呢？' }, onTry, done });
}
