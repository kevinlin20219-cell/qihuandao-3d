// 风暴云桥第三堵墙：甲溯滑出去、甲寻扑过去抓住他，两个人的肢体动作（用户 12-30：这一段没有动作）。
// 只在动画之后改两个人的骨头：站位、时间、台词、镜头都归 ch6_bridge.ts，这里一个也不动。
// 顺序：滑倒，趴着往桥边溜、两手乱扒 → 吊在桥边伸手够哥哥 → 哥哥扑过去，两只手抓住他的手 → 往回拉 → 跪着抱在一起 → 甲溯指着掉下去的游戏机 → 牵着手走。
import * as THREE from 'three';
import type { Actor } from '../actor';
import { gripBar, reach, squat } from './ch3_pose';

type Bones = Record<string, THREE.Object3D>; type Snap = { q: THREE.Quaternion; p: THREE.Vector3 }[];
interface Rig { m: THREE.Object3D; b: Bones; all: THREE.Object3D[]; raw: Snap; left: Snap | null }
const V3 = () => new THREE.Vector3(), Q4 = () => new THREE.Quaternion(), ss = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const wp = (o: THREE.Object3D) => o.getWorldPosition(V3());
/** 骨头在世界里绕轴 ax 再转 an */
function turn(o: THREE.Object3D | undefined, ax: THREE.Vector3, an: number) { if (!o) return; const w = o.getWorldQuaternion(Q4()).premultiply(Q4().setFromAxisAngle(ax, an)); o.quaternion.copy(o.parent!.getWorldQuaternion(Q4()).invert().multiply(w)); o.updateWorldMatrix(false, true); }
/** 骨头转到「子关节朝着 to」 */
function aim(o: THREE.Object3D, kid: THREE.Object3D, to: THREE.Vector3) { const a = wp(o), q = Q4().setFromUnitVectors(wp(kid).sub(a).normalize(), to.clone().sub(a).normalize()), w = o.getWorldQuaternion(Q4()).premultiply(q); o.quaternion.copy(o.parent!.getWorldQuaternion(Q4()).invert().multiply(w)); o.updateWorldMatrix(false, true); }
function hipTo(b: Bones, p: THREE.Vector3) { const h = b.Hips; h.position.copy(h.parent!.worldToLocal(p.clone())); h.updateWorldMatrix(false, true); }

/** 甲溯吓坏了的脸：模型没有表情键（笑脸是雕死的），所以在这一段里临时挪嘴和眉毛附近的点，走完放回原样，模型文件不动。
 * 坐标是模型自己的：脸朝 +x，左右是 z，上下是 y。换了甲溯的模型要重量。 */
