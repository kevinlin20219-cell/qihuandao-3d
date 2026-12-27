// 第五章支线的面板：石头琴自由弹（六个键）、挑叶子做叶笛、笔记里的「樱花林的秘密」。
import { DEFS, note, seen } from '../ui2/chapter_ui';
import { pic } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import type { Side5Save } from './ch5_state';

export const FREE_KEYS = ['A', 'S', 'D', 'J', 'K', 'L'];
/** 三首曲子：每首把六块石头换成自己要用的六个音；n = 按顺序敲第几块；br = 在哪里换行 */
export const SONGS: { name: string; f: number[]; num: string[]; n: number[]; br: number }[] = [
  { name: '小星星', f: [523.25, 587.33, 659.25, 698.46, 783.99, 880], num: ['1', '2', '3', '4', '5', '6'], n: [0, 0, 4, 4, 5, 5, 4, 3, 3, 2, 2, 1, 1, 0], br: 7 },
  { name: '樱花', f: [261.63, 329.63, 349.23, 440, 493.88, 523.25], num: ['1', '3', '4', '6', '7', '1̇'], n: [3, 3, 4, 3, 3, 4, 3, 4, 5, 4, 3, 4, 3, 2], br: 6 },
  { name: '森林之歌', f: [329.63, 349.23, 440, 493.88, 523.25, 659.25], num: ['3', '4', '6', '7', '1̇', '3̇'], n: [5, 4, 3, 2, 3, 4, 2, 1, 0, 2, 3, 4, 5, 3, 4, 2], br: 9 },
];
const CSS = `<style>.c5free .sts{display:flex;gap:9px;align-items:flex-end;justify-content:center;margin:12px 0 4px}body.ui2 .qpanel .c5free button.c5st{flex:1;max-width:96px;min-width:0;min-height:0;padding:0 0 6px;display:flex;flex-direction:column;align-items:center;gap:11px;background:none!important;border:0;box-shadow:none!important;filter:none;transform:none}.c5free .c5st::before,.c5free .c5st::after{display:none}.c5free .c5st i{display:block;width:100%;border-radius:15px 13px 11px 14px;background:linear-gradient(#93a3a6,#6c7b7f 70%,#5a686c);border:3px solid #fffef8;box-shadow:0 5px 0 #4b575b,0 8px 9px rgba(70,40,50,.28);position:relative}.c5free .c5st i b{position:absolute;inset:auto 0 9px;font-weight:700;font-size:25px;line-height:1;font-style:normal;color:#fffef8;text-align:center}.c5free .c5st.next i{background:linear-gradient(#ffd96a,#ffc838 70%,#e2a400);box-shadow:0 5px 0 #b07c00,0 0 0 4px rgba(255,200,56,.4)}.c5free .c5st.next i b{color:#3c2700}.c5free .c5st.hit i{animation:c5hit .32s}@keyframes c5hit{30%{transform:translateY(5px);box-shadow:0 0 0 #4b575b,0 0 0 9px rgba(240,138,180,.55)}}.c5free .ln{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:8px 0}.c5free .c5n{width:31px;height:31px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:17px;line-height:1;font-style:normal;background:#e9d3a6;color:#46202f;box-shadow:inset 0 2px 3px rgba(80,50,20,.3)}.c5free .c5n.now{background:#ffc838;box-shadow:0 0 0 4px rgba(255,200,56,.45)}.c5free .c5n.ok{background:#2f7a40;color:#fff;box-shadow:none}.c5free .br{flex-basis:100%;height:0}</style>`;
/** 自由弹：k = -1 随便弹 */
export function songPanel(P: Ch5Play, k: number, forest: boolean, done: number[], on: { note(i: number): void; song(k: number): void; close(): void }) {
  const S = SONGS[Math.max(0, k)], H = [104, 96, 88, 80, 72, 64];
  P.panel('石头琴 · 随便弹', CSS + `<div class="c5free"><div class="row" style="margin:0 0 10px">${[['x', '随便弹', k < 0], ...SONGS.map((q, i) => ['g' + i, q.name + (done.includes(i) ? ' ✓' : ''), k === i])].map(([a, n, me], i) => (i === 3 && !forest ? '' : `<button data-a="${a}" class="${me ? 'on' : 'alt'}">${n}</button>`)).join('')}</div>`
    + (k < 0 ? '<p class="q">六块石头，想怎么弹都行。</p>' : `<p class="q">哪块变黄，就按它下面的键。</p><div class="ln">${S.n.map((n, i) => (i === S.br ? '<span class="br"></span>' : '') + `<i class="c5n${i ? '' : ' now'}">${S.num[n]}</i>`).join('')}</div>`)
    + `<div class="sts">${S.num.map((n, i) => `<button class="c5st${k >= 0 && S.n[0] === i ? ' next' : ''}" data-a="s${i}"><i style="height:${H[i]}px"><b>${n}</b></i><kbd>${FREE_KEYS[i]}</kbd></button>`).join('')}</div>${k < 0 ? seen(forest ? '大石头声音低，小石头声音高。' : '用音符石走出一首歌，这里就多一首。') : ''}</div><div class="row end"><button class="alt" data-a="close">先不弹了</button></div>`,
    { close: on.close, x: () => on.song(-1), ...Object.fromEntries(SONGS.map((_, i) => ['g' + i, () => on.song(i)])), ...Object.fromEntries(FREE_KEYS.map((_, i) => ['s' + i, () => on.note(i)])) });
}

