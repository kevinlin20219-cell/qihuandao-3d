// 12-19 第二章握杆：角色守岗时，双手在游戏里实时对准杆子（不再靠烘焙动作去碰运气）。
// 做法：动作照常播放；每帧在动作之后：（可选）上身前倾/后仰 → 把掌心中心（不是手腕）用两节臂 IK 拉到杆轴线上 →
// 手腕转到掌心朝杆 → 再 IK 一次收回偏差 → 手指按杆粗细弯到够包住为止。进出岗位时按权重淡入淡出。
// 12-19 代码评审后重写：缓存骨头、掌心法线按需算、手指按目标角弯（已经弯够的不再动）、
// 手腕按掌面点对齐、零长度杆先判断再快照、尽量不分配对象。
import * as THREE from 'three';
import { solveArmContact } from '../codex/bridge_grip_ik';
import type { Actor } from '../actor';

type Side = 'Left' | 'Right';
interface HandRig {
  arm: THREE.Object3D; fore: THREE.Object3D; hand: THREE.Object3D;
  mid: THREE.Object3D; index: THREE.Object3D; pinky: THREE.Object3D; thumb1: THREE.Object3D | null;
  palm: THREE.Vector3;             // 掌面中心（手骨局部坐标，不含杆半径；用时再沿掌心法线加 半径 + 皮厚）
  fingers: THREE.Object3D[][];     // 四指各 3 节（+ 指尖）
  thumb: THREE.Object3D[];
}
interface ModelRig { L: HandRig; R: HandRig; spine: THREE.Object3D | null; bones: THREE.Object3D[]; pre: THREE.Quaternion[]; post: THREE.Quaternion[]; dirty: boolean }
const rigs = new WeakMap<THREE.Object3D, ModelRig | null>();
const SKIN = 0.012;
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _d = new THREE.Vector3(), _e = new THREE.Vector3();
const _n = new THREE.Vector3(), _ax = new THREE.Vector3(), _t = new THREE.Vector3(), _w = new THREE.Vector3(), _ctr = new THREE.Vector3(), _ab = new THREE.Vector3();
const _q = new THREE.Quaternion(), _qw = new THREE.Quaternion(), _qp = new THREE.Quaternion();

/** 手掌法线（世界坐标，从掌心朝外）：食指根→小指根 × 手腕→中指根，用拇指根定朝向 */
function palmNormal(r: HandRig, out: THREE.Vector3) {
  r.hand.getWorldPosition(_a); r.mid.getWorldPosition(_b); r.index.getWorldPosition(_c); r.pinky.getWorldPosition(_d);
  _c.sub(_d); _b.sub(_a); out.crossVectors(_c, _b).normalize();
  if (r.thumb1) { r.thumb1.getWorldPosition(_d); _d.sub(_a); if (out.dot(_d) < 0) out.negate(); }
  return out;
}

function handRig(model: THREE.Object3D, side: Side): HandRig | null {
  const g = (n: string) => model.getObjectByName(side + n) ?? null;
  const arm = g('Arm'), fore = g('ForeArm'), hand = g('Hand'), mid = g('HandMiddle1'), index = g('HandIndex1'), pinky = g('HandPinky1');
  if (!arm || !fore || !hand || !mid || !index || !pinky) return null;
  const r: HandRig = { arm, fore, hand, mid, index, pinky, thumb1: g('HandThumb1'), palm: new THREE.Vector3(),
    fingers: ['Index', 'Middle', 'Ring', 'Pinky'].map((f) => [1, 2, 3, 4].map((k) => g(`Hand${f}${k}`)).filter(Boolean) as THREE.Object3D[]),
    thumb: [2, 3, 4].map((k) => g(`HandThumb${k}`)).filter(Boolean) as THREE.Object3D[] };
  // 掌面中心：手腕到中指根的 62% 处，再往掌心方向 1 cm（手骨局部坐标，和姿势无关）
  model.updateWorldMatrix(true, true); palmNormal(r, _n);
  hand.getWorldPosition(_a); mid.getWorldPosition(_b); _e.copy(_a).lerp(_b, 0.62).addScaledVector(_n, 0.01);
  r.palm.copy(hand.worldToLocal(_e));
  return r;
}
function rigOf(model: THREE.Object3D): ModelRig | null {
  if (rigs.has(model)) return rigs.get(model)!;
  const L = handRig(model, 'Left'), R = handRig(model, 'Right');
  if (!L || !R) { rigs.set(model, null); return null; }
  const spine = model.getObjectByName('Spine1') ?? null;
  const bones = [...(spine ? [spine] : []), ...[L, R].flatMap((h) => [h.arm, h.fore, h.hand, ...h.fingers.flat(), ...h.thumb])];
  const m: ModelRig = { L, R, spine, bones, pre: bones.map(() => new THREE.Quaternion()), post: bones.map(() => new THREE.Quaternion()), dirty: false };
  rigs.set(model, m); return m;
}

