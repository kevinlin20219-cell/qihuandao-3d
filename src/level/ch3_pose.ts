// 坐着的姿势：在动画之后把腿弯到坐姿（大腿放平、小腿垂下），上身照常跟着动画动。没有正式模型的灰盒小人不处理。
import * as THREE from 'three';
import type { Actor } from '../actor';

const X = new THREE.Vector3(1, 0, 0), q = new THREE.Quaternion();
interface Legs { b: THREE.Bone; q0: THREE.Quaternion; a: number; z: number }
const cache = new WeakMap<THREE.Object3D, Legs[]>();
/** 坐下时整个人要降多少（米）：臀部落到座板上 */
export const sitDrop = (a: Actor) => (a.model ? a.def.height * .42 - .20 : 0);
export function sit(a: Actor) {
  const m = a.model; if (!m) return; let L = cache.get(m);
  if (!L) { L = []; m.traverse((o) => { const b = o as THREE.Bone; if (!b.isBone) return; const n = b.name.replace(/^mixamorig:?/, ''), s = n.startsWith('Left') ? 1 : -1; if (/^(Left|Right)UpLeg$/.test(n)) L!.push({ b, q0: b.quaternion.clone(), a: -1.45, z: s * .10 }); else if (/^(Left|Right)Leg$/.test(n)) L!.push({ b, q0: b.quaternion.clone(), a: 1.30, z: 0 }); }); cache.set(m, L); }
  for (const l of L) { l.b.quaternion.copy(l.q0).multiply(q.setFromAxisAngle(X, l.a)); }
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
