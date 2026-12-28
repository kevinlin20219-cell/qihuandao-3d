// 第一章的小动物（12-25）：松鼠和小鸟。模型、路线由 tools/envart/ch1/animals.py 生成（models/ch1_env/animals.wasm）。
// 纯装饰：没有碰撞、不挡路、不存档。松鼠在落脚点之间跑跳、坐下啃橡果，人走近就窜上树，人走了再下来；小鸟在地上蹦跳啄食，人走近就飞到高处，过一阵再飞回来。
import * as THREE from 'three';

type V3 = [number, number, number];
interface Bones { names: string[]; parent: number[]; pos: V3[] }
interface SqDef { tree: V3; a: number; climb: V3[]; n: number; routes: Record<string, V3[]> }
interface BirdZone { n: number; ground: [number, number, number, number, number][]; perch: V3[] }
interface Head { chick?: { bones: Bones; geo: V3 }; squirrel: { bones: Bones; geo: V3 }; bird: { bones: Bones; geo: V3[] }; squirrels: SqDef[]; birds: BirdZone[] }

const UP = new THREE.Vector3(0, 1, 0), T1 = new THREE.Vector3(), T2 = new THREE.Vector3(), T3 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), M1 = new THREE.Matrix4();
const rnd = (a: number, b: number) => a + Math.random() * (b - a), ease = (t: number) => t * t * (3 - 2 * t);
const damp = (a: number, b: number, k: number, dt: number) => a + (b - a) * (1 - Math.exp(-k * dt));
const turn = (a: number, b: number, k: number, dt: number) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * (1 - Math.exp(-k * dt)); };

/** 一只动物：一张蒙皮网格 + 按名字取的骨头 */
class Beast {
  mesh: THREE.SkinnedMesh; b: Record<string, THREE.Bone> = {}; home: Record<string, THREE.Vector3> = {}; clock = Math.random() * 20;
  constructor(geo: THREE.BufferGeometry, mat: THREE.Material, B: Bones, public size: number) {
    const bones = B.names.map((n, i) => { const o = new THREE.Bone(); o.name = n; const p = B.parent[i], q = B.pos[i], r = p < 0 ? [0, 0, 0] : B.pos[p]; o.position.set(q[0] - r[0], q[1] - r[1], q[2] - r[2]); this.b[n] = o; this.home[n] = o.position.clone(); return o; });
    this.mesh = new THREE.SkinnedMesh(geo, mat); bones.forEach((o, i) => { if (B.parent[i] < 0) this.mesh.add(o); else bones[B.parent[i]].add(o); }); this.mesh.updateMatrixWorld(true); this.mesh.bind(new THREE.Skeleton(bones)); this.mesh.scale.setScalar(size); this.mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .2, 0), .5); this.mesh.receiveShadow = true;
  }
  /** 远处不画；影子只在近处投 */
  lod(cam: THREE.Vector3) { const d = this.mesh.position.distanceTo(cam); this.mesh.visible = d < 42 && d > 3.6; /* 贴到镜头上时不画 */ this.mesh.castShadow = d < 15; return d; }
}

