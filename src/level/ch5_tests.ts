// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：竹管长短和声音高低（一样粗、一样用力吹，只有长短不同）。实验二：鼓面上的花瓣（敲轻、敲重、敲完按住）。
import type { Ch5Play } from './chapter5_play';
import { DEFS, quiz } from '../ui2/chapter_ui';

const PETAL = (x: number, y: number, r = 0) => `<ellipse cx="${x}" cy="${y}" rx="6" ry="4" fill="#f59ab8" stroke="#c25a80" stroke-width="1" transform="rotate(${r} ${x} ${y})"/>`;
export const PITCH_TRY = ['最长的', '不长不短的', '最短的'], PITCH_GUESS = ['最长的那根', '不长不短的那根', '最短的那根'], PITCH_CONCL = ['管子越短，声音越高', '管子越长，声音越高', '管子越长，声音越响'];
const PITCH_SEE = ['呜——声音很低。花瓣圈隔得远。', '呜——声音不高也不低。', '呜！声音很高。花瓣圈挨得近。'];
/** 一根竹管和它荡出来的花瓣圈：越短圈越小越密 */
export function pitchSvg(i: number, w = 230) {
  const L = [112, 84, 56][i], n = [2, 3, 5][i], gap = [38, 24, 13][i], y = 72;
  return `<svg viewBox="0 0 240 144" width="${w}">${DEFS}<rect x="${64 - 13}" y="${132 - L}" width="26" height="${L}" rx="6" fill="#a9c06a" stroke="#6b7f3a" stroke-width="4"/><path d="M52 ${132 - L * 0.5}h24" stroke="#6b7f3a" stroke-width="3"/><ellipse cx="64" cy="${133 - L}" rx="11" ry="4" fill="#4d5c28"/><g class="nf" fill="none" stroke="#f08ab4" stroke-width="5" stroke-linecap="round">${Array.from({ length: n }, (_, k) => { const r = 26 + k * gap; return `<path d="M${98 + r * 0.55} ${y - r * 0.72}A${r} ${r} 0 0 1 ${98 + r * 0.55} ${y + r * 0.72}" opacity="${1 - k * 0.13}"/>`; }).join('')}</g><path d="M22 ${128 - L} q12 -14 26 -4" fill="none" stroke="#8fb6c4" stroke-width="4" stroke-linecap="round"/></svg>`;
}
const pitchAsk = `<svg viewBox="0 0 260 140">${[112, 84, 56].map((L, i) => `<rect x="${44 + i * 74}" y="${128 - L}" width="26" height="${L}" rx="6" fill="#a9c06a" stroke="#6b7f3a" stroke-width="4"/><ellipse cx="${57 + i * 74}" cy="${129 - L}" rx="11" ry="4" fill="#4d5c28"/>`).join('')}<path d="M24 131H236" stroke="#8a5a38" stroke-width="7" stroke-linecap="round"/></svg>`;
export const pitchTest = (P: Ch5Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.pitch, name: '竹管长短', ask: '三根竹管一样粗。吹一下，哪根的声音最高？', pic: pitchAsk, guess: PITCH_GUESS, tries: PITCH_TRY, svg: (i) => pitchSvg(i), see: PITCH_SEE, lead: '用一样的力气，一根一根吹。', min: 3, enough: () => true, more: '三根都吹一次', compare: '花瓣圈有什么不一样？哪根声音最高？', concl: PITCH_CONCL, right: 0, wrong: { 1: '最长的那根，声音是高还是低？', 2: '用的力气一样。变的是声音高低，还是声音大小？' }, onTry, done });

export const SKIN_TRY = ['轻轻敲', '用力敲', '敲完按住'], SKIN_GUESS = ['马上停了', '还是一样响', '变得更响'], SKIN_CONCL = ['鼓面在动才有声音，不动就停了', '鼓面上有花瓣，鼓才会响', '敲得越用力，声音越高'];
const SKIN_SEE = ['咚。花瓣跳得低，声音小。', '咚！！花瓣跳得高，声音大。', '咚——停。花瓣不跳了，声音也没了。'];
/** 鼓面和跳起来的花瓣；按住时画一只手 */
export function skinSvg(i: number, w = 230) {
  const h = [16, 46, 0][i], X = [70, 92, 116, 140, 162];
  return `<svg viewBox="0 0 232 144" width="${w}">${DEFS}<path d="M46 84v34c0 12 32 20 70 20s70-8 70-20V84z" fill="#b5493a" stroke="#7a2c20" stroke-width="4"/><ellipse cx="116" cy="84" rx="70" ry="19" fill="#f3e3c0" stroke="#7a2c20" stroke-width="4"/>${i < 2 ? `<g class="nf" fill="none" stroke="#c9a56a" stroke-width="3" stroke-linecap="round"><path d="M62 ${84 - 4 - i * 3}q27 ${-6 - i * 8} 54 0t54 0"/></g>` : ''}${X.map((x, k) => PETAL(x, 80 - h * (0.6 + ((k * 37) % 40) / 100) + (i === 2 ? (k % 2) * 6 : 0), i === 2 ? 0 : k * 40)).join('')}${i === 2 ? '<path d="M96 42c0-7 9-7 9 0v18-24c0-7 10-7 10 0v22-25c0-7 10-7 10 0v26-19c0-7 9-7 9 0v30c0 14-8 20-20 20s-19-6-24-16l-9-17c-3-7 6-10 10-4l5 7z" fill="#f0cda6" stroke="#a87848" stroke-width="3" stroke-linejoin="round"/>' : `<path d="M196 ${18 - i * 6}L142 ${64 - i * 2}" stroke="#8a5a38" stroke-width="8" stroke-linecap="round"/><circle cx="142" cy="${64 - i * 2}" r="7" fill="#a5764a"/>`}</svg>`;
}
export const skinTest = (P: Ch5Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.skin, name: '鼓面上的花瓣', ask: '敲一下鼓，马上用手按住鼓面。声音会怎样？', pic: skinSvg(1, 230), guess: SKIN_GUESS, tries: SKIN_TRY, svg: (i) => skinSvg(i), see: SKIN_SEE, lead: '鼓面上撒一把花瓣，看它们怎么跳。', min: 3, enough: () => true, more: '三种都试一次', compare: '花瓣不跳的时候，还有声音吗？', concl: SKIN_CONCL, right: 0, wrong: { 1: '手按住的时候，花瓣还在。鼓响了吗？', 2: '用力敲，是变响了，还是变高了？' }, onTry, done });
