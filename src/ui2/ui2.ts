/// <reference types="vite/client" />
// 界面与文字标准 v1：剪纸贴纸风。body.ui2 打开时生效，ui.ts 里各方法先问 v2 再画。
// 图标全部自己画（不用表情符号：不同电脑画出来不一样）；头像从游戏里的正式模型拍下来（tools/ui/ava.py）。
import './ui2.css';
import './ui2_depth.css';
import './ui2_theme.css';
import { CHARS, CharId } from '../data/characters';

const AVA = import.meta.glob('./ava/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
const esc = (t: string) => t.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]!));
const hex = (id: CharId) => '#' + CHARS[id].body.toString(16).padStart(6, '0');

/** 头像图片的地址（画在 SVG 里用） */
export const avaUrl = (id: CharId) => AVA[`./ava/${id}.webp`] ?? '';
export const ava = (id: CharId, tag = 'span') => { const u = AVA[`./ava/${id}.webp`]; return `<${tag} class="ava" role="img" aria-label="${CHARS[id].name}" style="--who:${hex(id)}${u ? `;background-image:url(${u})` : ''}"></${tag}>`; };
/** 文字里写 [E] 就画成键帽，*派派* 就加粗 */
/** 对话按标点切成小段，换行只在标点后面，不把词拆开 */
export const segs = (t: string) => t.split(/(?<=[，。！？；：、]|——|……)(?![，。！？；：、」』）])/).map((x) => `<i>${rich(x).replace(/按(住?) ?([A-Z]|\d)(?![\w.])/g, '按$1<kbd>$2</kbd>')}</i>`).join(''); // 台词里的「按 E」画成键帽，原文一个字不动（配音按原文对应）
export const rich = (t: string) => esc(t).replace(/\[([^\]]{1,8})\]/g, '<kbd>$1</kbd>').replace(/\*([^*]+)\*/g, '<b>$1</b>');