class Squirrel extends Beast {
  protected st: 'sit' | 'run' | 'up' | 'cling' | 'down' = 'sit'; private node = 0; private next = 0; private path: THREE.Vector3[] = []; private len: number[] = []; private s = 0; private t = rnd(1, 4); protected yaw = rnd(0, 6); private sit = 1; private ph = 0; private flick = 0; private look = 0; private lookTo = 0; protected nib = 0; private climb: THREE.Vector3[]; private out: THREE.Vector3; protected speed = 0; private hang = 0;
  constructor(g: THREE.BufferGeometry, m: THREE.Material, B: Bones, private d: SqDef) {
    super(g, m, B, rnd(1.26, 1.42)); this.climb = d.climb.map((p) => new THREE.Vector3(...p)); this.out = new THREE.Vector3(Math.cos(d.a), 0, Math.sin(d.a)); this.node = 1 + Math.floor(Math.random() * (d.n - 1)); this.mesh.position.copy(this.at(this.node)); this.b.nut.scale.setScalar(1);
  }
  private route(a: number, b: number) { const r = this.d.routes[`${Math.min(a, b)},${Math.max(a, b)}`].map((p) => new THREE.Vector3(...p)); return a < b ? r : r.reverse(); }
  private at(i: number) { return i ? this.route(0, i).at(-1)! : this.route(0, 1)[0]; }
  private go(to: number, fast: boolean) { this.next = to; this.path = this.route(this.node, to); this.path[0] = this.mesh.position.clone(); this.len = [0]; for (let i = 1; i < this.path.length; i++) this.len.push(this.len[i - 1] + this.path[i].distanceTo(this.path[i - 1])); this.s = 0; this.st = 'run'; this.speed = fast ? 4.6 : rnd(2.4, 3.2); }
  private along(P: THREE.Vector3[], L: number[], s: number, o: THREE.Vector3) { let i = 1; while (i < L.length - 1 && L[i] < s) i++; const k = THREE.MathUtils.clamp((s - L[i - 1]) / Math.max(L[i] - L[i - 1], 1e-4), 0, 1); return o.lerpVectors(P[i - 1], P[i], k); }
  /** near = 离它最近的人有多远，who = 那个人的位置 */
  update(dt: number, near: number, who: THREE.Vector3) {
    this.clock += dt; this.t -= dt; const p = this.mesh.position; let wantSit = 0, gallop = 0, onTree = this.st === 'up' || this.st === 'cling' || this.st === 'down';
    if (this.st === 'sit') {
      wantSit = 1; if (near < 3.4) { if (this.node === 0) this.toTree(); else if (this.d.tree && Math.hypot(who.x - this.d.tree[0], who.z - this.d.tree[1]) > 2.6 || near < 1.6) this.go(0, true); }
      else if (this.t < 0) { let n = this.node; for (let k = 0; k < 8 && (n === this.node || this.at(n).distanceTo(who) < 4.2); k++) n = Math.floor(Math.random() * this.d.n); if (n !== this.node) this.go(n, false); else this.t = 2; }
    } else if (this.st === 'run') {
      if (near < 2.6 && this.speed < 4) this.speed = 4.6; const L = this.len.at(-1)!; this.s += this.speed * dt * (this.s > L - .5 ? .6 : 1); this.along(this.path, this.len, Math.min(this.s, L), T1); T2.subVectors(T1, p); if (T2.lengthSq() > 1e-7) this.yaw = turn(this.yaw, Math.atan2(T2.x, T2.z), 14, dt); { const ex = T1.x - who.x, ez = T1.z - who.z, e = Math.hypot(ex, ez); if (e < .95) { const k = .95 / Math.max(e, .05); T1.x = who.x + ex * k; T1.z = who.z + ez * k; } } /* 从人身边绕过去 */ p.copy(T1); gallop = 1;
      if (this.s >= L) { this.node = this.next; if (this.node === 0 && near < 5) this.toTree(); else { this.st = 'sit'; this.t = rnd(3.5, 9); this.nib = Math.random() < .65 ? rnd(2, 5) : 0; } }
    } else { // 树上：贴着树干，头朝上；up / down 沿树干走，cling 停着
      const C = this.climb, top = C.length - 1.01; if (this.st === 'up') { this.s = Math.min(top, this.s + dt * 11); gallop = 1; if (this.s >= top) { this.st = 'cling'; this.t = rnd(3, 6); } } else if (this.st === 'down') { this.s -= dt * 6; gallop = 1; if (this.s <= 0) { this.st = 'sit'; this.node = 0; this.t = rnd(1.5, 3); p.copy(this.at(0)); this.yaw = Math.atan2(this.out.x, this.out.z); } } else if (this.t < 0 && near > 6.5) this.st = 'down';
      if (this.st !== 'sit') { const i = Math.floor(Math.max(0, this.s)); p.lerpVectors(C[i], C[i + 1], Math.max(0, this.s) - i).addScaledVector(this.out, .012); } else onTree = false;
    }
    this.posing(dt, wantSit, gallop, onTree);
  }
  /** 朝向和全身姿势。wantSit = 坐着，gallop = 正在跑，onTree = 贴在树干上 */
  protected posing(dt: number, wantSit: number, gallop: number, onTree: boolean) {
    const B = this.b, H = this.home;
    // 朝向：地上按 yaw；树上头朝上（往下爬时头朝下）、背朝外
    if (onTree) { T1.copy(UP).multiplyScalar(this.st === 'down' ? -1 : 1); T3.copy(this.out); T2.crossVectors(T3, T1); M1.makeBasis(T2, T3, T1); this.mesh.quaternion.slerp(Q1.setFromRotationMatrix(M1), 1 - Math.exp(-16 * dt)); } else this.mesh.quaternion.slerp(Q1.setFromAxisAngle(UP, this.yaw), 1 - Math.exp(-18 * dt));
    // 姿势
    this.sit = damp(this.sit, wantSit, 9, dt); this.ph += dt * (gallop ? 8 + this.speed * 3.2 : 0); const S = ease(this.sit), g = gallop * (1 - S), w = this.ph, c = this.clock; this.nib = Math.max(0, this.nib - dt * (wantSit ? 1 : 9)); const nb = S * Math.min(1, this.nib * 3);
    if (Math.random() < dt * .5) this.flick = 1; this.flick = Math.max(0, this.flick - dt * 1.6); if (Math.random() < dt * .7) this.lookTo = rnd(-.8, .8); this.look = damp(this.look, nb > .5 ? 0 : this.lookTo, 10, dt);
    const fl = Math.sin(this.flick * 14) * this.flick;
    B.hips.position.y = H.hips.y + g * .034 * Math.max(0, Math.sin(w)) - S * .012; B.hips.rotation.x = g * .16 * Math.sin(w + .8);
    B.torso.rotation.x = -1.02 * S + g * .24 * Math.sin(w) + (1 - S) * .02 * Math.sin(c * 3); B.head.rotation.x = .92 * S - this.hang * .72 /* 趴在树上时抬头往外看 */ - g * .16 * Math.sin(w) + nb * (.10 + .05 * Math.sin(c * 26)); B.head.rotation.y = this.look * (1 - g); B.head.rotation.z = this.look * .18;
    const arm = -.30 * S - nb * (.42 + .05 * Math.sin(c * 26)); B.armL.rotation.x = arm + g * .95 * Math.sin(w + 2.4); B.armR.rotation.x = arm + g * .95 * Math.sin(w + 2.0); B.armL.rotation.z = -.26 * S; B.armR.rotation.z = .26 * S;
    B.legL.rotation.x = g * .95 * Math.sin(w + .2) + S * .05; B.legR.rotation.x = g * .95 * Math.sin(w - .2) + S * .05;
    if (onTree) { const k = this.st === 'cling' ? 1 : .4; this.hang = damp(this.hang, k, 6, dt); } else this.hang = damp(this.hang, 0, 8, dt);
    B.tail1.rotation.x = S * (.34 + .10 * fl) - (1 - S) * (.40 + .16 * Math.sin(w + 1)); B.tail2.rotation.x = S * (.10 + .22 * fl) - (1 - S) * (.42 + .14 * Math.sin(w + .2)); B.tail3.rotation.x = -S * (.50 - .28 * fl) - (1 - S) * (.30 + .18 * Math.sin(w - .6)); B.tail1.rotation.x += this.hang * (-.42 + .12 * fl); B.tail2.rotation.x += this.hang * (.10 + .2 * fl); B.tail3.rotation.x += this.hang * .62; /* 尾巴顺着树干垂下来，尾尖往外翘 */ B.tail1.rotation.y = .10 * Math.sin(c * 1.3) * S;
    B.nut.scale.setScalar(nb > .05 ? Math.max(.001, nb) : .001); B.nut.position.set(H.nut.x, H.nut.y + .012 * nb, H.nut.z + .01 * nb);
  }
  private toTree() { this.node = 0; this.st = 'up'; this.s = 0; }
}
/** 带路的松鼠（12-26 加内容）：去哪、坐不坐、啃不啃都听外面的；size 0 = 钻进洞里不见了 */
export class GuideSquirrel extends Squirrel {
  to: THREE.Vector3 | null = null; face: THREE.Vector3 | null = null; eat = false; show = 1; private full = 1;
  constructor(g: THREE.BufferGeometry, m: THREE.Material, B: Bones, at: V3) { super(g, m, B, { tree: at, a: 0, climb: [at, [at[0], at[1] + 1, at[2]]], n: 2, routes: { '0,1': [at, at] } }); this.full = this.size; this.mesh.position.set(...at); this.mesh.name = 'ch1x_squirrel'; }
  get arrived() { return !this.to; }
  guide(dt: number, speed = 2.6) {
    this.clock += dt; const p = this.mesh.position; let run = 0; this.speed = speed;
    if (this.to) { T1.copy(this.to).sub(p); const d = Math.hypot(T1.x, T1.z), v = Math.min(d, speed * dt); if (d < .04) { p.copy(this.to); this.to = null; } else { p.x += T1.x / d * v; p.z += T1.z / d * v; p.y += (this.to.y - p.y) * Math.min(1, v / Math.max(d, .01)); this.yaw = turn(this.yaw, Math.atan2(T1.x, T1.z), 14, dt); run = 1; } }
    else if (this.face) this.yaw = turn(this.yaw, Math.atan2(this.face.x - p.x, this.face.z - p.z), 7, dt);
    this.nib = this.eat && !run ? 2 : this.nib; this.posing(dt, run ? 0 : 1, run, false); const k = Math.max(.001, this.show) * this.full; this.mesh.scale.setScalar(k); this.mesh.visible = this.show > .02;
  }
}

