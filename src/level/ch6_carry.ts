// 抱小苗：先是佑佑抱着；坐雪橇时交给北北，一直抱到最后（用户 12-27 10:32：谁抱小苗，就让谁双手抱住花盆）。
// 这里管「谁抱着、是不是在欢呼、要不要举到面前看」；胳膊、手掌怎么抱用第五章的 ch5_hold.ts；花盆的模型由 ch6_art.ts 放进 pot。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';
import { Hold } from './ch5_hold';

export class Carry {
  /** 花盆，原点在盆身中间 */ pot = new THREE.Group(); /** 喝到水以后新长的那片叶子 */ bud = new THREE.Group();
  private hold = new Hold(this.pot, 0.125, 0.92); private look = 0; private grow = 0; private last: CharId | null = null; private neck: THREE.Object3D | null = null; private raw = new THREE.Quaternion(); private left = new THREE.Quaternion();
  constructor(private P: Ch6Play) { this.pot.name = 'ch6_seed'; this.pot.visible = false; this.bud.position.set(0, 0.215, 0); this.pot.add(this.bud); }
  /** 现在该谁抱 */
  who(): CharId { return this.P.s.stage === 'sled' || this.P.past('sled') ? 'beibei' : 'youyou'; }
  /** 举到面前给大家看几秒，新叶子长出来 */
  show(sec: number) { this.look = sec; }
  /** 每帧叫一次，在所有人的动作（走路、坐下、蹲下）摆好之后 */
  update(dt: number) {
    const P = this.P, id = this.who(), a = P.g.actors[id]; if (!this.pot.parent) P.root.add(this.pot); this.look = Math.max(0, this.look - dt); if (this.last !== id) { this.last = id; this.hold = new Hold(this.pot, 0.125, 0.92); }
    if (this.look > 0 || P.s.stage === 'done') this.grow = Math.min(1, this.grow + dt * (this.look > 0 ? 0.7 : 9)); else if (!P.s.thanked) this.grow = 0;
    const g = this.grow, k = g <= 0 ? 0 : 1 + 1.7 * Math.pow(g - 1, 3) + 0.7 * Math.pow(g - 1, 2); this.bud.visible = k > 0.01; this.bud.scale.setScalar(Math.max(0.001, k));
    const m = a?.root.getObjectByName('model_' + id), seen = !!a && a.root.visible && a.root.scale.x > 0.5 && (!m || m.visible) && !P.isFlying(id);
    // 低头看苗是在脖子现在的角度上再转一点；有的动作不管脖子，不先放回去就会一帧帧越转越歪
    if (a?.model && (!this.neck || !this.within(this.neck, a.model))) { let n: THREE.Object3D | null = null, h: THREE.Object3D | null = null; a.model.traverse((o) => { if (/Neck$/.test(o.name)) n ??= o; else if (/Head$/.test(o.name)) h ??= o; }); this.neck = n ?? h; this.left.set(9, 9, 9, 9); }
    const N = this.neck; if (N) { if (N.quaternion.equals(this.left)) N.quaternion.copy(this.raw); this.raw.copy(N.quaternion); }
    this.pot.visible = seen && this.hold.update(a, Math.min(0.1, dt), { cheer: a.pose === 'cheer', raise: this.look > 0 ? 1 : 0 }); if (N) this.left.copy(N.quaternion);
  }
  private within(o: THREE.Object3D, r: THREE.Object3D) { let q: THREE.Object3D | null = o; while (q && q !== r) q = q.parent; return !!q; }
  dispose() { this.pot.removeFromParent(); }
}