class Scare {
  private m: THREE.SkinnedMesh | null = null; private L: number[] = []; private P0: number[] = []; private D: number[] = []; private w = 0;
  private find(model: THREE.Object3D) {
    let m: THREE.SkinnedMesh | null = null; model.traverse((o) => { const k = o as THREE.SkinnedMesh; if (k.isSkinnedMesh && k.name !== 'lids' && !m) m = k; }); this.m = m; this.L = []; this.P0 = []; this.D = []; if (!m) return;
    const P = (m as THREE.SkinnedMesh).geometry.attributes.position, G = (x: number) => Math.exp(-x * x);
    for (let i = 0; i < P.count; i++) {
      const x = P.getX(i), y = P.getY(i), z = P.getZ(i); if (x < .17 || y < .29 || y > .72 || z < -.22 || z > .22) continue;
      const u = z - .004, a = Math.abs(u), W = (1 - ss(.086, .165, a)) * (1 - ss(.436, .474, y)) * ss(.288, .345, y) * ss(.175, .265, x), dz = -u * .40 * W, dx = 4.7 * (u * u - (u + dz) * (u + dz)); // 收窄；往里挪时顺着脸的弧面
      let dy = -W * (.044 * Math.min(1.25, (a / .077) ** 2) + .026 * (1 - ss(.362, .404, y)) * (1 - ss(.022, .072, a))); // 笑口翻成两头往下的弧，下唇再拉低
      const v = Math.abs(z - .004); dy += G((y - .635) / .045) * (.020 * G((v - .068) / .035) - .012 * G((v - .16) / .035)); // 眉头抬、眉梢压
      if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) < 4e-4) continue; this.L.push(i); this.P0.push(x, y, z); this.D.push(dx, dy, dz);
    }
  }
  set(model: THREE.Object3D | null, w: number) {
    if (model && w > 0 && (!this.m || !this.has(model))) { this.put(0); this.find(model); } if (!this.m) return; if (w === this.w || (w > 0 && w < 1 && Math.abs(w - this.w) < .04)) return; this.put(w);
  }
  private has(model: THREE.Object3D) { let o: THREE.Object3D | null = this.m; while (o && o !== model) o = o.parent; return !!o; }
  private put(w: number) { if (!this.m || w === this.w) return; this.w = w; const P = this.m.geometry.attributes.position; this.L.forEach((i, k) => P.setXYZ(i, this.P0[k * 3] + this.D[k * 3] * w, this.P0[k * 3 + 1] + this.D[k * 3 + 1] * w, this.P0[k * 3 + 2] + this.D[k * 3 + 2] * w)); P.needsUpdate = true; }
}

export class Grab {
  private rig = new Map<string, Rig>(); /** 0 没事；1 正在滑；2 吊在桥边；3 抓住以后；4 牵着手走 */
  private face = new Scare(); private mode = 0; private t = 0; private w = 0; private yaw = new Map<string, number>();
  private of(a: Actor): Rig | null {
    const m = a.model as THREE.Object3D | null; if (!m) return null; let r = this.rig.get(a.def.id); if (r && r.m === m) return r; const b: Bones = {}, all: THREE.Object3D[] = []; m.traverse((o) => { if ((o as THREE.Bone).isBone) { b[o.name.replace(/^mixamorig:?/, '')] = o; all.push(o); } });
    if (!b.Hips || !b.Spine || !b.LeftUpLeg || !b.RightUpLeg || !b.LeftArm || !b.RightHand) return null; r = { m, b, all, raw: [], left: null }; this.rig.set(a.def.id, r); return r;
  }
  private snap(r: Rig): Snap { return r.all.map((o) => ({ q: o.quaternion.clone(), p: o.position.clone() })); }
  private set(r: Rig, s: Snap) { r.all.forEach((o, i) => { o.quaternion.copy(s[i].q); o.position.copy(s[i].p); }); }
  /** 动画没重写过的骨头先放回去，不然会一帧帧叠上去 */
  private undo(r: Rig) { if (r.left) r.all.forEach((o, i) => { if (o.quaternion.equals(r.left![i].q)) o.quaternion.copy(r.raw[i].q); if (o.position.equals(r.left![i].p)) o.position.copy(r.raw[i].p); }); r.left = null; }
  /** 几个姿势按分量一层层混上去 */
  private blend(r: Rig, L: [number, () => void][]) {
    this.undo(r); r.raw = this.snap(r); let cur = r.raw; for (const [w, f] of L) { if (w <= .001) continue; this.set(r, r.raw); r.m.updateWorldMatrix(true, true); f(); const s = this.snap(r); cur = cur.map((c, i) => ({ q: c.q.clone().slerp(s[i].q, w), p: c.p.clone().lerp(s[i].p, w) })); }
    this.set(r, cur); r.m.updateWorldMatrix(true, true); r.left = cur;
  }
  reset() { for (const r of this.rig.values()) this.undo(r); this.face.set(null, 0); this.mode = 0; this.t = this.w = 0; }