class Bird extends Beast {
  protected st: 'ground' | 'perch' | 'fly' = 'ground'; private spot: { x: number; y: number; z: number; gx: number; gz: number }; private from = new THREE.Vector3(); private to = new THREE.Vector3(); private s = 0; private dur = 1; private lift = 1; private t = rnd(2, 9); protected yaw = rnd(0, 6); private act = 0; protected peck = 0; private hop = 0; private h0 = new THREE.Vector3(); private h1 = new THREE.Vector3(); private fly = 0; private look = 0; private lookTo = 0; private nextSt: 'ground' | 'perch' = 'ground'; key = '';
  constructor(g: THREE.BufferGeometry, m: THREE.Material, B: Bones, private z: BirdZone, private used: Set<string>) { super(g, m, B, rnd(1.24, 1.42)); const i = this.pick('ground', new THREE.Vector3(1e4, 0, 0), 0)!; this.spot = this.G(i); this.mesh.position.set(this.spot.x, this.spot.y, this.spot.z); }
  private G(i: number) { const q = this.z.ground[i]; return { x: q[0], y: q[1], z: q[2], gx: q[3], gz: q[4] }; }
  /** 挑一个没被别的鸟占着、离人够远的落点 */
  private pick(kind: 'ground' | 'perch', who: THREE.Vector3, far: number): number | null { const A = kind === 'ground' ? this.z.ground : this.z.perch, c = A.map((_, i) => i).filter((i) => !this.used.has(kind + i) && Math.hypot(A[i][0] - who.x, A[i][2] - who.z) > far); if (!c.length) return null; const i = c[Math.floor(Math.random() * c.length)]; this.used.delete(this.key); this.key = kind + i; this.used.add(this.key); return i; }
  private take(who: THREE.Vector3, scared: boolean) {
    let k: 'ground' | 'perch' = scared || this.st === 'ground' ? 'perch' : 'ground', i = this.pick(k, who, k === 'perch' ? 5 : 5.5); if (i === null) { k = k === 'perch' ? 'ground' : 'perch'; i = this.pick(k, who, 6); } if (i === null) { this.t = 2; return; }
    this.from.copy(this.mesh.position); if (k === 'ground') { this.spot = this.G(i); this.to.set(this.spot.x, this.spot.y, this.spot.z); } else this.to.set(...this.z.perch[i]); this.nextSt = k; const d = this.from.distanceTo(this.to); this.dur = d / (scared ? 6.6 : 5.2) + .55; this.lift = Math.min(3.2, .9 + d * .16); this.s = 0; this.st = 'fly';
  }
  update(dt: number, near: number, who: THREE.Vector3) {
    this.clock += dt; this.t -= dt; const p = this.mesh.position; let flap = 0, climb = 0, bob = 0;
    if (this.st === 'fly') {
      const pos = (k: number, o: THREE.Vector3) => { const e = k < .5 ? 2 * k * k * .6 + k * .4 : 1 - (2 * (1 - k) * (1 - k) * .6 + (1 - k) * .4); o.lerpVectors(this.from, this.to, e); o.y += this.lift * Math.sin(Math.PI * Math.min(1, e * 1.02)) * (1 - e * .3); return o; };
      this.s = Math.min(1, this.s + dt / this.dur); pos(this.s, T1); T2.subVectors(T1, p); climb = T2.y / Math.max(dt, .001); if (T2.x * T2.x + T2.z * T2.z > 1e-7) this.yaw = turn(this.yaw, Math.atan2(T2.x, T2.z), 9, dt); p.copy(T1); flap = 1;
      if (this.s >= 1) { this.st = this.nextSt; this.t = this.st === 'perch' ? rnd(7, 16) : rnd(9, 22); p.copy(this.to); }
    } else {
      if (near < (this.st === 'ground' ? 2.9 : 1.8)) this.take(who, true); else if (this.t < 0) this.take(who, false);
      else if (this.st === 'ground') { // 蹦两下、啄两口、抬头看看
        this.act -= dt; if (this.hop > 0) { this.hop = Math.max(0, this.hop - dt * 5.2); const k = 1 - this.hop; p.lerpVectors(this.h0, this.h1, k); bob = .045 * Math.sin(Math.PI * k); p.y += bob; } else if (this.act < 0) { const r = Math.random(); if (r < .5) { const a = this.yaw + rnd(-1.1, 1.1), l = rnd(.10, .20), S = this.spot; let x = p.x + Math.sin(a) * l, z = p.z + Math.cos(a) * l; if (Math.hypot(x - S.x, z - S.z) > .7) { x = p.x + (S.x - p.x) * .3; z = p.z + (S.z - p.z) * .3; } this.h0.copy(p); this.h1.set(x, S.y + (x - S.x) * S.gx + (z - S.z) * S.gz, z); this.yaw = Math.atan2(x - p.x, z - p.z); this.hop = 1; this.act = rnd(.05, .5); } else if (r < .82) { this.peck = 1; this.act = rnd(.5, 1.1); } else this.act = rnd(.6, 1.8); }
      }
    }
    this.posing(dt, flap, climb);
  }
  /** 全身姿势。flap = 正在飞，climb = 上升的速度 */
  protected posing(dt: number, flap: number, climb: number) {
    const B = this.b, H = this.home, c = this.clock;
    if (Math.random() < dt * 1.6) this.lookTo = rnd(-.9, .9); this.look = damp(this.look, this.lookTo, 18, dt); this.peck = Math.max(0, this.peck - dt * 1.7); const pk = this.peck > 0 ? Math.abs(Math.sin(this.peck * Math.PI * 2)) : 0;
    this.fly = damp(this.fly, flap, flap ? 22 : 14, dt); const f = this.fly; this.mesh.quaternion.slerp(Q1.setFromAxisAngle(UP, this.yaw), 1 - Math.exp(-16 * dt));
    const beat = Math.sin(c * 34), glide = climb < -.6 && this.s < .92 ? .35 : 1; B.wingL.scale.setScalar(Math.max(.001, f)); B.wingR.scale.setScalar(Math.max(.001, f)); B.fold.scale.setScalar(Math.max(.001, 1 - f)); B.wingL.rotation.z = beat * .68 * glide + .14; B.wingR.rotation.z = -B.wingL.rotation.z; B.tipL.rotation.z = Math.sin(c * 34 - .9) * .42 * glide; B.tipR.rotation.z = -B.tipL.rotation.z;
    B.body.rotation.x = pk * .82 + f * THREE.MathUtils.clamp(.42 - climb * .16, -.35, .6); B.body.position.y = H.body.y - pk * .012 + .004 * Math.sin(c * 5) * (1 - f) + f * .01 * beat; B.head.rotation.x = pk * .38 - f * .30; B.head.rotation.y = this.look * (1 - f) * (1 - pk); B.tail.rotation.x = -pk * .25 + .16 * Math.max(0, Math.sin(c * 2.1)) * Math.sin(c * 16) * (1 - f); B.legs.rotation.x = f * 1.0; B.legs.scale.setScalar(1 - f * .45);
  }
}