// ---------- 图标（24×24，两色平涂） ----------
const I: Record<string, string> = {
  leaf: '<path d="M4 20C3 9 9 3 21 3c0 12-6 18-15 17z" fill="currentColor"/><path d="M4 21C8 15 12 11 17 7" stroke="var(--id,#fffef8)" stroke-width="1.8" fill="none" stroke-linecap="round"/>',
  check: '<path d="M4.5 12.8l5 5L19.5 6.6" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
  book: '<path d="M4 4.5C4 3.7 4.7 3 5.5 3H18c1.1 0 2 .9 2 2v14c0 1.1-.9 2-2 2H6.500A2.5 2.5 0 0 1 4 18.500z" fill="currentColor"/><path d="M6.6 17.200H20v1.900H6.600a.95.95 0 0 1 0-1.900z" fill="var(--id,#fffef8)"/><path d="M8.5 7.500h7M8.5 11h5" stroke="var(--id,#fffef8)" stroke-width="1.9" stroke-linecap="round"/>',
  bulb: '<path d="M12 2.500a7 7 0 0 0-4.2 12.600c.8.6 1.2 1.3 1.2 2.200h6c0-.9.4-1.6 1.2-2.200A7 7 0 0 0 12 2.500z" fill="currentColor"/><path d="M9.3 19.300h5.400M10.3 21.700h3.4" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/><path d="M9.3 9.800a2.8 2.8 0 0 1 2.5-2.9" stroke="var(--id,#fffef8)" stroke-width="1.7" fill="none" stroke-linecap="round"/>',
  menu: '<path d="M4.500 6.500h15M4.500 12h15M4.500 17.500h15" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" fill="none"/>',
  skip: '<path d="M4 5.200v13.600c0 .8.9 1.3 1.6.8L12 15v3.800c0 .8.9 1.3 1.6.8l8-6.800c.5-.4.5-1.2 0-1.600l-8-6.800c-.7-.5-1.6 0-1.6.8V9L5.6 4.400C4.9 3.9 4 4.4 4 5.200z" fill="currentColor"/>',
  sound: '<path d="M3 9.500v5c0 .6.4 1 1 1h3.200l4.6 4c.6.6 1.7.1 1.7-.8V5.300c0-.9-1.1-1.4-1.7-.8l-4.6 4H4c-.6 0-1 .4-1 1z" fill="currentColor"/><path d="M16.4 9a4.3 4.3 0 0 1 0 6M18.9 6.400a8 8 0 0 1 0 11.2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
  mute: '<path d="M3 9.500v5c0 .6.4 1 1 1h3.200l4.6 4c.6.6 1.7.1 1.7-.8V5.300c0-.9-1.1-1.4-1.7-.8l-4.6 4H4c-.6 0-1 .4-1 1z" fill="currentColor"/><path d="M16.5 9.500l5 5M21.5 9.500l-5 5" stroke="#e8512b" stroke-width="2.4" stroke-linecap="round"/>',
  eye: '<path d="M1.8 12C4.5 7.3 8 5 12 5s7.5 2.3 10.2 7C19.5 16.7 16 19 12 19S4.5 16.7 1.8 12z" fill="currentColor"/><circle cx="12" cy="12" r="4.1" fill="var(--id,#fffef8)"/><circle cx="12" cy="12" r="2.1" fill="currentColor"/>',
  think: '<path d="M12 3c5.2 0 9 3 9 7s-3.8 7-9 7c-.8 0-1.6-.1-2.3-.2L5.5 20c-.5.3-1-.1-.9-.6l.6-4C3.8 14 3 12.1 3 10c0-4 3.8-7 9-7z" fill="currentColor"/><circle cx="8" cy="10" r="1.4" fill="var(--id,#fffef8)"/><circle cx="12" cy="10" r="1.4" fill="var(--id,#fffef8)"/><circle cx="16" cy="10" r="1.4" fill="var(--id,#fffef8)"/>',
  star: '<path d="M12 2.500l2.8 6 6.5.8-4.8 4.5 1.3 6.500L12 17.100l-5.8 3.2 1.3-6.500L2.7 9.300l6.5-.8z" fill="currentColor"/>',
  man: '<circle cx="12" cy="8.500" r="4.200" fill="currentColor"/><path d="M3.500 21c.6-5 4-7 8.500-7s7.900 2 8.500 7z" fill="currentColor"/>',
  gear: '<path d="M10.200 2h3.600l.6 2.900 1.900.8 2.500-1.600 2.500 2.500-1.600 2.500.8 1.900 2.900.6v3.600l-2.900.6-.8 1.900 1.600 2.500-2.500 2.500-2.500-1.600-1.900.8-.6 2.900h-3.600l-.6-2.900-1.900-.8-2.500 1.600-2.500-2.500 1.600-2.500-.8-1.900L1 14.200v-3.600l2.900-.6.8-1.900-1.600-2.500 2.500-2.500 2.500 1.600 1.900-.8z" fill="currentColor"/><circle cx="12" cy="12.200" r="3.600" fill="var(--id,#fffef8)"/>',
  drop: '<path d="M12 2.500c3.8 4.6 6.5 8 6.5 11.600a6.5 6.5 0 0 1-13 0C5.5 10.5 8.2 7.1 12 2.500z" fill="currentColor"/><path d="M8.8 14.500a3.3 3.3 0 0 0 2.6 3" stroke="var(--id,#fffef8)" stroke-width="1.8" fill="none" stroke-linecap="round"/>',
};
export const ico = (n: string) => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${I[n] ?? ''}</svg>`;

// 物品小图（48×40）：背包和实验里用同一张
const log = (x: number, y: number, s: number, a: string, b: string, c: string) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M7 9h30c3.5 0 6 4 6 9s-2.5 9-6 9H7z" fill="${a}"/><path d="M14 13.500h17M20 18.500h16M13 23h12" stroke="${b}" stroke-width="1.7" stroke-linecap="round"/><ellipse cx="7.5" cy="18" rx="5" ry="9" fill="${c}"/><ellipse cx="7.5" cy="18" rx="2.2" ry="4.3" fill="none" stroke="${b}" stroke-width="1.5"/></g>`;
const DROPS = (x: number, y: number) => `<path d="M${x} ${y}c2 2.7 3.2 4.3 3.2 6a3.2 3.2 0 0 1-6.4 0c0-1.7 1.2-3.3 3.2-6z" fill="#2f9fc0" stroke="#fffef8" stroke-width="1.2"/>`;
const PIC: Record<string, string> = {
  dry: log(1, 2, 1, '#c98f4e', '#8a5526', '#f0cd93'),
  soaked: log(1, 2, 1, '#6d5239', '#3d2b1c', '#a08360') + DROPS(17, 26) + DROPS(29, 28) + DROPS(39, 25),
  slab: '<path d="M5 13l5-4h29l5 4-3 5H9z" fill="#b8bfc0"/><path d="M5 13l4 5h32l3-5v11l-4 5H9l-4-5z" fill="#8a9497"/><path d="M14 22h9M29 25h7" stroke="#667073" stroke-width="1.7" stroke-linecap="round"/>',
  rope: '<path d="M24 5c10 0 17 5.5 17 14S34 34 24 34 7 28 7 19 14 5 24 5z" fill="none" stroke="#7d5a24" stroke-width="8"/><path d="M24 5c10 0 17 5.5 17 14S34 34 24 34 7 28 7 19 14 5 24 5z" fill="none" stroke="#d3a14f" stroke-width="5.5" stroke-dasharray="4 2.2"/><path d="M34 30c4 2 7 3 11 2" fill="none" stroke="#7d5a24" stroke-width="5" stroke-linecap="round"/>',
  oar: '<path d="M8 34L31 13" stroke="#8a5526" stroke-width="5" stroke-linecap="round"/><path d="M29 16c-1-6 4-12 12-13 1.5 8-3 14-10 15z" fill="#c98f4e" stroke="#8a5526" stroke-width="1.6" stroke-linejoin="round"/><path d="M33 13l5-6" stroke="#8a5526" stroke-width="1.5" stroke-linecap="round"/>',
  raft: '<path d="M4 22h40l-4 8H8z" fill="#c98f4e"/><path d="M4 22h40l-1.3 2.700H5.400z" fill="#e3b679"/><path d="M13 22l1.5 8M23 22v8M33 22l-1.5 8" stroke="#8a5526" stroke-width="1.7"/><path d="M23 21V5" stroke="#8a5526" stroke-width="2.4" stroke-linecap="round"/><path d="M25 6c6 1.5 10 5 11.5 11H25z" fill="#e8512b"/><path d="M3 33c4 0 4 2.5 8 2.500S15 33 19 33s4 2.5 8 2.5 4-2.5 8-2.5 4 2.5 8 2.5" fill="none" stroke="#2f9fc0" stroke-width="2.2" stroke-linecap="round"/>',
  stones: '<path d="M2 33c5 0 5 3 10 3s5-3 10-3 5 3 10 3 5-3 10-3" fill="none" stroke="#2f9fc0" stroke-width="2.4" stroke-linecap="round"/><path d="M3 29c0-6 4-9 8-9s8 3 8 9z" fill="#8f9a9c"/><path d="M17 24c0-6 4-10 9-10s9 4 9 10z" fill="#a9b2b4"/><path d="M31 18c0-5 3-8 7-8s7 3 7 8z" fill="#8f9a9c"/>',
  turtle: '<path d="M8 28C8 16 15 9 24 9s16 7 16 19z" fill="#7a6a45"/><path d="M12 20c3-7 7-9 12-9s9 2 12 9c-4-3-7-2-9 0-3-3-6-2-8 0-2-2-5-2-7 0z" fill="#5f9a3a"/><path d="M37 21c1-5 9-5 9 1 0 4-3 6-8 6z" fill="#a08a5c"/><circle cx="42" cy="21" r="1.3" fill="#14342a"/><path d="M11 28h7v6c0 1-7 1-7 0zM30 28h7v6c0 1-7 1-7 0z" fill="#a08a5c"/>',
  leaf: '<path d="M8 36C5 16 17 5 41 5c0 22-12 33-33 31z" fill="#3c8d4c"/>',
  // 第三章
  lily: '<path d="M2 33c5 0 5 3 10 3s5-3 10-3 5 3 10 3 5-3 10-3" fill="none" stroke="#2f9fc0" stroke-width="2.4" stroke-linecap="round"/><path d="M4 27c0-5 6-8 13-8s13 3 13 8c0 2-6 4-13 4S4 29 4 27z" fill="#3c8d4c"/><path d="M17 27l12-5-8-3z" fill="#fdefcd"/><path d="M22 17c0-4 5-7 11-7s11 3 11 7c0 2-5 4-11 4s-11-2-11-4z" fill="#6fae4a"/><path d="M33 17l10-4-6-3z" fill="#fdefcd"/>',
  boat: '<path d="M4 21h40c-2 8-7 12-12 12H16C10 33 6 29 4 21z" fill="#c98f4e"/><path d="M4 21h40l-1 4H5z" fill="#e3b679"/><circle cx="16" cy="13" r="5" fill="#f0cd93"/><circle cx="31" cy="13" r="5" fill="#f0cd93"/><path d="M10 21c0-4 3-5 6-5s6 1 6 5zM25 21c0-4 3-5 6-5s6 1 6 5z" fill="#2f7a40"/><path d="M3 35c4 0 4 2.500 8 2.500S15 35 19 35s4 2.500 8 2.500 4-2.500 8-2.500 4 2.500 8 2.500" fill="none" stroke="#2f9fc0" stroke-width="2.2" stroke-linecap="round"/>',
  tower: '<path d="M18 16h12l3 21H15z" fill="#fffaf0" stroke="#8f8660" stroke-width="1.5"/><path d="M17.300 22h13.400l.9 6H16.400z" fill="#e8512b"/><path d="M18 9h12v7H18z" fill="#ffd873" stroke="#8a5a00" stroke-width="1.5"/><path d="M24 2l8 7H16z" fill="#cb3c18"/><path d="M14 11L3 7v9zM34 11l11-4v9z" fill="#ffc838" opacity=".85"/>',
  slamp: '<path d="M24 3l12 9H12z" fill="#7c8a8c"/><path d="M15 13h18v12H15z" fill="#ffd873" stroke="#5f6c70" stroke-width="2"/><path d="M24 13v12" stroke="#5f6c70" stroke-width="2"/><path d="M19 26h10v6h6v5H13v-5h6z" fill="#8f9a9c"/>',
  gem: '<path d="M14 6h20l9 11-19 20L5 17z" fill="#5cc3d6"/><path d="M14 6l4 11 6 20L5 17z" fill="#8fdbe6"/><path d="M34 6l-4 11-6 20 19-20z" fill="#2f9fc0"/><path d="M14 6h20l-4 11H18z" fill="#c8f0f4"/>',
  wreck: '<path d="M5 20l34 6c-3 7-9 9-15 8L11 32C7 29 5 25 5 20z" fill="#7a5d42"/><path d="M20 22L25 4l12 9-13 4" fill="#e9dfc4" stroke="#7a5d42" stroke-width="2" stroke-linejoin="round"/><path d="M3 35c4 0 4 2.500 8 2.500S15 35 19 35s4 2.500 8 2.500 4-2.500 8-2.500 4 2.500 8 2.500" fill="none" stroke="#2f9fc0" stroke-width="2.2" stroke-linecap="round"/>',
  star: '<path d="M24 3l5.600 12 13 1.600-9.600 9 2.600 13L24 32l-11.600 6.600 2.600-13-9.600-9 13-1.600z" fill="#ffc838" stroke="#b97a00" stroke-width="2" stroke-linejoin="round"/>',
  // 第四章
  brush: '<path d="M6 35L30 13" stroke="#5f6c70" stroke-width="6" stroke-linecap="round"/><path d="M6 35L30 13" stroke="#b8bfc0" stroke-width="3" stroke-linecap="round"/><path d="M27 10l9 9 7-9-7-7z" fill="#ffc838" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M34 2l3-1M39 5l4-2M43 10l4-1" stroke="#8a5a00" stroke-width="2.500" stroke-linecap="round"/>',
  head: '<path d="M10 20h28v10H10z" fill="#ffc838" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M13 20V8M19 20V6M25 20V6M31 20V6M36 20V8" stroke="#8a5526" stroke-width="3.500" stroke-linecap="round"/><path d="M20 30h8v6h-8z" fill="#8f9a9c"/>',
  pipe: '<path d="M6 33L42 7" stroke="#5f6c70" stroke-width="9" stroke-linecap="round"/><path d="M6 33L42 7" stroke="#b8bfc0" stroke-width="5.500" stroke-linecap="round"/><path d="M13 26l22-16" stroke="#eef3f3" stroke-width="1.800" stroke-linecap="round"/>',
  seed: '<path d="M24 4c11 5 14 14 12 22-2 7-7 10-12 10s-10-3-12-10C10 18 13 9 24 4z" fill="#a0672f"/><path d="M19 14c-3 4-4 9-3 13" stroke="#d9a562" stroke-width="3" fill="none" stroke-linecap="round"/>',
  sprout: '<path d="M13 25h22l-3 12H16z" fill="#c8693a"/><path d="M11 21h26v6H11z" fill="#dd8148"/><path d="M24 21V11" stroke="#2f7a40" stroke-width="3" stroke-linecap="round"/><path d="M24 13C14 13 11 8 10 3c8-1 14 2 14 10zM24 11c0-6 4-9 12-9 0 7-5 10-12 9z" fill="#6fae4a"/>',
  valve: '<circle cx="24" cy="20" r="14" fill="none" stroke="#8a5a00" stroke-width="7"/><circle cx="24" cy="20" r="14" fill="none" stroke="#ffc838" stroke-width="4"/><path d="M24 7v26M11 20h26" stroke="#8a5a00" stroke-width="5"/><path d="M24 7v26M11 20h26" stroke="#ffc838" stroke-width="2.500"/><circle cx="24" cy="20" r="4.500" fill="#cb3c18"/>',
  robot: '<path d="M10 14h28v19c0 3-2 4-4 4H14c-2 0-4-1-4-4z" fill="#8fb5a0" stroke="#3d5247" stroke-width="2"/><circle cx="18" cy="22" r="4" fill="#fffef8"/><circle cx="30" cy="22" r="4" fill="#fffef8"/><circle cx="18" cy="22" r="1.800" fill="#14342a"/><circle cx="30" cy="22" r="1.800" fill="#14342a"/><path d="M18 30c3 2.500 9 2.500 12 0" stroke="#3d5247" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M24 14V8" stroke="#3d5247" stroke-width="2.500"/><path d="M24 8c-6 0-8-3-9-6 6 0 9 2 9 6zM24 8c0-4 3-6 9-6-1 3-3 6-9 6z" fill="#6fae4a"/>',
};
/** 各章自己的物品小图：[名字] = 48×40 的 svg 内容 */
export const addPic = (o: Record<string, string>) => { Object.assign(PIC, o); };
export const pic = (n: string) => `<svg class="ico" viewBox="0 0 48 40" aria-hidden="true">${PIC[n] ?? PIC.leaf}</svg>`;

