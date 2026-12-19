// 12-19 第二章握杆：角色守岗时，双手在游戏里实时对准杆子（不再靠烘焙动作去碰运气）。
// 做法：动作照常播放；每帧在动作之后，把手掌中心（不是手腕）用两节臂 IK 拉到杆子轴线上最近的点，
// 再把手指朝掌心弯，包住杆子。进出岗位时按权重淡入淡出。
import * as THREE from 'three';
import { solveArmContact } from '../codex/bridge_grip_ik';
import type { Actor } from '../actor';

type Side = 'Left' | 'Right';
interface HandRig {
  arm: THREE.Object3D; fore: THREE.Object3D; hand: THREE.Object3D;
  socket: THREE.Vector3;           // 手掌握杆中心，手骨局部坐标
  fingers: THREE.Object3D[][];     // 四指各 3 节
  thumb: THREE.Object3D[];
}
const rigs = new WeakMap<THREE.Object3D, Partial<Record<Side, HandRig>>>();
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _n = new THREE.Vector3(), _d = new THREE.Vector3();
const _q = new THREE.Quaternion(), _qw = new THREE.Quaternion(), _qp = new THREE.Quaternion();

/** 手掌法线（世界坐标，从掌心朝外）：食指根→小指根 与 手腕→中指根 的叉积，用拇指根确定朝向 */
function palmNormal(hand: THREE.Object3D, side: Side, out: THREE.Vector3) {
  const m = hand.getObjectByName(side + 'HandMiddle1'), i = hand.getObjectByName(side + 'HandIndex1'), p = hand.getObjectByName(side + 'HandPinky1'), t = hand.getObjectByName(side + 'HandThumb1');
  if (!m || !i || !p) return out.set(0, -1, 0);
  hand.getWorldPosition(_a); m.getWorldPosition(_b); i.getWorldPosition(_c); p.getWorldPosition(_d);
  _c.sub(_d); _b.sub(_a); out.crossVectors(_c, _b).normalize();
  if (t) { t.getWorldPosition(_d); _d.sub(_a); if (out.dot(_d) < 0) out.negate(); }
  return out;
}

function rigFor(model: THREE.Object3D, side: Side, radius: number): HandRig | null {
  let r = rigs.get(model); if (!r) { r = {}; rigs.set(model, r); }
  if (r[side]) return r[side]!;
  const arm = model.getObjectByName(side + 'Arm'), fore = model.getObjectByName(side + 'ForeArm'), hand = model.getObjectByName(side + 'Hand');
  const mid = model.getObjectByName(side + 'HandMiddle1');
  if (!arm || !fore || !hand || !mid) return null;
  model.updateWorldMatrix(true, true);
  // 掌心中心：手腕到中指根的 55%，再朝掌心方向偏一个杆子半径（杆子轴线就在握拳的中心）
  palmNormal(hand, side, _n); const hp = hand.getWorldPosition(new THREE.Vector3()), mp = mid.getWorldPosition(new THREE.Vector3());
  const w = hp.lerp(mp, 0.62).addScaledVector(_n, radius + 0.012);
  const socket = hand.worldToLocal(w.clone());
  const fingers = ['Index', 'Middle', 'Ring', 'Pinky'].map((f) => [1, 2, 3].map((k) => model.getObjectByName(`${side}Hand${f}${k}`)).filter(Boolean) as THREE.Object3D[]);
  const thumb = [2, 3].map((k) => model.getObjectByName(`${side}HandThumb${k}`)).filter(Boolean) as THREE.Object3D[];
  const rig = { arm, fore, hand, socket, fingers, thumb }; r[side] = rig; return rig;
}

/** 把一根骨头在世界空间里绕 axis 转 ang（保持父骨不动） */
function rotateWorld(bone: THREE.Object3D, axis: THREE.Vector3, ang: number) {
  _q.setFromAxisAngle(axis, ang); bone.getWorldQuaternion(_qw); _qw.premultiply(_q);
  if (bone.parent) bone.parent.getWorldQuaternion(_qp).invert(); else _qp.identity();
  bone.quaternion.copy(_qp.multiply(_qw)); bone.updateWorldMatrix(false, true);
}

/** 手指朝掌心弯：每节绕「骨头方向 × 掌心法线」转 */
function curl(rig: HandRig, side: Side, amount: number) {
  if (amount <= 0) return;
  for (const chain of rig.fingers) for (let k = 0; k < chain.length; k++) {
    const b = chain[k], child = chain[k + 1] ?? b.children[0];
    if (!child) continue;
    palmNormal(rig.hand, side, _n);
    b.getWorldPosition(_a); child.getWorldPosition(_b); _b.sub(_a).normalize();
    _c.crossVectors(_b, _n); if (_c.lengthSq() < 1e-6) continue; _c.normalize();
    rotateWorld(b, _c, amount * [0.95, 1.15, 0.8][k]);
  }
  for (const b of rig.thumb) {
    const child = b.children[0]; if (!child) continue;
    palmNormal(rig.hand, side, _n);
    b.getWorldPosition(_a); child.getWorldPosition(_b); _b.sub(_a).normalize();
    _c.crossVectors(_b, _n); if (_c.lengthSq() < 1e-6) continue; _c.normalize();
    rotateWorld(b, _c, amount * 0.45);
  }
}