/** 跟着大家走的小鸟（12-26 加内容）：人走它就飞在旁边，人停下它就落地啄两口；hide = 躲到派派的背包后面 */
export class PalBird extends Bird {
  private vel = new THREE.Vector3(); private still = 0; private side = 1; private full = 1; private land: THREE.Vector3 | null = null; private k = 1; private pc = 0; hidden = false;
  constructor(g: THREE.BufferGeometry, m: THREE.Material, B: Bones, at: V3) { super(g, m, B, { n: 1, ground: [[at[0], at[1], at[2], 0, 0]], perch: [at] }, new Set()); this.full = this.size; this.mesh.position.set(...at); this.mesh.name = 'ch1x_pal'; }
  follow(dt: number, lead: THREE.Vector3, yaw: number, speed: number, tall: number, hide: { at: THREE.Vector3 } | null) {
    this.clock += dt; const p = this.mesh.position, c = this.clock; this.still = speed > .3 || hide ? 0 : this.still + dt; this.st = 'fly'; const L = Math.hypot(lead.x - p.x, lead.z - p.z);
    if (this.land && (this.still <= 0 || L > 3.2)) { this.land = null; this.side = Math.random() < .5 ? -1 : 1; } if (!hide && !this.land && this.still > 1.6 && L < 3) this.land = new THREE.Vector3(lead.x + Math.cos(yaw) * this.side * .95 + Math.sin(yaw) * .35, lead.y + .02, lead.z - Math.sin(yaw) * this.side * .95 + Math.cos(yaw) * .35);
    if (hide) T1.copy(hide.at); else if (this.land) T1.copy(this.land); else T1.set(lead.x + Math.cos(yaw) * this.side * .85 - Math.sin(yaw) * .25 + Math.sin(c * 1.3) * .22, lead.y + tall + .42 + Math.sin(c * 2.1) * .12, lead.z - Math.sin(yaw) * this.side * .85 - Math.cos(yaw) * .25 + Math.cos(c * 1.1) * .22);
    if (p.distanceTo(T1) > 14) p.copy(T1); T2.subVectors(T1, p); const d = T2.length(), down = !!this.land && d < .05; this.k = damp(this.k, hide && d < .35 ? 0 : 1, 9, dt); this.hidden = !!hide && this.k < .3;
    if (down) { p.copy(T1); this.vel.set(0, 0, 0); if ((this.pc -= dt) < 0) { this.pc = rnd(1.2, 2.8); this.peck = 1; } } else { const v = Math.min(this.land || hide ? 3.6 : 6.5, d * 3.2 + .25); T2.multiplyScalar(v / Math.max(d, .001)); this.vel.lerp(T2, Math.min(1, dt * 6)); T3.copy(this.vel).multiplyScalar(dt); if (T3.length() > d) T3.setLength(d); p.add(T3); if (Math.hypot(this.vel.x, this.vel.z) > .35) this.yaw = turn(this.yaw, Math.atan2(this.vel.x, this.vel.z), 8, dt); }
    this.posing(dt, down ? 0 : 1, this.vel.y); this.mesh.scale.setScalar(this.full * Math.max(.001, this.k)); this.mesh.visible = this.k > .02;
  }
}

