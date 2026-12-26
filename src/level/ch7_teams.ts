// 四组分在四座岛：按 G 换岛，按 1、2 换岛上的两个人。这里也管「谁缺什么、东西从哪来、送到了没有」。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { IsleMap } from '../ui2/isle_map';
import type { Ch7Play } from './chapter7_play';
import { BRIDGE, ISLE, ISLE_NAME, ISLES, TEAM, type IsleId, type XZ } from './ch7_layout';
import type { Step } from './ch7_state';

export const NEED: Record<IsleId, string> = { glass: '水', wheel: '长藤', cherry: '灯光', gear: '歌声' };
export const FROM: Record<IsleId, IsleId> = { glass: 'wheel', wheel: 'glass', cherry: 'gear', gear: 'cherry' };
/** 进岛时站在哪 */
export const STAND: Record<IsleId, [XZ, XZ]> = { glass: [[-19.6, -13.4], [-18.2, -12.6]], wheel: [[-19.6, -46.6], [-18.2, -47.2]], cherry: [[19.6, -12.8], [18.4, -11.9]], gear: [[19.2, -47.2], [17.9, -47.9]] };
/** 收到东西时，那座岛上的人从喇叭里说的话 */
const GOT: Record<IsleId, [CharId, string]> = { glass: ['youyou', '（喇叭里）水流过来了！'], wheel: ['jiaxun', '（喇叭里）接到长藤了！'], cherry: ['beibei', '（喇叭里）这边亮起来了！'], gear: ['jiashuo', '（喇叭里）我听见大树的歌了！'] };
export class Teams {
  private pend = new Set<IsleId>();
  constructor(private P: Ch7Play) {}
  got(k: IsleId) { return this.P.s.half[FROM[k]] >= 1; }
  /** 这座岛现在有没有事可做 */
  todo(k: IsleId) { const h = this.P.s.half[k]; return h === 0 || (h === 1 && this.got(k)); }
  get left() { return ISLES.filter((k) => this.P.s.half[k] < 2).length; }
  /** 每座岛都会用到的两个空档：等东西、做完了 */
  idle(k: IsleId): Step | null { const h = this.P.s.half[k]; return h === 2 ? 'fin' : h === 1 && !this.got(k) ? 'wait' : null; }
  idleTask(k: IsleId, st: Step): Task { return st === 'wait' ? { title: `${ISLE_NAME[k]}还缺${NEED[k]}`, tip: `去别的岛帮他们，按 [G]` } : { title: `${ISLE_NAME[k]}修好了`, tip: '去下一座岛，按 [G]' }; }
  /** 按 G 会去哪：先去有事可做的岛 */
  nextId(): IsleId {
    const s = this.P.s, i = ISLES.indexOf(s.isle), L = [1, 2, 3].map((d) => ISLES[(i + d) % 4]); if (s.stage === 'fog') return s.fround === 0 ? 'wheel' : s.fround === 1 ? 'cherry' : L[0];
    return L.find((k) => this.todo(k)) ?? L.find((k) => s.half[k] < 2) ?? L[0];
  }
  next() { const P = this.P, k = this.nextId(); if (k === P.s.isle) { P.now(P.g.active, '就是这座岛，快帮忙！', 1.6); return; } this.go(k); P.save(); }
  go(k: IsleId, now = false) {
    const P = this.P, s = P.s; P.g.ui.clearLines(); s.isle = k; P.setSquad(TEAM[k], TEAM[k][0]); P.resetCam(); P.progress(); if (!now) { P.snd.tick(); const [w] = TEAM[k]; if (this.pend.delete(k)) { P.now(w, `${NEED[k]}到了，快来！`, 1.8); if (k === 'wheel') P.then('tangtuan', '把长藤撕开，撕成八根！', 2.2); if (k === 'gear') P.then('jiashuo', '歌一响，门松开了一点！', 2.2); } else if (s.stage === 'isles') { const h = s.half[k]; P.now(w, h === 0 ? '我们来啦！' : this.idle(k) === 'wait' ? `这里还缺${NEED[k]}，谁那里有？` : h === 2 ? '这里都修好啦。' : '接着做！', 1.8); } }
  }
  /** 前一半做完：东西送出去 */
  sent(k: IsleId) { const P = this.P, to = FROM[k]; P.s.half[k] = 1; P.save(); P.progress(); P.snd.good(); this.pend.add(to); const [w, t] = GOT[to]; P.then(w, t, 2.2); }
  /** 一座岛全做完：桥绷紧，灯亮一串，小苗长一片叶子 */
  finish(k: IsleId, lines: [CharId, string, number][] = []) {
    const P = this.P, s = P.s; s.half[k] = 2; P.save(); P.progress(); P.snd.good(); P.snd.creak({ at: BRIDGE[k].p }); P.sh.isleLight(k, true); P.sh.bridge(k, true); P.sprout.set(P.leavesNow()); P.bag(); const { u, q } = BRIDGE[k], [x, z] = ISLE[k], sd = u[1];
    P.shot([x + u[0] * 2 + sd * 2.6, 3.6, z + u[1] * 2 - u[0] * 2.6], [x - u[0] * 1.5 + sd * 2.2, 3, z - u[1] * 1.5 - u[0] * 2.2], [q[0] - u[0] * 5, 0.4, q[1] - u[1] * 5], 3.4); P.play([[0.3, () => P.now(TEAM[k][0], '桥绷紧了，灯也亮了！', 2)], [3.5, () => { P.snd.leaf(P.leavesNow() - 1); P.talk([...lines, ['youyou', k === 'glass' ? '小苗又长了一片叶子！' : '（喇叭里）小苗又长了一片叶子！', 2.2]]); if (this.left === 0) P.fogPart.wake(); }]]);
  }
  /** 三级提示说「换岛」时，图上该亮圈的那座。只管眼前这一步的提示；在自己岛上有事可做时不亮，免得把人指走 */
  private hot(dark: IsleId | null): IsleId | null { const P = this.P, st = P.part().step(), h = P.lastHint; if (h?.tier !== 3 || h.step !== st) return null; return P.s.stage === 'fog' ? (dark !== P.s.isle ? dark : null) : st === 'wait' || st === 'fin' ? this.nextId() : null; }
  /** 右上角的四岛小图 */
  map(): IsleMap { const P = this.P, s = P.s, dark = s.stage === 'fog' ? P.fogPart.dark : null, hot = this.hot(dark); return { at: s.isle, who: P.g.active, hot, list: ISLES.map((k) => ({ id: k, name: ISLE_NAME[k], need: NEED[k], state: s.half[k], got: this.got(k), dim: dark === k })) }; }
  readonly v = new THREE.Vector3();
}
