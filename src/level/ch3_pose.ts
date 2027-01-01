// 坐着的姿势：在动画之后把腿弯到坐姿（大腿放平、小腿垂下），上身照常跟着动画动。没有正式模型的灰盒小人不处理。
import * as THREE from 'three';
import type { Actor } from '../actor';
import { handsOf } from '../hands';

/** 坐下时整个人要降多少（米）：臀部落到座板上 */
export const sitDrop = (a: Actor) => (a.model ? a.def.height * .42 - .20 : 0);
const legs = new WeakMap<THREE.Object3D, { u: THREE.Object3D; l: THREE.Object3D; f: THREE.Object3D; s: number }[]>();
/** 大腿朝身体正前方放平、小腿垂下，两膝分开一点（按身体朝向算，不会甩到一边） */
export function sit(a: Actor) {
  const m = a.model; if (!m) return; let L = legs.get(m);
  if (!L) { const g: Record<string, THREE.Object3D> = {}; m.traverse((o) => { if ((o as THREE.Bone).isBone) g[o.name.replace(/^mixamorig:?/, '')] = o; }); L = (['Left', 'Right'] as const).filter((k) => g[k + 'UpLeg'] && g[k + 'Leg'] && g[k + 'Foot']).map((k) => ({ u: g[k + 'UpLeg'], l: g[k + 'Leg'], f: g[k + 'Foot'], s: k === 'Left' ? 1 : -1 })); legs.set(m, L); }
  m.updateWorldMatrix(true, true); const sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), T = new THREE.Vector3();
  for (const q of L) { q.u.getWorldPosition(T); T.x += sy + cy * q.s * .42; T.z += cy - sy * q.s * .42; T.y -= .10; aim(q.u, q.l, T); q.l.getWorldPosition(T); T.x += sy * .22; T.z += cy * .22; T.y -= 1; aim(q.l, q.f, T); }
}

const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), D = new THREE.Vector3(), E = new THREE.Vector3(), V = new THREE.Vector3(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion();
type Arm = { u: THREE.Object3D; f: THREE.Object3D; h: THREE.Object3D };
const arms = new WeakMap<THREE.Object3D, Partial<Record<'Left' | 'Right', Arm>>>();
/** 把骨头转到「它的子关节朝着 to」（世界坐标） */
function aim(b: THREE.Object3D, child: THREE.Object3D, to: THREE.Vector3) { b.getWorldPosition(A); child.getWorldPosition(B).sub(A).normalize(); V.copy(to).sub(A).normalize(); q1.setFromUnitVectors(B, V); b.getWorldQuaternion(q2).premultiply(q1); b.parent!.getWorldQuaternion(q1).invert(); b.quaternion.copy(q1.multiply(q2)); b.updateWorldMatrix(false, true); }
/** 一只手伸到世界坐标 T（握桨、握把手）：上臂、小臂两节算好，肘朝下朝外 */
export function reach(a: Actor, side: 'Left' | 'Right', T: THREE.Vector3) {
  const m = a.model; if (!m) return; let R = arms.get(m); if (!R) arms.set(m, (R = {})); let r = R[side];
  if (!r) { const g: Record<string, THREE.Object3D> = {}; m.traverse((o) => { if ((o as THREE.Bone).isBone) g[o.name.replace(/^mixamorig:?/, '')] = o; }); if (!g[side + 'Arm'] || !g[side + 'ForeArm'] || !g[side + 'Hand']) return; r = R[side] = { u: g[side + 'Arm'], f: g[side + 'ForeArm'], h: g[side + 'Hand'] }; }
  r.u.updateWorldMatrix(true, true); const S = r.u.getWorldPosition(C).clone(), l1 = r.f.getWorldPosition(D).distanceTo(S), l2 = r.h.getWorldPosition(E).distanceTo(D), dir = T.clone().sub(S), d = Math.min(dir.length(), (l1 + l2) * .985); dir.normalize();
  const al = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - al * al)), k = side === 'Left' ? 1 : -1, pole = new THREE.Vector3(Math.cos(a.yaw) * k * .7, -1, -Math.sin(a.yaw) * k * .7); pole.addScaledVector(dir, -pole.dot(dir)).normalize();
  aim(r.u, r.f, S.clone().addScaledVector(dir, al).addScaledVector(pole, h)); aim(r.f, r.h, S.clone().addScaledVector(dir, d));
}