/** 从窝里掉下来的小小鸟（12-26 加内容）：小鸟哥哥的弟弟，一身绒毛、翅膀还短。模型由 tools/envart/ch1/chick.py 加进 animals.wasm。
 *  站在哪由 ch1_side.ts 管，这里只管表情：lost 在地上着急地叫，held 在手心里乖乖的，home 回到窝里高兴 */
export class BabyBird extends Beast {
  private cry = 0; private wait = .5; private blink = 0; private blinkT = 1.5; private lx = 0; private lz = 0; private tx = 0; private tz = 0; private lookT = 0; private flap = 0; private flapT = .8; private up = 0;
  constructor(g: THREE.BufferGeometry, m: THREE.Material, B: Bones) { super(g, m, B, 1.22); this.mesh.name = 'ch1x_chick'; }
  live(dt: number, mood: 'lost' | 'held' | 'home') {
    this.clock += dt; const B = this.b, H = this.home, c = this.clock, lost = mood === 'lost', home = mood === 'home';
    // 叫：一次叫三声，嘴一张一合，头跟着抬
    this.cry = Math.max(0, this.cry - dt); if ((this.wait -= dt) < 0) { this.cry = mood === 'held' ? .42 : 1.02; this.wait = this.cry + (lost ? rnd(.7, 1.5) : home ? rnd(1.2, 2.6) : rnd(2.6, 4.5)); } const open = this.cry > 0 ? Math.pow(Math.abs(Math.sin(this.cry * Math.PI * 2.94)), .6) : 0;
    B.jaw.rotation.x = .40 * open; this.up = damp(this.up, this.cry > 0 ? (home ? .34 : .24) : 0, 10, dt);
    // 东张西望、歪头、眨眼
    if ((this.lookT -= dt) < 0) { this.lookT = rnd(.6, 1.8); this.tx = rnd(-.75, .75); this.tz = rnd(-.32, .32); } this.lx = damp(this.lx, this.cry > 0 ? 0 : this.tx, 13, dt); this.lz = damp(this.lz, this.tz, 9, dt); B.head.rotation.set(-this.up + .03 * Math.sin(c * 2.2), this.lx, this.lz); B.head.position.y = H.head.y + .0025 * Math.sin(c * 4.4) + .004 * open;
    if ((this.blinkT -= dt) < 0) { this.blinkT = rnd(1.6, 4.2); this.blink = 1; } this.blink = Math.max(0, this.blink - dt * 7); const e = 1 - .92 * Math.sin(Math.min(1, this.blink) * Math.PI); B.eyeL.scale.y = B.eyeR.scale.y = e;
    // 短翅膀：着急、高兴的时候扑棱几下
    if ((this.flapT -= dt) < 0) { this.flap = mood === 'held' ? .35 : rnd(.5, .9); this.flapT = this.flap + (mood === 'held' ? rnd(2.5, 5) : rnd(.5, 1.4)); } this.flap = Math.max(0, this.flap - dt); const w = this.flap > 0 ? .62 + .50 * Math.sin(c * 36) : .04 + .03 * Math.sin(c * 4.4); this.fw = damp(this.fw, w, this.flap > 0 ? 40 : 10, dt); B.wingL.rotation.z = this.fw; B.wingR.rotation.z = -this.fw;
    const br = 1 + .018 * Math.sin(c * 4.4); B.body.scale.set(br, 1, br);
  }
  private fw = 0;
}

