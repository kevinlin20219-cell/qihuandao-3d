// 双手抱着旅行幼苗（八个孩子谁抱都行，按身高和骨头长度自己算）：两只手掌贴住花盆两侧，胳膊肘自然弯着，花盆贴在胸口下面。
// 别的章怎么用：const h = new Hold(花盆, 花盆半径, 缩放); 每次画之前（骨骼动作更新以后）调 h.update(人, 这一帧的秒数, { cheer, raise })。
//   花盆的原点在盆身中间；cheer = 正在欢呼；raise = 0～1，举到面前看。换人抱直接传另一个人。返回 false 表示这一帧没抱成（人物模型还没好）。
// 走路时花盆跟着身体轻轻起伏；站着时隔一会儿低头看看小苗；大家欢呼时把小苗举高一点。
// 只在画每一帧之前改这个人两条胳膊和脖子的骨头，走路、跑步那些动作照旧，公用的人物文件不动。
import * as THREE from 'three';
import type { Actor } from '../actor';

interface Arm { side: 1 | -1; arm: THREE.Bone; fore: THREE.Bone; hand: THREE.Bone; tips: { b: THREE.Bone; q: THREE.Quaternion }[]; rest: [THREE.Quaternion, THREE.Quaternion, THREE.Quaternion]; l1: number; l2: number; grip: THREE.Quaternion }
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
export class Hold {
  protected arms: Arm[] = []; protected chest: THREE.Bone | null = null; protected neck: THREE.Bone | null = null; protected model: THREE.Object3D | null = null; private lift = 0; private up = 0; private look = 0; private t = 0; private bob = 0; private y0 = 0; private raw = new THREE.Quaternion(); private left = new THREE.Quaternion(9, 9, 9, 9);
  constructor(protected pot: THREE.Object3D, /** 花盆半径、盆底到原点的高度 */ private r = .15, private scale = 1) {}
  /** 从模型的初始姿势里量出骨头长度、手掌朝向 */
  protected bind(m: THREE.Object3D) {
    this.model = m; this.arms = []; this.chest = this.neck = null; this.y0 = this.bob = 0; let sk: THREE.Skeleton | null = null; m.traverse((o) => { const s = (o as THREE.SkinnedMesh).skeleton; if (s && !sk && s.bones.some((b) => /LeftForeArm$/.test(b.name))) sk = s; }); if (!sk) return;
    const S = sk as THREE.Skeleton, find = (n: string) => S.bones.find((b) => b.name.endsWith(n)) ?? null, inv = new Map(S.bones.map((b, i) => [b, S.boneInverses[i]])), W = (b: THREE.Object3D) => { const i = inv.get(b as THREE.Bone); return i ? i.clone().invert() : null; };
    const pos = (b: THREE.Object3D) => V().setFromMatrixPosition(W(b)!), rot = (b: THREE.Object3D) => { const q = Q(); W(b)!.decompose(V(), q, V()); return q; }, local = (b: THREE.Bone) => { const p = b.parent && W(b.parent); return p ? rot(b.parent!).invert().multiply(rot(b)) : b.quaternion.clone(); };
    this.chest = find('Spine2'); this.neck = find('Neck') ?? find('Head'); for (const side of [1, -1] as const) {
      const n = side > 0 ? 'Left' : 'Right', arm = find(n + 'Arm'), fore = find(n + 'ForeArm'), hand = find(n + 'Hand'), mid = find(n + 'HandMiddle1'), th = find(n + 'HandThumb1'); if (!arm || !fore || !hand || !mid || !th) continue;
      // 初始姿势里：手指朝哪、大拇指在哪边、手掌心朝哪
      const p = pos(hand), f = pos(mid).sub(p).normalize(), tv = pos(th).sub(p), tn = tv.addScaledVector(f, -tv.dot(f)).normalize(), palm = V().crossVectors(f, tn).multiplyScalar(side).normalize(), B = new THREE.Matrix4().makeBasis(f, tn, V().crossVectors(f, tn)), g = Q().setFromRotationMatrix(B).invert().multiply(rot(hand));
      const tips = S.bones.filter((b) => new RegExp(`${n}Hand(Index|Middle|Ring|Pinky)[123]$`).test(b.name)).map((b) => { const ax = V().crossVectors(f, palm).normalize().applyQuaternion(rot(b).invert()); return { b, q: local(b).multiply(Q().setFromAxisAngle(ax, /1$/.test(b.name) ? .30 : .42)) }; });
      this.arms.push({ side, arm, fore, hand, tips, rest: [local(arm), local(fore), local(hand)], l1: pos(fore).distanceTo(pos(arm)), l2: p.distanceTo(pos(fore)), grip: g });
    }
  }
  /** 脖子放回低头以前的角度。站着的动作不一定每帧都重写脖子，不先放回去，低头会一帧帧叠上去，头就转起圈来。放下花盆时也要调一次 */
  release() { const n = this.neck; if (n && n.quaternion.equals(this.left)) n.quaternion.copy(this.raw); this.left.set(9, 9, 9, 9); }
  /** 每帧画之前调一次 */
  update(a: Actor, dt: number, { cheer = false, raise = 0 }: { cheer?: boolean; raise?: number } = {}) {
    const m = a.model as THREE.Object3D | null; if (!m) return false; this.release(); if (m !== this.model) this.bind(m); if (this.neck) this.raw.copy(this.neck.quaternion); if (!this.chest || this.arms.length < 2) return false;
    this.t += dt; const h = a.def.height, y = a.yaw, F = V().set(Math.sin(y), 0, Math.cos(y)), L = V().set(Math.cos(y), 0, -Math.sin(y)), UP = V().set(0, 1, 0), v = Math.hypot(a.vel.x, a.vel.z), ez = (x: number, to: number, k: number) => x + (to - x) * Math.min(1, dt * k);
    this.lift = ez(this.lift, cheer ? 1 : 0, 5); this.up = ez(this.up, raise, 7); const c = this.t % 9; this.look = ez(this.look, v < .2 && !cheer && !raise && c > 5.2 && c < 8 ? 1 : 0, 3); m.updateWorldMatrix(true, true);
    // 花盆：跟着胸口走，上下起伏只留一半，免得抖
    const C = V().setFromMatrixPosition(this.chest.matrixWorld), rel = C.y - a.pos.y; if (!this.y0) this.y0 = rel; this.y0 = ez(this.y0, rel, 2); this.bob = ez(this.bob, (rel - this.y0) * .5, 14);
    const s = this.scale, r = this.r * s, P = V().copy(C).addScaledVector(F, h * (.098 + .05 * this.lift + .065 * this.up) + r * .92); const pk = a.pick?.active ? a.pick : null; if (pk) { this.y0 = ez(this.y0, rel, 30); this.bob = 0; } /* 抱着花盆捡东西：腾出一只手，花盆跟着身子蹲下去 */ P.y = a.pos.y + this.y0 + this.bob - h * (.088 - .045 * this.lift - .10 * this.up) + Math.sin(this.t * 1.7) * .003; const tilt = Math.sin(this.t * 1.1) * .02 - .05 * this.look;
    this.pot.position.copy(this.pot.parent ? this.pot.parent.worldToLocal(P.clone()) : P); this.pot.quaternion.setFromEuler(new THREE.Euler(tilt, y, Math.sin(this.t * .9) * .015, 'YXZ')); this.pot.scale.setScalar(s);
    // 低头看小苗
    if (this.neck && this.look > .01) { const w = Q(), pq = Q(); this.neck.getWorldQuaternion(w); this.neck.parent!.getWorldQuaternion(pq); this.neck.quaternion.copy(pq.invert().multiply(Q().setFromAxisAngle(L, .30 * this.look)).multiply(w)); this.left.copy(this.neck.quaternion); this.neck.updateWorldMatrix(false, true); }
    const X = Q(), D = V();
    for (const A of this.arms) {
      if (pk && pk.side === A.side) continue;
      const out = L.clone().multiplyScalar(A.side), sh = V().setFromMatrixPosition(A.arm.matrixWorld), k = sh.distanceTo(V().setFromMatrixPosition(A.fore.matrixWorld)), l1 = k, l2 = A.l2 * (k / A.l1);
      // 手掌贴在盆的两侧偏前、偏下一点，手指往前拢
      const to = V().copy(P).addScaledVector(out, r * 1.00 + h * .016).addScaledVector(F, -r * .10).addScaledVector(UP, -r * .26), dir = to.clone().sub(sh), d = Math.min(dir.length(), (l1 + l2) * .985); dir.normalize(); to.copy(sh).addScaledVector(dir, d);
      const pole = UP.clone().multiplyScalar(-1).addScaledVector(out, .62).addScaledVector(F, -.50); pole.addScaledVector(dir, -pole.dot(dir)).normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), e = V().copy(sh).addScaledVector(dir, x).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - x * x)));
      const point = (b: THREE.Bone, rest: THREE.Quaternion, child: THREE.Bone, want: THREE.Vector3) => { b.quaternion.copy(rest); b.updateWorldMatrix(false, true); const o = V().setFromMatrixPosition(b.matrixWorld), cur = V().setFromMatrixPosition(child.matrixWorld).sub(o).normalize(), w = b.getWorldQuaternion(Q()); X.setFromUnitVectors(cur, D.copy(want).sub(o).normalize()); b.quaternion.copy(b.parent!.getWorldQuaternion(Q()).invert().multiply(X.multiply(w))); b.updateWorldMatrix(false, true); };
      point(A.arm, A.rest[0], A.fore, e); point(A.fore, A.rest[1], A.hand, to);
      // 手指往前、稍往里往上；掌心朝着花盆
      const f = F.clone().addScaledVector(out, -.62).addScaledVector(UP, .06).normalize(), palm = out.clone().multiplyScalar(-1); palm.addScaledVector(f, -palm.dot(f)).normalize(); const tn = V().crossVectors(palm, f).multiplyScalar(A.side).normalize(), B = new THREE.Matrix4().makeBasis(f, tn, V().crossVectors(f, tn));
      A.hand.quaternion.copy(A.hand.parent!.getWorldQuaternion(Q()).invert().multiply(Q().setFromRotationMatrix(B).multiply(A.grip))); for (const q of A.tips) q.b.quaternion.copy(q.q); A.hand.updateWorldMatrix(false, true);
    }
    return true;
  }
}
