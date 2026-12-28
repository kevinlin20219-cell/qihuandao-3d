// L4 后半：大树下。涵涵不安排，大家自己说会什么 → 看四块路牌，挑两个人 → 雾打了个大哈欠，把四组吹到四座岛上。
import type { CharId } from '../data/characters';
import { CHARS } from '../data/characters';
import { ava, pic, type Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, FRONT, ISLE_NAME, ISLES, SIGN, TEAM, type IsleId, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { STAND } from './ch7_teams';

const SHOW: Record<IsleId, string[]> = { glass: ['c7atlas', 'c7ball'], wheel: ['c7fist', 'c7way'], cherry: ['c7glass', 'c7note'], gear: ['c7hole', 'c7drum'] };
const SAY: [CharId, string, number][] = [['tangtuan', '我力气大！', 1.4], ['jiaxun', '我会看路。', 1.4], ['paipai', '很小的东西，我也看得见。', 2.2], ['beibei', '很轻的声音，我听得见。', 2.2], ['youyou', '我会查书。', 1.4], ['oudi', '我会踢球！', 1.4], ['jiashuo', '我钻得进小小的洞。', 2], ['hanhan', '我会敲鼓，会喊口令。', 2.2]];
/** 面板里的大头像 */
export const face = (id: CharId, px = 54) => ava(id).replace('style="', `style="width:calc(${px}px*var(--u));height:calc(${px}px*var(--u));`);
const BYE: Record<IsleId, [CharId, string]> = { glass: ['youyou', '书和足球，是我和欧弟！'], wheel: ['tangtuan', '甲寻看路，我来推！'], cherry: ['paipai', '我来看，北北来听。'], gear: ['jiashuo', '洞这么矮，只有我行！'] };
export class Pairs implements Part {
  stages: Part['stages'] = ['pairs'];
  constructor(private P: Ch7Play) { for (const k of ISLES) { const [x, z] = SIGN[k]; P.still(P.box(x, 0.75, z, 0.14, 1.5, 0.14, 0x8a6446)); P.col(x, 0.8, z, 0.3, 1.6, 0.3); P.picSign(SHOW[k], 0.85, x, 1.95, z); } }
  restore() {
    const P = this.P, s = P.s; if (s.stage !== 'pairs') return; P.gather(); P.setSquad(['hanhan'], 'hanhan'); P.resetCam(); s.picked.forEach((k) => this.off(k)); if (s.told) return;
    P.g.ui.clearLines(); P.shot([4.5, 3.4, -12.5], [-2.5, 2.9, -14], [0, 2.4, -27], 9.9);
    P.play([[0.3, () => P.now('oudi', '好大一团棉花糖！', 1.7)], [2, () => P.now('beibei', '嘘……它睡着了。', 1.8)], [3.8, () => P.now('jiaxun', '它一呼气，小岛就晃。', 2)], [5.6, () => P.now('jiaxun', '四座桥都松了，灯也灭了。', 2)], [7.6, () => P.now('jiaxun', '修好桥，点亮灯，小岛就不晃了。', 2.4)], [10, () => { P.shot([0, 2.3, -15.2], [0, 2.2, -16.2], [0, 1.1, -21], 5.4); P.now('hanhan', '我来安排！汤团去——', 1.6); }], [11.6, () => P.now('hanhan', '……不。这次我不安排。', 2)], [13.6, () => P.now('hanhan', '大家说说，自己会什么？', 2)], [15.4, () => { s.told = true; P.save(); P.progress(); P.look(0.5); P.talk(SAY); }]]);
  }
  /** 分好的两个人先走到路牌旁 */
  private off(k: IsleId) { const P = this.P, [x, z] = SIGN[k], d = Math.hypot(x, z + 30), u: XZ = [x / d, (z + 30) / d]; TEAM[k].forEach((id, i) => { if (id !== 'hanhan') P.send(id, [x - u[0] * (0.9 + i * 0.2) + u[1] * (i ? 0.7 : -0.7), z - u[1] * (0.9 + i * 0.2) - u[0] * (i ? 0.7 : -0.7)]); }); }
  update() {}
  private at() { return ISLES.find((k) => !this.P.s.picked.includes(k) && this.P.dist(SIGN[k]) < 1.9) ?? null; }
  e() { const k = this.at(); if (!k) return false; this.open(k); return true; }
  private open(k: IsleId) {
    const P = this.P, s = P.s, on: CharId[] = []; let msg = ''; const free = ALL.filter((id) => !s.picked.some((q) => TEAM[q].includes(id)));
    const draw = () => P.panel(`路牌：${ISLE_NAME[k]}`, `<p class="q">${msg || '路牌上画了两样东西。谁会？'}</p><div style="display:flex;gap:calc(16px*var(--u));justify-content:center;margin:0 0 calc(14px*var(--u))">${SHOW[k].map((q) => `<div class="fig" style="width:calc(132px*var(--u));margin:0">${pic(q)}</div>`).join('')}</div>`
      + `<div class="cards" style="grid-template-columns:repeat(4,1fr);font-size:calc(17px*var(--u))">${free.map((id, i) => `<button data-a="a${i}" class="${on.includes(id) ? 'on' : ''}"><kbd class="kn">${i + 1}</kbd>${face(id)}${CHARS[id].name}</button>`).join('')}</div><div class="row end"><button class="alt" data-a="close">先去看别的</button></div>`, { close: () => P.closePanel(), ...Object.fromEntries(free.map((id, i) => ['a' + i, () => pick(id)])) });
    const pick = (id: CharId) => {
      if (on.includes(id)) return; if (!TEAM[k].includes(id)) { msg = `${CHARS[id].name}：「这个我不太会。」`; P.snd.soft(); P.err(); draw(); return; } on.push(id); P.snd.tick(); msg = `${CHARS[id].name}：「我会！」${on.length < 2 ? '还差一个人。' : ''}`; if (on.length < 2) { draw(); return; }
      P.closePanel(); s.picked.push(k); P.snd.good(); P.save(); P.progress(); P.now(...BYE[k], 2); this.off(k); if (s.picked.length === 4) this.yawn();
    }; draw();
  }
  private yawn() {
    const P = this.P; P.play([[2, () => { P.shot([0, 5, -10], [0, 7, -8], [0, 2.5, -28], 6.4); P.now(null, '雾张开嘴，打了一个大大的哈欠——', 2); }], [3.6, () => { P.snd.puff(); P.snd.creak(); P.now('oudi', '哇！云把我们托起来了！', 2); for (const k of ISLES) TEAM[k].forEach((id, i) => P.fly(id, [STAND[k][i][0], 0.06, STAND[k][i][1]], 4, 4.5, undefined, i * 0.15)); }], [5.8, () => P.now('jiaxun', '弟弟，抓稳！', 1.6)], [8, () => { P.sproutAt = 'table'; P.goto('isles'); P.teams.go('glass', true); P.talk([['youyou', '我们掉在小温室旁边了。', 2.2], ['youyou', '（喇叭里）你们都好吗？', 1.8], ['tangtuan', '（喇叭里）我们在雪地里！', 1.8], ['beibei', '（喇叭里）我们这边有樱花。', 2], ['hanhan', '（喇叭里）齿轮这边也好！', 1.8], ['hanhan', '（喇叭里）缺什么，就喊一声。', 2.2]]); }]]);
  }
  help() { const P = this.P, k = this.at() ?? ISLES.find((q) => !P.s.picked.includes(q)); if (k) P.then('hanhan', `${ISLE_NAME[k]}，请${CHARS[TEAM[k][0]].name}和${CHARS[TEAM[k][1]].name}。`, 3); }
  anim() {}
  step(): Step { return 'signs'; }
  target(): XZ { const P = this.P, L = ISLES.filter((k) => !P.s.picked.includes(k)); return L.length ? SIGN[L.reduce((a, b) => (P.dist(SIGN[a]) < P.dist(SIGN[b]) ? a : b))] : FRONT.hanhan; }
  task(): Task { const P = this.P; return { title: '谁去哪座岛？', tip: this.at() ? '看路牌，按 [E]，再挑两个人' : '走到桥头的路牌旁', list: ISLES.map((k) => ({ done: P.s.picked.includes(k), who: P.s.picked.includes(k) ? TEAM[k][0] : undefined, text: ISLE_NAME[k] })) }; }
  keys(k: [string, string][]) { if (this.at()) k.push(['E', '看路牌']); }
}