export class Ch1Animals {
  private H: Head | null = null; private sg: THREE.BufferGeometry | null = null; private cg: THREE.BufferGeometry | null = null; private bg: THREE.BufferGeometry[] = [];
  /** 另外加一只：带路的松鼠、跟着走的小鸟（模型和林子里的一样） */
  guide(at: V3) { return this.H && this.sg ? new GuideSquirrel(this.sg, this.mat, this.H.squirrel.bones, at) : null; }
  baby() { return this.H?.chick && this.cg ? new BabyBird(this.cg, this.mat, this.H.chick.bones) : null; }
  pal(at: V3) { return this.H && this.bg.length ? new PalBird(this.bg[1 % this.bg.length], this.mat, this.H.bird.bones, at) : null; }
  group = new THREE.Group(); private sq: Squirrel[] = []; private birds: Bird[] = []; private geos: THREE.BufferGeometry[] = []; private mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  async load(url: string) {
    const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await r.arrayBuffer(), jl = new Uint32Array(b, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, jl))) as Head;
    const lin = Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); });
    const geo = ([off, nv, ni]: V3) => { let p = 4 + jl + off; const g = new THREE.BufferGeometry(), q = new Int16Array(b, p, nv * 3), P = new Float32Array(nv * 3); for (let i = 0; i < P.length; i++) P[i] = q[i] / 20000; p += nv * 6 + (nv % 2 ? 2 : 0); const N = new Int8Array(b, p, nv * 4); p += nv * 4; const c8 = new Uint8Array(b, p, nv * 4), C = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = lin[c8[i * 4 + k]]; p += nv * 4; const J = new Uint8Array(b, p, nv * 4); p += nv * 4; const W = new Uint8Array(b, p, nv * 4); p += nv * 4;
      const N3 = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) for (let k = 0; k < 3; k++) N3[i * 3 + k] = N[i * 4 + k] / 127; g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N3, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, p, ni), 1)); this.geos.push(g); return g; };
    // 逆光时毛边透一点暖光，和旁边的草木接得上
    this.mat.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n{ float rim = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 3.); reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1., .72, .38) * (.06 + rim * .7); }'); };
    const sg = geo(H.squirrel.geo), bg = H.bird.geo.map(geo); this.H = H; this.sg = sg; this.bg = bg; this.cg = H.chick ? geo(H.chick.geo) : null; H.squirrels.forEach((d) => this.sq.push(new Squirrel(sg, this.mat, H.squirrel.bones, d))); H.birds.forEach((z, k) => { const used = new Set<string>(); for (let i = 0; i < z.n; i++) this.birds.push(new Bird(bg[(i + k) % bg.length], this.mat, H.bird.bones, z, used)); });
    this.group.name = 'ch1w_animals'; for (const o of [...this.sq, ...this.birds]) { o.mesh.name = o instanceof Bird ? 'ch1w_bird' : 'ch1w_squirrel'; this.group.add(o.mesh); }
  }
  /** people = 队伍里每个人的位置 */
  update(dt: number, cam: THREE.Vector3, people: THREE.Vector3[]) { dt = Math.min(dt, .05); for (const o of [...this.sq, ...this.birds]) { if (o.lod(cam) > 60) continue; let d = 1e9, w = people[0] ?? cam; for (const q of people) { const e = Math.hypot(q.x - o.mesh.position.x, q.z - o.mesh.position.z); if (e < d) { d = e; w = q; } } o.update(dt, d, w); } }
  /** 镜头近处的松鼠站在哪（给脚下压暗斑用），由近到远 */
  near(cam: THREE.Vector3) { return this.sq.map((o) => o.mesh.position).filter((p) => p.distanceToSquared(cam) < 400).sort((a, b) => a.distanceToSquared(cam) - b.distanceToSquared(cam)); }
  dispose() { this.group.removeFromParent(); for (const o of [...this.sq, ...this.birds]) o.mesh.skeleton.dispose(); this.geos.forEach((g) => g.dispose()); this.mat.dispose(); }
}
