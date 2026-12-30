// 第六章的小效果：飘雪（跟着风走）、脚印、滚雪球、毛线围巾。全部合并绘制，不一个一个画。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';
import { floorY, roomsAt } from './ch6_layout';

const FN = 1100, SN = 170, BOX: [number, number, number] = [26, 13, 26];
/** 雪花：一团跟着镜头走的点。wind = 往哪边吹（米/秒），amount = 多大的雪 0…1 */
export class Flakes {
  wind = new THREE.Vector3(); amount = 0.16; /** 雪线多长：坐雪橇时短一点，免得像划痕 */ len = 1; private pts: THREE.Points; private lines: THREE.InstancedMesh; private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); private sv = new THREE.Vector3(); private pv = new THREE.Vector3(); private p = new Float32Array(FN * 3); private w = new THREE.Vector3(); private a = 0.16;
  constructor(private P: Ch6Play) { const g = P.track(new THREE.BufferGeometry()); for (let i = 0; i < FN; i++) for (let k = 0; k < 3; k++) this.p[i * 3 + k] = Math.random() * BOX[k]; g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); const m = P.track(new THREE.PointsMaterial({ color: 0xffffff, map: P.tex((c) => { const g = c.createRadialGradient(16, 16, 2, 16, 16, 15); g.addColorStop(0, '#fff'); g.addColorStop(0.55, '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); }, 32, 32), size: 0.075, sizeAttenuation: true, transparent: true, opacity: 0.95, depthWrite: false, fog: false })); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <logdepthbuf_vertex>', 'gl_PointSize = min(gl_PointSize, 9.0);\n#include <logdepthbuf_vertex>'); }; /* 贴到镜头上的雪花不要变成大圆球 */ this.pts = new THREE.Points(g, m); this.pts.name = 'ch6_snow'; this.pts.frustumCulled = false; P.root.add(this.pts);
    // 大风里的雪线：一眼看得出往哪边吹
    this.lines = new THREE.InstancedMesh(P.track(new THREE.BoxGeometry(1, 0.012, 0.012)), P.track(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, fog: false })), SN); this.lines.name = 'ch6_streaks'; this.lines.frustumCulled = false; this.lines.visible = false; P.root.add(this.lines); }
  dispose() { this.lines.dispose(); }
  /** 进屋里就不下雪 */ hide(on: boolean) { this.pts.visible = !on; if (on) this.lines.visible = false; }
  update(dt: number) {
    this.w.lerp(this.wind, Math.min(1, dt * 2.5)); this.a += (this.amount - this.a) * Math.min(1, dt); const c = (window as any).__qhd?.camera?.position as THREE.Vector3 | undefined, O = this.P.O, cx = (c?.x ?? O.x) - O.x - BOX[0] / 2, cy = (c?.y ?? 0) - 6, cz = (c?.z ?? 0) - O.z - BOX[2] / 2, n = Math.max(40, Math.round(FN * this.a)), p = this.p, wrap = (v: number, o: number, s: number) => o + ((((v - o) % s) + s) % s);
    for (let i = 0; i < n; i++) { const j = i * 3, s = 0.7 + (i % 7) * 0.09; p[j] = wrap(p[j] + (this.w.x * s + Math.sin(i + p[j + 1]) * 0.25) * dt, cx, BOX[0]); p[j + 1] = wrap(p[j + 1] - (0.9 + (i % 5) * 0.16) * dt, cy, BOX[1]); p[j + 2] = wrap(p[j + 2] + this.w.z * s * dt, cz, BOX[2]); }
    (this.pts.material as THREE.PointsMaterial).size = 0.07 + this.a * 0.07; const g = this.pts.geometry; g.setDrawRange(0, n); g.getAttribute('position').needsUpdate = true; const sp = Math.hypot(this.w.x, this.w.z), on = sp > 1.6 && !this.P.sled?.tour /* 夜里坐雪橇不画雪线：短短的，像白色小棍 */; this.lines.visible = on; if (!on) return;
    this.q.setFromAxisAngle(this.pv.set(0, 1, 0), -Math.atan2(this.w.z, this.w.x)); for (let i = 0; i < SN; i++) { const j = i * 3, L = (0.25 + (0.5 + (i % 7) * 0.13) * Math.min(1, sp / 11)) * this.len; this.lines.setMatrixAt(i, this.M.compose(this.pv.set(p[j], p[j + 1], p[j + 2]), this.q, this.sv.setScalar(1).set(L * (Math.hypot(p[j] - cx - BOX[0] / 2, p[j + 1] - cy - 6, p[j + 2] - cz - BOX[2] / 2) < 4.5 ? 0 : 1), 1, 1))); } this.lines.instanceMatrix.needsUpdate = true; (this.lines.material as THREE.MeshBasicMaterial).opacity = Math.min(0.62, 0.26 + sp * 0.03);
  }
}

