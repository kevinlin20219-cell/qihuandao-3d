// 瀑布后面的山洞（第二章支线）：单独一间，放在很远的地方，黑一下屏切过去。里面很暗，三股水：滴水、细流、大水柱；小水车放到大水柱下面才转得动，
// 灯一盏盏亮，墙上的画露出来（八个孩子手拉手围着大树，看不清脸，给第七章留的伏笔），碎片升起来。随时能走出去。
// 洞壁、画用自己的着色（不加新的灯：灯的数量一变，全场材质要重编，会卡一下）；人物靠把场景原有的灯调暗。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import { join as joinP, propMat } from './ch1_props';
import type { Ch2Extra } from './ch2_extra';
import { at, part, stand, wheel } from './ch2_props';
import { CaveRock, LAMPS } from './ch2_caverock';
import { CAVE, FLOWS, MOUTH, type XZ } from './ch2_spots';
import type { Ch2World } from './ch2_world';
import { gripBar } from './ch3_pose';

type NextFn = (id: CharId, go: string) => string;
const LIE: XZ = [-.35, -.35], EXIT_Z = 2.75, ease = (k: number) => k * k * (3 - 2 * k);

export class Cave {
  inside = false; private o = new THREE.Group(); private wheel: THREE.Mesh; private U = { uK: { value: [0, 0, 0, 0, 0] }, uL: { value: LAMPS.map((q) => new THREE.Vector3(...q)) }, uTorch: { value: new THREE.Vector4(0, 1.4, -4, 0) }, uT: { value: 0 }, uAct: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 1, 0)) }, tD1: { value: null as THREE.Texture | null } };
  private hand = false; private spin = 0; private vel = 0; private ang = 0; private lit = 0; private glass: THREE.InstancedMesh; private halo: THREE.InstancedMesh; private drops: THREE.InstancedMesh; private water: THREE.Mesh | null = null; private dim: { l: THREE.Light; i: number; k: number; k1: number; c: THREE.Color }[] = []; private seenArt = false; private t = 0; private rock: CaveRock;
  constructor(private x: Ch2Extra) {
    const O = this.o; O.name = 'ch2x_cave'; O.position.set(CAVE[0], 0, CAVE[1]); O.visible = false; x.root.add(O);
    this.rock = new CaveRock(this.U as unknown as Record<string, THREE.IUniform>); x.own(this.rock); O.add(this.rock.o); const dark = new THREE.Mesh(new THREE.BoxGeometry(50, 40, 50), new THREE.MeshBasicMaterial({ color: 0x06080a, side: THREE.BackSide, fog: false })); dark.name = 'ch2x_dark';
    const st = new THREE.Mesh(joinP(FLOWS.map(([a, b], i) => at(stand(), a + (i === 2 ? -.52 : .10), 0, b, 0, i === 2 ? .15 : -.12))), propMat()); st.name = 'ch2x_stands'; O.add(dark, st); x.own(dark.geometry, dark.material as THREE.Material, st.geometry);
    this.wheel = wheel(); x.own(this.wheel.geometry); O.add(this.wheel);
    // 五盏灯：玻璃罩一次画，光晕一次画；挂灯的绳子和水车连着
    const gg = new THREE.SphereGeometry(.15, 12, 9); gg.scale(1, 1.18, 1); const gm = new THREE.MeshBasicMaterial({ fog: false }); this.glass = new THREE.InstancedMesh(gg, gm, 5); this.glass.name = 'ch2x_lamps'; const hg = new THREE.PlaneGeometry(2.6, 2.6), hm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; varying float vK; void main(){ vU = uv * 2. - 1.; vK = instanceColor.r; vec4 mv = modelViewMatrix * instanceMatrix * vec4(0., 0., 0., 1.); mv.xy += position.xy; gl_Position = projectionMatrix * mv; }', fragmentShader: 'varying vec2 vU; varying float vK; void main(){ float r = length(vU); gl_FragColor = vec4(vec3(1., .72, .34) * pow(max(0., 1. - r), 2.4) * .62 * vK, 1.); }' }); this.halo = new THREE.InstancedMesh(hg, hm, 5); this.halo.name = 'ch2x_halo'; this.halo.frustumCulled = false; this.halo.renderOrder = 5;
    LAMPS.forEach((q, i) => { const m = new THREE.Matrix4().setPosition(...q); this.glass.setMatrixAt(i, m); this.halo.setMatrixAt(i, m); this.glass.setColorAt(i, new THREE.Color(.10, .12, .11)); this.halo.setColorAt(i, new THREE.Color(0, 0, 0)); }); O.add(this.glass, this.halo); x.own(gg, gm, hg, hm, this.glass, this.halo);
    { const l: THREE.BufferGeometry[] = [], P = [new THREE.Vector3(FLOWS[2][0] - .80, .72, FLOWS[2][1]), ...LAMPS.map((q) => new THREE.Vector3(q[0], q[1] + .30, q[2]))]; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], m = a.clone().add(b).multiplyScalar(.5); m.y -= i === 1 ? .05 : .16; l.push(part(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, m, b), 10, .022, 5), 'rope', [.9, .82, .7], 9)); } for (const q of LAMPS) l.push(at(part(new THREE.ConeGeometry(.13, .12, 9), 'iron', [.62, .46, .26]), q[0], q[1] + .21, q[2]), at(part(new THREE.CylinderGeometry(.075, .06, .06, 9), 'iron', [.62, .46, .26]), q[0], q[1] - .18, q[2])); const r = new THREE.Mesh(joinP(l), propMat()); r.name = 'ch2x_wires'; O.add(r); x.own(r.geometry); }
    { const g = new THREE.SphereGeometry(.035, 7, 6); g.scale(1, 1.5, 1); const m = new THREE.MeshBasicMaterial({ color: 0x9fd6e6, fog: false }); this.drops = new THREE.InstancedMesh(g, m, 3); this.drops.name = 'ch2x_drops'; this.drops.frustumCulled = false; O.add(this.drops); x.own(g, m, this.drops); }
    const c = (p: [number, number, number], s: [number, number, number], y = 0) => x.box([CAVE[0] + p[0], p[1], CAVE[1] + p[2]], s, y); c([0, -.5, 0], [16, 1, 14]); c([-5.35, 2, 0], [.6, 5, 12]); c([5.35, 2, 0], [.6, 5, 12]); c([0, 2, -4.0], [14, 5, .6]); c([0, 2, 4.35], [14, 5, .6]); c([-4.3, 2, -3.2], [2.6, 5, .6], .75); c([4.3, 2, -3.2], [2.6, 5, .6], -.75); FLOWS.forEach(([a, b], i) => c([a - (i === 2 ? .24 : 0), .35, b], [i === 2 ? 1.40 : .95, .7, .72]));
  }
  private get s() { return this.x.s; }
  private get g() { return this.x.g; }
  get lock() { return this.busy > 0; }
  /** 石壁的纹路，外面的洞口也用这一张 */
  get rockTex() { return this.rock.rockTex; }
  private busy = 0;
  /** 三股水：和外面的瀑布同一种画法，暗一点 */
  dress(w: Ch2World) {
    const f = w.group.getObjectByName('ch2w_falls') as THREE.Mesh | undefined; if (!f) return; const src = f.material as THREE.Material, u0 = { uniforms: {} as Record<string, THREE.IUniform>, vertexShader: '', fragmentShader: '' }; src.onBeforeCompile(u0 as unknown as THREE.WebGLProgramParametersWithUniforms, null as unknown as THREE.WebGLRenderer); this.U.tD1.value = (u0.uniforms.tD1?.value as THREE.Texture | undefined) ?? null; /* 水雾的纹路：直接从外面瀑布的材质里拿。不能按图片地址找，打包以后地址就变了 */ const P: number[] = [], A: number[] = [], B: number[] = [], I: number[] = [];
    const strand = (cx: number, y0: number, cz: number, w0: number, w1: number, s: number) => { const h = y0, T1 = Math.sqrt(2 * h / 9.8) * 1.25, n = 10, nx = 8; for (let l = 0; l < 2; l++) { const base = P.length / 3; for (let j = 0; j <= n; j++) { const k = j / n, ww = (w0 + (w1 - w0) * Math.pow(k, 1.3)) * (l ? 1.15 : 1), ta = T1 * k - .24; for (let i = 0; i <= nx; i++) { const u = i / nx, v = u * 2 - 1; P.push(cx + v * ww * .5 + (s < 6 ? Math.sin(k * 5.5 + s * 2) * .030 * k : 0), y0 - h * k * k, cz + Math.sqrt(Math.max(0, 1 - v * v * .96)) * ww * .22 + l * .04); A.push(u, ta, v * ww * .5 + s, l); B.push(k * .8, s, Math.max(.35, w1)); } if (j) for (let i = 0; i < nx; i++) { const a = base + (j - 1) * (nx + 1) + i; I.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } } } };
    strand(FLOWS[1][0] - .19, 2.80, FLOWS[1][1] - .05, .085, .15, 4); strand(FLOWS[1][0] - .085, 2.78, FLOWS[1][1] + .02, .055, .125, 5.3); strand(FLOWS[1][0] - .02, 2.74, FLOWS[1][1] - .06, .040, .090, 2.6); strand(FLOWS[2][0] + .16, 4.22, FLOWS[2][1] - .12, .60, 1.22, 7); const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('fa', new THREE.Float32BufferAttribute(A, 4)); G.setAttribute('fb', new THREE.Float32BufferAttribute(B, 3)); G.setIndex(I);
    const m = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true, fog: false }), lit = this.waterK; m.onBeforeCompile = (s, r) => { src.onBeforeCompile(s, r); s.uniforms.uDim = lit; s.fragmentShader = s.fragmentShader.replace('(1. - smoothstep(-.12, .18, vF.y)) * .65', '(1. - smoothstep(-.12, .18, vF.y)) * .10').replace('vec3 c = mix(vec3(.20, .47, .55), vec3(.40, .68, .74)', 'vec3 c = mix(vec3(.36, .58, .64), vec3(.55, .76, .80)').replace('#include <common>', '#include <common>\nuniform float uDim;').replace('#include <opaque_fragment>', 'outgoingLight *= uDim; { float e = min(vF.x, 1. - vF.x) * 2., q = texture2D(tWatN, vec2(vF.x * 1.7 + vF.w * .31, vF.y * .55 - uT * .62)).r * .6 + texture2D(tWatN, vec2(vF.x * 4.3, vF.y * 1.1 - uT * .95)).g * .4; diffuseColor.a *= smoothstep(0., .34, e - (q - .36) * 1.15); if (vB.y < 6.) diffuseColor.a *= mix(1., smoothstep(.34, .54, q + e * .14), .35 + vB.x * .55); { float q3 = texture2D(tWatN, vec2(vF.x * 2.6 + .3, vF.y * .42 - uT * .5)).b; outgoingLight = mix(outgoingLight, vec3(.16, .46, .56) * uDim, smoothstep(.30, .62, q3) * .62 * smoothstep(.95, .35, vB.x)); outgoingLight = mix(outgoingLight, outgoingLight * vec3(.62, .84, .94), .55); } }\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'ch2x_cavewater'; this.water = new THREE.Mesh(G, m); this.water.name = 'ch2x_water'; this.water.renderOrder = 3; this.o.add(this.water); this.x.own(G, m); this.mist();
  }
  private waterK = { value: .5 };
  /** 水落下来的地方，一团细水雾 */
  private mist() {
    const g = new THREE.PlaneGeometry(1, 1), m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: this.U.uT, uD: this.waterK, tD1: this.U.tD1 }, vertexShader: 'varying vec2 vU; varying float vI; void main(){ vU = uv; vI = instanceMatrix[3].x; vec4 mv = modelViewMatrix * instanceMatrix * vec4(0., 0., 0., 1.); mv.xy += position.xy * vec2(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz)); gl_Position = projectionMatrix * mv; }', fragmentShader: 'varying vec2 vU; varying float vI; uniform float uT, uD; uniform sampler2D tD1; void main(){ vec2 p = vU * 2. - 1.; float n = texture2D(tD1, vU * .35 + vec2(vI * .37 + uT * .02, -uT * .09)).g * .6 + texture2D(tD1, vU * .8 + vec2(-uT * .03, -uT * .16 + vI)).b * .4; float a = pow(max(0., 1. - length(p * vec2(1., 1.05))), 1.3) * smoothstep(.25, .8, n + .18 - p.y * .22); gl_FragColor = vec4(vec3(.80, .90, .95) * uD * 1.2, a * .85); }' }), o = new THREE.InstancedMesh(g, m, 3), M = new THREE.Matrix4();
    ([[FLOWS[2][0] + .16, .34, FLOWS[2][1] + .30, 2.1, 1.25], [FLOWS[2][0] - .30, .26, FLOWS[2][1] + .22, 1.1, .8], [FLOWS[1][0] - .12, .20, FLOWS[1][1] + .16, .75, .6]] as number[][]).forEach(([a, b, c, sx, sy], i) => o.setMatrixAt(i, M.makeScale(sx, sy, 1).setPosition(a, b, c))); o.name = 'ch2x_mist'; o.frustumCulled = false; o.renderOrder = 4; this.o.add(o); this.x.own(g, m, o);
  }

  // ---------- 进出 ----------
  enter() { const x = this.x; if (this.inside) return; x.blink(() => { this.on(); const g = this.g, id0 = g.active; let n = 0; for (const id of g.squad) { const a = g.actors[id]; if (!a) continue; a.goal = null; a.holding = false; const i = id === id0 ? 0 : ++n; a.teleport(x.W(CAVE[0] + [0, -1.1, 1.1, -.6, .7][i], CAVE[1] + [1.55, 1.9, 1.85, 2.45, 2.5][i]), Math.PI); } g.crumbs = []; x.progress(); if (this.s.lit) x.say('hanhan', '灯还亮着呢。', 1.8); else { x.say('hanhan', '里面好黑……大家靠近一点。', 2.4); x.then('paipai', '听，有水声。地上还有个东西。', 2.4); } }); }
  exit() { const x = this.x; if (!this.inside) return; x.blink(() => { const g = this.g; this.off(); let n = 0; for (const id of g.squad) { const a = g.actors[id]; if (!a) continue; const i = id === g.active ? 0 : ++n; const p = [MOUTH, [2.1, -54.0], [1.75, -53.0], [1.35, -51.8], [.85, -50.4]][i === 0 ? 0 : i] as XZ; a.teleport(x.W(p[0], p[1]), 0); } g.crumbs = []; const c = (window as any).__qhd?.cam; if (c) { c.yaw = 0; c.pitch = .32; } x.progress(); }); }
  private on() { const w = this.x.P.world; this.inside = true; this.o.visible = true; if (w) w.group.visible = false; const sc = (window as any).__qhd?.scene as THREE.Scene | undefined; this.dim = []; sc?.traverse((o) => { const l = o as THREE.Light; if (l.isLight) this.dim.push({ l, i: l.intensity, k: (l as THREE.HemisphereLight).isHemisphereLight ? .10 : (l as THREE.DirectionalLight).castShadow ? .05 : .11, k1: (l as THREE.HemisphereLight).isHemisphereLight ? .64 : (l as THREE.DirectionalLight).castShadow ? .24 : .80, c: l.color.clone() }); }); this.x.P.rimU.value = .30; this.shadeAll(); }
  /** 离开（也用在换章前）：灯、世界都还原 */
  off() { if (!this.inside) return; this.inside = false; this.o.visible = false; for (const d of this.dim) { d.l.intensity = d.i; d.l.color.copy(d.c); } this.dim = []; const w = this.x.P.world; if (w) { w.group.visible = true; this.x.P.rimU.value = 1; } if (this.hand) { this.hand = false; this.s.wheel = -1; } this.x.freeCam(); }
  private shadeAll() { const k = this.lit / 5; for (const d of this.dim) { d.l.intensity = d.i * (d.k + (d.k1 - d.k) * k); d.l.color.setRGB(d.c.r * (.66 + .46 * k), d.c.g * (.86 + .10 * k), d.c.b * (1.12 - .34 * k)); } this.x.P.rimU.value = .62 - .30 * k; this.waterK.value = .42 + .38 * k; }
  restore() { this.hand = false; this.lit = this.s.lit ? 5 : 0; this.vel = this.s.lit ? 3.2 : 0; this.paintLamps(); }
  /** 灯都亮了，碎片才升起来 */
  get shardUp() { return this.lit >= 5; }

  // ---------- 小水车 ----------
  private p(a?: Actor): XZ { const l = this.x.loc(a ?? this.g.leader); return [l.x - CAVE[0], l.z - CAVE[1]]; }
  private d(q: XZ) { const p = this.p(); return Math.hypot(p[0] - q[0], p[1] - q[1]); }
  private flow() { let k = -1, m = 1.9; FLOWS.forEach((q, i) => { const d = this.d(q); if (d < m) { m = d; k = i; } }); return k; }
  private get atExit() { const p = this.p(); return p[1] > EXIT_Z; }
  private lie = new THREE.Quaternion(); private hug() { const a = this.x.g.leader, r = a.root.position; return new THREE.Vector3(r.x + Math.sin(a.yaw) * .40, r.y + a.def.height * .50, r.z + Math.cos(a.yaw) * .40); }
  private wheelAt(): XZ { return this.s.wheel >= 0 ? FLOWS[this.s.wheel] : LIE; }
  interact(): boolean {
    if (!this.inside) return false; const x = this.x, s = this.s, id = x.id; if (this.busy > 0) return true; const k = this.flow();
    if (this.hand) { if (k >= 0) { this.put(k); return true; } if (this.atExit) { this.exit(); return true; } x.say(id, '放到水流下面，看看转不转。', 1.8); return true; }
    if (!s.lit && this.d(this.wheelAt()) < 1.55) { x.g.leader.pickUp(null, { at: this.wheel.getWorldPosition(new THREE.Vector3()), keep: () => this.hug() }); this.lie.copy(this.wheel.quaternion); this.hand = true; s.wheel = -1; x.progress(); x.sfx('pick'); if (!x.once('mill', () => { x.say(id, '是一个小水车！', 1.6); x.then('hanhan', '有三股水，哪股推得动它？', 2.2); })) x.say(id, '换一股水试试。', 1.4); return true; }
    if (this.atExit) { this.exit(); return true; } if (s.lit && this.d([0, -3.2]) < 2.2) { x.say('paipai', '画的是谁呢？看不清脸。', 2); return true; } return true;
  }
  private put(k: number) {
    const x = this.x, s = this.s; this.hand = false; s.wheel = k; x.sfx('drop'); this.busy = 1.5; x.save(); if (k < 2) { x.err(); this.tried.add(k); }
    x.later(.7, () => { if (!this.inside) return; if (k === 0) { x.say('paipai', '一滴一滴的，推不动它。', 2.2); x.then('hanhan', '换一股大一点的水。', 1.8); } else if (k === 1) { x.say('paipai', '晃了一下，又停了。', 2); x.then('hanhan', '这股水太细，力气不够。', 2); } else this.light(); });
  }
  private tried = new Set<number>();
  /** 大水柱推动了水车：灯一盏盏亮，画露出来 */
  private light() {
    const x = this.x, C = CAVE; this.busy = 99; x.say('tangtuan', '转起来了！哗啦啦！', 1.8); this.s.lit = true; x.save(); x.progress();
    x.film([{ p: [C[0] + 1.2, 2.2, C[1] + 2.6], q: [C[0] + .9, 2.3, C[1] + 3.0], l: [C[0] + 3.6, 1.5, C[1] - 1.4], d: 2.4 }, { p: [C[0] + .7, 2.2, C[1] + 3.2], q: [C[0], 1.95, C[1] + 1.9], l: [C[0], 1.75, C[1] - 4], d: 4.6, f: () => x.say('paipai', '灯亮了！墙上有一幅大画！', 2.4) }], () => { this.busy = 0; x.say('hanhan', '水越多、越急，推得越有力！', 2.6); x.then('hanhan', '一、二、三……画上有八个孩子。', 2.6); x.then('youyou', '他们手拉着手，围着一棵大树。', 2.6); if (!x.has(3)) x.then('beibei', '画前面，有东西升起来了。', 2.2); });
  }
  /** 派派的放大镜：照见画的一角 */
  private torch(dt: number) { const g = this.g, x = this.x, on = x.id === 'paipai' && g.observing && !this.s.lit, p = this.p(), T = this.U.uTorch.value, near = p[1] < -.9 && Math.abs(p[0]) < 3.2; T.x += (Math.max(-1.9, Math.min(1.9, p[0])) - T.x) * Math.min(1, dt * 6); T.y = 1.45; T.z = -4.15; T.w += ((on && near ? 1 : 0) - T.w) * Math.min(1, dt * 5); if (on && near && !this.seenArt && T.w > .7) { this.seenArt = true; x.progress(); x.say('paipai', '墙上有画！可是只照得见一角。', 2.4); x.then('hanhan', '要是这些灯能亮起来就好了。', 2.2); } else if (on && !near) g.ui.say('paipai', '走到墙边，再照一照。', 1.8, 'x2_torch'); }

  // ---------- 按键条、任务卡、提示 ----------
  eDo(): string { if (!this.inside || this.busy > 0) return ''; const k = this.flow(); if (this.hand) return k >= 0 ? '放到水流下面' : this.atExit ? '走出山洞' : ''; if (!this.s.lit && this.d(this.wheelAt()) < 1.55) return this.s.wheel < 0 ? '抱起小水车' : '拿起来'; if (this.atExit) return '走出山洞'; return ''; }
  task(_next: NextFn): Task | null { if (!this.inside) return null; const s = this.s, k = this.flow(); if (s.lit) return { title: '墙上的画', tip: this.x.has(3) ? '往洞口走，就能出去' : '画前面有东西在发光' }; if (this.hand) return { title: '哪股水推得动它？', tip: k >= 0 ? '按 [E] 放到水流下面' : '抱到水流下面试一试' }; const n = this.d(this.wheelAt()) < 1.55; return { title: s.wheel < 0 ? '黑黑的山洞' : '哪股水推得动它？', tip: s.wheel < 0 ? (n ? '按 [E] 抱起小水车' : '去看看地上的小水车') : n ? '按 [E] 拿起来，换一股水' : '拿起小水车，换一股水' }; }
  stepName(): string | null { return !this.inside || this.s.lit ? null : this.hand || this.s.wheel >= 0 ? 'mill1' : 'mill0'; }
  spotOf(st: string): [number, number, number] | null { if (st === 'mill0') return [CAVE[0] + LIE[0], 0, CAVE[1] + LIE[1]]; if (st === 'mill1') return [CAVE[0] + FLOWS[2][0], 0, CAVE[1] + FLOWS[2][1]]; return null; }

  // ---------- 每一步 ----------
  private paintLamps() { const C = new THREE.Color(); LAMPS.forEach((_, i) => { const k = ease(Math.max(0, Math.min(1, this.lit - i))); this.U.uK.value[i] = k; this.glass.setColorAt(i, C.setRGB(.10 + 1.55 * k, .12 + 1.05 * k, .11 + .42 * k)); this.halo.setColorAt(i, C.setRGB(k, k, k)); }); if (this.glass.instanceColor) this.glass.instanceColor.needsUpdate = true; if (this.halo.instanceColor) this.halo.instanceColor.needsUpdate = true; }
  update(dt: number) {
    if (!this.inside) return; const s = this.s, x = this.x; this.t += dt; this.U.uT.value = this.t; if (this.busy > 0 && this.busy < 90) this.busy = Math.max(0, this.busy - dt); this.torch(dt); if (s.lit && this.lit < 5 && this.busy > 0) { this.lit = Math.min(5, this.lit + dt * .95); this.paintLamps(); } else if (s.lit && this.lit < 5) { this.lit = 5; this.paintLamps(); } this.shadeAll();
    // 水车：滴水推不动；细流推得晃一晃；大水柱推得一直转
    const on = !this.hand && s.wheel >= 0; if (on && s.wheel === 2) this.vel += (3.4 - this.vel) * Math.min(1, dt * 1.1); else this.vel = 0; this.ang -= this.vel * dt; const rock = on && s.wheel === 1 ? Math.sin(this.t * 2.6) * .10 : on && s.wheel === 0 ? Math.sin(this.t * 9) * .012 * Math.max(0, 1 - (this.t % 1.1) * 3) : 0, W = this.wheel;
    if (this.hand) { const a = this.g.leader, r = a.root.position, O = x.origin; W.position.set(r.x - O.x - CAVE[0] + Math.sin(a.yaw) * .40, r.y - O.y + a.def.height * .50, r.z - O.z - CAVE[1] + Math.cos(a.yaw) * .40); W.rotation.set(0, a.yaw, 0, 'YXZ'); const q = a.pick?.bring; if (q) { W.position.set(q.x - O.x - CAVE[0], q.y - O.y, q.z - O.z - CAVE[1]); W.quaternion.copy(this.lie.clone().slerp(W.quaternion, a.pick!.k)); } } else if (on) { const [a, b] = FLOWS[s.wheel]; W.position.set(a + (s.wheel === 2 ? -.52 : .10), .74, b); W.rotation.set(0, s.wheel === 2 ? .15 : -.12, this.ang + rock, 'YXZ'); } else { W.position.set(LIE[0], .17, LIE[1]); W.rotation.set(-Math.PI / 2 + .12, 0, .3, 'XYZ'); }
    { const m = new THREE.Matrix4(); for (let i = 0; i < 3; i++) { const u = (this.t * .9 + i / 3) % 1, y = 3.1 * (1 - u * u); m.makeTranslation(FLOWS[0][0] - .10, y, FLOWS[0][1] - .02); this.drops.setMatrixAt(i, m); } this.drops.instanceMatrix.needsUpdate = true; }
    // 脚下的影子：五个人、小水车、三个木架
    { let i = 0; const A = this.U.uAct.value; for (const id of this.g.squad) { const a = this.g.actors[id]; if (a && i < 5) { const l = x.loc(a); A[i++].set(l.x - CAVE[0], l.z - CAVE[1], .46, .62); } } for (; i < 5; i++) A[i].w = 0; A[5].set(W.position.x, W.position.z, .62, W.position.y < .3 ? .7 : 0); }
    // 固定镜头：从洞口往里看，左右跟着主角挪一点
    const p = this.p(); x.fixCam([CAVE[0] + p[0] * .32, 3.25, CAVE[1] + 7.3], [CAVE[0] + p[0] * .45, 1.52, CAVE[1] - 1.0]); if (p[1] > 3.35 && !x.blinking) this.exit();
  }
  /** 抱着小水车的手 */
  bones(keep: (a: Actor) => void) { if (!this.inside || !this.hand) return; const a = this.g.leader, r = a.root.position; if (!a.model) return; keep(a); gripBar(a, a.pick?.bring ?? new THREE.Vector3(r.x + Math.sin(a.yaw) * .36, r.y + a.def.height * .50, r.z + Math.cos(a.yaw) * .36), .24); }
}

