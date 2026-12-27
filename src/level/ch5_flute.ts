// 吹叶笛（用户 12-27 14:42 要的动作）：两只手把叶子横着捏到嘴边，胳膊肘自然张开，每吹一下叶子抖一抖、头轻轻一点；停下来一会儿，手慢慢放下。
// 借用抱花盆那套量骨头的办法（ch5_hold.ts），只在画每一帧之前改两条胳膊，走路跑步照旧。四个孩子的身高、脸型都试过。
import * as THREE from 'three';
import type { Actor } from '../actor';
import { Hold } from './ch5_hold';

const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
/** 嘴离头骨的位置：往前、往上，按身高的几成 */
const MOUTH: Record<string, [number, number]> = { beibei: [.124, -.012], hanhan: [.112, -.026], oudi: [.128, -.010], paipai: [.122, -.012] };
export class Flute extends Hold {
  private w = 0; private tt = 0; private kid: Actor | null = null;
  constructor(leaf: THREE.Object3D) { super(leaf); }
  /** a = 谁在吹；on = 叶子还举着；puff = 刚吹的这一下还剩多少（1 → 0）。返回手里有没有叶子 */
  play(a: Actor, dt: number, on: boolean, puff: number): boolean {
    if (on) this.kid = a; else if (this.kid && this.kid !== a) this.kid = null; this.w += ((on ? 1 : 0) - this.w) * Math.min(1, dt * (on ? 13 : 6)); const w = this.w * this.w * (3 - 2 * this.w), who = this.kid; this.tt += dt; if (!who || w < .02) { this.pot.visible = false; return false; }
    const m = who.model as THREE.Object3D | null; if (!m) return false; if (m !== this.model) this.bind(m); const head = this.neck; if (!head || this.arms.length < 2) return false; m.updateWorldMatrix(true, true);
    const h = who.def.height, y = who.yaw, F = V().set(Math.sin(y), 0, Math.cos(y)), L = V().set(Math.cos(y), 0, -Math.sin(y)), UP = V().set(0, 1, 0), hd = this.top(m) ?? head, id = (who as unknown as { id?: string }).id ?? who.def.id;
    { const q = hd.getWorldQuaternion(Q()), pq = hd.parent!.getWorldQuaternion(Q()); hd.quaternion.copy(pq.invert().multiply(Q().setFromAxisAngle(L, w * (.05 + .10 * puff))).multiply(q)); hd.updateWorldMatrix(false, true); } // 吹的时候头轻轻一点
    const M = MOUTH[id] ?? MOUTH.beibei, P = V().setFromMatrixPosition(hd.matrixWorld).addScaledVector(F, h * M[0]).addScaledVector(UP, h * M[1]), leaf = this.pot;
    leaf.visible = w > .45; const at = P.clone().addScaledVector(F, h * .012); leaf.position.copy(leaf.parent ? leaf.parent.worldToLocal(at.clone()) : at); leaf.quaternion.setFromEuler(new THREE.Euler(-.55 + puff * .10 * Math.sin(this.tt * 70), y, puff * .05 * Math.sin(this.tt * 57), 'YXZ')); leaf.scale.setScalar(h * .52);
    const X = Q(), D = V();
    for (const A of this.arms) {
      const save = [A.arm, A.fore, A.hand].map((b) => b.quaternion.clone()), tips = A.tips.map((t) => t.b.quaternion.clone()), out = L.clone().multiplyScalar(A.side), sh = V().setFromMatrixPosition(A.arm.matrixWorld), l1 = sh.distanceTo(V().setFromMatrixPosition(A.fore.matrixWorld)), l2 = A.l2 * (l1 / A.l1);
      const f = out.clone().multiplyScalar(-.62).addScaledVector(UP, .66).addScaledVector(F, -.10).normalize(); // 手指往里、往上，捏住叶子的一头
      const to = P.clone().addScaledVector(out, h * .050).addScaledVector(F, h * .030).addScaledVector(UP, h * -.006).addScaledVector(f, -h * .082), dir = to.clone().sub(sh), d = Math.max(Math.abs(l1 - l2) * 1.05, Math.min(dir.length(), (l1 + l2) * .985)); dir.normalize(); to.copy(sh).addScaledVector(dir, d);
      const pole = UP.clone().multiplyScalar(-.80).addScaledVector(out, .85).addScaledVector(F, .10); pole.addScaledVector(dir, -pole.dot(dir)).normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), e = sh.clone().addScaledVector(dir, x).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - x * x)));
      const point = (b: THREE.Bone, rest: THREE.Quaternion, child: THREE.Bone, want: THREE.Vector3) => { b.quaternion.copy(rest); b.updateWorldMatrix(false, true); const o = V().setFromMatrixPosition(b.matrixWorld), cur = V().setFromMatrixPosition(child.matrixWorld).sub(o).normalize(), wq = b.getWorldQuaternion(Q()); X.setFromUnitVectors(cur, D.copy(want).sub(o).normalize()); b.quaternion.copy(b.parent!.getWorldQuaternion(Q()).invert().multiply(X.multiply(wq))); b.updateWorldMatrix(false, true); };
      point(A.arm, A.rest[0], A.fore, e); point(A.fore, A.rest[1], A.hand, to);
      const palm = F.clone().multiplyScalar(-1); palm.addScaledVector(f, -palm.dot(f)).normalize(); const tn = V().crossVectors(palm, f).multiplyScalar(A.side).normalize(), B = new THREE.Matrix4().makeBasis(f, tn, V().crossVectors(f, tn));
      A.hand.quaternion.copy(A.hand.parent!.getWorldQuaternion(Q()).invert().multiply(Q().setFromRotationMatrix(B).multiply(A.grip))); A.tips.forEach((q) => q.b.quaternion.copy(q.q));
      if (w < .999) { [A.arm, A.fore, A.hand].forEach((b, i) => b.quaternion.slerpQuaternions(save[i], b.quaternion.clone(), w)); A.tips.forEach((t, i) => t.b.quaternion.slerpQuaternions(tips[i], t.b.quaternion.clone(), w)); } A.arm.updateWorldMatrix(false, true);
    }
    return true;
  }
  private hb: { m: THREE.Object3D; b: THREE.Bone | null } | null = null;
  private top(m: THREE.Object3D) { if (this.hb?.m !== m) { let b: THREE.Bone | null = null; m.traverse((o) => { if ((o as THREE.Bone).isBone && /Head$/.test(o.name)) b ??= o as THREE.Bone; }); this.hb = { m, b }; } return this.hb.b; }
}
