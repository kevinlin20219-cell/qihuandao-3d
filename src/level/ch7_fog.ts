// L9：雾醒了，吹暗两座岛（先雪地水车，再樱花石琴），赶过去点亮；然后派派一个人走进雾里，坐在它旁边，再叫大家进来。
// 只会暗一座岛，没有限时，不会失败。雾不是坏人：它只是大树累了的时候呼出来的气。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, FRONT, HARP, ISLE, ISLE_NAME, ISLES, ROPE, SIT, TEAM, type IsleId, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { sit, sitDrop } from './ch3_pose';

const WHO: IsleId[] = ['wheel', 'cherry'];
export class FogPart implements Part {
  stages: Part['stages'] = ['fog']; dark: IsleId | null = null; private warn = 0; private taps = 0;
  constructor(private P: Ch7Play) {}
  /** 演出、提醒的时候先不能换岛 */
  get quiet() { return this.dark === null; }
  /** 四座岛都亮了：雾醒过来（由 ch7_teams 的 finish 调） */
  wake() { const P = this.P; P.play([[6.2, () => { P.goto('fog'); P.s.fround = 0; P.clearPosts(); this.round(true); }]]); }
  restore() { const P = this.P; this.dark = null; this.taps = 0; if (P.s.stage === 'fog') { if (P.s.fround >= 2) this.calm(); else this.round(P.s.fround === 0); } }
  /** 先提醒 4 秒，灯才变暗 */
  private round(first: boolean) {
    const P = this.P, k = WHO[P.s.fround], [x, z] = ISLE[k]; this.dark = null; this.taps = 0; P.g.ui.clearLines(); P.shot([first ? 6 : -4, 7, -6], [first ? 3 : -2, 6, -9], [0, 2.5, -30], 3.2); P.mist.set('pant');
    P.play([[0.2, () => { P.snd.puff(); P.now(first ? 'hanhan' : 'paipai', first ? '灯一亮，它就醒了！' : '它停下来喘气了……', 1.8); }], [2.2, () => P.now('jiaxun', first ? '弟弟，抓稳！' : '它又要吹了，抓稳！', 1.5)], [3.3, () => { P.mist.set('blow', k); P.shot([x * 0.35, 8, z + (z > -30 ? 14 : 18)], [x * 0.45, 7, z + (z > -30 ? 12 : 16)], [x, 1, z], 4.2); P.now('hanhan', `它朝${ISLE_NAME[k]}吹过去了！`, 2); }], [7.4, () => { this.dark = k; P.sh.isleLight(k, false); P.snd.soft(); P.progress(); P.now(TEAM[k][0], P.s.isle === k ? '灯灭了！快，再来一次！' : '（喇叭里）灯灭了，快来帮忙！', 2.2); }]]);
  }
  update(dt: number) {
    const P = this.P, s = P.s; if (this.dark === null || P.busy) return; if (this.dark === 'wheel' && s.isle === 'wheel') { if (P.isle.wheel.pullUp(dt, 1.8)) this.lit(); } else if (this.dark === 'cherry' && s.isle === 'cherry') { if (P.g.active === 'beibei' && P.dist(HARP) < 2.4) P.bar('敲三下，把花叫醒', this.taps / 3, 'beibei', 'J'); else P.bar(null); }
  }
  key() { const P = this.P; if (this.dark !== 'cherry' || P.s.isle !== 'cherry') return false; const i = P.isle.cherry.tap(); if (i < 0) return false; this.taps++; P.progress(); if (this.taps >= 3) this.lit(); return true; }
  private lit() {
    const P = this.P, s = P.s, k = this.dark!; P.bar(null); this.dark = null; P.sh.isleLight(k, true); P.mist.set('pant'); P.snd.good(); s.fround = (s.fround + 1) as 1 | 2; P.save(); P.progress(); P.now(TEAM[k][0], k === 'wheel' ? '亮了！它吹不倒我们！' : '亮了！花又开了。', 1.8);
    if (k === 'wheel') P.play([[2, () => P.now(null, '「呼……呼……」雾停下来，喘着气。', 2.4)], [4.2, () => this.round(false)]]); else P.play([[2, () => P.now('paipai', '你们看，它每吹一次，都要喘好久。', 2.6)], [4.8, () => this.calm()]]);
  }
  /** 雾一下子变得很大，大家都回到大树前面 */
  private calm() { const P = this.P; P.g.ui.clearLines(); P.g.ui.fade(true); P.play([[0.7, () => { P.goto('walk'); P.mistWalk.restore(); P.g.ui.fade(false); }]]); }
  e() { const P = this.P; if (this.dark === 'wheel' && P.dist(ROPE) < 2.1) { if (P.g.active !== 'tangtuan') { P.now(P.g.active, '让汤团来拉。', 1.4); P.err(); } return true; } if (this.dark === 'cherry' && P.dist(HARP) < 2.4) { P.now(P.g.active, P.g.active === 'beibei' ? '按 J、K、L，敲三下。' : '让北北来敲。', 1.6); return true; } return false; }
  q() { return false; }
  anim(dt: number) { this.warn = Math.max(0, this.warn - dt); }
  step(): Step { return this.dark === 'wheel' ? 'f_wheel' : this.dark === 'cherry' ? 'f_cherry' : 'watch'; }
  target(st: Step): XZ | null { return st === 'f_wheel' ? ROPE : st === 'f_cherry' ? [HARP[0], HARP[1] - 1.1] : null; }
  task(st: Step): Task {
    const P = this.P, k = this.dark; if (!k || st === 'watch') return { title: '雾醒了', tip: '看它要往哪边吹' }; const list = ISLES.map((q) => ({ done: q !== k, who: TEAM[q][0], text: q === k ? `${ISLE_NAME[q]}：灯灭了` : ISLE_NAME[q] }));
    if (P.s.isle !== k) return { title: `${ISLE_NAME[k]}的灯灭了`, tip: `按 [G] 去${ISLE_NAME[k]}`, list }; return k === 'wheel' ? { title: '让水车再转起来', tip: P.next('tangtuan', P.dist(ROPE) < 2.1 ? '按住 [E] 用力拉' : '走到水车前面'), list } : { title: '把樱花叫醒', tip: P.next('beibei', P.dist(HARP) < 2.4 ? '按 [J] 敲三下石琴' : '走到三块石琴旁'), list };
  }
  keys(k: [string, string][]) { const P = this.P; if (this.dark === 'wheel' && P.near('tangtuan', ROPE, 2.1)) k.push(['E', '按住拉']); if (this.dark === 'cherry' && P.near('beibei', HARP, 2.4)) k.push(['J K L', '敲']); }
  help() { const P = this.P; if (this.dark && P.s.isle !== this.dark) P.then('hanhan', `按 G，去${ISLE_NAME[this.dark]}。`, 2.2); }
}

