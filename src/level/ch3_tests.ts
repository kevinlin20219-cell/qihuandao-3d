// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：船怎样坐才稳（只比左右两边谁重）。实验二：灯怎样照得更远（灯和位置不变，只换灯后面的东西）。
import type { Ch3Play } from './chapter3_play';
import { CHARS, type CharId } from '../data/characters';
import { quiz, DEFS } from '../ui2/chapter_ui';
import { avaUrl } from '../ui2/ui2';

/** 船尾看过去的小船模型：左右小人越重越往哪边歪 */
/** 一个木头小人：越重越高越宽，头是他的头像。y = 脚的高度 */
function doll(x: number, kg: number, n: string, foot = 70) { const id = (Object.keys(CHARS) as CharId[]).find((k) => CHARS[k].name === n)!, h = 8 + kg * 0.42, w = 9 + kg * 0.36, r = 12.5, y = foot - h - r + 3; const c = '#' + CHARS[id].body.toString(16).padStart(6, '0'), t = foot - h, a = w / 2;
  return `<path d="M${x - a} ${foot}V${t + 7}Q${x - a} ${t} ${x - a + 7} ${t}H${x + a - 7}Q${x + a} ${t} ${x + a} ${t + 7}V${foot}Z" fill="${c}" stroke="#14342a" stroke-opacity=".45" stroke-width="1.300"/><path class="nf" d="M${x - a + 1} ${foot}V${t + 8}Q${x - a + 1} ${t + 1} ${x - a + 7} ${t + 1}H${x}V${foot}Z" fill="#fff" opacity=".22"/><path class="nf" d="M${x} ${t + 3}V${foot}" stroke="#14342a" stroke-opacity=".4" stroke-width="1.200"/><path d="M${x - a - 2.5} ${t + 8}v${Math.max(5, h * 0.42)}M${x + a + 2.5} ${t + 8}v${Math.max(5, h * 0.42)}" stroke="${c}" stroke-width="5" stroke-linecap="round"/><circle cx="${x}" cy="${y}" r="${r + 1.6}" fill="#fffef8"/><svg x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" viewBox="0 0 40 40"><defs><clipPath id="hd40"><circle cx="20" cy="20" r="20"/></clipPath></defs><image href="${avaUrl(id)}" width="40" height="40" clip-path="url(#hd40)"/></svg>`; }
/** 从船尾看过去：左右小人越重越往哪边歪（两边写着「左」「右」，中间的人坐在中线上） */
export function boatSvg(l: [string, number] | null, r: [string, number] | null, mid: string[], w = 250) {
  const d = (l?.[1] ?? 0) - (r?.[1] ?? 0), a = Math.max(-16, Math.min(16, -d * (Math.abs(d) <= 9 ? 0.25 : 0.75)));
  return `<svg viewBox="0 0 220 128" width="${w}">${DEFS}<rect x="0" y="92" width="220" height="36" rx="8" fill="url(#wtr)"/><g transform="rotate(${a} 110 92)">${mid.map((n, i) => doll(mid.length > 1 ? 93 + i * 34 : 110, CHARS[(Object.keys(CHARS) as CharId[]).find((k) => CHARS[k].name === n)!].weight, n, 78)).join('')}${l ? doll(46, l[1], l[0], 78) : ''}${r ? doll(174, r[1], r[0], 78) : ''}<path d="M20 74h180c0 22-26 40-90 40S20 96 20 74z" fill="#a87a48" stroke="#6a4a28" stroke-width="2.500"/><path class="nf" d="M24 85h172M32 97h156M50 107h120" stroke="#6a4a28" stroke-opacity=".38" stroke-width="1.600"/><path d="M16 73h188" stroke="#c99a5e" stroke-width="5" stroke-linecap="round"/><path class="nf" d="M110 80v32" stroke="#d9b07a" stroke-width="2.500" stroke-dasharray="5 4"/><text x="46" y="95" font-size="15" font-weight="700" text-anchor="middle" fill="#fff" stroke="#6a4a28" stroke-width="3" paint-order="stroke">左</text><text x="174" y="95" font-size="15" font-weight="700" text-anchor="middle" fill="#fff" stroke="#6a4a28" stroke-width="3" paint-order="stroke">右</text></g></svg>`;
}
const LAY = [
  { t: '汤团坐左边，派派坐右边', l: ['汤团', 45], r: ['派派', 27], m: ['涵涵', '甲寻'], see: '船往左边歪了一大截！' },
  { t: '派派坐左边，汤团坐右边', l: ['派派', 27], r: ['汤团', 45], m: ['涵涵', '甲寻'], see: '这次往右边歪了一大截！' },
  { t: '汤团坐中间，涵涵和派派坐两边', l: ['涵涵', 35], r: ['派派', 27], m: ['汤团', '甲寻'], see: '船几乎是平的，稳稳的。' },
] as const;
export const balanceSvg = (i: number, w = 230) => { const L = LAY[i]; return boatSvg(L.l as unknown as [string, number], L.r as unknown as [string, number], [...L.m], w); };
export const BALANCE_GUESS = ['左边', '右边', '中间'], BALANCE_CONCL = ['坐得越靠边，船越稳', '两边差不多重，船就稳', '重的人坐哪里都一样'];
export const BALANCE_TRY = LAY.map((x) => x.t);