const PN = 220;
/** 走过的雪地上留下脚印；后来的压在先来的上面 */
/** 画一只靴子印（前掌、后跟、中间收窄），软边；画在白底上，用“正片叠底”贴到雪面 */
export function bootTex(c: CanvasRenderingContext2D, x: number, y: number, k: number, flip = 1) {
  const sole = (dx: number, dy: number) => { const X = (v: number) => x + flip * v * k + dx, Y = (v: number) => y + v * k + dy; c.beginPath(); c.moveTo(X(-2), Y(-45)); c.bezierCurveTo(X(12), Y(-46), X(17), Y(-26), X(14), Y(-12)); c.bezierCurveTo(X(11), Y(0), X(8), Y(8), X(10), Y(22)); c.bezierCurveTo(X(12), Y(36), X(5), Y(42), X(-1), Y(42)); c.bezierCurveTo(X(-10), Y(42), X(-12), Y(34), X(-10), Y(22)); c.bezierCurveTo(X(-8), Y(8), X(-13), Y(-2), X(-14), Y(-16)); c.bezierCurveTo(X(-15), Y(-34), X(-10), Y(-45), X(-2), Y(-45)); c.fill(); };
  /* 一整只鞋底：迎光的一侧深，另一侧亮，中间平 */
  c.save(); c.shadowColor = '#b9cde8'; c.shadowBlur = 6 * k; c.fillStyle = '#a9c3e4'; sole(0, 0); c.restore();
  c.save(); c.globalCompositeOperation = 'source-atop'; const g = c.createLinearGradient(x - 15 * k, y - 10 * k, x + 15 * k, y + 10 * k); g.addColorStop(0, '#7f9fcd'); g.addColorStop(0.30, '#9ab6dc'); g.addColorStop(0.72, '#b4cbe8'); g.addColorStop(1, '#d6e4f5'); c.fillStyle = g; sole(0, 0); c.restore();
  c.save(); c.strokeStyle = 'rgba(120,150,195,.38)'; c.lineWidth = 2.2 * k; for (let i = -3; i <= 5; i++) { if (i === 1 || i === 2) continue; const yy = y + (i * 8 - 12) * k, w = (i > 2 ? 7 : 9.5) * k; c.beginPath(); c.moveTo(x - w + flip * k, yy); c.quadraticCurveTo(x + flip * k, yy - 3 * k, x + w + flip * k, yy); c.stroke(); } c.restore();
}
export class Prints {
  private o: THREE.InstancedMesh; private i = 0; private last = new Map<CharId, { p: THREE.Vector3; s: number }>(); private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); count = 0;
  constructor(private P: Ch6Play) { const g = P.track(new THREE.PlaneGeometry(3.1, 2.9)); g.rotateX(-Math.PI / 2); const map = P.tex((c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, 64, 128); bootTex(c, 32, 64, 1); }, 64, 128); this.o = new THREE.InstancedMesh(g, P.track(new THREE.MeshBasicMaterial({ map, transparent: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2 })), PN); this.o.name = 'ch6_prints'; this.o.frustumCulled = false; for (let k = 0; k < PN; k++) this.o.setMatrixAt(k, this.M.makeScale(0, 0, 0)); P.root.add(this.o); }
  update() {
    const P = this.P; let dirty = false; for (const a of Object.values(P.g.actors)) { if (!a.root.visible || !a.grounded || P.isFlying(a.def.id)) continue; const p = P.local(a), L = this.last.get(a.def.id); if (!L) { this.last.set(a.def.id, { p, s: 1 }); continue; } const d = Math.hypot(p.x - L.p.x, p.z - L.p.z); if (d < 0.27 + a.def.height * 0.16 + (a.def.id.length % 3) * 0.035) continue; /* 个子高步子大，几个人走在一起脚印也不会对齐 */ if (d < 1.4 && roomsAt(p.x, p.z, 0).some((r) => r === 'yard' || r === 'snow' || r === 'terrace' || r === 'gate')) { const y = a.yaw, w = a.def.height * 0.05, f = floorY(p.x, p.z); if (Math.abs(p.y - f) < 0.12 && f < 0.05 || f > 1) { this.M.compose(new THREE.Vector3(p.x + Math.cos(y) * w * L.s, f + 0.036 + (this.i % 9) * 0.0006, p.z - Math.sin(y) * w * L.s), this.q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), y), new THREE.Vector3(a.def.height * 0.036, 1, a.def.height * 0.075)); this.o.setMatrixAt(this.i, this.M); this.i = (this.i + 1) % PN; this.count++; dirty = true; } } L.p = p; L.s = -L.s; }
    if (dirty) this.o.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.o.dispose(); }
}

/** 被风吹走的人裹成一个小雪球 */
export class Snowballs {
  private o: THREE.InstancedMesh; private M = new THREE.Matrix4(); private q = new THREE.Quaternion();
  constructor(P: Ch6Play) { this.o = new THREE.InstancedMesh(P.track(new THREE.IcosahedronGeometry(0.5, 2)), P.std(0xf6fafe), 8); this.o.name = 'ch6_balls'; this.o.castShadow = true; this.o.frustumCulled = false; this.o.count = 0; P.root.add(this.o); }
  set(list: { p: THREE.Vector3; r: number }[]) { this.o.count = Math.min(8, list.length); list.slice(0, 8).forEach((b, i) => this.o.setMatrixAt(i, this.M.compose(new THREE.Vector3(b.p.x, b.p.y + 0.46, b.p.z), this.q.setFromEuler(new THREE.Euler(b.r, b.r * 0.4, 0)), new THREE.Vector3(1, 0.92, 1)))); if (list.length) this.o.instanceMatrix.needsUpdate = true; }
  dispose() { this.o.dispose(); }
}