// 为什么要还原：three 的 PropertyMixer 在动作值和上一帧一样时不写回骨头（定格帧、暂停、权重不变的循环段都会这样），
// 那 IK 上一帧写进去的旋转就会留下来，下一帧再叠一次，越拧越歪。所以每帧开始先看：骨头还是上一帧我们写的值 → 还原成改之前的值。
function restore(m: ModelRig) {
  if (!m.dirty) return;
  m.bones.forEach((b, i) => { if (b.quaternion.equals(m.post[i])) b.quaternion.copy(m.pre[i]); });
  m.dirty = false;
}

/** 绕世界轴转一根骨头（父骨不动），只更新它自己和子骨的世界矩阵 */
function rotateWorld(bone: THREE.Object3D, axis: THREE.Vector3, ang: number) {
  _q.setFromAxisAngle(axis, ang); bone.getWorldQuaternion(_qw); _qw.premultiply(_q);
  if (bone.parent) bone.parent.getWorldQuaternion(_qp).invert(); else _qp.identity();
  bone.quaternion.copy(_qp.multiply(_qw)); bone.updateWorldMatrix(false, true);
}

/**
 * 手指弯到「刚好包住半径 r 的杆」：每根手指先量现在从手掌方向到指尖弯了多少（动作本身可能已经握拳），
 * 不够目标角才补，补的量按 4:3.5:2.5 分到三节；够了就不动（不会把动作里握紧的拳掰开）。
 * 转轴固定用「手掌方向 × 掌心法线」，这样指节弯过 90° 以后也不会反着转。
 */
function curl(r: HandRig, n: THREE.Vector3, radius: number, amount: number) {
  if (amount <= 0) return;
  const target = THREE.MathUtils.clamp(3.2 - 24 * radius, 1.6, 2.7); // 细把手（半径 2.6 cm）约 148°，撑杆（5.5 cm）约 108°
  r.hand.getWorldPosition(_a); r.mid.getWorldPosition(_b); const dir = _d.copy(_b).sub(_a).normalize();
  _ax.crossVectors(dir, n).normalize(); // 绕它正转 = 朝掌心弯
  const share = [0.4, 0.35, 0.25];
  for (const ch of r.fingers) {
    if (ch.length < 3) continue;
    ch[ch.length - 1].getWorldPosition(_b); ch[ch.length - 2].getWorldPosition(_c); _e.copy(_b).sub(_c).normalize();
    let flex = Math.atan2(_e.dot(n), _e.dot(dir)); if (flex < -Math.PI / 2) flex += Math.PI * 2;
    const need = (target - flex) * amount; if (need <= 0.02) continue;
    for (let k = 0; k < 3 && k < ch.length - 1; k++) rotateWorld(ch[k], _ax, need * share[k]);
  }
  for (const b of r.thumb.slice(0, 2)) rotateWorld(b, _ax, 0.25 * amount);
}

export interface GripBar { a: THREE.Vector3; b: THREE.Vector3; radius: number; }
export interface GripStats { left: number; right: number; weight: number }

/** 离开岗位、离开章节时调用：把没被动作覆盖的骨头还原 */
export function releaseGrip(actor: Actor) { const m = actor.model ? rigs.get(actor.model) : null; if (m) { restore(m); actor.model!.updateWorldMatrix(true, true); } }

/**
 * 双手握住一根杆（世界坐标线段 a→b）。每只手取它当前掌心在杆轴线上的最近点为目标；两手至少隔 gap 米。
 * pin 给了就用固定点（杆上的参数 0..1）。lean：上身绕左右轴转（正 = 后仰，负 = 前倾），在手臂 IK 之前做。
 */