// ---------- 开关与大小 ----------
let ready = false;
function fit() { const u = Math.max(0.86, Math.min(1.6, Math.min(innerWidth / 1280, innerHeight / 760))); document.body.style.setProperty('--u', u.toFixed(3)); }
/** 真的按键盘时，屏幕上画着同一个键的键帽跟着沉下去 */
const CAP: Record<string, string> = { Space: '空格', Enter: '回车', NumpadEnter: '回车', ShiftLeft: 'Shift', ShiftRight: 'Shift', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→' };
const cap = (e: KeyboardEvent, on: boolean) => { if (on && e.repeat) return; const n = CAP[e.code] ?? e.code.replace(/^(Key|Digit|Numpad)/, ''); document.querySelectorAll('kbd').forEach((k) => { if (k.textContent === n) k.classList.toggle('dn', on); else if (!on && e.code.startsWith('Shift')) k.classList.remove('dn'); }); };
let capOn = false;
const capUp = () => document.querySelectorAll('kbd.dn').forEach((k) => k.classList.remove('dn'));
export function theme(on: boolean) {
  if (on && !capOn) { capOn = true; addEventListener('keydown', (e) => cap(e, true), true); addEventListener('keyup', (e) => cap(e, false), true); addEventListener('blur', capUp); }
  document.body.classList.toggle('ui2', on);
  if (!on) return; fit();
  if (!ready) { ready = true; addEventListener('resize', fit); }
}
/** 字体到了再继续（画布上的字要等它），最多等 4 秒 */
export const fontReady = () => Promise.race([Promise.all([document.fonts.load('700 20px "QHD Round"', '三二一'), document.fonts.load('400 20px "QHD Round"', '三二一')]).then(() => true, () => false), new Promise<boolean>((r) => setTimeout(() => r(false), 4000))]);

// ---------- 左上任务卡 ----------
export interface Task { title: string; tip?: string; list?: { done: boolean; who?: CharId; text: string }[]; n?: [number, number, string]; /** 另一小队在干什么：那边是谁、在做什么 */ side?: { at: string; who: CharId[]; text: string } }
export function taskHtml(t: Task) {
  const L = t.list ?? [], all = L.length > 1 && L.every((l) => l.done), some = L.some((q) => q.who);
  return `<div class="tk">${ico('leaf')}${esc(t.title)}</div>`
    + (t.tip ? `<div class="tp">${rich(t.tip)}</div>` : '')   // 现在做什么：放在标题下面，最大
    + (all ? `<div class="ls all"><div class="ok">${L.filter((l) => l.who).map((l) => ava(l.who!)).join('')}<span>${L.length} 件都做好了</span><i class="bx">${ico('check')}</i></div></div>`
      : L.length ? `<div class="ls">${L.map((l) => `<div class="${l.done ? 'ok' : ''}">${l.who ? ava(l.who) : some ? `<i class="nob">${ico('man')}</i>` : ''}<span>${rich(l.text)}</span><i class="bx">${l.done ? ico('check') : ''}</i></div>`).join('')}</div>` : '')
    + (t.n ? `<div class="pg">${esc(t.n[2])}${Array.from({ length: t.n[1] }, (_, i) => `<i class="${i < t.n![0] ? 'on' : ''}"></i>`).join('')}${t.n[0]}/${t.n[1]}</div>` : '')
    + (t.side ? `<div class="sd2"><span>${esc(t.side.at)}</span>${t.side.who.map((id) => ava(id)).join('')}<em>${rich(t.side.text)}</em></div>` : '');
}
export function party(el: HTMLElement, squad: CharId[], active: CharId) {
  el.innerHTML = squad.map((id, i) => `<div class="pm${id === active ? ' on' : ''}"><span class="nm">${CHARS[id].name}${id === active ? `<small>${DO_NOW[id] ?? DO[id] ?? CHARS[id].skill}</small>` : ''}</span>${ava(id)}${squad.length > 1 ? `<span class="kn">${i + 1}</span>` : ''}</div>`).join('');
}
export function bagHtml(items: { icon: string; name: string; img?: string; pic?: string; n?: number }[]) {
  return items.slice(0, 6).map((it) => `<div class="st it">${it.img ? `<img src="${it.img}" alt="">` : pic(it.pic ?? 'leaf')}${it.name}${it.n ? `<span class="n">${it.n}</span>` : ''}</div>`).join('');
}
/** 要换谁：右上角那个头像跳一跳（n = 键号，0 = 没有） */
export function want(n: number) { document.querySelectorAll('#party .pm').forEach((e, i) => { const on = i === n - 1; if (e.classList.contains('want') !== on) e.classList.toggle('want', on); }); }
/** 左下按键条：同一张纸上排开；数字键一颗一颗画，要按哪颗只亮哪颗 */
// 走、跑、跳会了就收起来（用过 5 秒后），只留当下有用的键；按 H 再展开 8 秒
const BASIC: Record<string, string> = { KeyW: 'W A S D', KeyA: 'W A S D', KeyS: 'W A S D', KeyD: 'W A S D', ShiftLeft: 'Shift', ShiftRight: 'Shift', Space: '空格' }, learnt: Record<string, number> = {}; let showAll = 0;
if (typeof addEventListener === 'function') addEventListener('keydown', (e) => { if (e.repeat) return; if (e.code === 'KeyH') showAll = performance.now() + 8000; const b = BASIC[e.code]; if (b) learnt[b] ??= performance.now(); }, true);
const known = (k: string) => learnt[k] !== undefined && performance.now() - learnt[k] > 5000 && performance.now() > showAll;
export const keysHtml = (list: [string, string, string?][]) => list.filter(([k]) => !known(k)).map(([k, n, hot]) => { const ks = /^[\d ]+$/.test(k) || k.includes(' ') ? k.split(' ') : [k]; return `<span class="${hot ? 'main' : ''}">${ks.map((x) => `<kbd class="${hot && (hot === x || !/^\d$/.test(hot)) ? 'h' : ''}">${x}</kbd>`).join('')}${n}</span>`; }).join('');
/** 孩子看得懂的本领说法（只在界面上用） */
const DO: Partial<Record<CharId, string>> = { tangtuan: '力气大', hanhan: '喊口令', paipai: '放大镜', youyou: '看地图', beibei: '摸一摸', oudi: '踢足球', jiaxun: '找路', jiashuo: '修东西' };
/** 某一章里本领换了说法（例如第五章涵涵敲大鼓）：进章时写上，离开时删掉 */
export const DO_NOW: Partial<Record<CharId, string>> = {};
/** 右下角的圆按钮 */
export const toolInner = (icon: string, label: string, key = '') => `<span class="c">${ico(icon)}${key ? `<kbd>${key}</kbd>` : ''}</span><span class="l">${label}</span>`;
/** 右下角「菜单」、结算页「回到地图」：点了由 main.ts 统一接（data-h），各章不用写 */
export const menuTool = () => tool('data-h="menu" title="存档、回到地图"', 'menu', '菜单', 'Esc');
export const MAP_BTN = '<button class="alt" data-h="map">回到地图</button>';
export const tool = (attr: string, icon: string, label: string, key = '') => `<button class="tb" ${attr}>${toolInner(icon, label, key)}</button>`;

/** 限时条：头像 + 要做的事 + 还剩几秒 */
export function hold(who: CharId | null, text: string | null, frac: number, sec: number) {
  let el = document.getElementById('hold2');
  if (!el) { if (!text) return; el = document.createElement('div'); el.id = 'hold2'; el.className = 'st'; el.innerHTML = '<span class="a"></span><div class="m"><div class="t"></div><div class="bar"><i></i></div></div><div class="s"></div>'; document.body.appendChild(el); }
  el.classList.toggle('on', !!text); if (!text || sec >= 0) nowPop(''); if (!text) return;
  const a = el.querySelector('.a') as HTMLElement, k = who ?? ''; if (a.dataset.k !== k) { a.dataset.k = k; a.innerHTML = who ? ava(who) : ''; }
  const set = (q: string, v: string) => { const e = el!.querySelector(q) as HTMLElement; if (e.textContent !== v) e.textContent = v; };
  set('.t', text); if (sec >= 0) { el.classList.remove('gg', 'now', 'rest'); const n = el.querySelector('.s') as HTMLElement, h = `${sec}<small>秒</small>`; if (n.dataset.h !== h) { n.dataset.h = h; n.innerHTML = h; } } (el.querySelector('.bar i') as HTMLElement).style.width = Math.round(Math.max(0, Math.min(1, frac)) * 100) + '%'; el.classList.toggle('last', sec >= 0 && sec <= 3);
}

/** 进度条：抬东西、压泵、哼歌……没有秒数。key 画在右边；now = 就是现在按（整条变红） */
export function gauge(who: CharId | null, text: string | null, frac: number, key = '', now = false) {
  hold(who, text, frac, -1); const el = document.getElementById('hold2'); if (!el || !text) return; el.classList.add('gg'); el.classList.remove('rest'); el.classList.toggle('now', now);
  const s = el.querySelector('.s') as HTMLElement, h = key ? `<kbd>${key}</kbd>` : ''; if (s.dataset.h !== h) { s.dataset.h = h; s.innerHTML = h; }
  nowPop(now ? key : '');
}
/** 「就是现在」：画面正上方弹出一张红色小爆炸贴，中间一个大键帽在按；和喊口令的「1」是同一种东西 */
function nowPop(key: string) {
  let el = document.getElementById('nowk'); if (!key) { el?.classList.remove('on'); return; } if (el?.classList.contains('on') && el.dataset.k === key) return;
  if (!el) { el = document.createElement('div'); el.id = 'nowk'; el.setAttribute('aria-hidden', 'true'); document.body.appendChild(el); }
  el.dataset.k = key; el.innerHTML = `<svg class="burst" viewBox="0 0 200 200">${LAYERS(SHAPE[2])}</svg><kbd>${key}</kbd>`; el.classList.add('on'); hit(el);
}

// ---------- 喊口令 ----------
// 喊的人在左下，喊出来的字从他嘴边炸开：一声比一声大（绿 → 黄 → 红）；下面一根节拍绳，绳子走到哪、什么时候按键，一眼看得见。
/** 剪刀剪出来的爆炸形：n 个角，长短不一（固定的，不随机），朝右上喊出去的方向更长；soft 越大角越圆 */
function burst(n: number, r0: number, r1: number, seed: number, soft: number) {
  const P: [number, number][] = []; let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 5; i++) rnd();
  for (let i = 0; i < n * 2; i++) { const a = ((i + (rnd() - 0.5) * 0.42) / (n * 2)) * Math.PI * 2 - Math.PI / 2, k = 1 + 0.13 * Math.cos(a + 0.75), r = (i % 2 ? r0 * (0.94 + rnd() * 0.1) : r1 * (0.8 + rnd() * 0.26)) * k; P.push([100 + Math.cos(a) * r, 100 + Math.sin(a) * r]); }
  let d = ''; for (let i = 0; i < P.length; i++) { const [x, y] = P[i], [px, py] = P[(i + P.length - 1) % P.length], [nx, ny] = P[(i + 1) % P.length], k = i % 2 ? 0.4 : soft; d += `${i ? 'L' : 'M'}${(x + (px - x) * k).toFixed(1)} ${(y + (py - y) * k).toFixed(1)}Q${x.toFixed(1)} ${y.toFixed(1)} ${(x + (nx - x) * k).toFixed(1)} ${(y + (ny - y) * k).toFixed(1)}`; } return d + 'Z';
}
const SHAPE = [burst(8, 64, 83, 11, 0.42), burst(10, 66, 95, 29, 0.2), burst(12, 68, 112, 47, 0.09)];
/** 一层层叠起来的爆炸贴：影子、后面一张、厚边、白卡、彩纸的边、彩纸、中间亮的 */
const LAYERS = (d: string) => `<g class="lay">${([['sh', 'translate(3 21)'], ['b2k', 'translate(6 -3) rotate(15 100 100)'], ...[1, 2, 3, 4, 5].map((k) => [`ex e${k}`, `translate(0 ${(13 - k * 2.3).toFixed(1)})`]), ['bk', ''], ['f2', 'translate(7.5 11) scale(.925)'], ['fr', 'translate(7.5 6) scale(.925)'], ['in', 'translate(29 25) scale(.72)']] as string[][]).map(([c, t]) => `<path class="${c}" transform="${t}" d="${d}"/>`).join('')}</g>`;
/** 喊声边上飞出来的小纸条 */
const SLIVER = [[-62, 104], [-28, 116], [8, 112], [-98, 108], [38, 106], [-128, 104]].map(([a, r], i) => { const c = Math.cos((a * Math.PI) / 180), s = Math.sin((a * Math.PI) / 180), L = 20 + (i % 3) * 7, w = 4.2 + (i % 2) * 1.4, x = 100 + c * r * 1.1, y = 100 + s * r * 1.1; return `<path class="sv v${i}" d="M${(x - s * w).toFixed(1)} ${(y + c * w).toFixed(1)}L${(x + s * w).toFixed(1)} ${(y - c * w).toFixed(1)}L${(x + c * L).toFixed(1)} ${(y + s * L).toFixed(1)}Z"/>`; }).join('');
export interface Shout { who: CharId; words: string[]; step: number; win: number; key?: string; tip: string; now: string; to?: CharId; low?: boolean; /** 没对上以后要按哪个键重来；不写 = 自己会重来 */ again?: string }
let hide = 0;
function cdEl(o: Shout) {
  let el = document.getElementById('cd'); const sig = [o.who, o.words.join(), o.key, o.to].join('|');
  if (!el) { el = document.createElement('div'); el.id = 'cd'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
  if (el.dataset.sig !== sig) {
    el.dataset.sig = sig; const w = o.words.map((x) => x.replace(/[—！!]/g, ''));
    el.innerHTML = `<div class="stage"><svg class="burst" viewBox="0 0 200 200">${SLIVER}${LAYERS('')}</svg><div class="num"></div>`
      + `<div class="who">${ava(o.who)}<svg viewBox="0 0 60 60"><path d="M12 30A22 22 0 0 1 30 48"/><path d="M14 10A42 42 0 0 1 50 46"/></svg></div>`
      + `<div class="conf">${[[-150, -70, -160], [-95, -130, 120], [-20, -150, 200], [70, -140, -140], [140, -80, 180], [165, 10, -200], [-165, 20, 140]].map(([x, y, r], i) => `<i style="--x:${x}px;--y:${y}px;--r:${r}deg;background:${['#ffc838', '#3c8d4c', '#e8512b'][i % 3]}"></i>`).join('')}</div></div>`
      + `<div class="track">${w.map((t, i) => `${i ? `<span class="rp r${i}"><i></i></span>` : ''}<span class="st s${i}${t.length > 1 ? ' w2' : ''}">${t}</span>`).join('')}<div class="key">${o.key ? `<span class="kw"><kbd>${o.key}</kbd><svg class="ring" viewBox="0 0 70 70"><rect class="bg" x="4" y="4" width="62" height="62" rx="19"/><rect x="4" y="4" width="62" height="62" rx="19" pathLength="100"/></svg></span>` : o.to ? ava(o.to) : ''}<span class="tx"></span></div><i class="run"><b></b></i></div>`;
  }
  return el;
}
const hit = (el: Element | null) => { if (!el) return; el.classList.remove('hit'); void (el as HTMLElement).getBoundingClientRect(); el.classList.add('hit'); };
function face(el: HTMLElement, b: number, text: string) {
  const d = SHAPE[b], n = el.querySelector('.num') as HTMLElement; el.querySelectorAll('.burst .lay path').forEach((p) => p.setAttribute('d', d));
  n.textContent = text; n.dataset.t = text; n.style.setProperty('--ns', text === '再来' ? '64px' : text.length > 1 ? '76px' : ['112px', '126px', '140px'][b]); hit(n); hit(el.querySelector('.burst'));
}
/** 喊第 beat 声（0、1、2） */
let again = '';
export function shout(o: Shout, beat: number) {
  const el = cdEl(o); again = o.again ?? ''; clearTimeout(hide); el.classList.remove('b0', 'b1', 'b2', 'ok', 'miss'); const low = !!o.low || innerHeight < 640; el.classList.toggle('low', low); document.body.classList.toggle('cdlow', low); el.classList.add('on', 'b' + beat);
  el.style.setProperty('--win', o.win + 's');
  face(el, beat, o.words[beat].replace(/[—！!]/g, '')); hit(el.querySelector('.who'));
  el.querySelectorAll('.track .st').forEach((s, i) => s.classList.toggle('lit', i <= beat));
  el.querySelectorAll('.track .rp i').forEach((r, i) => { const h = r as HTMLElement; h.style.transition = 'none'; h.style.transform = `scaleX(${i < beat ? 1 : 0})`; if (i === beat) { void h.getBoundingClientRect(); h.style.transition = `transform ${o.step}s linear`; h.style.transform = 'scaleX(1)'; } });
  (el.querySelector('.key .tx') as HTMLElement).innerHTML = rich(beat === 2 ? o.now : o.tip);
  // 小叶子顺着绳子走：这一拍从这一站匀速走到下一站，到站弹一下
  const run = el.querySelector('.run') as HTMLElement, st = [...el.querySelectorAll<HTMLElement>('.track .st')], at = (i: number) => st[i].offsetLeft + st[i].offsetWidth / 2;
  run.style.transition = 'none'; run.style.left = at(beat) + 'px'; hit(run); if (beat < 2) { void run.getBoundingClientRect(); run.style.transition = `left ${o.step}s linear`; run.style.left = at(beat + 1) + 'px'; }
  const ring = el.querySelector('.ring'); if (ring) { ring.classList.remove('go'); if (beat === 2) { void ring.getBoundingClientRect(); ring.classList.add('go'); } }
}
export function shoutEnd(r?: 'ok' | 'miss') {
  const el = document.getElementById('cd'); if (!el || !el.classList.contains('on')) return; clearTimeout(hide);
  if (!r) { el.classList.remove('on'); document.body.classList.remove('cdlow'); return; }
  el.classList.remove('b0', 'b1', 'b2'); el.classList.add(r); el.querySelector('.ring')?.classList.remove('go');
  face(el, r === 'ok' ? 2 : 1, r === 'ok' ? '好!' : '再来'); (el.querySelector('.key .tx') as HTMLElement).innerHTML = r === 'ok' ? '大家一起！' : again ? `没关系，按<kbd>${again}</kbd>再来` : '没关系，再来一次';
  hide = window.setTimeout(() => { el.classList.remove('on'); document.body.classList.remove('cdlow'); }, r === 'ok' ? 950 : 1300);
}

// ---------- 面板（实验、笔记、结算）：各章共用 ----------
// 标题写成「实验名 · 2/4 这一步」会拆成：小字实验名 + 大标题 + 圆点进度。
// 键盘也能玩：数字选、回车确定（拦在游戏前面，免得按 1 换了人）。
export type PanelActs = Record<string, (el: HTMLElement) => void>;
let cur: HTMLDivElement | null = null;
const panelKey = (e: KeyboardEvent) => {
  const el = cur; if (!el) return; const d = /^(?:Digit|Numpad)([1-9])$/.exec(e.code);
  if (d) { const b = el.querySelectorAll<HTMLElement>('.pick,.cards button,button.opt,.ask button')[+d[1] - 1]; if (!b) return; e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat) b.click(); }
  else if (e.code === 'Enter' || e.code === 'NumpadEnter') { const f = document.activeElement as HTMLElement | null, b = f && f.tagName === 'BUTTON' && el.contains(f) ? f : el.querySelector<HTMLElement>('.row button:not(.alt):not(.on):not(:disabled)'); if (!b) return; e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat) b.click(); }
  else if (e.code === 'Escape') { /* 面板开着时按 Esc：有「合上、先不、再想想」就按它，不在面板背后弹暂停页 */ e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat) [...el.querySelectorAll<HTMLButtonElement>('.row button')].find((b) => !b.disabled && /^(合上|关上|先不|再想想)/.test(b.textContent ?? ''))?.click(); }
};
export function openPanel(id: string, title: string, html: string, acts: PanelActs, kind: 'leaf' | 'water' | 'fine' = 'leaf') {
  let el = cur;
  if (!el) {
    if (!document.getElementById('qdim')) { const dm = document.createElement('div'); dm.id = 'qdim'; document.body.appendChild(dm); }
    el = cur = document.createElement('div'); el.id = id; el.setAttribute('role', 'dialog'); el.addEventListener('mousedown', (e) => e.stopPropagation());
    document.body.appendChild(el); document.body.classList.add('panel'); addEventListener('keydown', panelKey, true);
  }
  el.className = 'qpanel ' + kind; const m = /^(.+?) · (\d)\/(\d) (.+)$/.exec(title); el.setAttribute('aria-label', title);
  el.style.setProperty('--hc', kind === 'water' ? 'var(--hw)' : kind === 'fine' ? 'var(--sun2)' : 'var(--acc)'); el.style.setProperty('--ht', kind === 'fine' ? '#3c2700' : '#fff');
  el.innerHTML = `<div class="hd"><div>${m ? `<small>${m[1]}</small>` : ''}<h3>${m ? m[4] : title}</h3></div>${m ? `<div class="pp">${Array.from({ length: +m[3] }, (_, i) => `<i class="${i < +m[2] ? 'on' : ''}"></i>`).join('')}</div>` : ''}</div><div class="bd">${html}</div>`;
  const main = el.querySelector('.row button:not(.alt):not(.on):not(:disabled)'); if (main) main.insertAdjacentHTML('beforeend', '<kbd class="en">回车</kbd>');
  el.onclick = (e) => { const b = (e.target as HTMLElement).closest('button') as HTMLButtonElement | null; if (!b || b.disabled) return; e.stopPropagation(); acts[b.dataset.a || '']?.(el!); };
  return el;
}
export function closePanel() { removeEventListener('keydown', panelKey, true); cur?.remove(); cur = null; document.body.classList.remove('panel'); }
export const option = (a: string, no: number, text: string) => `<button class="opt" data-a="${a}"><kbd>${no}</kbd>${text}</button>`;
/** 结算页：全队头像（拿到光之叶的亮起来）+ 做成的三件事 */
export function finale(say: string, squad: CharId[], lit: CharId[], done: [string, string][], small: string, mark: 'leaf' | 'badge' = 'leaf') {
  const col = ['#ffc838', '#2f7a40', '#e8512b', '#7fb24a', '#1f8699', '#f08ab4'];
  // 彩纸：近的大、远的小，从横幅两头喷出来，落到面板外面
  const bit = (i: number) => { const L = i % 2 ? -1 : 1, z = i % 3, x = L * (((i * 97) % 250) - 190), y = -120 + ((i * 61) % 430), k = [1.25, 0.9, 0.62][z]; return `<i class="z${z}${i % 4 === 3 ? ' sq' : ''}${Math.abs(x) > 60 && x * L < 0 && i % 3 !== 1 ? ' st' : ''}" style="background:var(--c${i % 6},${col[i % 6]});--x:${x}px;--y:${y}px;--s:${k};--r:${L * (140 + i * 37)}deg;animation-delay:${(0.25 + (i % 7) * 0.05).toFixed(2)}s"></i>`; };
  return `<div class="fin"><div class="rain l">${Array.from({ length: 34 }, (_, i) => bit(i * 2)).join('')}</div><div class="rain r">${Array.from({ length: 34 }, (_, i) => bit(i * 2 + 1)).join('')}</div>`
    + `<p class="q">${say}</p><div class="five${squad.length > 5 ? ' n' + squad.length : ''}">${squad.map((id, i) => `<div style="--i:${i}" class="${lit.includes(id) ? 'lit' : ''}">${lit.includes(id) ? (mark === 'badge' ? `<i class="lf bg">${ico('gear')}</i>` : '<i class="lf"></i>') : ''}${ava(id)}${CHARS[id].name}</div>`).join('')}</div>`
    + `<div class="bdg">${done.map(([p, n], i) => `<div style="--i:${i};--a:${[-3, 2, -2][i % 3]}deg">${pic(p)}${n}</div>`).join('')}</div><p class="sm">${small}</p></div>`;
}

/** 齿轮的图形（24×24），画地图时用 */
export const GEAR = I.gear;