  /** 趴着：身子往前倒 pitch，两腿拖在后面乱蹬，抬着头；back = 整个人往后挪多少 */
  private prone(a: Actor, b: Bones, pitch: number, hip: number, back: number, kick: number, drop: number) {
    const h = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), R = V3().set(cy, 0, -sy), F = V3().set(sy, 0, cy); hipTo(b, V3().copy(a.pos).addScaledVector(F, -back).setY(a.pos.y + hip * h)); turn(b.Hips, R, pitch);
    for (const s of [1, -1]) { const n = s > 0 ? 'Left' : 'Right', u = b[n + 'UpLeg'], l = b[n + 'Leg'], f = b[n + 'Foot'], k = Math.sin(this.t * 9 + (s > 0 ? 0 : 2.6)) * kick; if (!l || !f) continue; const p = wp(u); aim(u, l, p.clone().addScaledVector(F, -1).addScaledVector(R, s * .22).add(V3().set(0, -drop * .55 + k * .30, 0))); const q = wp(l); aim(l, f, q.clone().addScaledVector(F, -1 + drop * .55).addScaledVector(R, s * .08).add(V3().set(0, -drop * 1.4 + k * .75 + .10, 0))); }
    turn(b.Spine1 ?? b.Spine, R, -pitch * .16); turn(b.Neck, R, -pitch * .34); turn(b.Head, R, -pitch * .26);
  }
  /** 单膝跪低、上身往前探：hip 是胯离地多高 */
  private lunge(a: Actor, b: Bones, hip: number, lean: number, back: number, side = 0, lead: 1 | -1 = 1 /* 哪条腿在前：1 左 -1 右 */) {
    const h = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), R = V3().set(cy, 0, -sy), F = V3().set(sy, 0, cy); hipTo(b, V3().copy(a.pos).addScaledVector(F, -back).addScaledVector(R, side).setY(a.pos.y + hip * h)); const H = wp(b.Hips);
    const leg = (n: string, s: number, foot: THREE.Vector3, knee: THREE.Vector3) => { const u = b[n + 'UpLeg'], l = b[n + 'Leg'], f = b[n + 'Foot']; if (!l || !f) return; const S = wp(u), l1 = wp(l).distanceTo(S), l2 = wp(f).distanceTo(wp(l)), dir = foot.clone().sub(S), d = Math.min(dir.length(), (l1 + l2) * .985), fq = f.getWorldQuaternion(Q4()); dir.normalize(); const al = (l1 * l1 - l2 * l2 + d * d) / (2 * d), hh = Math.sqrt(Math.max(0, l1 * l1 - al * al)), pole = knee.clone().addScaledVector(dir, -knee.dot(dir)).normalize(); aim(u, l, S.clone().addScaledVector(dir, al).addScaledVector(pole, hh)); aim(l, f, S.clone().addScaledVector(dir, d)); f.quaternion.copy(f.parent!.getWorldQuaternion(Q4()).invert().multiply(s > 0 ? fq : Q4().setFromAxisAngle(R, .9).multiply(fq))); f.updateWorldMatrix(false, true); };
    leg(lead > 0 ? 'Left' : 'Right', 1, V3().copy(H).addScaledVector(F, h * .17).addScaledVector(R, lead * h * .10).setY(a.pos.y + h * .055), F.clone().add(V3().set(0, .8, 0))); // 前腿踩着
    leg(lead > 0 ? 'Right' : 'Left', -1, V3().copy(H).addScaledVector(F, -h * .23).addScaledVector(R, -lead * h * .09).setY(a.pos.y + h * .085), F.clone().add(V3().set(0, -.9, 0))); // 后腿跪着
    turn(b.Spine, R, lean * .6); turn(b.Spine1, R, lean * .4); turn(b.Neck, R, -lean * .35); turn(b.Head, R, -lean * .20);
  }
  /** 双膝跪着：胯在膝盖上方，小腿往后平放 */
  private kneel(a: Actor, b: Bones, lean: number, fwd: number, side: number) {
    const h = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), R = V3().set(cy, 0, -sy), F = V3().set(sy, 0, cy), th = wp(b.LeftUpLeg).distanceTo(wp(b.LeftLeg)), drop = wp(b.Hips).y - wp(b.LeftUpLeg).y;
    hipTo(b, V3().copy(a.pos).addScaledVector(F, fwd).addScaledVector(R, side).setY(a.pos.y + th * .97 + drop + h * .05));
    for (const s of [1, -1]) { const n = s > 0 ? 'Left' : 'Right', u = b[n + 'UpLeg'], l = b[n + 'Leg'], f = b[n + 'Foot'], t = b[n + 'ToeBase']; if (!l || !f) continue; const p = wp(u); aim(u, l, p.clone().addScaledVector(F, .20).addScaledVector(R, s * .05).add(V3().set(0, -1, 0))); aim(l, f, wp(l).addScaledVector(F, -1).add(V3().set(0, .03, 0))); if (t) aim(f, t, wp(f).addScaledVector(F, -.8).add(V3().set(0, -.6, 0))); }
    turn(b.Spine, R, lean * .6); turn(b.Spine1, R, lean * .4);
  }
  /** 每帧，动画更新完以后调。sliding = 甲溯正在往外滑；slip = 抓弟弟这一段；hand = 刚抓回来、还没走远 */
  late(big: Actor | undefined, kid: Actor | undefined, sliding: boolean, slip: { t: number; ok: boolean } | null, hand: boolean, dt: number, toy: THREE.Vector3 | null) {
    const m = slip ? (slip.ok ? 3 : 2) : sliding || this.mode === 1 /* 滑到头、还没轮到按 E 的那一小会儿，别站起来 */ ? 1 : hand ? 4 : 0; if (m !== this.mode) { if (!(m === 2 && this.mode === 1)) this.t = 0; if (m === 1) { this.w = 0; this.yaw.clear(); } this.mode = m; } this.t += dt; this.face.set(kid?.model ?? null, !m || m === 4 ? 0 : m === 1 ? ss(0, .25, this.t) : m === 2 ? 1 : 1 - .75 * ss(1.7, 2.6, this.t) - .25 * ss(5.4, 6.2, this.t));
    if (!m || !big || !kid) { for (const r of this.rig.values()) this.undo(r); return; } const A = this.of(big), K = this.of(kid); if (!A || !K) return; const t = this.t, hk = kid.def.height, hb = big.def.height, up = V3().set(0, 1, 0);
    if (m === 4) { // 牵手：走远了或者跑起来就慢慢松开
      const d = Math.hypot(big.pos.x - kid.pos.x, big.pos.z - kid.pos.z), w = ss(1.15, .75, d) * (1 - ss(5, 6.5, t)), C = V3().copy(big.pos).add(kid.pos).multiplyScalar(.5).setY(kid.pos.y + hk * .40), side = (a: Actor, o: Actor) => ((o.pos.x - a.pos.x) * Math.cos(a.yaw) - (o.pos.z - a.pos.z) * Math.sin(a.yaw) > 0 ? 'Left' : 'Right') as 'Left' | 'Right';
      this.blend(K, [[w, () => reach(kid, side(kid, big), C)]]); this.blend(A, [[w, () => reach(big, side(big, kid), C)]]); return;
    }
    // 两个人一直看着对方（滑的时候、吊着的时候、抓住以后）
    const face = (a: Actor, o: Actor, k: number) => { const y = Math.atan2(o.pos.x - a.pos.x, o.pos.z - a.pos.z), y0 = this.yaw.get(a.def.id) ?? a.yaw; let d = y - y0; d = Math.atan2(Math.sin(d), Math.cos(d)); a.yaw = y0 + d * Math.min(1, dt * k); this.yaw.set(a.def.id, a.yaw); /* 平移的时候玩法每帧会把脸转向走的方向，所以自己记着 */ a.root.rotation.y = a.yaw; a.root.updateWorldMatrix(true, true); };
    if (m < 3 || t < 4.4) { face(kid, big, 9); face(big, kid, 9); }
    const Fk = V3().set(Math.sin(kid.yaw), 0, Math.cos(kid.yaw)), Rk = V3().set(Math.cos(kid.yaw), 0, -Math.sin(kid.yaw)), Fb = V3().set(Math.sin(big.yaw), 0, Math.cos(big.yaw)), Rb = V3().set(Math.cos(big.yaw), 0, -Math.sin(big.yaw));
    if (m < 3) {
      this.w = m === 1 ? ss(0, .55, t) : 1; const hang = m === 2 ? 1 : ss(1.7, 2.5, t), scr = (s: number) => Math.max(0, Math.sin(t * 7 + (s > 0 ? 0 : Math.PI)));
      this.blend(K, [[this.w, () => { this.prone(kid, K.b, 1.22 - hang * .10, .17, hang * .10, 1 - hang * .35, .15 + hang * .22);
        for (const s of [1, -1]) { const c = s > 0 ? 'Left' : 'Right', S = wp(K.b[c + 'Arm']); if (s < 0 && hang > .02) { const lift = V3().copy(S).addScaledVector(Fk, hk * .30).setY(kid.pos.y + hk * (.42 + .035 * Math.sin(t * 6))), flat = V3().copy(S).addScaledVector(Fk, hk * .30).setY(kid.pos.y + .04); reach(kid, c, flat.lerp(lift, hang)); } /* 一只手够哥哥 */ else reach(kid, c, V3().copy(S).addScaledVector(Fk, hk * (.31 - .15 * scr(s) * (1 - hang))).addScaledVector(Rk, s * hk * .07).setY(kid.pos.y + .03 + .05 * scr(s) * (1 - hang))); } }]]);
      this.blend(A, [[m === 1 ? ss(.35, .9, t) : 1, () => { squat(big, hb * .11, .42); const S = wp(A.b.RightArm), L = wp(A.b.LeftArm), to = V3().copy(kid.pos).setY(kid.pos.y + hk * .35); reach(big, 'Right', S.addScaledVector(to.clone().sub(S).normalize(), hb * .36)); reach(big, 'Left', L.addScaledVector(Rb, hb * .22).addScaledVector(Fb, hb * .14).add(V3().set(0, -hb * .12, 0))); }]]); return;
    }
    // ---- 抓住以后：0–0.5 扑过去，0.5–1.5 抓紧，1.5–2.3 往回拉，2.3–4.6 抱住，4.7–6.2 指游戏机
    const pull = ss(1.45, 2.25, t), hug = ss(1.75, 2.45, t) * (1 - ss(4.45, 4.95, t)), point = ss(4.7, 5.15, t), G = Math.hypot(big.pos.x - kid.pos.x, big.pos.z - kid.pos.z), strain = Math.sin(t * 23) * .006 * ss(.5, .7, t) * (1 - pull);
    const backB = .20 * ss(.18, .5, t) * (1 - hug), near = (gap: number) => Math.max(0, G - gap) * .5; // 抓的时候哥哥往后留出两条胳膊的距离；抱的时候两人各往前凑一点
    this.blend(K, [[1 - pull, () => { this.prone(kid, K.b, 1.12, .17, .10 - .10 * pull, .65 * (1 - ss(.6, 1.3, t)), .42); for (const s of [1, -1]) { const S = wp(K.b[(s > 0 ? 'Left' : 'Right') + 'Arm']), up1 = ss(.35, .6, t), T = V3().copy(kid.pos).addScaledVector(Fk, hk * .56 + strain).addScaledVector(Rk, s * hk * .035).setY(kid.pos.y + hk * .33); reach(kid, s > 0 ? 'Left' : 'Right', s < 0 ? T : S.clone().addScaledVector(Fk, hk * .3).setY(kid.pos.y + .03).lerp(T, up1)); } }],
      [pull * (1 - point), () => { this.kneel(kid, K.b, .10, near(.27) * hug, -.075 * hug); const S = wp(A.b.Spine1 ?? A.b.Spine); for (const s of [1, -1]) reach(kid, s > 0 ? 'Left' : 'Right', S.clone().addScaledVector(Fk, hk * .10).addScaledVector(Rk, s * hk * .085).add(V3().set(0, ((s > 0 ? .02 : -.05) - (s > 0 ? .17 : .10) * hug) * hk, 0))); /* 抱着哥哥的腰，手臂不挡嘴 */ turn(K.b.Neck, up, -.30 * hug); turn(K.b.Head, up, -.28 * hug); turn(K.b.Head, Fk, .20 * hug); /* 脸靠在哥哥肩上，朝着镜头这边 */ }],
      [point, () => { squat(kid, hk * .03, .05); const S = wp(K.b.RightArm), D = (toy ? toy.clone() : V3().copy(kid.pos).addScaledVector(Fk, 3)).sub(S).setY(0).normalize(); let an = Math.atan2(D.x, D.z) - kid.yaw; an = Math.atan2(Math.sin(an), Math.cos(an)); an = Math.max(-1.1, Math.min(-.62, an)); /* 从哥哥身边指过去，朝镜头这边，不被哥哥挡住 */ turn(K.b.Neck, up, an * .55); turn(K.b.Head, up, an * .35); const Q = Fk.clone().applyAxisAngle(up, an); const side = an > 0 ? 'Left' : 'Right'; reach(kid, side, wp(K.b[side + 'Arm']).addScaledVector(Q, hk * .42).add(V3().set(0, -hk * .02, 0))); }]]);
    const shut = ss(2.35, 2.55, t) * (1 - ss(4.35, 4.55, t)); if (shut > 0) kid.model!.traverse((o) => { const l = o as THREE.Mesh, i = l.morphTargetDictionary?.blink; if (l.isMesh && i !== undefined) { l.morphTargetInfluences![i] = Math.max(l.morphTargetInfluences![i], shut); l.visible = true; } }); // 抱住了，闭上眼睛（眨眼每帧会重写，不用还原）
    const hands = wp(K.b.RightHand).add(wp(K.b.LeftHand)).multiplyScalar(.5), dive = ss(0, .22, t) * (1 - ss(.42, .75, t)), shake = Math.sin(t * 17) * .004 * hug;
    this.blend(A, [[dive, () => { squat(big, hb * .10, .85, -.1, .7); for (const c of ['Left', 'Right'] as const) reach(big, c, wp(A.b[c + 'Arm']).addScaledVector(Fb, hb * .42).add(V3().set(0, -hb * .08, 0))); }],
      [ss(.40, .72, t) * (1 - ss(4.9, 5.4, t)), () => { const lean = .52 - .62 * pull * (1 - hug) - .34 * hug; this.lunge(big, A.b, .27 + .02 * hug, lean, backB - near(.27) * hug + strain, -.05 * hug, -1); /* 右腿在前：左边是镜头，不挡弟弟的脸，抱住时腿也错开 */
        if (hug < .02) { const g = hands.clone().addScaledVector(Fb, .075).add(V3().set(0, -.02, 0)); gripBar(big, g, .045); } /* 握过手指、扣住手腕 */ else { const S = wp(K.b.Spine1 ?? K.b.Spine), T = (s: number) => S.clone().addScaledVector(Fb, hk * .15).addScaledVector(Rb, s * hk * .10 + shake).add(V3().set(0, (s > 0 ? -.13 : .07) * hk, 0)) /* 镜头这边的手放低，搂着腰背，不挡弟弟的脸 */; for (const s of [1, -1]) reach(big, s > 0 ? 'Left' : 'Right', hands.clone().addScaledVector(Rb, s * .035).lerp(T(s), hug)); turn(A.b.Neck, Fb, -.24 * hug); turn(A.b.Head, Rb, .30 * hug); } }]]);
  }
}