export function gripBar(actor: Actor, bar: GripBar, weight: number, opts: { gap?: number; pin?: Partial<Record<Side, number>>; curl?: number; lean?: number } = {}): GripStats | null {
  const model = actor.model; if (!model) return null;
  const m = rigOf(model); if (!m) return null;
  restore(m);
  _ab.copy(bar.b).sub(bar.a); const len2 = _ab.lengthSq();
  if (weight <= 0.001 || len2 < 1e-8) return null;
  model.updateWorldMatrix(true, true);
  m.bones.forEach((b, i) => m.pre[i].copy(b.quaternion)); m.dirty = true;
  if (opts.lean && m.spine) { _w.set(1, 0, 0).transformDirection(actor.root.matrixWorld); rotateWorld(m.spine, _w, -opts.lean * weight); }
  const r = bar.radius + SKIN;
  const centre = (h: HandRig, n: THREE.Vector3, out: THREE.Vector3) => h.hand.localToWorld(out.copy(h.palm)).addScaledVector(n, r);
  const param = (h: HandRig) => { palmNormal(h, _n); centre(h, _n, _t); return THREE.MathUtils.clamp(_t.sub(bar.a).dot(_ab) / len2, 0, 1); };
  let uL = opts.pin?.Left ?? param(m.L), uR = opts.pin?.Right ?? param(m.R);
  const gap = Math.min(0.9, (opts.gap ?? 0.12) / Math.sqrt(len2));
  if (Math.abs(uL - uR) < gap) { const mid = THREE.MathUtils.clamp((uL + uR) / 2, gap / 2, 1 - gap / 2), s = uL <= uR ? -1 : 1; uL = mid + s * gap / 2; uR = mid - s * gap / 2; }
  const stats: GripStats = { left: 0, right: 0, weight };
  for (const [h, u, side] of [[m.L, uL, 'Left'], [m.R, uR, 'Right']] as const) {
    _t.copy(bar.a).addScaledVector(_ab, u); // 目标：杆轴线上的点
    for (let it = 0; it < 2; it++) {
      // IK 解的是手腕：手腕目标 = 目标 − (掌心中心 − 手腕)
      palmNormal(h, _n); centre(h, _n, _ctr); h.hand.getWorldPosition(_w);
      solveArmContact(THREE, h.arm, h.fore, h.hand, _w.add(_t).sub(_ctr), weight);
      // 手腕转：让掌心法线指向「掌面点 → 杆轴」（只取垂直于杆的分量）
      palmNormal(h, _n); h.hand.localToWorld(_e.copy(h.palm)); _c.copy(_t).sub(_e); _d.copy(_ab).normalize(); _c.addScaledVector(_d, -_c.dot(_d));
      if (_c.lengthSq() > 1e-6) { _c.normalize(); const ang = Math.acos(THREE.MathUtils.clamp(_n.dot(_c), -1, 1)); if (ang > 1e-3) { _w.crossVectors(_n, _c).normalize(); rotateWorld(h.hand, _w, Math.min(ang, 1.2) * weight); } }
    }
    palmNormal(h, _n); centre(h, _n, _ctr); h.hand.getWorldPosition(_w);
    solveArmContact(THREE, h.arm, h.fore, h.hand, _w.add(_t).sub(_ctr), weight);
    palmNormal(h, _n); curl(h, _n, bar.radius, (opts.curl ?? 1) * weight);
    const after = centre(h, palmNormal(h, _n), _ctr).distanceTo(_t);
    if (side === 'Left') stats.left = after; else stats.right = after;
  }
  m.bones.forEach((b, i) => m.post[i].copy(b.quaternion));
  return stats;
}

/** 两只手掌握杆中心（世界坐标）。radius = 手里东西的半径 */
export function palmCentres(actor: Actor, radius = 0.03): { Left: THREE.Vector3; Right: THREE.Vector3 } | null {
  const model = actor.model; if (!model) return null; const m = rigOf(model); if (!m) return null;
  model.updateWorldMatrix(true, true);
  const f = (h: HandRig) => h.hand.localToWorld(h.palm.clone()).addScaledVector(palmNormal(h, new THREE.Vector3()), radius + SKIN);
  return { Left: f(m.L), Right: f(m.R) };
}
