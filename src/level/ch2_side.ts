// 第二章的支线和探索：两岸的石钮（一起按，瀑布像帘子一样拉开，水里升起石头路）、蘑菇圈下的石板、四块岛之碎片、章末的笔记石、上游的古碑。
// 不做也能通关。碎片另外存一份（ch2_spots.ts 的 Keep2），从头再玩时，拿过的不再出现。山洞里面在 ch2_cave.ts。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import { pic, type Task } from '../ui2/ui2';
import { Mark } from './ch1_bench';
import { shard } from './ch1_props';
import type { Ch2Extra } from './ch2_extra';
import { carve, carveOn, footShade, hewnSet, gouge, Knobs, leafCut, mushrooms, ss, standStone, wear } from './ch2_props';
import { BTN_E, BTN_W, CAVE, CHERRY, MOUTH, NOTE2, PATH, RED, RING, STELE, type V3, type XZ } from './ch2_spots';
import type { Ch2World } from './ch2_world';

type NextFn = (id: CharId, go: string) => string;
const ease = (k: number) => k * k * (3 - 2 * k), PAIR: CharId[] = ['youyou', 'beibei'], FX = 2.35;

/** 刻字石上挂的草（standStone 的子物体）：几何体也要交给 own，离开本章才会释放 */
const grassOf = (m: THREE.Mesh) => m.children.map((c) => (c as THREE.Mesh).geometry);
export class Ch2Side {
  private shards: { o: THREE.Group; at: V3; pop: number }[]; private btn = [{ k: 0 }, { k: 0 }]; private knobs: Knobs; private small = new THREE.Group(); private marks: Mark[];
  /** 佑佑、北北在对面的石钮旁 */ over: 'west' | 'east' | null = null; private call: { t: number; beat: number } | null = null; private miss = 0; private sink = 0;
  /** 瀑布拉开了多少、石头升起来多少 */ private open = 0; private rise = 0; private want = 0; private solid = false;
  private steps: THREE.InstancedMesh | null = null; private slabM: THREE.Object3D | null = null; private slabK = 0; private slabTop: THREE.Object3D | null = null; private slabH = .1; private curtain: { p: THREE.BufferAttribute; p0: Float32Array; k: number; cx: number }[] = []; private feet: THREE.Object3D[] = []; private slit: (() => void) | null = null; private mouth: THREE.Mesh | null = null; private rim: THREE.InstancedMesh | null = null; private foam: THREE.InstancedMesh | null = null; private foamM: THREE.ShaderMaterial | null = null; private m4 = new THREE.Matrix4();
  constructor(private x: Ch2Extra) {
    const R = x.root; this.knobs = new Knobs([BTN_W, BTN_E], (...l) => x.own(...l)); this.small.add(this.knobs.o); R.add(this.small); { const S = hewnSet([BTN_W, BTN_E].flatMap(([a, b], i) => [[a, -.14, b, 1.12, .49, 1.04, i * 1.3 + 1.1, .8], [a + (i ? -.62 : .62), -.12, b + .30, .34, .30, .28, 1 + i, .8], [a - (i ? -.52 : .52), -.05, b + .48, .24, .15, .20, 2.2 + i, .3]]), 33); S.name = 'ch2x_seats'; this.small.add(S); x.own(S.geometry); } for (const q of [BTN_W, BTN_E]) { const f = footShade(2.0, 1.8, .5); f.position.set(q[0], .006, q[1] + .10); this.small.add(f); x.own(f.geometry, f.material as THREE.Material); x.box([q[0], .22, q[1]], [.95, .55, .95], 0); }
    this.shards = ([[CHERRY[0], .95, CHERRY[1]], [RING[0], .85, RING[1]], [RED[0], .92, RED[1]], [CAVE[0], 1.15, CAVE[1] - 2.2]] as V3[]).map((at) => { const o = shard(); o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) x.own(m.geometry, m.material as THREE.Material); }); R.add(o); return { o, at, pop: 1 }; });
    this.marks = [0, 1, 2, 3].map(() => new Mark(R));
  }
  private get s() { return this.x.s; }
  private get P() { return this.x.P; }
  private get g() { return this.x.g; }
  /** 五个人到齐以后、上木筏以前，才能一起按石钮 */
  private get free() { return this.P.s.stage === 'reunited'; }
  get lock() { return !!this.call; }
  has(k: number) { return this.x.keep.shards.includes(k); }

  // ---------- 搭场景（世界的模型到了以后） ----------
  dress(w: Ch2World) {
    const x = this.x, R = x.root, put = (n: string, k: 'leaf' | 'rock' | 'wood' | 'hero' | 'hlow', p: V3, ry = 0, s: number | V3 = 1) => { const o = w.prop(n, k); if (!o) return null; o.position.set(...p); o.rotation.y = ry; if (typeof s === 'number') o.scale.setScalar(s); else o.scale.set(...s); o.frustumCulled = true; o.computeBoundingSphere(); (p[2] < 0 ? this.small : R).add(o); o.updateWorldMatrix(true, true); return o; };
    const st = w.prop('stepD', 'hdry'); if (st) { const im = this.steps = new THREE.InstancedMesh(st.geometry, st.material, PATH.length); im.name = 'ch2x_path'; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; R.add(im);
      const fg = new THREE.RingGeometry(.40, 1.36, 40, 5), fm = this.foamM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uA: { value: 0 } }, vertexShader: 'varying vec2 vP; varying float vS; void main(){ vP = position.xy; vec4 w = instanceMatrix * vec4(position.x, 0., position.y, 1.); vS = w.x * 1.7 + w.z; gl_Position = projectionMatrix * modelViewMatrix * w; }', fragmentShader: 'varying vec2 vP; varying float vS; uniform float uT, uA; void main(){ float r = length(vP), a = atan(vP.y, vP.x), n = .5 + .25 * sin(a * 5. + vS + uT * .7) + .25 * sin(a * 9. - vS * 2. - uT * 1.1); float br = smoothstep(.22, .55, n); float d = smoothstep(.44, .49, r) * (1. - smoothstep(.50 + n * .05, .56 + n * .12, r)) * (.45 + .55 * br), q = fract(uT * .16 + vS), R = .60 + q * .30, k = (1. - smoothstep(0., .035, abs(r + n * .03 - R))) * (1. - q) * br; float fo = clamp(d * .75 + k * .40, 0., 1.), veil = smoothstep(.44, .50, r) * (1. - smoothstep(.74, 1.34, r)) * .84; gl_FragColor = vec4(mix(vec3(.15, .50, .60), vec3(.93, .98, .98), fo / max(.001, max(fo, veil))), max(fo, veil) * uA);\n#include <colorspace_fragment>\n }' }), fi = this.foam = new THREE.InstancedMesh(fg, fm, PATH.length); fi.name = 'ch2x_foam'; fi.frustumCulled = false; fi.renderOrder = 3; PATH.forEach(([a, b], i) => fi.setMatrixAt(i, new THREE.Matrix4().makeRotationY(i * 1.7).scale(new THREE.Vector3(1.16 + .22 * Math.sin(i * 2.4 + 1), 1, 1.12 + .20 * Math.cos(i * 3.1))).setPosition(a, -.12 + .035, b))); R.add(fi); x.own(fg, fm, fi); }
    // 蘑菇圈：八朵蘑菇围一圈，中间一块扁石板
    { const m = mushrooms(); m.position.set(RING[0], 0, RING[1]); this.small.add(m); x.own(m.geometry); } { const m = hewnSet([[0, -.07, 0, 1.18, .23, .88, 0, .55]], 5); m.position.set(RING[0], .03, RING[1]); m.rotation.y = .4; this.small.add(m); m.updateWorldMatrix(true, true); x.own(m.geometry); this.slabM = m; }
    // 石板上刻着叶子，跟着石板一起搬开
    if (this.slabM) { const d = carve(.62, .62, (g, W, H) => { leafCut(g, W, H); leafCut(g, W, H); }), b = new THREE.Box3().setFromObject(this.slabM); d.rotation.set(-Math.PI / 2, 0, .5); this.slabTop = d; this.slabH = b.max.y - .03 + .004; this.small.add(d); x.own(d.geometry, d.material as THREE.Material, (d.material as THREE.MeshLambertMaterial).map); }
    // 上游的古碑：一块立着的石头，刻着「先上后下」的画；章末的笔记石：刻着叶子
    { const c = Math.cos(.52), t = Math.sin(.52), S = hewnSet([[-.70, -.16, .30, .62, .52, .50, .6, 1.2], [.72, -.16, .20, .56, .47, .48, 2.1, 1.2], [.40, -.10, .50, .30, .25, .26, 4, .8], [-.30, -.09, .54, .24, .21, .22, 1.2, .5], [-1.04, -.09, .46, .24, .21, .20, 2.4, .4]], 21); S.position.set(STELE[0], 0, STELE[1]); S.rotation.y = .52; this.small.add(S); x.own(S.geometry); for (const [n, a, b, r, q] of [['fernA', -.98, -.04, 1., .62], ['fernA_b', 1.02, -.12, 3.3, .58], ['fernA', -.12, -.52, 5., .70], ['fernA_b', .98, .34, 2., .36]] as const) put(n, 'hlow', [STELE[0] + a * c + b * t, 0, STELE[1] - a * t + b * c], r, q); } // 碑脚：碎石和蕨，碑是埋在土里的
    const s = standStone(1.34, 1.56, .62, 7.3); s.position.set(STELE[0], 0, STELE[1]); s.rotation.y = .52; this.small.add(s); { const f = footShade(2.5, 1.9); f.position.set(STELE[0] + .1, -.022, STELE[1] + .28); f.rotation.y = .52; this.small.add(f); x.own(f.geometry, f.material as THREE.Material); } x.own(s.geometry, ...grassOf(s)); s.updateWorldMatrix(true, true); { const d = carveOn(s, [STELE[0], .90, STELE[1]], .52, .80, .92, stack, x.origin); if (d) { x.own(d.geometry, d.material as THREE.Material, (d.material as THREE.MeshLambertMaterial).map); this.small.add(d); } } x.box([STELE[0], .8, STELE[1]], [1.2, 1.6, .7], .52);
    const n = standStone(1.25, 1.30, .72, 4.2); n.position.set(NOTE2[0], 0, NOTE2[1]); n.rotation.y = .55 + Math.PI; R.add(n); x.own(n.geometry, ...grassOf(n)); n.updateWorldMatrix(true, true); { const d = carveOn(n, [NOTE2[0], .92, NOTE2[1]], .55 + Math.PI, .62, .62, leafCut, x.origin); if (d) { x.own(d.geometry, d.material as THREE.Material, (d.material as THREE.MeshLambertMaterial).map); R.add(d); } } x.box([NOTE2[0], .6, NOTE2[1]], [1.3, 1.3, .8], .55);
    // 瀑布：记下原来的顶点，拉开时往两边推；后面藏着黑黑的洞口
    w.group.traverse((o) => { if (o.name !== 'ch2w_falls_rocks') return; const e = (o as THREE.InstancedMesh).instanceMatrix.array; if (e[13] < -.5) this.feet.push(o); }); // 瀑布脚下的几块石头：水帘拉开后沉下去，不然从踏石里戳出来
    for (const name of ['ch2w_falls', 'ch2w_spray']) { const f = w.group.getObjectByName(name) as THREE.Mesh | undefined, a = f?.geometry.attributes[name === 'ch2w_falls' ? 'position' : 'aC'] as THREE.BufferAttribute | undefined; if (a) this.curtain.push({ p: a, p0: (a.array as Float32Array).slice(), k: -1, cx: FX });
      // 跨在正中的三角形：拉开以后会被扯成一片，挡住洞口，拉开时去掉
      if (a && f && name === 'ch2w_falls') { const I = f.geometry.index!, A = a.array as Float32Array, keep: number[] = []; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)], d = t.map((q) => A[q * 3] - FX), y = Math.min(...t.map((q) => A[q * 3 + 1])); if (y < 5.6 && Math.min(...d) < 0 && Math.max(...d) >= 0) continue; keep.push(...t); } this.slit = () => { f.geometry.setIndex(keep); this.slit = null; }; } }
    if (this.curtain[0]) this.flow = this.strands(this.curtain[0].p0); if (!this.flow) console.warn('[ch2] 瀑布的形状和 env_world 对不上，退回旧的拉开办法');
    { // 洞口：在着色里算视线打在里面哪块石壁上——两三米深的一段石洞，越往里越暗，尽头漏一点天窗的光，墙根有两簇发光的小蘑菇
      const P: number[] = [], I: number[] = [], N = 26; for (let k = 0; k <= N; k++) { const a = Math.PI * k / N; P.push(Math.cos(a) * 1.22, -.55 + Math.sin(a) * 3.5, 0); } P.push(0, -.55, 0); for (let k = 0; k < N; k++) I.push(k, k + 1, N + 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
      const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { tR: { value: x.cave.rockTex }, uT: { value: 0 } }, vertexShader: 'varying vec3 vP, vD; void main(){ vP = position; vD = (modelMatrix * vec4(position, 1.)).xyz - cameraPosition; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vP, vD; uniform sampler2D tR; uniform float uT;
void main(){ vec3 d = normalize(vD); d.z = min(d.z, -.02); vec2 R = vec2(1.26, 3.62), o = vec2(vP.x, vP.y + .55) / R, e = d.xy / R; float A = dot(e, e) + 1e-5, B = dot(o, e), C = dot(o, o) - 1., t = (-B + sqrt(max(0., B * B - A * C))) / A; vec3 h = vP + d * t; bool fl = false; if (d.y < 0.) { float s = (-.12 - vP.y) / d.y; if (s > 0. && s < t) { t = s; h = vP + d * s; fl = true; } } float D = 3.4; bool en = false; if (-h.z > D) { t = (-D - vP.z) / d.z; h = vP + d * t; en = true; fl = false; }
 float z = -h.z, an = atan(h.x / R.x, (h.y + .55) / R.y); vec3 n = fl ? vec3(0., 1., 0.) : en ? vec3(0., 0., 1.) : normalize(vec3(-h.x / (R.x * R.x), -(h.y + .55) / (R.y * R.y), .12)); vec2 u = fl ? h.xz * .42 : en ? h.xy * .40 : vec2(z, h.y) * .44, u1 = vec2(h.x, z) * .44; float tp = fl || en ? 0. : smoothstep(.45, .75, n.y < 0. ? -n.y : 0.); vec3 q = mix(textureLod(tR, u, 1.).rgb, textureLod(tR, u1, 1.).rgb, tp), q2 = mix(textureLod(tR, u * 2.3 + .4, 1.).rgb, textureLod(tR, u1 * 2.3 + .4, 1.).rgb, tp); float b = q.b * .7 + q2.b * .3; n = normalize(n + vec3(q.r - .5, q.g - .5, (q2.r - .5) * .6) * 1.7);
 // 一层层凸出来的石棱
 float rib = fl ? 0. : smoothstep(.35, .5, fract(z * .82 + q.b * .35)) * smoothstep(1., .86, fract(z * .82 + q.b * .35)); vec3 a = mix(vec3(.105, .092, .082), vec3(.56, .49, .40), smoothstep(.18, .66, b)) * (en ? 1. : .42 + .86 * rib); if (fl) a = mix(vec3(.06, .10, .105), a, smoothstep(.45, .70, b)) * .8;
 vec3 L = vec3(.78, .92, 1.0) * exp(-z * .92) * (.30 + .85 * max(0., dot(n, normalize(vec3(.15, .5, 1.))))) * .95 + vec3(.030, .046, .060); float bx = (h.x + .18 - h.y * .10 + (q.b - .5) * .5) * 1.15; L += vec3(.30, .52, .60) * exp(-bx * bx) * smoothstep(1.4, 3.4, z) * (.45 + .55 * max(0., n.z)) * smoothstep(3.4, 1.2, h.y) * .85;
 for (int i = 0; i < 2; i++) { vec3 s = vec3(i == 0 ? -.92 : .98, .10, i == 0 ? -1.15 : -2.05), v = s - h; float r = dot(v, v); L += vec3(.06, .70, .62) * exp(-r * 5.) * .75; a += vec3(.10, .95, .85) * smoothstep(.0085, .003, dot(v.xy - vec2(.05, .02), v.xy - vec2(.05, .02))) * step(r, .3); }
 vec3 c = a * L * mix(.55, 1., smoothstep(1.0, .80, length(o))); gl_FragColor = vec4(c, 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); x.own(g, m); this.mouth = new THREE.Mesh(g, m); this.mouth.name = 'ch2x_mouth'; this.mouth.position.set(FX, 0, -55.95); R.add(this.mouth);
      // 洞口一圈真石头：把整齐的边挡住，看着像崖壁自己裂开的
      const rk = w.prop('blockF', 'rock'); if (rk) { const L: [number, number, number, number, number][] = [[-1.46, .10, .62, .9, .2], [-1.52, .95, .52, .95, 1.4], [-1.40, 1.80, .50, .80, 2.5], [-.90, 2.58, .58, .55, .7], [.06, 3.06, .74, .50, 3.3], [.98, 2.56, .56, .62, 4.4], [1.44, 1.76, .50, .85, 5.2], [1.54, .88, .54, .95, .4], [1.50, .05, .62, .85, 2.0], [-.42, 2.82, .50, .46, 1.9], [.56, 2.88, .50, .44, 5.0], [-1.20, 2.20, .46, .56, 3.9], [1.28, 2.18, .44, .52, .9]], im = this.rim = new THREE.InstancedMesh(rk.geometry, rk.material, L.length), o = new THREE.Object3D(); rk.geometry.computeBoundingSphere(); const br = rk.geometry.boundingSphere!.radius, bc = rk.geometry.boundingSphere!.center; L.forEach(([a, b, s1, s2, ry], i) => { o.rotation.set(.25 * Math.sin(i * 2.1), ry, .30 * Math.cos(i * 1.7)); o.scale.set(s1 * 1.42 / br, s2 * 1.18 / br, s1 * 1.25 / br); o.updateMatrix(); const c = bc.clone().applyMatrix4(new THREE.Matrix4().extractRotation(o.matrix).scale(o.scale)); o.position.set(FX + a, b, -55.88).sub(c); o.updateMatrix(); im.setMatrixAt(i, o.matrix); o.position.set(0, 0, 0); }); im.name = 'ch2x_rim'; im.receiveShadow = true; im.computeBoundingSphere(); R.add(im); x.own(im); } }
    this.place(0, true);
  }
  /** 读档：开过的瀑布直接是开的 */
  restore() { this.over = null; this.call = null; const s = this.s; this.want = this.open = this.rise = s.falls ? 1 : 0; this.slabK = s.slab ? 1 : 0; if (s.falls) this.solidify(); this.place(0, true); }
  /** 石头路能踩了：一段一段的看不见的平台，1.5 米宽 */
  private solidify() {
    if (this.solid) return; this.solid = true; const x = this.x, L: XZ[] = [[-6.6, -39.2], ...PATH, [FX + .05, -55.3]]; for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i]; x.box([(a[0] + b[0]) / 2, -.31, (a[1] + b[1]) / 2], [1.5, .6, Math.hypot(b[0] - a[0], b[1] - a[1]) + .5], Math.atan2(b[0] - a[0], b[1] - a[1])); }
    x.P.g.ch2!.gates.falls_w?.setOpen(true); // 潭边的崖壁原来没有碰撞，镜头会钻进石头里：补三面看不见的墙
    x.box([2.5, 3, -57.4], [12, 8, 1], 0); x.box([-5.4, 3, -51.2], [1, 8, 12], .62); x.box([8.6, 3, -50.5], [1, 8, 13], -.16);
  }

  // ---------- 碎片 ----------
  private shown(k: number) { if (this.has(k)) return false; const s = this.s, st = this.P.s.stage; if (st === 'tracks') return false; return k === 0 ? st === 'spotted' || st === 'reunited' : k === 1 ? s.slab && this.slabK > .7 : k === 2 ? s.got >= 2 && st !== 'turtle' && st !== 'done' : s.lit && this.x.cave.shardUp; }
  private got(k: number) { const x = this.x, K = x.keep; if (K.shards.includes(k)) return; this.g.leader.pickUp(this.shards[k].o); K.shards.push(k); x.saveKeep(); x.save(); x.sfx('shard'); const n = K.shards.length; this.g.ui.toast(`岛之碎片：找到 ${n} 块，一共 4 块`, 2.8); x.then(this.P.team === 'east' && this.P.s.stage === 'spotted' ? 'youyou' : n % 2 ? 'hanhan' : 'tangtuan', ['是岛之碎片！先收好。', '又一块！和刚才那块能拼上。', '第三块！还缺一个角。', '四块都齐了！拼成一片叶子啦！'][n - 1], 2.6); }

  // ---------- 石钮 ----------
  private atBtn(): 'west' | 'east' | null { const x = this.x; return x.near(BTN_W, 2.1) ? 'west' : x.near(BTN_E, 2.1) ? 'east' : null; }
  private btnE(): boolean {
    const x = this.x, s = this.s, id = x.id, b = this.atBtn(); if (!b || s.falls || this.P.s.stage === 'tracks') return false; if (this.call) return true;
    this.btn[b === 'west' ? 0 : 1].k = 1; x.err();
    if (this.over) { x.say(id, '按下去，又弹回来了。', 1.6); x.then('hanhan', '要一起按。先喊口令！', 2); return true; }
    if (x.once('knob', () => { x.say(id, '「一个人打不开的门，是留给朋友的。」', 3.2); })) x.then('hanhan', this.free ? '对岸也有一个，要两边一起按！' : '对岸也有一个。等大家到齐再来。', 2.6); else { x.say(id, '按下去，又弹回来了。', 1.6); x.then('hanhan', this.free ? '对岸那个，也要有人按。' : '等大家到齐，再来试试。', 2.2); } return true;
  }
  /** F：涵涵派佑佑、北北去对岸；到了以后再喊口令 */
  callF(): boolean {
    const x = this.x, s = this.s, b = this.atBtn(); if (!b || s.falls || !this.free) return false; if (this.call) return true;
    if (x.id !== 'hanhan') { x.say(x.id, '大家一起按，要涵涵来喊。', 2); x.err(); return true; } if (this.over) { this.call = { t: 0, beat: 0 }; return true; }
    x.say('hanhan', '佑佑、北北，对岸那个交给你们！', 2.2); x.blink(() => { this.over = b === 'west' ? 'east' : 'west'; const q = this.over === 'east' ? BTN_E : BTN_W, d = this.over === 'east' ? 1 : -1; PAIR.forEach((id, i) => { const a = this.g.actors[id]; if (!a) return; const w: XZ = [q[0] + d * (1.25 + i * .15), q[1] + .35 - i * 1.05]; a.goal = x.W(w[0], w[1]); a.holding = true; a.teleport(x.W(w[0], w[1]), -d * Math.PI / 2); });
      x.film([{ p: [q[0] - d * 5.4, 2.7, q[1] + 3.4], q: [q[0] - d * 4.6, 2.4, q[1] + 2.9], l: [q[0] + d * .6, .9, q[1]], d: 2.4, f: () => x.say('youyou', '我们到啦！等你喊口令。', 2.2) }], () => { x.progress(); }); }); return true;
  }
  private counting(dt: number) {
    const C = this.call!, x = this.x, ui = this.g.ui, win = this.miss >= 2 ? 1.3 : .75; C.t += dt; while (C.beat < 3 && C.t >= C.beat * .9) { ui.shout({ who: 'hanhan', words: ['3', '2', '1'], step: .9, win, key: 'E', again: 'F', tip: '数到 1，两边一起按', now: '现在按！' }, C.beat); C.beat++; }
    const hit = this.g.input.pressed('KeyE'), over = C.t > 1.8 + win; if (hit && C.t >= 1.8 && !over) { ui.countEnd('ok'); this.call = null; this.done(); } else if (hit || over) { ui.countEnd('miss'); this.call = null; this.miss++; x.err(); this.btn.forEach((b) => (b.k = 1)); x.say('hanhan', hit ? '早了一点，没对齐。再来！' : '慢了一点，没对齐。再来！', 2.2); }
  }
  private done() {
    const x = this.x, s = this.s; s.falls = true; this.sink = 1; this.want = 1; x.progress(); x.save(); x.sfx('stone');
    x.film([{ p: [-5.2, 3.6, -37.6], q: [-3.4, 3.0, -41.5], l: [FX, 1.9, -56], d: 3.4, f: () => x.say('paipai', '瀑布拉开了，像帘子一样！', 2.6) }, { p: [-6.9, 2.1, -36.6], q: [-6.6, 1.8, -37.2], l: [-1.2, -.2, -46.5], d: 2.8, f: () => { x.say('hanhan', '水里冒出一串石头！', 2.2); this.rise = Math.max(this.rise, .02); } }],
      () => { x.blink(() => { this.solidify(); this.gather(); x.say('tangtuan', '瀑布后面黑黑的，进去看看！', 2.6); }); });
  }
  /** 佑佑、北北回到大家身边 */
  private gather() { const x = this.x, g = this.g, L = g.leader; this.over = null; for (const id of PAIR) { const a = g.actors[id]; if (a) { a.goal = null; a.holding = false; } } g.crumbs = []; const w = x.loc(L).x < 0, c: XZ = w ? [x.loc(L).x, x.loc(L).z] : [-8, -37.4]; if (!w) L.teleport(x.W(c[0], c[1]), Math.PI); g.squad.filter((id) => id !== g.active).forEach((id, i) => g.actors[id]?.teleport(x.W(Math.min(-7.6, c[0]) - .3 - (i % 2) * 1.1, c[1] + 1.1 + Math.floor(i / 2) * 1.1), Math.PI)); }

  // ---------- 蘑菇圈、笔记石 ----------
  private slabE(): boolean {
    const x = this.x, s = this.s, id = x.id; if (s.slab || this.P.s.stage === 'tracks' || !x.near(RING, 1.9)) return false; if (!s.felt) { x.say(id, '蘑菇中间有块石板，平平的。', 2.2); if (this.free) x.then('hanhan', '北北，你来摸一摸。', 2); return true; }
    if (id !== 'tangtuan') { x.say(id, '石板好重。汤团，看你的！', 2); return true; } s.slab = true; this.g.leader.playOnce('skill_push_wave'); x.progress(); x.save(); x.sfx('stone'); x.say('tangtuan', this.has(1) ? '搬开了。下面空空的。' : '搬开了！下面有东西在发光。', 2.4); return true;
  }
  private atNote() { return this.P.s.stage === 'turtle' && this.P.s.turtle && !this.s.note && this.x.near(NOTE2, 2.3); }
  private noteE(): boolean {
    if (!this.atNote()) return false; const x = this.x, id = x.id; if (id !== 'tangtuan') { x.say(id, '这块石头，也刻着叶子！', 2); x.then('hanhan', '上次也是汤团读的，让他来。', 2); return true; }
    this.s.note = true; x.save(); x.progress(); const g = this.g; g.leader.faceTo(x.W(NOTE2[0], NOTE2[1])); g.leader.playOnce('inspect_mechanism'); x.say('tangtuan', '「她总是跑在最前面。」', 2.6); x.then('tangtuan', '「那天我们第一次等她回头。」', 3); x.then('youyou', '下次，我也回头等等你们。', 2.6); x.then('hanhan', '好呀。走吧，一起出去！', 2.2); const y = g.actors.youyou; if (y && y !== g.leader) y.faceTo(g.leader.pos); x.busy = 12.5; return true;
  }
  /** 走到出口了，笔记石还没读：先别结算 */
  exitOk(): boolean { if (this.s.note) return true; const x = this.x; if (x.once('exitnote', () => x.say('paipai', '等等，那块石头上刻着字。', 2.4))) x.err(); else this.g.ui.say('hanhan', '先读一读那块石头吧。', 2, 'x2_exit'); return false; }

  // ---------- 按键 ----------
  interact(): boolean { return this.btnE() || (this.s.falls && this.free && this.x.near(MOUTH, 1.5) ? (this.x.cave.enter(), true) : false) || this.slabE() || this.noteE(); }
  skill(): boolean { const x = this.x, s = this.s; if (x.id !== 'beibei' || s.slab || this.P.s.stage === 'tracks' || !x.near(RING, 2.2)) return false; this.g.leader.interactOnce('crouch_grab_rope'); if (s.felt) { x.say('beibei', '下面是空的，没错。', 1.8); return true; } s.felt = true; x.progress(); x.save(); x.say('beibei', '咚咚……下面是空的！', 2.2); x.then('tangtuan', '那我来搬开它！', 1.8); return true; }
  eDo(): string {
    const x = this.x, s = this.s, st = this.P.s.stage; if (this.call) return '按下去'; if (this.atBtn() && !s.falls && st !== 'tracks') return '按石钮'; if (s.falls && this.free && x.near(MOUTH, 1.5)) return '走进山洞'; if (!s.slab && s.felt && x.id === 'tangtuan' && x.near(RING, 1.9)) return '搬开石板'; if (this.atNote()) return '读石头上的字'; return '';
  }
  fDo(): string { return this.atBtn() && !this.s.falls && this.free && this.x.id === 'hanhan' && !this.call ? (this.over ? '喊口令' : '派人去对岸') : ''; }
  task(next: NextFn): Task | null {
    const x = this.x, s = this.s, st = this.P.s.stage; if (st === 'turtle' && this.P.s.turtle && !s.note) return { title: '石头上刻着什么？', tip: this.atNote() ? next('tangtuan', '按 [E] 读一读') : '出口旁边，有块刻着叶子的石头' };
    if (this.call) return { title: '两边一起按石钮', tip: '数到 1，就按 [E]' }; if (this.free && !s.falls && (this.over || x.near(BTN_W, 4) || x.near(BTN_E, 4))) return { title: '两边一起按石钮', tip: !this.atBtn() ? '走到石钮旁边' : next('hanhan', this.over ? '按 [F] 喊口令' : '按 [F] 派人去对岸') };
    if (this.free && s.falls && !s.lit && x.loc().z < -37 && x.loc().x < 9) return { title: '瀑布后面有个洞', tip: x.near(MOUTH, 1.5) ? '按 [E] 走进去' : '踩着石头走过去' };
    if (!s.slab && (st === 'reunited' || s.felt) && x.near(RING, 3)) return { title: '一圈蘑菇', tip: s.felt ? next('tangtuan', '按 [E] 搬开石板') : next('beibei', '按 [Q] 摸一摸石板') }; return null;
  }
  stepName(): string | null { const x = this.x, s = this.s, st = this.P.s.stage; if (st === 'turtle' && this.P.s.turtle && !s.note) return 'note2'; if (this.free && !s.falls && (this.over || x.near(BTN_W, 4) || x.near(BTN_E, 4))) return this.over ? 'count' : 'knob'; if (this.free && s.falls && !s.lit && x.loc().z < -37 && x.loc().x < 9) return 'path'; if (this.free && !s.slab && x.near(RING, 3)) return 'slab'; return null; }
  spotOf(st: string): V3 | null { const f = (q: XZ, y = 0): V3 => [q[0], y, q[1]]; if (st === 'note2') return f(NOTE2); if (st === 'knob' || st === 'count') return f(this.x.loc().x < 0 ? BTN_W : BTN_E); if (st === 'path') return f(MOUTH); if (st === 'slab') return f(RING); return null; }

  // ---------- 每一步 ----------
  update(dt: number, t: number) {
    const x = this.x, g = this.g, s = this.s, st = this.P.s.stage; if (this.call) this.counting(dt); this.place(dt, false);
    // 走远了，佑佑、北北自己回来
    if (this.over && !this.call && !g.cinematic && !x.blinking && (!this.free || (!x.near(BTN_W, 13) && !x.near(BTN_E, 13)) || PAIR.includes(x.id))) { this.over = null; for (const id of PAIR) { const a = g.actors[id]; if (a) { a.goal = null; a.holding = false; if (id !== x.id) a.teleport(g.leader.pos.clone().add(new THREE.Vector3(id === 'youyou' ? -1.2 : 1.2, .05, 1))); } } g.crumbs = []; x.say(x.id === 'youyou' ? 'beibei' : 'youyou', '我们先回来了。', 1.6); }
    this.shards.forEach((h, k) => { const on = this.shown(k); h.o.visible = on; if (!on) { h.pop = 0; return; } h.pop += dt; h.o.scale.setScalar(Math.min(1, h.pop / .35)); h.o.position.set(h.at[0], h.at[1] + Math.sin(t * 1.7 + k) * .07, h.at[2]); h.o.rotation.y = t * 1.1 + k; if (h.pop > 1.3 && x.near([h.at[0], h.at[2]], 1.25) && !g.cinematic && !this.P.panelOpen) this.got(k); });
    // 路过时伙伴提一句
    if (!g.ui.busy() && !g.cinematic && !x.lock && !this.P.panelOpen) {
      if (this.shown(0) && x.near(CHERRY, 7.5)) x.once('cherry', () => x.then(st === 'spotted' ? 'beibei' : 'paipai', '樱花树下，有东西在闪！', 2)); else if (this.free && !s.falls && (x.near(BTN_W, 5) || x.near(BTN_E, 5))) x.once('seeknob', () => x.then('youyou', '这里有个石钮，对岸也有一个。', 2.4)); else if (st === 'reunited' && !s.slab && x.near(RING, 5.5)) x.once('seering', () => x.then('paipai', '蘑菇围成了一个圈！', 2));
    }
    { const c = x.cam, z = c ? c.z - x.origin.z : 0; this.small.visible = z < 8; } /* 离上游远了，小东西看不见，不画 */ this.tagsOn(dt);
  }
  private tagsOn(dt: number) {
    const x = this.x, s = this.s, cam = x.cam, st = this.P.s.stage, on = !this.g.cinematic && !this.P.panelOpen && !x.lock && !x.cave.inside; if (!cam) return; const L = x.camLocal(cam), M = this.marks;
    [BTN_W, BTN_E].forEach((q, i) => { M[i].show = on && this.free && !s.falls && x.distTo(q) < 17; if (M[i].show) M[i].setPic('knob', pic('knob'), q[0], 1.55, q[1]); M[i].tick(dt, L); });
    M[2].show = on && st === 'turtle' && this.P.s.turtle && !s.note; if (M[2].show) M[2].setPic('note', pic('note'), NOTE2[0], 1.9, NOTE2[1]); M[2].tick(dt, L); M[3].show = on && this.free && !s.slab && x.distTo(RING) < 9; if (M[3].show) M[3].setPic('shroom', pic('shroom'), RING[0], 1.5, RING[1]); M[3].tick(dt, L);
  }
  /** 瀑布拉开：和 env_world 里 falls() 同一个算法重算每股水的顶点，k = 0 是原样，k = 1 时正中让出洞口，几股水各自落到两边的水里。
   *  顶点先后和原来一样，所以只换位置，不换三角形；对不上（那边改过）就返回空，退回旧办法 */
  private strands(B: Float32Array) {
    const x5 = B[5 * 3], n1 = 11 * 2 + 11 * (Math.max(5, Math.round(4.08 * 2.2)) + 1) + 11 * Math.max(5, Math.round(3.37 * 2.2)), y5 = B[(n1 + 5) * 3], c0 = x5 - .05 * Math.sin(-1.5 + 1), c1 = y5 - .05 * Math.sin(-1.5 + 5), W = (c1 - c0) / .52, x0 = c0 - .38 * W, X = (u: number) => x0 + u * W, F = FX; if (!(W > 2 && W < 8)) return null;
    type Pt = [number, number, number, number]; const S: { a: Pt[]; m?: Pt[]; b: Pt[]; s: number }[] = [
      { a: [[X(.38), 7.03, -59.25, 2.05], [X(.38) - .45, 7.03, -59.25, 1.30]], m: [[X(.37), 2.95, -56.95, 2.45], [F - 2.34, 2.95, -56.55, 1.10]], b: [[X(.42), -.42, -55.5, 3.10], [F - 2.34, -.42, -54.95, 1.02]], s: 1 },
      { a: [[X(.90), 7.03, -59.35, 1.0], [F + 1.75, 7.03, -59.35, 1.05]], b: [[X(.96), -.42, -56.4, 1.65], [F + 2.65, -.42, -55.5, 1.55]], s: 5 },
      { a: [[X(.04), 7.03, -59.45, .46], [X(.04), 7.03, -59.45, .46]], m: [[X(.02), 4.65, -58.05, .60], [F - 2.50, 4.65, -57.60, .06]], b: [[X(-.03), -.42, -56.7, 1.0], [F - 2.50, -.42, -55.10, .06]], s: 9 },
      { a: [[X(.16), 2.92, -56.75, .55], [F - 2.15, 2.92, -56.55, .42]], b: [[X(.08), -.42, -55.6, .95], [F - 2.10, -.42, -55.0, .50]], s: 13 },
      { a: [[X(.70), 7.0, -59.5, .20], [F + 1.10, 7.0, -59.5, .20]], b: [[X(.71), -.42, -57.2, .42], [F + 1.86, -.42, -55.4, .50]], s: 17 }];
    const N = B.length, out = (k: number, A: Float32Array) => { const L = (q: Pt[]): Pt => q[0].map((v, i) => v + (q[1][i] - v) * k) as Pt; let w = 0; for (let l = 0; l < 2; l++) for (const T of S) { const a = L(T.a), m = T.m && L(T.m), b = L(T.b), U0 = m ? Math.sqrt((a[1] - m[1]) / (a[1] - b[1])) : 0; if (m) for (const i of [0, 2, 3]) m[i] += (a[i] + (b[i] - a[i]) * U0 - m[i]) * k; /* 拉开以后不再经过半山的石台：一条顺的弧线落下来，没有折断 */ const legs: [Pt, Pt, number][] = m ? [[a, m, 0], [m, b, 1]] : [[a, b, 0]]; let tau = 0; const rows: number[][] = []; if (a[1] > 6) for (const q of [0, .5]) rows.push([a[0], 7.12 - .05 * q, a[2] - 1.2 + 1.2 * q, a[3] * (1.06 - .06 * q), -.30 + .30 * q]);
      for (const [p, q, hop] of legs) { const h = p[1] - q[1], T1 = Math.sqrt(2 * h / 9.8) * 1.25, n = Math.max(5, Math.round(h * 2.2)); for (let j = hop ? 1 : 0; j <= n; j++) { const u = j / n; rows.push([p[0] + (q[0] - p[0]) * u, (p[1] - h * u * u + (hop ? .55 * u * (1 - u) : 0)) * (1 - k * (hop && m ? 1 : 0)) + (hop && m ? k * (a[1] - (a[1] - b[1]) * (U0 + (1 - U0) * u) ** 2) : 0), p[2] + (q[2] - p[2]) * u, p[3] + (q[3] - p[3]) * Math.pow(u, 1.4), tau + T1 * u]); } tau += T1; }
      for (const [cx, y, z, wd, ta] of rows) for (let i = 0; i <= 10; i++) { const v = i / 5 - 1, c = Math.sqrt(Math.max(0, 1 - v * v * .96)), ww = wd * (l ? 1.16 : 1), lump = .10 * Math.sin(v * 5 + T.s + ta * 2) * Math.min(1, ta + .3); if (w + 3 > N) return -1; A[w++] = cx + v * ww * .5 + .05 * Math.sin(ta * 5 + T.s); A[w++] = y + (ta <= 0 ? -.05 * v * v : 0); A[w++] = z + (c * (.10 + .20 * Math.min(1, wd)) + lump) * Math.min(1, Math.max(0, ta) * 2.4 + .15) + l * .10; } } return w; };
    const t = new Float32Array(N); if (out(0, t) !== N) return null; for (let i = 0; i < N; i++) if (Math.abs(t[i] - B[i]) > .02) return null;
    return { out, land: S.flatMap((T) => [T.b, ...(T.m ? [[T.m[0], [T.b[1][0], -.36, T.b[1][2], T.b[1][3]] as Pt]] : [])]) };
  }
  private flow: ReturnType<Ch2Side['strands']> = null;
  /** 石钮的高低、石板、石头路、瀑布拉开的样子 */
  private place(dt: number, force: boolean) {
    this.sink += ((this.s.falls ? 1 : 0) - this.sink) * Math.min(1, dt * 5 + (force ? 1 : 0)); for (const b of this.btn) { b.k = Math.max(0, b.k - dt * 1.8); const d = Math.max(this.sink, Math.sin(Math.min(1, b.k) * Math.PI)) * .11; this.knobs.press(this.btn.indexOf(b), d); }
    this.slabK = Math.max(0, Math.min(1, this.slabK + (this.s.slab ? dt * .9 : -9))); if (this.slabM) { const k = ease(this.slabK); this.slabM.position.set(RING[0] - .95 * k, .03 + .20 * Math.sin(k * Math.PI), RING[1] + .75 * k); this.slabM.rotation.z = .10 * k; if (this.slabTop) { this.slabTop.position.set(this.slabM.position.x + .02, this.slabM.position.y + this.slabH + .006 + .02 * k, this.slabM.position.z); this.slabTop.rotation.y = .10 * k; } }
    this.open += Math.max(0, Math.min(this.want - this.open, dt / 1.9)); if (this.want && this.open > .55 && this.rise < 1) this.rise = Math.min(1, this.rise + dt / 3.4); if (this.mouth) this.mouth.visible = this.open > .02; if (this.rim) this.rim.visible = this.open > .02;
    if (this.foam && this.foamM) { this.foam.visible = this.rise > .4; this.foamM.uniforms.uT.value += dt; this.foamM.uniforms.uA.value = ss(.4, 1, this.rise); }
    if (this.steps) { this.steps.visible = this.rise > 0; PATH.forEach(([a, b], i) => { const k = ease(Math.max(0, Math.min(1, this.rise * 2.2 - i * .11))); this.m4.makeRotationY(i * 1.7).scale(new THREE.Vector3(1.16 + .22 * Math.sin(i * 2.4 + 1), 1.5 + .10 * Math.sin(i * 4), 1.12 + .20 * Math.cos(i * 3.1))).setPosition(a, -.05 - (1 - k) * .9, b); this.steps!.setMatrixAt(i, this.m4); }); if (this.rise < 1 || force) this.steps.instanceMatrix.needsUpdate = true; }
    for (const r of this.feet) r.position.y = -1.6 * this.open; if (this.open > .01 && !this.flow) this.slit?.(); const o = ease(this.open); for (const c of this.curtain) { if (Math.abs(c.k - o) < 1e-4) continue; c.k = o; const A = c.p.array as Float32Array, B = c.p0;
      if (this.flow) { if (c === this.curtain[0]) this.flow.out(o, A); else for (let i = 0; i < A.length; i += 3) { let d = 1e9, dx = 0, dz = 0; for (const [p, q] of this.flow.land) { const e = Math.max(0, Math.abs(B[i] - p[0]) - p[3] * .5) + Math.abs(B[i + 1] - p[1]) * .6 + Math.abs(B[i + 2] - p[2]) * .5; if (e < d) { d = e; const r = (B[i] - p[0]) * (q[3] / p[3]), m = q[3] * .30; /* 白沫不超出水柱的脚，免得挤进旁边的崖缝 */ dx = q[0] + Math.max(-m, Math.min(m, r)) - B[i]; dz = q[2] - p[2]; } } A[i] = B[i] + dx * o; A[i + 1] = B[i + 1] + (B[i + 1] > 2 ? (-.36 - B[i + 1]) * o : 0); A[i + 2] = B[i + 2] + dz * o; } c.p.needsUpdate = true; continue; } for (let i = 0; i < A.length; i += 3) { const d = B[i] - c.cx, y = B[i + 1], w = (c === this.curtain[1] ? 2.3 : 1.45) * o * ss(5.6, 2.6, y), e = c === this.curtain[1] ? 2.6 : 1.9; /* 离正中越近推得越多，外面的几乎不动 */ A[i] = B[i] + (Math.abs(d) < e ? Math.sign(d || 1) * w * (1 - Math.abs(d) / (e * 1.35)) : 0); } c.p.needsUpdate = true; }
  }
  /** 走石头路（只动外观，不动碰撞）：大家沿着石头排成一队，前后隔一块；两块石头之间一步一跳；停下来的人各站一块，不踩在水上。
   *  主角往回走，挡在后面的人就一块一块往岸上退 */
  private line = new Map<Actor, { s: number; w: number; o: THREE.Vector3 }>();
  /** 走石头路不会掉下去：人物的真实位置拉在石头正中附近，按偏了只是顺着路往前滑。画面上本来就把人摆在石头正中（hop），
   *  真实位置偏到平台外面以前看不出来，孩子会觉得「好好地走着突然掉水」。每帧在走路算完以后调（ch2_extra.after） */
  rail(dt: number) {
    const x = this.x, g = this.g; if (!this.solid || !this.s.falls || x.cave.inside || g.cinematic || x.blinking) return; const O = x.origin, L: XZ[] = [[-6.9, -38.9], ...PATH, [FX + .05, -55.3]], E = L.length - 1;
    for (const id of g.squad) { const a = g.actors[id]; if (!a || a.pos.y < -.7) continue; const near = (X: number, Z: number) => { let s = 0, d = 9, px = 0, pz = 0; for (let i = 0; i < E; i++) { const [ax, az] = L[i], vx = L[i + 1][0] - ax, vz = L[i + 1][1] - az, u = Math.max(0, Math.min(1, ((X - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz))), qx = ax + vx * u, qz = az + vz * u, e = Math.hypot(X - qx, Z - qz); if (e < d) { d = e; s = i + u; px = qx; pz = qz; } } return { s, d, px, pz }; };
      const c = near(a.pos.x - O.x, a.pos.z - O.z); if (c.d > 1.6 || c.s < .15) continue; const n = a.body.nextTranslation(), q = near(n.x - O.x, n.z - O.z), lim = Math.max(.22 + .33 * (1 - Math.min(1, Math.max(0, q.s - .3) / 1.2)), c.d - 4 * dt); // 刚上石头时宽，走过第一块以后收到 0.22 米
      if (q.d > lim && q.s < E - .02) { const k = lim / q.d; a.body.setNextKinematicTranslation({ x: O.x + q.px + (n.x - O.x - q.px) * k, y: n.y, z: O.z + q.pz + (n.z - O.z - q.pz) * k }); }
    }
  }
  hop(dt: number) {
    const x = this.x, g = this.g, O = x.origin, on = this.s.falls && this.rise >= 1 && !x.cave.inside && !g.cinematic && !x.blinking, L: XZ[] = [[-6.9, -38.9], ...PATH], E = L.length - 1; if (!on && !this.line.size) return;
    const at = (a: Actor) => { const p = a.pos, X = p.x - O.x, Z = p.z - O.z; let s = 0, d = 9; for (let i = 0; i < E; i++) { const [ax, az] = L[i], vx = L[i + 1][0] - ax, vz = L[i + 1][1] - az, u = Math.max(0, Math.min(1, ((X - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz))), e = Math.hypot(X - ax - vx * u, Z - az - vz * u); if (e < d) { d = e; s = i + u; } } return { a, p, s, d }; };
    const all = g.squad.map((id) => g.actors[id]).filter((a): a is Actor => !!a).map(at), me = all.find((q) => q.a === g.leader), T = new Map<Actor, number>(), fast = !!me && Math.hypot(me.a.vel.x, me.a.vel.z) > .6, R = (v: number) => (fast ? v : Math.round(v));
    if (on && me && me.d < 1.5 && me.s > .35) { const m = Math.max(1, R(me.s)); T.set(me.a, m); const rest = all.filter((q) => q !== me && q.d < 1.9); let c = m; for (const q of rest.filter((v) => v.s <= me.s + .6).sort((a, b) => b.s - a.s)) { c = Math.min(R(q.s), c - 1); if (c > 0 || q.s > .35) T.set(q.a, Math.max(0, c)); } c = m; for (const q of rest.filter((v) => v.s > me.s + .6).sort((a, b) => a.s - b.s)) { c = Math.min(E, Math.max(R(q.s), c + 1)); T.set(q.a, c); } }
    else if (on) for (const q of all) if (q.d < 1.9 && q.s > .6) T.set(q.a, Math.max(1, Math.round(q.s)));
    for (const { a, p, s } of all) {
      const t = T.get(a); let q = this.line.get(a); if (t === undefined) { if (!q) continue; q.w -= dt * 5; if (q.w <= 0) { this.line.delete(a); continue; } } else { if (!q) { q = { s, w: 0, o: new THREE.Vector3() }; this.line.set(a, q); } q.w = Math.min(1, q.w + dt * 5); const v = a === me?.a && fast ? 9 : 3.4; q.s += Math.max(-v * dt, Math.min(v * dt, t - q.s)); }
      const i = Math.min(E - 1, Math.floor(q.s)), u = q.s - i, e = u + (ease(u) - u) * .85, b = L[i], n = L[i + 1]; q.o.set(O.x + b[0] + (n[0] - b[0]) * e, p.y + Math.sin(u * Math.PI) * .24, O.z + b[1] + (n[1] - b[1]) * e); const w = ease(q.w); a.root.position.set(p.x + (q.o.x - p.x) * w, p.y + (q.o.y - p.y) * w, p.z + (q.o.z - p.z) * w);
    }
  }
  /** 掉水以后回哪里：在石头路上掉的，回到路口 */
  safe(): XZ { return [-8, -37.6]; }
  leave() { this.over = null; this.call = null; }
}
/** 古碑上的画：四根木头叠着，箭头从最上面那根往外指 */
function stack(g: CanvasRenderingContext2D, W: number, H: number) {
  gouge(g, W, H, [[.14, .90, .86, .88], [.18, .74, .82, .66]], .075, '#8d8874', 3); gouge(g, W, H, [[.16, .50, .84, .58]], .078, '#a87f3c', 5); gouge(g, W, H, [[.50, .41, .50, .13], [.37, .25, .50, .11], [.50, .11, .63, .25]], .058, '#a87f3c', 7); wear(g, W, H, 9);
  const f = g.createRadialGradient(W * .5, H * .5, W * .2, W * .5, H * .5, W * .62); f.addColorStop(0, 'rgba(230,224,204,.16)'); f.addColorStop(1, 'rgba(230,224,204,0)'); g.globalCompositeOperation = 'destination-over'; g.fillStyle = f; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
}