export const BEAM_SAY = ['什么都不放，照得最远', '放平镜子，照得最远', '放弯的反光碗，照得最远'];
export const BACKS = ['什么都不放', '平镜子', '弯的反光碗'], BEAM_CONCL = ['灯后面放什么都一样远', '反光碗把光收成一束，照得最远', '镜子越平，照得越远'];
const BEAM_SEE = ['光往四处散开，只照到最近的木牌。', '光被挡回来一些，照到了中间的木牌。', '光收成一束，最远的木牌也亮了！'];
/** 光怎么走：什么都不放 = 往四面八方散开；平镜子 = 往后跑的光挡回来，前面亮一些，可还是散的；反光碗 = 收成和碗一样宽、不散开的一束 */
export function beamSvg(i: number, w = 300) {
  const n = [1, 2, 3][i], rays = (list: number[], len: number) => list.map((g) => { const a = (g * Math.PI) / 180; return `M${46 + Math.cos(a) * 13} ${48 + Math.sin(a) * 13}L${46 + Math.cos(a) * len} ${48 + Math.sin(a) * len}`; }).join('');
  const art = i === 0 ? `<circle class="nf" cx="46" cy="48" r="44" fill="#ffe08a" opacity=".28"/><circle class="nf" cx="46" cy="48" r="28" fill="#ffe9a4" opacity=".35"/><path class="nf" d="${rays([0, 45, 90, 135, 180, 225, 270, 315], 40)}" stroke="#ffe08a" stroke-width="3" stroke-linecap="round"/>`
    : i === 1 ? `<path class="nf" d="M46 48L184 6V90Z" fill="url(#bem)" opacity=".5"/><path class="nf" d="${rays([-17, -6, 6, 17], 128)}" stroke="#ffe08a" stroke-width="2.500" stroke-linecap="round" opacity=".8"/><rect x="24" y="20" width="6" height="56" rx="2" fill="#cfe6ee"/>`
      : '<path class="nf" d="M34 20H252V76H34Q22 48 34 20z" fill="url(#bem)" opacity=".34"/><path class="nf" d="M32 27H252V69H32Q24 48 32 27z" fill="url(#bem)" opacity=".62"/><path class="nf" d="M52 34H236M56 48H246M52 62H236" stroke="#fffbe6" stroke-width="2.500" stroke-linecap="round" opacity=".8"/><path d="M46 14Q8 48 46 82" fill="none" stroke="#cfe6ee" stroke-width="7" stroke-linecap="round"/>';
  return `<svg viewBox="0 0 260 112" width="${w}">${DEFS}<rect width="260" height="112" rx="8" fill="#1c2f4c"/>${art}<circle cx="46" cy="48" r="8" fill="#fff4c0"/>${[84, 156, 228].map((x, k) => `<rect x="${x}" y="33" width="11" height="30" rx="2" fill="${k < n ? '#ffe9a0' : '#5b6d86'}" stroke="${k < n ? '#fff' : 'none'}" stroke-width="2"/><text x="${x + 5}" y="104" font-size="15" text-anchor="middle" fill="#dfe8f4">${['近', '中', '远'][k]}</text>`).join('')}</svg>`;
}

/** 猜之前看的图：四个小人从重到轻；一盏灯和三块还没亮的木牌 */
const balanceAsk = `<svg viewBox="0 0 220 66">${(['汤团', '涵涵', '甲寻', '派派'] as const).map((n, i) => doll(38 + i * 48, [45, 35, 31, 27][i], n, 62)).join('')}<path d="M8 63H212" stroke="#8a5526" stroke-width="3" stroke-linecap="round"/></svg>`;
const beamAsk = `<svg viewBox="0 0 260 76"><rect width="260" height="76" rx="8" fill="#1c2f4c"/><rect x="12" y="16" width="12" height="44" rx="4" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="4 4"/><circle cx="44" cy="38" r="9" fill="#ffd873"/>${[95, 160, 228].map((x, k) => `<rect x="${x}" y="22" width="10" height="26" rx="2" fill="#5b6d86"/><text x="${x + 5}" y="66" font-size="13" text-anchor="middle" fill="#dfe8f4">${['近', '中', '远'][k]}</text>`).join('')}</svg>`;
export function balanceTest(P: Ch3Play, done: () => void) {
  quiz(P, { note: P.s.balance, name: '小船模型', kind: 'water', ask: '汤团最重，派派最轻。汤团坐在哪里，船最稳？', pic: balanceAsk, guess: BALANCE_GUESS, lead: '一个一个试，看船往哪边歪。', tries: ['汤团坐左边', '汤团坐右边', '汤团坐中间'], svg: (i) => balanceSvg(i), see: LAY.map((x) => x.see), min: 2, enough: (t) => t.includes(2) && (t.includes(0) || t.includes(1)), more: '边上和中间，都要试',
    compare: '哪一次船更平？汤团坐在哪里？', concl: BALANCE_CONCL, right: 1, wrong: { 0: '汤团坐到边上的时候，船往哪边歪？', 2: '汤团坐边上和坐中间，船一样平吗？' }, done });
}
export function beamTest(P: Ch3Play, onTry: (i: number) => void, done: () => void) {
  quiz(P, { note: P.s.beam, name: '让灯照得更远', kind: 'water', ask: '灯后面放什么，能照到最远的木牌？', pic: beamAsk, guess: BACKS, lead: '灯不动，只换灯后面的东西。', tries: BACKS, svg: (i) => beamSvg(i, 230), see: BEAM_SEE, min: 3, enough: () => true, more: '三种都试一次', compare: '哪一次，最远的木牌也亮了？', concl: BEAM_CONCL, right: 1, wrong: { 0: '看看木牌：每次亮的块数一样多吗？', 2: '平镜子照到了哪一块？反光碗呢？' }, onTry, done });
}
