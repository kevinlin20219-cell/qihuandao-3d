// 四岛小图（第七章用，12-26 主对话做）：右上角一张小剪纸地图，看得出四座岛各缺什么、东西到了没有、哪座亮了、自己在哪座。
// 用法：isleMap({ at: 'glass', who: 'youyou', list: [{ id: 'glass', name: '小温室', need: '水', state: 0, got: false }, …] })；每帧调也行，内容没变就不动。
//   state 0 = 没修好，1 = 前一半做好了，2 = 全修好（岛变亮、桥上的灯亮一串）；got = 缺的东西到了（岛会跳一下）；
//   dim = 雾把灯吹暗了；hot = 三级提示时要孩子去的那座（圈会一跳一跳，旁边画出 G 键）。
// 离开这一段、离开章节：isleMap(null)。
import './ui2_isles.css';
import type { CharId } from '../data/characters';
import { ava, ico } from './ui2';

export type IsleKey = 'glass' | 'wheel' | 'cherry' | 'gear';
export interface IsleState { id: IsleKey; name: string; need: string; state: 0 | 1 | 2; got: boolean; dim?: boolean }
export interface IsleMap { at: IsleKey; who?: CharId; hot?: IsleKey | null; list: IsleState[] }

/** 岛在图上的位置和真的地图一样：往前走是上 */
const AT: Record<IsleKey, [number, number]> = { wheel: [68, 50], gear: [212, 50], glass: [68, 182], cherry: [212, 182] };
const K = 'stroke="#4a3216" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"';
const ROCK = 'M-41 3Q-36 14-23 15-17 27-3 27 10 29 18 16 35 14 41 3Z', TOP = 'M-42 2Q-40-8-20-9H20Q40-8 42 2 32 10 0 10-32 10-42 2Z';
/** 每座岛：[剪影（给白边和夜色用）, 岛面颜色, 岛上的东西, 亮灯时才有的光] */
const ART: Record<IsleKey, [string, string, string, string]> = {
  glass: ['M-23-3V-25L0-41 23-25V-3Z', '#6fae4a',
    `<path d="M-21-3V-24L0-38 21-24V-3Z" fill="#cfe9e4" ${K}/><path d="M-15-4c0-9 4-13 9-13 0 8-3 12-9 13zM-9-4c1-8 6-11 11-11-1 7-5 11-11 11zM8-4c0-8 4-11 9-11 0 7-3 10-9 11z" fill="#3c8d4c"/><path d="M-21-24H21M-7-3V-33M7-3V-33M-21-13H21" fill="none" stroke="#fffef8" stroke-width="2.6"/><path d="M-21-3V-24L0-38 21-24V-3Z" fill="none" ${K}/>`,
    '<path d="M-20-4V-23.500L0-37 20-23.500V-4Z" fill="#ffd94d" opacity=".5"/>'],
  wheel: ['M-7-3a18 18 0 1 1 6-10L5-26 19-38 34-26 31-3Z', '#f2f7fb',
    `<path d="M7-4V-23H30V-4Z" fill="#a86a35" ${K}/><path d="M2-21 18-37 35-21Q31-17 27-21 23-17 18-21 13-17 9-21 5-18 2-21Z" fill="#fff" ${K}/><rect x="14" y="-17" width="9" height="8" rx="1" fill="#3a2f28"/><circle cx="-15" cy="-13" r="14.500" fill="none" stroke="#7a4a1f" stroke-width="5"/><circle cx="-15" cy="-13" r="14.500" fill="none" stroke="#c98f4e" stroke-width="2.200"/><path d="M-15-27V1M-29-13H-1M-25-23-5-3M-5-23-25-3" stroke="#7a4a1f" stroke-width="2.600"/><circle cx="-15" cy="-13" r="3.600" fill="#c98f4e" ${K}/><path d="M-34 3Q-24-3-14 3T6 3" fill="none" stroke="#4aa3d8" stroke-width="4.500" stroke-linecap="round"/>`,
    '<rect x="14" y="-17" width="9" height="8" rx="1" fill="#ffd94d"/>'],
  cherry: ['M-10-4-12-14Q-28-14-26-26-22-40-6-38 6-46 16-36 30-34 27-21 24-12 10-14L8-4 34-9V4H-30V-9Z', '#8fbf5a',
    `<path d="M-5-3Q-1-12-5-19L1-22 3-18 9-23 12-20 4-12Q3-7 6-3Z" fill="#7a4a2c" ${K}/><path d="M-11-14Q-26-14-24-25-21-37-7-35 4-43 14-34 27-32 24-21 21-13 9-16-1-11-11-14Z" fill="#f290b2" ${K}/><g fill="#fbd3df"><circle cx="-13" cy="-25" r="4.500"/><circle cx="1" cy="-32" r="4.500"/><circle cx="14" cy="-26" r="4"/><circle cx="-1" cy="-21" r="3.500"/></g><g ${K}><path d="M-32 3v-8q4-4 8 0v8z" fill="#8f9aa0"/><path d="M-21 6v-8q4-4 8 0v8z" fill="#a9b3b8"/><path d="M22 4v-8q4-4 8 0v8z" fill="#8f9aa0"/></g>`,
    '<g fill="#ffe27a"><circle cx="-13" cy="-25" r="2.600"/><circle cx="1" cy="-32" r="2.600"/><circle cx="14" cy="-26" r="2.400"/><circle cx="-1" cy="-21" r="2.200"/></g>'],
  gear: ['M-24-3V-14Q-22-36 0-37 8-37 13-30A16.500 16.500 0 1 1 31-3Z', '#8d9c6a',
    `<path d="M-22-3V-13Q-20-34 0-34T22-13V-3Z" fill="#b3a88f" ${K}/><path d="M-20-16H-9M-14-25H-4M6-28h8M12-17h8" stroke="#8c816a" stroke-width="2" stroke-linecap="round"/><path d="M-9-3v-8q0-8 8-8t8 8v8z" fill="#3a2f28" ${K}/><g transform="translate(23 -17)"><path d="M-2.500-13h5l1 3.500 3.500 1.500 3-2 3.500 3.500-2 3 1.500 3.500 3.500 1v5l-3.500 1-1.500 3.500 2 3-3.500 3.500-3-2-3.500 1.500-1 3.500h-5l-1-3.500-3.500-1.500-3 2-3.500-3.500 2-3-1.500-3.500-3.500-1v-5l3.500-1 1.500-3.500-2-3 3.500-3.500 3 2 3.500-1.500z" transform="translate(0 -2.500) scale(.92)" fill="#e0a52a" ${K}/><circle r="4" fill="#8a5a00"/></g>`,
    '<path d="M-8-4v-7q0-7 7-7t7 7v7z" fill="#ffd94d"/>'],
};
/** 缺的东西：水、长藤、灯光、歌声。24×24 */
const NEED: Record<IsleKey, string> = {
  glass: '<path d="M12 2C17 9 20 12 20 16A8 7.500 0 0 1 4 16C4 12 7 9 12 2Z" fill="#3f9fd8" stroke="#17506f" stroke-width="1.800" stroke-linejoin="round"/><path d="M8 16q0 3 3 4" fill="none" stroke="#dff3ff" stroke-width="2" stroke-linecap="round"/>',
  wheel: '<path d="M4 21C2 13 9 13 11 9S10 2 17 3" fill="none" stroke="#24592f" stroke-width="3.600" stroke-linecap="round"/><path d="M11 10c4-3 8-2 11 1-4 3-8 3-11-1zM7 14c-1-4 0-7-4-9-2 4 0 8 4 9zM6 17c4-1 7 0 9 3-4 2-7 1-9-3z" fill="#5fa845" stroke="#24592f" stroke-width="1.400" stroke-linejoin="round"/>',
  cherry: '<path d="M2 9 10 6v12L2 15Z" fill="#8a5a00" stroke="#4d3200" stroke-width="1.500" stroke-linejoin="round"/><path d="M10 6 22 1v22L10 18Z" fill="#ffd23f" stroke="#a86f00" stroke-width="1.500" stroke-linejoin="round"/><path d="M13 12h6" stroke="#fff8d8" stroke-width="2.600" stroke-linecap="round"/>',
  gear: '<path d="M9 18V5l11-3v13" fill="none" stroke="#7a3d8c" stroke-width="2.800" stroke-linejoin="round"/><ellipse cx="6" cy="18.500" rx="4" ry="3.200" fill="#7a3d8c"/><ellipse cx="17" cy="15.500" rx="4" ry="3.200" fill="#7a3d8c"/>',
};
const isle = (k: IsleKey) => {
  const [sil, top, body, light] = ART[k], [x, y] = AT[k], all = `<path d="${sil}"/><path d="${ROCK}"/><path d="${TOP}"/>`;
  return `<g class="is" data-k="${k}" transform="translate(${x} ${y})"><ellipse class="halo" cy="-8" rx="62" ry="50" fill="url(#imHalo)"/><g class="bd"><g class="ring">${all}</g><g class="side" transform="translate(0 3.500)">${all}</g><g class="cut">${all}</g>`
    + `<path d="${ROCK}" fill="#94714a" ${K}/><path d="M-22 12q3 5 6 2M4 20q4 3 8-2M-6 14q1 5 5 6" fill="none" stroke="#6b4d2c" stroke-width="1.800" stroke-linecap="round"/><path d="${TOP}" fill="${top}" ${K}/>${body}<g class="lt">${light}</g><g class="dusk">${all}</g></g>`
    + `<g class="cld"><path d="M-36-12q-10-1-9-9t11-8q3-10 14-8 8-8 17-1 12-3 14 7 10 0 10 9t-11 9q-6 7-14 2-9 6-16 0-9 5-16-1z"/></g></g>`;
};
const TREE = [140, 114], bridge = (k: IsleKey) => {
  const [x, y] = AT[k], ax = TREE[0] + Math.sign(x - 140) * 15, ay = TREE[1] + (y > 114 ? 12 : -4), bx = x + Math.sign(140 - x) * 36, by = y + (y > 114 ? -2 : 8), mx = (ax + bx) / 2, my = (ay + by) / 2 + 9;
  const P = (t: number) => [(1 - t) ** 2 * ax + 2 * t * (1 - t) * mx + t * t * bx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * my + t * t * by];
  return `<g class="br" data-k="${k}"><path d="M${ax} ${ay}Q${mx} ${my} ${bx} ${by}"/>${[0.16, 0.5, 0.84].map((t, i) => { const [cx, cy] = P(t); return `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="3.400" style="transition-delay:${i * 0.18}s"/>`; }).join('')}</g>`;
};
const ORDER: IsleKey[] = ['wheel', 'gear', 'glass', 'cherry'];
const shell = () => `<svg viewBox="0 0 280 264" aria-hidden="true"><defs><radialGradient id="imHalo"><stop offset="0" stop-color="#fff0b0" stop-opacity=".95"/><stop offset=".45" stop-color="#ffcf4a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb52e" stop-opacity="0"/></radialGradient></defs>`
  + '<g fill="#fff7d6">' + [[20, 14], [118, 16], [152, 30], [262, 96], [14, 108], [126, 214], [160, 196], [268, 232], [140, 8], [10, 244]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${i % 3 ? 1.1 : 1.7}" opacity="${i % 2 ? 0.5 : 0.8}"/>`).join('') + '</g>'
  + ORDER.map(bridge).join('')
  + '<g class="tr" transform="translate(0 10)"><g class="g0"><path d="M132 124Q137 108 133 98H147Q143 108 148 124Q140 128 132 124Z"/><path d="M140 62Q165 62 168 82 170 100 150 102H130Q110 100 112 82 115 62 140 62Z"/></g><path d="M133 123Q138 108 134 97H146Q142 108 147 123 140 126 133 123Z" fill="#8a5526"/><path class="cr" d="M140 65Q162 65 165 82 166 98 149 99H131Q114 98 115 82 118 65 140 65Z"/><path class="c2" d="M126 82q6-9 14-8M146 90q8-1 10-9M130 92q4 3 9 1" fill="none" stroke-width="3" stroke-linecap="round"/></g>'
  + ORDER.map(isle).join('') + '</svg>'
  + ORDER.map((k) => `<div class="im-t" data-k="${k}" style="left:${(AT[k][0] / 2.8).toFixed(2)}%;top:${((AT[k][1] + 30) / 2.64).toFixed(2)}%"><b></b><span class="nd"></span></div><i class="im-g" data-k="${k}" style="left:${((AT[k][0] + 34) / 2.8).toFixed(2)}%;top:${((AT[k][1] - 38) / 2.64).toFixed(2)}%"><kbd>G</kbd></i>`).join('') + '<i class="im-me"></i>';

let el: HTMLElement | null = null, last = ''; const seen: Partial<Record<IsleKey, string>> = {};
const pop = (n: Element | null, c: string) => { if (!n) return; n.classList.remove(c); void (n as HTMLElement).getBoundingClientRect(); n.classList.add(c); };
export function isleMap(m: IsleMap | null) {
  if (!m) { el?.remove(); el = null; last = ''; for (const k of ORDER) delete seen[k]; return; }
  const sig = JSON.stringify(m); if (sig === last && el) return; const first = !el; last = sig;
  if (!el) { el = document.createElement('div'); el.id = 'isles'; el.className = 'st'; el.innerHTML = shell(); document.body.appendChild(el); }
  for (const q of m.list) {
    const g = el.querySelector(`.is[data-k="${q.id}"]`) as SVGGElement, t = el.querySelector(`.im-t[data-k="${q.id}"]`) as HTMLElement, lit = q.state === 2 && !q.dim;
    const cls = (n: Element, c: string, on: boolean) => n.classList.toggle(c, on);
    cls(g, 'lit', lit); cls(g, 'mid', !lit && !q.dim && (q.state === 1 || q.got)); cls(g, 'dim', !!q.dim); cls(g, 'at', q.id === m.at); cls(g, 'hot', q.id === m.hot);
    cls(el.querySelector(`.br[data-k="${q.id}"]`)!, 'lit', lit); cls(el.querySelector(`.im-g[data-k="${q.id}"]`)!, 'on', q.id === m.hot && q.id !== m.at);
    const mode = q.dim ? 'dim' : q.state === 2 ? 'lit' : q.got ? 'got' : 'miss', word = { dim: '灯灭了', lit: '亮了', got: `${q.need}到了`, miss: `缺${q.need}` }[mode];
    if (seen[q.id] !== mode) {
      const was = seen[q.id]; seen[q.id] = mode; t.dataset.m = mode; t.querySelector('b')!.textContent = q.name;
      t.querySelector('.nd')!.innerHTML = (mode === 'lit' ? ico('check') : mode === 'dim' ? '' : `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${NEED[q.id]}</svg>`) + word;
      if (!first && was) { pop(g, mode === 'dim' ? 'shk' : 'hop'); pop(t.querySelector('.nd'), 'in'); }
    }
  }
  const me = el.querySelector('.im-me') as HTMLElement, [x, y] = AT[m.at], key = `${m.at}|${m.who ?? ''}`;
  if (me.dataset.k !== key) { me.dataset.k = key; me.innerHTML = m.who ? ava(m.who) : ''; me.style.left = `${((x - 44) / 2.8).toFixed(2)}%`; me.style.top = `${((y - 30) / 2.64).toFixed(2)}%`; if (!first) pop(me, 'in'); }
  const n = m.list.filter((q) => q.state === 2 && !q.dim).length; (el.querySelector('.tr') as SVGGElement).style.setProperty('--n', String(n));
  el.setAttribute('role', 'img'); el.setAttribute('aria-label', m.list.map((q) => `${q.name}${q.dim ? '灯灭了' : q.state === 2 ? '亮了' : q.got ? `${q.need}到了` : `缺${q.need}`}`).join('，'));
}
