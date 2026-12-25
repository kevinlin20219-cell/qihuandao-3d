// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：水往哪边流（只看水面高低，不看水多水少）。实验二：种子发芽要什么（四杯豆子一样、冷热一样，①③④ 和 ② 都只差一样东西）。
import type { Ch4Play } from './chapter4_play';
import type { TestNote } from './ch4_state';

const btn = (a: string, t: string, on = false) => `<button data-a="${a}" ${on ? 'class="on"' : ''}>${t}</button>`;

// ---------- 实验一：细高管（宽 18）和大宽盆（宽 112）用软管连着；最后的水面按两边的宽窄算出来，画得和真的一样 ----------
const TW = 18, BW = 112, LV = [[92, 34], [22, 58], [48, 48]]; // 三次试验：[细管水面, 大盆水面]（离底的高度）
export const LEVEL_TRY = ['细管水面高，大盆水面低', '大盆水面高，细管水面低', '两边水面一样高'];
export const LEVEL_GUESS = ['细管流向大盆', '大盆流向细管', '不流'];
export const LEVEL_CONCL = ['水从多的一边流到少的一边', '水从水面高的一边流到水面低的一边，一样高就停', '水总是往细的管子里流'];
export function levelSvg(i: number, w = 250) {
  const [a, b] = LV[i], end = (a * TW + b * BW) / (TW + BW), Y = (h: number) => 116 - h, dash = (x: number, y: number, l: number) => `<path d="M${x} ${y} h${l}" stroke="#c8552a" stroke-width="2" stroke-dasharray="4 3"/>`;
  const arrow = i === 2 ? '<text x="100" y="147" font-size="13" text-anchor="middle" fill="#8a3a12">没有流动</text>' : `<path d="M${i === 0 ? '72 141 H128 m-9 -6 l9 6 l-9 6' : '128 141 H72 m9 -6 l-9 6 l9 6'}" fill="none" stroke="#c8552a" stroke-width="4"/>`;
  return `<svg viewBox="0 0 240 156" width="${w}"><rect x="40" y="${Y(end)}" width="${TW}" height="${end}" fill="#6fb6d6"/><rect x="112" y="${Y(end)}" width="${BW}" height="${end}" fill="#6fb6d6"/><path d="M49 116 V128 H168 V116" fill="none" stroke="#6fb6d6" stroke-width="7"/><path d="M40 12 V116 H${40 + TW} V12 M112 40 V116 H${112 + BW} V40" fill="none" stroke="#4a5a60" stroke-width="3"/>${dash(28, Y(a), TW + 24)}${dash(104, Y(b), BW + 16)}${arrow}<text x="16" y="${Math.max(12, Y(a) - 4)}" font-size="10" fill="#8a3a12">原来</text></svg>`;
}
const LEVEL_SEE = ['细管里的水明明很少，却流进了大盆！水面降到和大盆一样高，就停了。', '这次大盆的水面高，水流进细管，细管的水面升上来，和大盆一样高才停。', '夹子松开了，可是一点也没流。两边的水面本来就一样高。'];

// ---------- 实验二 ----------
export const SPROUT_TRY = ['① 干土', '② 湿土', '③ 湿土，盖黑罩子（没有光）', '④ 整颗泡在水底'];
export const SPROUT_GUESS = ['会发芽', '不会发芽'];
export const SPROUT_CONCL = ['水越多，发芽越快', '没有光就不能发芽', '发芽要有水，也要有空气；没有光也能发芽'];
const SPROUT_SEE = ['三天了，豆子还是硬硬的，一点动静都没有。它没有喝到水。', '发芽了！白白的小根，顶着两片小叶子。', '黑罩子拿开——也发芽了！就是颜色有点黄。', '豆子泡得胀胀的，变软了，没有发芽。水底下没有空气，它喘不过气。'];
export function sproutSvg(i: number, w = 230) {
  const soil = ['#c9a878', '#7a5636', '#7a5636', '#7a5636'][i], up = i === 1 || i === 2, leaf = i === 1 ? '#6fae4a' : '#d8cf6a';
  return `<svg viewBox="0 0 160 120" width="${w}"><path d="M46 30 L54 108 H106 L114 30" fill="${i === 3 ? '#a9d4e2' : '#eef4f0'}" stroke="#4a5a60" stroke-width="3"/><path d="M${i === 3 ? '53 92 L54.6 106 H105.4 L107 92Z' : '50.5 72 L54.6 106 H105.4 L109.5 72Z'}" fill="${soil}"/>${i === 0 ? '<path d="M62 78 l8 10 l-5 9 M92 76 l-6 12 l8 8" stroke="#8a6a40" stroke-width="2" fill="none"/>' : ''}<ellipse cx="80" cy="${i === 3 ? 88 : 80}" rx="${i === 3 ? 11 : 8}" ry="${i === 3 ? 7 : 5.5}" fill="${i === 3 ? '#b9b48a' : '#8fae5a'}"/>${up ? `<path d="M80 78 C76 62 84 54 80 40 M80 84 q-4 8 2 14" stroke="${i === 1 ? '#cfe0a0' : '#eee6b0'}" stroke-width="4" fill="none"/><ellipse cx="70" cy="38" rx="11" ry="6" fill="${leaf}" transform="rotate(20 70 38)"/><ellipse cx="90" cy="38" rx="11" ry="6" fill="${leaf}" transform="rotate(-20 90 38)"/>` : ''}${i === 2 ? '<path d="M122 108 V52 a14 14 0 0 1 28 0 V108Z" fill="#2c3136"/>' : ''}${i === 3 ? '<circle cx="70" cy="50" r="2.5" fill="#fff"/><circle cx="92" cy="42" r="2" fill="#fff"/>' : ''}</svg>`;
}

