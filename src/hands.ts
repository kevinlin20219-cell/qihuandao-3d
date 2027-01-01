// 八个孩子的手：握住东西、张开。按每个人自己的手指长短算，不改动作文件；动作算完以后再叠上去，下一帧先还原。
//   握：四根手指绕着东西弯过去，拇指从对面扣到食指外侧。粗的握得松，细的握得紧。
//   用法：const H = handsOf(actor.model); H.grip('Right', 半径, 力度 0～1); H.bar('Right', 半径, P, X) → 东西的中心 P、横轴 X（都是世界坐标）
import * as THREE from 'three';
export type Side = 'Left' | 'Right';
type Bone = THREE.Object3D;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), FN = ['Index', 'Middle', 'Ring', 'Pinky'] as const, clamp = THREE.MathUtils.clamp;
interface Pose { q: THREE.Quaternion[]; c: THREE.Vector3 }
interface Hand {
  side: Side; hand: Bone; fore: Bone; bones: Bone[]; /** 初始姿势：每根骨头自己的角度、在手掌坐标里的位置和方向 */ rest: THREE.Quaternion[]; rw: THREE.Quaternion[]; p: THREE.Vector3[];
  /** 手掌坐标里：手指朝哪、食指→小指、手心朝哪 */ f: THREE.Vector3; ax: THREE.Vector3; pal: THREE.Vector3; L: number; fr: number; cache: Map<string, Pose>;
}
const all = new WeakMap<THREE.Object3D, Hands | null>();
export function handsOf(m: THREE.Object3D | null | undefined): Hands | null { if (!m) return null; let h = all.get(m); if (h === undefined) { h = new Hands(m); if (!h.h.Left || !h.h.Right) h = null; all.set(m, h); } return h; }

export class Hands {
  h: Partial<Record<Side, Hand>> = {}; private saved = new Map<Bone, THREE.Quaternion>();
  constructor(m: THREE.Object3D) {
    let sk: THREE.Skeleton | null = null; m.traverse((o) => { const s = (o as THREE.SkinnedMesh).skeleton; if (s && !sk && s.bones.some((b) => /LeftForeArm$/.test(b.name))) sk = s; }); if (!sk) return; const S = sk as THREE.Skeleton;
    for (const side of ['Left', 'Right'] as const) {
      const at = (n: string) => S.bones.findIndex((b) => b.name.endsWith(side + n)), ih = at('Hand'), fi = at('ForeArm'); if (ih < 0 || fi < 0) continue; const ids: number[] = []; for (const n of ['Thumb', ...FN]) for (const k of [1, 2, 3, 4]) ids.push(at('Hand' + n + k)); if (ids.some((i) => i < 0)) continue;
      const inv = S.boneInverses[ih], M = ids.map((i) => inv.clone().multiply(S.boneInverses[i].clone().invert())), p = M.map((q) => V().setFromMatrixPosition(q)), rw = M.map((q) => { const r = Q(); q.decompose(V(), r, V()); return r; });
      const f = p[8].clone().normalize(), ax = p[16].clone().sub(p[4]); ax.addScaledVector(f, -ax.dot(f)).normalize(); const pal = V().crossVectors(ax, f).multiplyScalar(side === 'Left' ? 1 : -1).normalize();
      const rest = rw.map((q, i) => (i % 4 ? rw[i - 1].clone().invert().multiply(q) : q.clone()));
      this.h[side] = { side, hand: S.bones[ih], fore: S.bones[fi], bones: ids.map((i) => S.bones[i]), rest, rw, p, f, ax, pal, L: p[8].length(), fr: p[4].distanceTo(p[8]) * .46, cache: new Map() };
    }
  }
  /** 手掌坐标里的一段长度在画面上是多少米 */
  private scale(h: Hand) { return V().setFromMatrixScale(h.hand.matrixWorld).x; }
  private keep(b: Bone) { if (!this.saved.has(b)) this.saved.set(b, b.quaternion.clone()); }
  /** 下一帧动作算之前调：把改过的骨头放回去 */
  undo() { for (const [b, q] of this.saved) b.quaternion.copy(q); this.saved.clear(); }

