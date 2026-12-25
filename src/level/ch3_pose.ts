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