// ---------- 挑叶子 ----------
const LEAF_N = ['干干的叶子', '又厚又硬的叶子', '又薄又软的叶子'], LEAF_SEE = ['沙——叶子碎了，吹不响。', '呼……吹不动，它一点也不抖。', '吱——！叶子抖得飞快，响了！'];
export function leafSvg(i: number, w = 120, blow = false) {
  const C = [['#b98a4a', '#7a5426'], ['#3f7a3a', '#235026'], ['#9fd05a', '#5a8f2c']][i];
  return `<svg viewBox="0 0 120 86" width="${w}">${DEFS}${blow && i === 2 ? '<g class="nf" fill="none" stroke="#f08ab4" stroke-width="4" stroke-linecap="round"><path d="M96 18q14 24 0 48M106 10q20 32 0 64"/></g>' : ''}<path d="M10 46C24 ${i === 1 ? 8 : 16} 66 ${i === 1 ? 4 : 14} 102 40 70 ${i === 1 ? 82 : 72} 26 ${i === 1 ? 82 : 70} 10 46z" fill="${C[0]}" stroke="${C[1]}" stroke-width="${i === 1 ? 6 : 3}" stroke-linejoin="round"/><path class="nf" d="M4 47C34 46 68 43 98 40M34 45l12-14M34 45l14 13M56 44l12-14M56 44l14 12" fill="none" stroke="${C[1]}" stroke-width="2.600" stroke-linecap="round"/>${i === 0 ? `<path class="nf" d="M44 20l8 9 7-6M62 68l6-10 8 6" fill="none" stroke="#fdefcd" stroke-width="5" stroke-linejoin="round"/>` : ''}</svg>`;
}
/** 三片叶子挨个吹：只有薄薄软软的会抖，抖了才有声音 */
export function fluteTest(P: Ch5Play, done: () => void) {
  const tried: number[] = []; const page = (say = '', i = -1) => P.panel('挑一片能吹响的叶子', `<p class="q">${i < 0 ? '哪一片叶子能吹响？' : '再挑一片试试。'}</p>${i >= 0 ? seen(say) : ''}<div class="cards" style="grid-template-columns:repeat(3,1fr)">${LEAF_N.map((n, k) => `<button data-a="l${k}" class="${tried.includes(k) ? 'tried' : ''}" ${tried.includes(k) ? 'disabled' : ''}><kbd class="kn">${k + 1}</kbd>${leafSvg(k)}<span>${n}</span></button>`).join('')}</div><div class="row end"><button class="alt" data-a="close">先不挑了</button></div>`,
    { close: () => P.closePanel(), ...Object.fromEntries(LEAF_N.map((_, k) => ['l' + k, () => { tried.push(k); if (k < 2) { P.snd.leaves(); page(LEAF_SEE[k], k); return; } P.snd.flute(1046.5); P.panel('挑一片能吹响的叶子', `<p class="q">响了！</p><div class="fig ask">${leafSvg(2, 230, true)}</div>${seen(LEAF_SEE[2])}<div class="row end"><button data-a="go">做成叶笛</button></div>`, { go: () => { P.closePanel(); done(); } }); }])) });
  page();
}