/** 派派走进雾里 */
export class MistWalk implements Part {
  stages: Part['stages'] = ['walk']; private said = 0; private sat = false; private in = 0;
  constructor(private P: Ch7Play) {}
  restore() {
    const P = this.P, s = P.s; this.said = 0; this.in = 0; this.sat = s.sat; if (s.stage !== 'walk') return; P.world('sky'); P.clearPosts(); P.look7.set('white', true); P.mist.set('big'); P.sproutAt = 'arms'; P.sprout.set(P.leavesNow(), true); for (const k of ISLES) { P.sh.isleLight(k, true); P.sh.bridge(k, true, true); }
    P.gather(); if (s.sat) { P.place('paipai', SIT, Math.PI); } else P.place('paipai', [0, -20.2], Math.PI); for (const id of ALL) if (id !== 'paipai') P.place(id, [FRONT[id][0] * 1.1, FRONT[id][1] + 0.9], Math.PI); P.place('hanhan', [0.9, -19.6], Math.PI); P.setSquad(['paipai'], 'paipai'); P.look7.thin = 0; P.resetCam(0, 3.5);
    if (!s.sat) P.talk([['jiaxun', '雾一下子变得好大……', 1.8], ['hanhan', '大家往后退！', 1.4], ['paipai', '……我去看看。', 1.6], ['oudi', '派派，你不是怕黑吗？', 2], ['paipai', '怕。可是它好像更难受。', 2.4]]);
  }
  pace() { return 0.26; }
  update() {
    const P = this.P, s = P.s, z = P.local().z; if (P.busy || s.sat) return; const L: [number, () => void][] = [[-21.6, () => P.now(null, '身后的声音，越来越远。', 2)], [-23, () => P.now('paipai', '呼……呼……好慢的呼吸。', 2.2)], [-24.4, () => P.now('paipai', '它的手，凉凉的。', 1.8)]];
    while (this.said < L.length && z < L[this.said][0]) L[this.said++][1]();
  }
  private there() { return this.P.dist(SIT) < 1; }
  e() {
    const P = this.P, s = P.s; if (!s.sat) { if (!this.there()) return true; s.sat = true; this.sat = true; P.save(); P.progress(); P.place('paipai', SIT, Math.PI); P.shot([2.6, 1.6, -22.8], [2.2, 1.4, -23.3], [0, 0.9, -26.4], 6.6); P.play([[0.3, () => P.now('paipai', '它不是要伤害我们……', 2.2)], [2.5, () => P.now('paipai', '它只是太累了。', 2)], [4.6, () => P.now('paipai', '你睡吧，我们来守着。', 2.2)], [6.6, () => P.now('paipai', '大家，进来吧。不用怕。', 2.2)]]); return true; }
    if (this.in) return true; this.in = 1; const L: CharId[] = ['hanhan', 'tangtuan', 'beibei', 'youyou', 'jiaxun', 'oudi', 'jiashuo'], T = ['我来了。', '我陪你坐。', '我给它哼一首歌。', '小苗也来了。', '跟紧我，弟弟。', '它好软啊！', '雾，晚安。']; P.g.ui.clearLines(); P.shot([3.8, 2.6, -19.4], [3, 2.8, -18.6], [0, 1, -26], 10.4); P.mist.size = 0.94;
    P.play([...L.map((id, i): [number, () => void] => [0.4 + i * 1.25, () => { const a = (i - 3) * 0.42; P.send(id, [Math.sin(a) * 2.5, SIT[1] + Math.cos(a) * 2.5 - 0.6]); P.now(id, T[i], 1.2); P.mist.size = 0.82 - i * 0.12; P.look7.thin = (i + 1) / 7; P.snd.leaf(i); }]), [9.4, () => { P.mist.set('cloud'); P.look7.set('dawn'); P.snd.glow(); }], [10.4, () => { P.goto('plant'); P.plant.restore(); P.talk([['oudi', '它变成一朵小小的云了！', 2.2], ['paipai', '嘘……它在我帽子上睡着了。', 2.4]]); }]]); return true;
  }
  late() { const P = this.P, on = P.s.stage === 'walk' && P.s.sat, a = P.g.actors.paipai; if (!on) return; const d = sitDrop(a); a.root.position.y -= d * 0.98; P.keepPose('paipai'); sit(a); }
  anim() {}
  locked() { return this.P.s.sat; }
  step(): Step { return this.P.s.sat ? 'p_call' : this.there() ? 'p_sit' : 'p_walk'; }
  target(): XZ | null { return this.P.s.sat ? null : SIT; }
  task(st: Step): Task { return st === 'p_walk' ? { title: '往雾里走', tip: '按住 [W] 慢慢往前走' } : st === 'p_sit' ? { title: '它就在前面', tip: '按 [E] 在它旁边坐下' } : { title: '叫大家进来', tip: '按 [E] 回头叫大家' }; }
  keys(k: [string, string][]) { const st = this.step(); if (st === 'p_sit') k.push(['E', '坐下']); if (st === 'p_call') k.push(['E', '叫大家']); }
}
void THREE;