// 动作没有驱动的骨头（例如某些片段不带手指），IK 改过的旋转会留到下一帧再叠加。
// 每帧开始时：骨头还是上一帧我们写的值 → 说明动作没覆盖它 → 先还原成改之前的值
const touched = new WeakMap<THREE.Object3D, { bones: THREE.Object3D[]; pre: THREE.Quaternion[]; post: THREE.Quaternion[] }>();
function bonesOf(model: THREE.Object3D) { const r = rigs.get(model); const out: THREE.Object3D[] = []; for (const k of ['Left', 'Right'] as const) { const g = r?.[k]; if (g) out.push(g.arm, g.fore, g.hand, ...g.fingers.flat(), ...g.thumb); } return out; }
function restore(model: THREE.Object3D) {
  const t = touched.get(model); if (!t) return;
  t.bones.forEach((b, i) => { if (b.quaternion.equals(t.post[i])) b.quaternion.copy(t.pre[i]); });
  touched.delete(model); model.updateWorldMatrix(true, true);
}
function snapshot(model: THREE.Object3D) { const bones = bonesOf(model); touched.set(model, { bones, pre: bones.map((b) => b.quaternion.clone()), post: [] }); }
function commit(model: THREE.Object3D) { const t = touched.get(model); if (t) t.post = t.bones.map((b) => b.quaternion.clone()); }
/** 离开岗位后调用一次：把没被动作覆盖的骨头还原 */
export function releaseGrip(actor: Actor) { if (actor.model) restore(actor.model); }

export interface GripBar { a: THREE.Vector3; b: THREE.Vector3; radius: number; }
export interface GripStats { left: number; right: number; weight: number }

/**
 * 双手握住一根杆（世界坐标线段 a→b）。每只手取它当前掌心在杆轴线上的最近点为目标；
 * 两手至少隔 gap 米。pin 给了就用固定点（杆上的参数 0..1），不跟着动作找最近点。
 */
export function gripBar(actor: Actor, bar: GripBar, weight: number, opts: { gap?: number; pin?: Partial<Record<Side, number>>; curl?: number } = {}): GripStats | null {
  const model = actor.model; if (!model) return null;
  restore(model);
  if (weight <= 0.001) return null;
  model.updateWorldMatrix(true, true);
  const L = rigFor(model, 'Left', bar.radius), R = rigFor(model, 'Right', bar.radius);
  if (!L || !R) return null;
  snapshot(model);
  const ab = bar.b.clone().sub(bar.a); const len2 = ab.lengthSq(); if (len2 < 1e-8) return null;
  const param = (rig: HandRig) => { const c = rig.hand.localToWorld(rig.socket.clone()); return Math.max(0, Math.min(1, c.sub(bar.a).dot(ab) / len2)); };
  let uL = opts.pin?.Left ?? param(L), uR = opts.pin?.Right ?? param(R);
  const gap = (opts.gap ?? 0.12) / Math.sqrt(len2);
  if (Math.abs(uL - uR) < gap) { const m = (uL + uR) / 2, s = uL <= uR ? -1 : 1; uL = Math.max(0, Math.min(1, m + s * gap / 2)); uR = Math.max(0, Math.min(1, m - s * gap / 2)); }
  const stats: GripStats = { left: 0, right: 0, weight };
  for (const [rig, u, side] of [[L, uL, 'Left'], [R, uR, 'Right']] as const) {
    const target = bar.a.clone().addScaledVector(ab, u);
    // 目标是掌心中心，IK 解的是手腕：手腕目标 = 目标 - (掌心 - 手腕)
    const centre = rig.hand.localToWorld(rig.socket.clone()), wrist = rig.hand.getWorldPosition(new THREE.Vector3());
    solveArmContact(THREE, rig.arm, rig.fore, rig.hand, wrist.add(target).sub(centre), weight);
    // 手腕转一点，让掌心法线朝向杆轴（手掌包住杆，不是手背贴杆）
    const c2 = rig.hand.localToWorld(rig.socket.clone()); palmNormal(rig.hand, side, _n);
    const toBar = target.clone().sub(rig.hand.getWorldPosition(new THREE.Vector3())); const along = ab.clone().normalize();
    toBar.addScaledVector(along, -toBar.dot(along)); if (toBar.lengthSq() > 1e-6) { toBar.normalize(); _q.setFromUnitVectors(_n, toBar); const ang = 2 * Math.acos(Math.min(1, Math.abs(_q.w))); if (ang > 1e-3) { _c.set(_q.x, _q.y, _q.z).normalize(); rotateWorld(rig.hand, _c, Math.min(ang, 0.9) * weight * 0.6); } }
    // 转完手腕掌心中心会偏，再用一次 IK 收回来
    const centre2 = rig.hand.localToWorld(rig.socket.clone()), wrist2 = rig.hand.getWorldPosition(new THREE.Vector3());
    solveArmContact(THREE, rig.arm, rig.fore, rig.hand, wrist2.add(target).sub(centre2), weight);
    curl(rig, side, (opts.curl ?? 0.9) * weight);
    const after = rig.hand.localToWorld(rig.socket.clone()).distanceTo(target); void c2;
    if (side === 'Left') stats.left = after; else stats.right = after;
  }
  commit(model);
  return stats;
}

/** 两只手掌心中心（世界坐标）。用来让手里拿的道具跟着动作走 */
export function palmCentres(actor: Actor, radius = 0.03): { Left: THREE.Vector3; Right: THREE.Vector3 } | null {
  const model = actor.model; if (!model) return null;
  model.updateWorldMatrix(true, true);
  const L = rigFor(model, 'Left', radius), R = rigFor(model, 'Right', radius); if (!L || !R) return null;
  return { Left: L.hand.localToWorld(L.socket.clone()), Right: R.hand.localToWorld(R.socket.clone()) };
}