// ---------- 笔记：樱花林的秘密 ----------
const SHARD = (on: boolean) => `<svg viewBox="0 0 40 56" width="40"><path d="M20 3l14 20-14 30L6 23z" fill="${on ? '#7fe3d2' : 'none'}" stroke="${on ? '#1f8699' : '#b9a98c'}" stroke-width="3" stroke-linejoin="round" ${on ? '' : 'stroke-dasharray="5 4"'}/>${on ? '<path class="nf" d="M20 3v50M6 23h28" stroke="#d6fff6" stroke-width="2"/>' : ''}</svg>`;
const STONE = (i: number, on: boolean) => `<svg viewBox="0 0 44 44" width="${46 - i * 3}"><ellipse cx="22" cy="26" rx="19" ry="13" fill="${on ? '#8b9a9e' : 'none'}" stroke="${on ? '#5a686c' : '#b9a98c'}" stroke-width="3" ${on ? '' : 'stroke-dasharray="5 4"'}/>${on ? '<g class="nf" fill="#f59ab8"><circle cx="22" cy="20" r="3.4"/><circle cx="27" cy="24" r="3.4"/><circle cx="25" cy="29.500" r="3.4"/><circle cx="19" cy="29.500" r="3.4"/><circle cx="17" cy="24" r="3.4"/></g><circle class="nf" cx="22" cy="25.500" r="2.200" fill="#ffd34a"/>' : ''}</svg>`;
export function secrets(s: Side5Save) {
  const row = (L: string[]) => `<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:4px 0">${L.join('')}</div>`, where = ['开头的路边，有一条老树根。', '绕到小岛的镜子背后看看。', '大树后面，有一个窝。', '把音符石摆好，走出一首歌。'], k = [0, 1, 2, 3].find((i) => !s.shards.includes(i));
  return note('leaf', `岛之碎片 ${s.shards.length}/4`, row([0, 1, 2, 3].map((i) => SHARD(s.shards.includes(i)))) + (k === undefined ? '拼成了一片叶子。' : where[k])) + note('sound', `音符石 ${s.notes.length}/7`, row([0, 1, 2, 3, 4, 5, 6].map((i) => STONE(i, s.notes.includes(i)))) + (s.sang ? '走出了《森林之歌》。' : s.laid ? '从最大的石头，走到最小的。' : s.notes.length === 7 ? '摆到空地沙圈的小坑里。' : s.flute ? '吹叶笛，近处的石头会答应。' : '走近了，会听见它们在唱歌。'))
    + note('eye', '会唱歌的东西', `<div style="display:flex;gap:16px;flex-wrap:wrap">${s.flute ? `<span style="display:inline-flex;align-items:center;gap:6px">${leafSvg(2, 54)}叶笛</span>` : ''}${SONGS.map((q, i) => (s.songs.includes(i) ? `<span style="display:inline-flex;align-items:center;gap:6px">${pic('c5harp')}《${q.name}》</span>` : '')).join('')}${!s.flute && !s.songs.length ? '叶子能吹响。大树唱完歌，石头琴还能再弹。' : ''}</div>`);
}