const COL: Record<CharId, number> = { tangtuan: 0xd9482f, hanhan: 0x8a63c9, paipai: 0xf0a030, youyou: 0x2f86c4, beibei: 0x3aa59a, oudi: 0x4a9a4a, jiaxun: 0xe0b030, jiashuo: 0xd0508a };
/** 毛线围巾：脖子上一圈，背后一条，会跟着风飘。只画两次 */
export class Scarves {
  private ring: THREE.InstancedMesh; private tail: THREE.InstancedMesh; private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private neck = new Map<CharId, THREE.Object3D | null>(); private t = 0; private uT = { value: 0 }; private uW = { value: 0 };
  constructor(private P: Ch6Play) { const g = P.track(new THREE.TorusGeometry(0.072, 0.034, 7, 14)); g.rotateX(Math.PI / 2); g.scale(1.12, 1.15, 1); const b = P.track(new THREE.BoxGeometry(0.078, 0.016, 0.32, 4, 1, 16)); b.translate(0, 0, 0.16); const m = P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 })), mt = P.track(m.clone()); mt.customProgramCacheKey = () => 'ch6_scarf_tail'; mt.onBeforeCompile = (s) => { s.uniforms.uT = this.uT; s.uniforms.uW = this.uW; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT,uW;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  { float z=transformed.z,f=uT*(3.+uW*7.)-z*19.+instanceMatrix[3].x*5.; float e=z/.32; transformed.y*=1.-.35*e; transformed.x*=.72+.30*smoothstep(0.,.5,e); transformed.y-=abs(position.x)*.22*(1.-e*.5); transformed.y+=(sin(f)*.26*uW-z*mix(1.1,1.7,uW))*z; transformed.z-=z*z*.55*uW; transformed.x+=cos(f*.7+position.x*6.)*z*(.05+.20*uW); }'); }; /* 尾巴一节一节地飘，不是一根硬棍 */ this.ring = new THREE.InstancedMesh(g, m, 8); this.tail = new THREE.InstancedMesh(b, mt, 8); for (const o of [this.ring, this.tail]) { o.frustumCulled = false; o.castShadow = true; o.name = 'ch6_scarf'; P.root.add(o); } }
  private bone(a: Actor) { if (!a.model) return null; if (!this.neck.has(a.def.id)) { let n: THREE.Object3D | null = null; a.model.traverse((o) => { if (!n && (o as THREE.Bone).isBone && /Neck$/.test(o.name)) n = o; }); this.neck.set(a.def.id, n); } return this.neck.get(a.def.id) ?? null; }
  update(dt: number) {
    this.t += dt; const P = this.P, w = P.fx.wind, sp = Math.hypot(w.x, w.z); this.uT.value = this.t; this.uW.value = Math.min(1, sp / 6); let i = 0; const v = new THREE.Vector3(), c = new THREE.Color(), one = new THREE.Vector3(1, 1, 1);
    for (const a of Object.values(P.g.actors)) { if (!a.root.visible || P.gone.has(a.def.id)) continue; const n = this.bone(a), h = a.def.height, k = 0.72 + h * 0.2; if (n) { n.updateWorldMatrix(true, false); n.getWorldPosition(v); v.y += 0.012; } else { a.root.getWorldPosition(v); v.y += h * 0.79; } v.sub(P.O); one.setScalar(k); this.ring.setMatrixAt(i, this.M.compose(v, this.q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), a.yaw), one)); this.ring.setColorAt(i, c.setHex(COL[a.def.id]));
      const sway = Math.sin(this.t * (3 + sp) + i) * (0.08 + sp * 0.02), yaw = sp > 1.5 ? Math.atan2(w.x, w.z) : a.yaw + Math.PI, blow = sp > 1.5, up = blow ? 0.22 : 1.15, ax = blow ? w.x / sp : -Math.sin(a.yaw), az = blow ? w.z / sp : -Math.cos(a.yaw); /* 风大时从下风那边的脖子边飘出去，不从脖子里穿过来 */ this.tail.setMatrixAt(i, this.M.compose(new THREE.Vector3(v.x + ax * 0.07, v.y - 0.01, v.z + az * 0.07), this.q.setFromEuler(this.e.set(up + sway * 0.5, yaw + sway, 0, 'YXZ')), one)); this.tail.setColorAt(i, c); i++; if (i >= 8) break; }
    this.ring.count = this.tail.count = i; for (const o of [this.ring, this.tail]) { o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; }
  }
  dispose() { this.ring.dispose(); this.tail.dispose(); }
}