  /** 握住半径 r（手掌坐标）的圆棍时，每节手指的角度 */
  private pose(h: Hand, r: number): Pose {
    const key = 'g' + Math.round(r / h.L * 50), old = h.cache.get(key); if (old) return old; r = Math.round(r / h.L * 50) * h.L / 50;
    const R = r + h.fr, phi = .42, mid = h.p[4].clone().add(h.p[8]).add(h.p[12]).add(h.p[16]).multiplyScalar(.25), c = mid.clone().addScaledVector(h.pal, R * Math.cos(phi)).addScaledVector(h.f, R * Math.sin(phi)), q: THREE.Quaternion[] = h.rest.map((x) => x.clone());
    const dirAt = (a: number, fan: number) => h.f.clone().multiplyScalar(Math.cos(a)).addScaledVector(h.pal, Math.sin(a)).addScaledVector(h.ax, fan).normalize();
    FN.forEach((_, n) => { const i = 4 + n * 4; let ang = -phi, used = 0, w = Q(), prev = 0; for (let k = 0; k < 3; k++) {
      const l = h.p[i + k + 1].distanceTo(h.p[i + k]), th = 2.3 * Math.asin(Math.min(1, l / 2 / R)), want = ang + th / 2; ang += th; let d = clamp(want - prev, .12, k === 0 ? 1.30 : k === 1 ? 1.62 : 1.15); d = Math.min(d, 3.95 - used); prev += d; used += d;
      const dir = dirAt(prev, k === 0 ? (n - 1.5) * .02 : 0), now = h.p[i + k + 1].clone().sub(h.p[i + k]).normalize(), target = Q().setFromUnitVectors(now, now).multiply(h.rw[i + k]); // 先按初始姿势，再把这一节转到该去的方向（绕指节横轴转，手指不扭）
      const a0 = Math.atan2(now.dot(h.pal), now.dot(h.f)), turn = Q().setFromAxisAngle(V().crossVectors(h.f, h.pal).normalize(), prev - a0), after = now.clone().applyQuaternion(turn), fix = Q().setFromUnitVectors(after, dir); target.copy(fix.multiply(turn).multiply(h.rw[i + k])); q[i + k] = (k ? w.clone().invert() : Q()).multiply(target); w = target;
    } });
    // 拇指：三节依次转，让指尖落到「棍子对面、食指旁边」
    const ci = h.p[4].clone().addScaledVector(h.pal, R * Math.cos(phi)).addScaledVector(h.f, R * Math.sin(phi)), slim = clamp(1 - r / (h.fr * 2.2), 0, 1), goal = ci.clone().addScaledVector(h.pal, R * .62 + h.fr * (.5 + 1.5 * slim)).addScaledVector(h.f, -R * .35).addScaledVector(h.ax, -h.fr * (.9 - 1.5 * slim));
    const P = [0, 1, 2, 3].map((k) => h.p[k].clone()), W = [0, 1, 2].map((k) => h.rw[k].clone()), lim = [.95, .75, .95], sum = [Q(), Q(), Q()];
    for (let it = 0; it < 14; it++) for (let k = 2; k >= 0; k--) { const a = P[3].clone().sub(P[k]).normalize(), b = goal.clone().sub(P[k]).normalize(), d = Q().setFromUnitVectors(a, b), t = d.clone().multiply(sum[k]), an = 2 * Math.acos(clamp(Math.abs(t.w), 0, 1)); if (an > lim[k]) { t.slerp(Q(), 1 - lim[k] / an); d.copy(t).multiply(sum[k].clone().invert()); } sum[k].copy(t); for (let j = k; j < 3; j++) { W[j].premultiply(d); P[j + 1].sub(P[k]).applyQuaternion(d).add(P[k]); } }
    for (let k = 0; k < 3; k++) q[k] = (k ? W[k - 1].clone().invert() : Q()).multiply(W[k]);
    const o = { q, c }; h.cache.set(key, o); return o;
  }
  private set(h: Hand, q: THREE.Quaternion[], w: number) { h.bones.forEach((b, i) => { if (i % 4 === 3) return; this.keep(b); b.quaternion.slerp(q[i], w); }); h.hand.updateWorldMatrix(false, true); }
  /** 手指握住半径 r 米的东西，w = 力度 */
  grip(side: Side, r: number, w = 1) { const h = this.h[side]; if (!h || w <= .001) return; h.hand.updateWorldMatrix(true, false); this.set(h, this.pose(h, r / this.scale(h)).q, w); }
  /** 握着半径 r 米的棍子时，棍子中心在哪、朝哪（世界坐标，方向是小指→食指） */
  bar(side: Side, r: number, P: THREE.Vector3, X?: THREE.Vector3) { const h = this.h[side]; if (!h) return false; h.hand.updateWorldMatrix(true, false); P.copy(this.pose(h, r / this.scale(h)).c).applyMatrix4(h.hand.matrixWorld); X?.copy(h.ax).negate().transformDirection(h.hand.matrixWorld); return true; }
  private want(h: Hand, f: THREE.Vector3, palm: THREE.Vector3) { const a = f.clone().normalize(), p = palm.clone(); p.addScaledVector(a, -p.dot(a)).normalize(); const B = (x: THREE.Vector3, y: THREE.Vector3) => Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, V().crossVectors(x, y))); return B(a, p).multiply(B(h.f, h.pal).invert()); }
  /** 手掌按 f、palm 的方向摆好时，从手腕到「棍子中心」的距离和方向（世界坐标）：先算好手腕该去哪 */
  offset(side: Side, r: number, f: THREE.Vector3, palm: THREE.Vector3) { const h = this.h[side]; if (!h) return V(); h.hand.updateWorldMatrix(true, false); const s = this.scale(h); return this.pose(h, r / s).c.clone().multiplyScalar(s).applyQuaternion(this.want(h, f, palm)); }
  /** 把手掌转到：手指朝 f、手心朝 palm（世界方向），w = 转多少 */
  turn(side: Side, f: THREE.Vector3, palm: THREE.Vector3, w = 1) {
    const h = this.h[side]; if (!h) return; h.hand.updateWorldMatrix(true, false); const want = this.want(h, f, palm);
    this.keep(h.hand); h.hand.quaternion.slerp(h.hand.parent!.getWorldQuaternion(Q()).invert().multiply(want), w); h.hand.updateWorldMatrix(false, true);
  }
  /** 手指以外的骨头要改，先登记，下一帧才放得回去 */
  hold(b: Bone) { this.keep(b); }
  /** 手掌现在朝哪（世界方向） */
  dirs(side: Side) { const h = this.h[side]; if (!h) return null; h.hand.updateWorldMatrix(true, false); const t = (v: THREE.Vector3) => v.clone().transformDirection(h.hand.matrixWorld); return { f: t(h.f), pal: t(h.pal), ax: t(h.ax) }; }
  /** 手垂着没事做：四指并拢、从食指到小指一根比一根弯，拇指靠着 */
  relax(side: Side, w = 1) {
    const h = this.h[side]; if (!h || w <= .001) return; let o = h.cache.get('rest'); if (!o) {
      const q = h.rest.map((x) => x.clone()); [.30, .40, .50, .60].forEach((a0, n) => { let W = Q(); for (let k = 0; k < 3; k++) { const i = 4 + n * 4 + k, a = a0 * [.75, 1.75, 2.45][k], now = h.p[i + 1].clone().sub(h.p[i]).normalize(), t = Q().setFromUnitVectors(now, h.f.clone().multiplyScalar(Math.cos(a)).addScaledVector(h.pal, Math.sin(a)).addScaledVector(h.ax, (n - 1.5) * -.035).normalize()).multiply(h.rw[i]); q[i] = (k ? W.clone().invert() : Q()).multiply(t); W = t; } });
      { let W = Q(); for (let k = 0; k < 3; k++) { const now = h.p[k + 1].clone().sub(h.p[k]).normalize(), t = Q().setFromUnitVectors(now, now.clone().multiplyScalar(k ? .45 : .75).addScaledVector(h.f, k ? .62 : .30).addScaledVector(h.pal, .16).normalize()).multiply(h.rw[k]); q[k] = (k ? W.clone().invert() : Q()).multiply(t); W = t; } }
      h.cache.set('rest', (o = { q, c: V() }));
    } this.set(h, o.q, w);
  }
  /** 五指伸直张开 */
  open(side: Side, w = 1) {
    const h = this.h[side]; if (!h || w <= .001) return; let o = h.cache.get('open'); if (!o) { const q = h.rest.map((x) => x.clone()); [-.20, -.04, .11, .28].forEach((fan, n) => { let W = Q(); for (let k = 0; k < 3; k++) { const i = 4 + n * 4 + k, now = h.p[i + 1].clone().sub(h.p[i]).normalize(), t = Q().setFromUnitVectors(now, h.f.clone().addScaledVector(h.ax, fan).addScaledVector(h.pal, .05 + k * .05).normalize()).multiply(h.rw[i]); q[i] = (k ? W.clone().invert() : Q()).multiply(t); W = t; } }); o = { q, c: V() }; h.cache.set('open', o); } this.set(h, o.q, w);
  }
}