// ---------- 右手提灯 ----------
interface Grip { sgn: number; h: THREE.Object3D; f: THREE.Object3D; idx: THREE.Object3D; mid: THREE.Object3D; pky: THREE.Object3D; seg: { b: THREE.Object3D; q0: THREE.Quaternion; ax: THREE.Vector3; a: number }[] }
const gripsR = new WeakMap<THREE.Object3D, Grip | null>(), gripsL = new WeakMap<THREE.Object3D, Grip | null>();
const F = new THREE.Vector3(), K = new THREE.Vector3(), N = new THREE.Vector3(), M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), q3 = new THREE.Quaternion();
/** 手指朝向 f、指节横轴 k（小指→食指）拼成的方向矩阵 */
function basis(m: THREE.Matrix4, f: THREE.Vector3, k: THREE.Vector3) { const z = f.clone().normalize(), x = k.clone().addScaledVector(z, -k.dot(z)).normalize(), y = z.clone().cross(x); return m.makeBasis(x, y, z); }
function gripOf(m: THREE.Object3D, side: 'Left' | 'Right' = 'Right'): Grip | null {
  const grips = side === 'Left' ? gripsL : gripsR; let g = grips.get(m); if (g !== undefined) return g; const B0: Record<string, THREE.Object3D> = {}; m.traverse((o) => { if ((o as THREE.Bone).isBone) B0[o.name.replace(/^mixamorig:?/, '')] = o; });
  const R = side + 'Hand', sgn = side === 'Left' ? -1 : 1, h = B0[R], idx = B0[R + 'Index1'], mid = B0[R + 'Middle1'], pky = B0[R + 'Pinky1'], f = B0[side + 'ForeArm']; if (!h || !idx || !mid || !pky || !f) { grips.set(m, null); return null; }
  h.updateWorldMatrix(true, true); const p = (o: THREE.Object3D) => o.getWorldPosition(new THREE.Vector3()), fw = p(mid).sub(p(h)).normalize(), kw = p(idx).sub(p(pky)); kw.addScaledVector(fw, -kw.dot(fw)).normalize(); // 弯手指的轴：绕指节横轴，朝掌心
  g = { sgn, h, f, idx, mid, pky, seg: [] }; const seg = g.seg;
  for (const n of ['Index', 'Middle', 'Ring', 'Pinky']) [1, 2, 3].forEach((j) => { const b = B0[R + n + j]; if (b) seg.push({ b, q0: b.quaternion.clone(), ax: kw.clone().applyQuaternion(b.getWorldQuaternion(new THREE.Quaternion()).invert()).normalize(), a: [1.05, 1.45, .95][j - 1] * sgn }); });
  [1, 2, 3].forEach((j) => { const b = B0[R + 'Thumb' + j]; if (b) seg.push({ b, q0: b.quaternion.clone(), ax: fw.clone().applyQuaternion(b.getWorldQuaternion(new THREE.Quaternion()).invert()).normalize(), a: [-.35, -.45, -.5][j - 1] * sgn }); });
  grips.set(m, g); return g;
}
/** 右手提着东西：手抬到身前偏右、手背朝上、手指握住。w = 0..1 过渡；out = 握住的那一点（世界坐标）。返回 false = 没有手指骨头 */
export function carry(a: Actor, w: number, bob: number, out: THREE.Vector3) {
  const m = a.model; if (!m) return false; const g = gripOf(m); if (!g) return false; const arm = g.f.parent!; if (w > .3) a.rightBusy = 4; // 右手提着灯：捡东西换左手
  arm.updateWorldMatrix(true, true); const S = arm.getWorldPosition(new THREE.Vector3()), e = g.f.getWorldPosition(new THREE.Vector3()), h0 = g.h.getWorldPosition(new THREE.Vector3()), L = S.distanceTo(e) + e.distanceTo(h0), sy = Math.sin(a.yaw), cy = Math.cos(a.yaw);
  const T = new THREE.Vector3(S.x + (sy * .50 - cy * .34) * L, S.y - (.66 - bob * .03) * L, S.z + (cy * .50 + sy * .34) * L); /* 手臂往外张一点：从背后也看得见手提着灯 */ reach(a, 'Right', h0.lerp(T, w));
  // 手腕：手指顺着小臂略往下，手背朝上；提把横着握（食指在左）
  const p = (o: THREE.Object3D) => o.getWorldPosition(new THREE.Vector3()), H = p(g.h); F.copy(H).sub(p(g.f)).normalize(); F.y -= .12; F.normalize(); K.set(cy, 0, -sy);
  basis(M1, p(g.mid).sub(H), p(g.idx).sub(p(g.pky))); basis(M2, F, K); q3.setFromRotationMatrix(M2.multiply(M1.transpose())); g.h.getWorldQuaternion(q2); q1.copy(q3).multiply(q2); q2.slerp(q1, w); g.h.parent!.getWorldQuaternion(q1).invert(); g.h.quaternion.copy(q1.multiply(q2));
  const H8 = handsOf(m); if (H8) { H8.grip('Right', .019, w); H8.bar('Right', .019, out); return true; } // 手指和拇指真的扣住木把（src/hands.ts）
  for (const s of g.seg) s.b.quaternion.copy(s.q0).multiply(q1.setFromAxisAngle(s.ax, s.a * w)); g.h.updateWorldMatrix(false, true);
  const A1 = p(g.idx), B1 = p(g.pky), H2 = p(g.h); out.copy(A1).add(B1).multiplyScalar(.5); F.copy(out).sub(H2); const l = F.length(); F.normalize(); K.copy(A1).sub(B1).normalize(); N.copy(K).cross(F).normalize(); out.addScaledVector(N, l * .30).addScaledVector(F, l * .02); return true;
}
/** 不用手提的时候挂在腰边：胯骨右侧（世界坐标） */
export function belt(a: Actor, out: THREE.Vector3) { const h = a.model?.getObjectByName('Hips') ?? a.model?.getObjectByName('mixamorigHips') ?? a.model?.getObjectByName('mixamorig:Hips'); if (h) h.getWorldPosition(out); else out.set(a.pos.x, a.pos.y + a.def.height * .48, a.pos.z); const r = a.def.height * .135; out.x -= Math.cos(a.yaw) * r; out.z += Math.sin(a.yaw) * r; out.y += .02; return out; }
/** 两只手握住一根横杆：C = 握的地方（世界坐标），两手左右分开 half 米，r = 杆子半径；粗木头（7 厘米以上）从下面托住，手指从前面包上来 */
export function gripBar(a: Actor, C: THREE.Vector3, half: number, r = .030) {
  const m = a.model; if (!m) return; const H8 = handsOf(m); const cy = Math.cos(a.yaw), sy = Math.sin(a.yaw), T = new THREE.Vector3();
  if (H8) {
    if (r >= .07) { r *= .92; const q = handPair(a, r, half, 0, (k) => [new THREE.Vector3(-k * .15, .66, .74), new THREE.Vector3(0, .75, -.66)]); for (const p of q) { p.o.x += sy * .035; p.o.z += cy * .035; } /* 手再往前托一点，手指从前面扣上来 */ pull(C, q, .16); return place(a, C, q, r, 1.6); }
    // 手从肩膀朝杆子伸过去，手心压在杆子上：杆子低就往下压，杆子高就往上抓
    const q = handPair(a, r, half, 0, (_k, S) => { const d = C.clone().sub(S), fw = Math.max(.02, d.x * sy + d.z * cy), n = Math.atan2(d.y, fw) * (d.y > 0 ? .95 : .8) - .12, c = Math.cos(n), u = Math.sin(n); return [new THREE.Vector3(0, u, c), new THREE.Vector3(0, -c, u)]; }); return place(a, C, q, r);
  }
  for (const side of ['Left', 'Right'] as const) { const k = side === 'Left' ? 1 : -1, g = gripOf(m, side); T.set(C.x + cy * k * half - sy * .045, C.y + .035, C.z - sy * k * half - cy * .045); reach(a, side, T); if (g) { for (const s of g.seg) s.b.quaternion.copy(s.q0).multiply(q1.setFromAxisAngle(s.ax, s.a * .8)); g.h.updateWorldMatrix(false, true); } }
}
interface Pair { side: 'Left' | 'Right'; f: THREE.Vector3; pal: THREE.Vector3; S: THREE.Vector3; len: number; o: THREE.Vector3 }
/** 两只手怎么摆：dir 给出每只手的手指朝向和手心朝向（x = 他的左边、y = 上、z = 前） */
function handPair(a: Actor, r: number, half: number, ahead: number, dir: (k: number, S: THREE.Vector3) => [THREE.Vector3, THREE.Vector3]): Pair[] {
  const H8 = handsOf(a.model)!, cy = Math.cos(a.yaw), sy = Math.sin(a.yaw), D3 = (v: THREE.Vector3) => v.set(cy * v.x + sy * v.z, v.y, -sy * v.x + cy * v.z), W = (o: THREE.Object3D) => o.getWorldPosition(new THREE.Vector3());
  return (['Left', 'Right'] as const).map((side) => { const k = side === 'Left' ? 1 : -1, h = H8.h[side]!, S = W(h.fore.parent!), E = W(h.fore), [f, pal] = dir(k, S); D3(f); D3(pal); return { side, f, pal, S, len: (E.distanceTo(S) + W(h.hand).distanceTo(E)) * .92, o: D3(new THREE.Vector3(k * half, 0, k * ahead)).sub(H8.offset(side, r, f, pal)) }; });
}
/** 够不着就把东西往身边挪，最多挪 max 米 */
function pull(C: THREE.Vector3, two: Pair[], max: number) { const C0 = C.clone(), v = new THREE.Vector3(); for (let i = 0; i < 4; i++) for (const q of two) { v.copy(C).add(q.o).sub(q.S); const d = v.length(); if (d > q.len) C.addScaledVector(v, (q.len - d) / d); } v.copy(C).sub(C0); const d = v.length(); if (d > max) C.copy(C0).addScaledVector(v, max / d); }
function place(a: Actor, C: THREE.Vector3, two: Pair[], r: number, bend = .85) {
  const H8 = handsOf(a.model)!; for (const q of two) {
    for (let i = 0; i < 3; i++) { // 手腕最多弯 50 度：弯过头手套和小臂会断开，就让整只手顺着小臂转回来一点
      reach(a, q.side, C.clone().add(q.o)); const h = H8.h[q.side]!, d = h.hand.getWorldPosition(new THREE.Vector3()).sub(h.fore.getWorldPosition(new THREE.Vector3())).normalize(), f = q.f.clone().normalize(), n = d.angleTo(f); if (n <= bend + .02) break;
      const R = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3().crossVectors(f, d).normalize(), n - bend); q.o.add(H8.offset(q.side, r, q.f, q.pal)); q.f.applyQuaternion(R); q.pal.applyQuaternion(R); q.o.sub(H8.offset(q.side, r, q.f, q.pal));
    }
    reach(a, q.side, C.clone().add(q.o)); H8.turn(q.side, q.f, q.pal); H8.grip(q.side, r);
  }
}
/** 两手一前一后抓住一根朝前拉的绳子：C = 两手中间（世界坐标，够不着会改成够得着的地方），r = 绳子半径 */
export function gripRope(a: Actor, C: THREE.Vector3, r = .033, gap = .05) {
  if (!handsOf(a.model)) return gripBar(a, C, gap, r); const q = handPair(a, r, 0, gap, (k) => [new THREE.Vector3(-k * .50, -.45, .70), new THREE.Vector3(-k * .75, .65, 0)]); pull(C, q, 1); place(a, C, q, r);
}
/** 蹲下：胯往下放 drop 米，两脚留在原地、膝盖向前弯，上身前倾 lean 弧度（在动画之后调） */
const squats = new WeakMap<THREE.Object3D, Record<string, THREE.Object3D>>();
export function squat(a: Actor, drop: number, lean: number, fwd = -.35, head = .45) {
  const m = a.model; if (!m) return; let g = squats.get(m); if (!g) { g = {}; const G = g; m.traverse((o) => { if ((o as THREE.Bone).isBone) G[o.name.replace(/^mixamorig:?/, '')] = o; }); squats.set(m, g); }
  const hip = g.Hips; if (!hip || !g.LeftUpLeg || !g.LeftFoot) return; m.updateWorldMatrix(true, true); const sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), W = (o: THREE.Object3D) => o.getWorldPosition(new THREE.Vector3());
  const feet = (['Left', 'Right'] as const).map((k) => { const f = W(g![k + 'Foot']); const s = k === 'Left' ? 1 : -1; f.set(a.pos.x + cy * s * .13 + sy * (k === 'Left' ? .10 : -.12), f.y, a.pos.z - sy * s * .13 + cy * (k === 'Left' ? .10 : -.12)); return f; }), H = W(hip); H.y -= drop; H.x += sy * drop * fwd; H.z += cy * drop * fwd; hip.parent!.worldToLocal(H); hip.position.copy(H); hip.updateWorldMatrix(false, true);
  (['Left', 'Right'] as const).forEach((k, i) => { const u = g![k + 'UpLeg'], l = g![k + 'Leg'], f = g![k + 'Foot'], S = W(u), l1 = W(l).distanceTo(S), l2 = W(f).distanceTo(W(l)), T = feet[i], dir = T.clone().sub(S), d = Math.min(dir.length(), (l1 + l2) * .985); dir.normalize(); const al = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - al * al)), s = k === 'Left' ? 1 : -1, pole = new THREE.Vector3(sy + cy * s * .35, .15, cy - sy * s * .35); pole.addScaledVector(dir, -pole.dot(dir)).normalize(); const fq = f.getWorldQuaternion(new THREE.Quaternion()); aim(u, l, S.clone().addScaledVector(dir, al).addScaledVector(pole, h)); aim(l, f, S.clone().addScaledVector(dir, d)); f.parent!.getWorldQuaternion(q1).invert(); f.quaternion.copy(q1.multiply(fq)); f.updateWorldMatrix(false, true); });
  const sp = g.Spine; if (sp) { q1.setFromAxisAngle(V.set(cy, 0, -sy), lean); sp.getWorldQuaternion(q2).premultiply(q1); sp.parent!.getWorldQuaternion(q1).invert(); sp.quaternion.copy(q1.multiply(q2)); sp.updateWorldMatrix(false, true); } const nk = g.Neck; if (nk) { q1.setFromAxisAngle(V.set(cy, 0, -sy), -lean * head); nk.getWorldQuaternion(q2).premultiply(q1); nk.parent!.getWorldQuaternion(q1).invert(); nk.quaternion.copy(q1.multiply(q2)); nk.updateWorldMatrix(false, true); }
}