interface Def { note: TestNote; name: string; ask: string; guess: string[]; tries: string[]; svg: (i: number, w?: number) => string; see: string[]; more: string; lead: string; concl: string[]; right: number; wrong: Record<number, string>; onTry?: (i: number) => void; done: () => void }
function run(P: Ch4Play, D: Def) {
  const N = D.note, n = D.tries.length;
  const guess = () => P.panel(`${D.name} · 1/4 猜一猜`, `<p>${D.ask}</p><p>${D.guess.map((g, i) => btn('g' + i, g)).join(' ')}</p>`, Object.fromEntries(D.guess.map((_, i) => ['g' + i, () => { N.guess = i; tryIt(null); }])));
  const tryIt = (now: number | null) => {
    if (now !== null) { if (!N.tried.includes(now)) N.tried.push(now); D.onTry?.(now); P.progress(); } const ok = N.tried.length >= n;
    P.panel(`${D.name} · 2/4 试一试`, (now === null ? `<p>${D.lead}</p>` : `<p style="text-align:center;margin:4px 0">${D.svg(now)}</p><p class="seen">${D.see[now]}</p>`) + D.tries.map((t, i) => `<p>${btn('t' + i, (N.tried.includes(i) ? '✓ ' : '') + t, i === now)}</p>`).join('') + `<p>${ok ? btn('next', '放在一起比一比 →') : `<span style="color:#8a7a5a">${D.more}</span>`}</p>`,
      { ...Object.fromEntries(D.tries.map((_, i) => ['t' + i, () => tryIt(i)])), next: compare });
  };
  const compare = () => P.panel(`${D.name} · 3/4 比一比`, `<div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center">${D.tries.map((t, i) => `<div style="text-align:center;font-size:13px;width:${n > 3 ? 122 : 165}px">${D.svg(i, n > 3 ? 118 : 160)}<br>${t}</div>`).join('')}</div><p>${btn('next', '我知道为什么了')}</p>`, { next: concl });
  const concl = () => P.panel(`${D.name} · 4/4 说结论`, '<p>哪句话说得对？</p>' + D.concl.map((t, i) => `<p>${btn('c' + i, t)}</p>`).join(''), Object.fromEntries(D.concl.map((_, i) => ['c' + i, () => { N.concl = i; if (i === D.right) { N.done = true; P.closePanel(); P.save(); P.progress(); D.done(); } else { P.err(); P.panel('我们再看一眼', `<p>${D.wrong[i]}</p><p>${btn('next', '再看一次')}</p>`, { next: compare }); } }])));
  guess();
}
export const levelTest = (P: Ch4Play, onTry: (i: number) => void, done: () => void) => run(P, { note: P.s.level, name: '水往哪边流', ask: '一根细高管，一个大宽盆，底下用软管连着，中间夹着夹子。细管里<b>水少，但是水面高</b>；大盆里<b>水多，但是水面低</b>。松开夹子，水往哪边流？',
  guess: LEVEL_GUESS, tries: LEVEL_TRY, svg: levelSvg, see: LEVEL_SEE, lead: '三种摆法都试一遍，每次松开夹子看水怎么走。红虚线是原来的水面。', more: '三种都要试一次，才好比较。', concl: LEVEL_CONCL, right: 1, wrong: { 0: '第一次，细管里的水比大盆少得多，可是水往哪边流了？', 2: '第一次，水是流进细管，还是从细管里流出来？' }, onTry, done });
export const sproutTest = (P: Ch4Play, onTry: (i: number) => void, done: () => void) => run(P, { note: P.s.sprout, name: '种子发芽要什么', ask: '四杯一样的豆子，放在一样暖和的地方。其中一杯<b>盖着黑罩子，一点光都没有</b>。你猜，它会不会发芽？',
  guess: SPROUT_GUESS, tries: SPROUT_TRY, svg: sproutSvg, see: SPROUT_SEE, lead: '催芽钟罩拨一圈，罩子里就过了三天。一杯一杯打开看。', more: '四杯都要看一看。', concl: SPROUT_CONCL, right: 2, wrong: { 0: '水最多的是第几杯？它发芽了吗？', 1: '看看盖黑罩子的那一杯，它发芽了吗？' }, onTry, done });
