// 瀑布后面的山洞（第二章支线）：单独一间，放在很远的地方，黑一下屏切过去。里面很暗，三股水：滴水、细流、大水柱；小水车放到大水柱下面才转得动，
// 灯一盏盏亮，墙上的画露出来（八个孩子手拉手围着大树，看不清脸，给第七章留的伏笔），碎片升起来。随时能走出去。
// 洞壁、画用自己的着色（不加新的灯：灯的数量一变，全场材质要重编，会卡一下）；人物靠把场景原有的灯调暗。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import { propMat } from './ch1_props';
import type { Ch2Extra } from './ch2_extra';
import { at, join, part, rng, stand, wheel } from './ch2_props';
import { CAVE, FLOWS, MOUTH, type XZ } from './ch2_spots';
import type { Ch2World } from './ch2_world';
import { gripBar } from './ch3_pose';

type NextFn = (id: CharId, go: string) => string;
const LAMPS: [number, number, number][] = [[3.35, 2.25, -2.75], [2.05, 2.95, -3.35], [.05, 3.22, -3.55], [-1.95, 2.95, -3.35], [-3.3, 2.25, -2.75]], LIE: XZ = [-.35, -.35], EXIT_Z = 2.75, ease = (k: number) => k * k * (3 - 2 * k);

export class Cave {
  inside = false; private o = new THREE.Group(); private wheel: THREE.Mesh; private U = { uK: { value: [0, 0, 0, 0, 0] }, uL: { value: LAMPS.map((q) => new THREE.Vector3(...q)) }, uTorch: { value: new THREE.Vector4(0, 1.4, -4, 0) }, uT: { value: 0 } };
  private hand = false; private spin = 0; private vel = 0; private ang = 0; private lit = 0; private glass: THREE.InstancedMesh; private halo: THREE.InstancedMesh; private drops: THREE.InstancedMesh; private water: THREE.Mesh | null = null; private dim: { l: THREE.Light; i: number; k: number }[] = []; private seenArt = false; private t = 0; private shell: THREE.Mesh; private rock: THREE.ShaderMaterial;
  constructor(private x: Ch2Extra) {
    const O = this.o; O.name = 'ch2x_cave'; O.position.set(CAVE[0], 0, CAVE[1]); O.visible = false; x.root.add(O);
    this.rock = this.shade(false); this.shell = new THREE.Mesh(shellGeo(), this.rock); this.shell.name = 'ch2x_shell'; const fl = new THREE.Mesh(floorGeo(), this.rock); fl.name = 'ch2x_floor'; const dark = new THREE.Mesh(new THREE.BoxGeometry(50, 40, 50), new THREE.MeshBasicMaterial({ color: 0x06080a, side: THREE.BackSide, fog: false })); dark.name = 'ch2x_dark';
    const st = new THREE.Mesh(join(FLOWS.map(([a, b], i) => at(stand(), a + (i === 2 ? -.10 : .10), 0, b, 0, i === 2 ? .15 : -.12))), propMat()); st.name = 'ch2x_stands'; O.add(this.shell, fl, dark, st); x.own(this.shell.geometry, fl.geometry, dark.geometry, dark.material as THREE.Material, st.geometry);
    this.wheel = wheel(); x.own(this.wheel.geometry); O.add(this.wheel);
    // 五盏灯：玻璃罩一次画，光晕一次画；挂灯的绳子和水车连着
    const gg = new THREE.SphereGeometry(.15, 12, 9); gg.scale(1, 1.18, 1); const gm = new THREE.MeshBasicMaterial({ fog: false }); this.glass = new THREE.InstancedMesh(gg, gm, 5); this.glass.name = 'ch2x_lamps'; const hg = new THREE.PlaneGeometry(2.6, 2.6), hm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; varying float vK; void main(){ vU = uv * 2. - 1.; vK = instanceColor.r; vec4 mv = modelViewMatrix * instanceMatrix * vec4(0., 0., 0., 1.); mv.xy += position.xy; gl_Position = projectionMatrix * mv; }', fragmentShader: 'varying vec2 vU; varying float vK; void main(){ float r = length(vU); gl_FragColor = vec4(vec3(1., .72, .34) * pow(max(0., 1. - r), 2.4) * .62 * vK, 1.); }' }); this.halo = new THREE.InstancedMesh(hg, hm, 5); this.halo.name = 'ch2x_halo'; this.halo.frustumCulled = false; this.halo.renderOrder = 5;
    LAMPS.forEach((q, i) => { const m = new THREE.Matrix4().setPosition(...q); this.glass.setMatrixAt(i, m); this.halo.setMatrixAt(i, m); this.glass.setColorAt(i, new THREE.Color(.10, .12, .11)); this.halo.setColorAt(i, new THREE.Color(0, 0, 0)); }); O.add(this.glass, this.halo); x.own(gg, gm, hg, hm, this.glass, this.halo);
    { const l: THREE.BufferGeometry[] = [], P = [new THREE.Vector3(FLOWS[2][0] - .35, .72, FLOWS[2][1]), ...LAMPS.map((q) => new THREE.Vector3(q[0], q[1] + .30, q[2]))]; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], m = a.clone().add(b).multiplyScalar(.5); m.y -= i === 1 ? .05 : .16; l.push(part(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, m, b), 10, .022, 5), 'rope', [.9, .82, .7], 9)); } for (const q of LAMPS) l.push(at(part(new THREE.ConeGeometry(.13, .12, 9), 'iron', [.62, .46, .26]), q[0], q[1] + .21, q[2]), at(part(new THREE.CylinderGeometry(.075, .06, .06, 9), 'iron', [.62, .46, .26]), q[0], q[1] - .18, q[2])); const r = new THREE.Mesh(join(l), propMat()); r.name = 'ch2x_wires'; O.add(r); x.own(r.geometry); }
    { const g = new THREE.SphereGeometry(.035, 7, 6); g.scale(1, 1.5, 1); const m = new THREE.MeshBasicMaterial({ color: 0x9fd6e6, fog: false }); this.drops = new THREE.InstancedMesh(g, m, 3); this.drops.name = 'ch2x_drops'; this.drops.frustumCulled = false; O.add(this.drops); x.own(g, m, this.drops); }
    { O.updateMatrixWorld(true); const art = this.mural(); if (art) O.add(art); }
    const c = (p: [number, number, number], s: [number, number, number], y = 0) => x.box([CAVE[0] + p[0], p[1], CAVE[1] + p[2]], s, y); c([0, -.5, 0], [16, 1, 14]); c([-5.35, 2, 0], [.6, 5, 12]); c([5.35, 2, 0], [.6, 5, 12]); c([0, 2, -4.0], [14, 5, .6]); c([0, 2, 4.35], [14, 5, .6]); c([-4.3, 2, -3.2], [2.6, 5, .6], .75); c([4.3, 2, -3.2], [2.6, 5, .6], -.75); FLOWS.forEach(([a, b]) => c([a, .35, b], [.95, .7, .72]));
  }
  private get s() { return this.x.s; }
  private get g() { return this.x.g; }
  get lock() { return this.busy > 0; }
  private busy = 0;
  /** 洞壁和画的着色：洞口透进来一点天光 + 五盏灯 + 派派的放大镜 */
  private shade(map: boolean) {
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexColors: true, transparent: map, depthWrite: !map, uniforms: { ...this.U, tMap: { value: null } } as Record<string, THREE.IUniform>, vertexShader: 'varying vec3 vP, vN, vC; varying vec2 vU; void main(){ vP = position; vN = normal; vU = uv; vC = vec3(1.);\n#ifdef USE_COLOR\n vC = color;\n#endif\n gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec3 vP, vN, vC; varying vec2 vU; uniform float uK[5]; uniform vec3 uL[5]; uniform vec4 uTorch; uniform sampler2D tMap;
void main(){ vec3 n = normalize(vN), a = vC; float al = 1.;
${map ? ' vec4 q = texture2D(tMap, vU); a = q.rgb; al = q.a;' : ''}
 vec3 L = vec3(.20, .27, .33) * exp((vP.z - 4.6) * .30) * 1.75 + vec3(.040, .055, .070);
 for (int i = 0; i < 5; i++) { vec3 d = uL[i] - vP; float r = length(d); L += vec3(1.28, .82, .44) * uK[i] * (.35 + .65 * max(0., dot(n, d / r))) * 1.12 / (1. + r * r * .42); }
 float t = uTorch.w * smoothstep(1.05, .55, distance(vP.xy, uTorch.xy)) * smoothstep(1.6, .4, abs(vP.z - uTorch.z)); L += vec3(1.5, 1.35, 1.0) * t;
${map ? ' al *= clamp(max(max(uK[0], uK[4]) * .0 + (uK[0] + uK[1] + uK[2] + uK[3] + uK[4]) * .2 , t) + .10, 0., 1.);' : ''}
 gl_FragColor = vec4(a * L, al);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); this.x.own(m); return m;
  }
  private mural() {
    const c = document.createElement('canvas'); c.width = 1280; c.height = 720; paint(c.getContext('2d')!, 1280, 720); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = this.shade(true); m.uniforms.tMap.value = t; m.vertexColors = false; this.x.own(t);
    const G = new THREE.PlaneGeometry(4.7, 2.64, 26, 14), p = G.attributes.position as THREE.BufferAttribute, R = new THREE.Raycaster(), O = this.shell.getWorldPosition(new THREE.Vector3()), v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i), p.getY(i) + 1.66, 0); R.set(v.clone().add(O), new THREE.Vector3(0, 0, -1)); const h = R.intersectObject(this.shell, false)[0]; p.setXYZ(i, v.x, v.y, (h ? h.point.z - O.z : -4.2) + .03); } G.computeVertexNormals(); G.computeBoundingSphere(); this.x.own(G); const o = new THREE.Mesh(G, m); o.name = 'ch2x_mural'; o.renderOrder = 1; return o;
  }
  /** 三股水：和外面的瀑布同一种画法，暗一点 */
  dress(w: Ch2World) {
    const f = w.group.getObjectByName('ch2w_falls') as THREE.Mesh | undefined; if (!f) return; const src = f.material as THREE.Material, P: number[] = [], A: number[] = [], B: number[] = [], I: number[] = [];
    const strand = (cx: number, y0: number, cz: number, w0: number, w1: number, s: number) => { const h = y0, T1 = Math.sqrt(2 * h / 9.8) * 1.25, n = 10, nx = 8; for (let l = 0; l < 2; l++) { const base = P.length / 3; for (let j = 0; j <= n; j++) { const k = j / n, ww = (w0 + (w1 - w0) * Math.pow(k, 1.3)) * (l ? 1.15 : 1), ta = T1 * k - .24; for (let i = 0; i <= nx; i++) { const u = i / nx, v = u * 2 - 1; P.push(cx + v * ww * .5, y0 - h * k * k, cz + Math.sqrt(Math.max(0, 1 - v * v * .96)) * ww * .22 + l * .04); A.push(u, ta, v * ww * .5 + s, l); B.push(k * .8, s, Math.max(.35, w1)); } if (j) for (let i = 0; i < nx; i++) { const a = base + (j - 1) * (nx + 1) + i; I.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } } } };
    strand(FLOWS[1][0] - .12, 3.3, FLOWS[1][1] - .05, .12, .17, 4); strand(FLOWS[2][0] + .16, 3.9, FLOWS[2][1] - .12, .72, 1.02, 7); const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('fa', new THREE.Float32BufferAttribute(A, 4)); G.setAttribute('fb', new THREE.Float32BufferAttribute(B, 3)); G.setIndex(I);
    const m = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true, fog: false }), lit = this.waterK; m.onBeforeCompile = (s, r) => { src.onBeforeCompile(s, r); s.uniforms.uDim = lit; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uDim;').replace('#include <opaque_fragment>', 'outgoingLight *= uDim;\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'ch2x_cavewater'; this.water = new THREE.Mesh(G, m); this.water.name = 'ch2x_water'; this.water.renderOrder = 3; this.o.add(this.water); this.x.own(G, m);
  }
  private waterK = { value: .5 };

  // ---------- 进出 ----------
  enter() { const x = this.x; if (this.inside) return; x.blink(() => { this.on(); const g = this.g, id0 = g.active; let n = 0; for (const id of g.squad) { const a = g.actors[id]; if (!a) continue; a.goal = null; a.holding = false; const i = id === id0 ? 0 : ++n; a.teleport(x.W(CAVE[0] + [0, -1.1, 1.1, -.6, .7][i], CAVE[1] + [1.55, 1.9, 1.85, 2.45, 2.5][i]), Math.PI); } g.crumbs = []; x.progress(); if (this.s.lit) x.say('hanhan', '灯还亮着呢。', 1.8); else { x.say('hanhan', '里面好黑……大家靠近一点。', 2.4); x.then('paipai', '听，有水声。地上还有个东西。', 2.4); } }); }
  exit() { const x = this.x; if (!this.inside) return; x.blink(() => { const g = this.g; this.off(); let n = 0; for (const id of g.squad) { const a = g.actors[id]; if (!a) continue; const i = id === g.active ? 0 : ++n; const p = [MOUTH, [2.1, -54.0], [1.75, -53.0], [1.35, -51.8], [.85, -50.4]][i === 0 ? 0 : i] as XZ; a.teleport(x.W(p[0], p[1]), 0); } g.crumbs = []; const c = (window as any).__qhd?.cam; if (c) { c.yaw = 0; c.pitch = .32; } x.progress(); }); }
  private on() { const w = this.x.P.world; this.inside = true; this.o.visible = true; if (w) w.group.visible = false; const sc = (window as any).__qhd?.scene as THREE.Scene | undefined; this.dim = []; sc?.traverse((o) => { const l = o as THREE.Light; if (l.isLight) this.dim.push({ l, i: l.intensity, k: (l as THREE.HemisphereLight).isHemisphereLight ? .30 : (l as THREE.DirectionalLight).castShadow ? .10 : .34 }); }); this.x.P.rimU.value = .30; this.shadeAll(); }
  /** 离开（也用在换章前）：灯、世界都还原 */
  off() { if (!this.inside) return; this.inside = false; this.o.visible = false; for (const d of this.dim) d.l.intensity = d.i; this.dim = []; const w = this.x.P.world; if (w) { w.group.visible = true; this.x.P.rimU.value = 1; } if (this.hand) { this.hand = false; this.s.wheel = -1; } this.x.freeCam(); }
  private shadeAll() { const k = this.lit / 5; for (const d of this.dim) d.l.intensity = d.i * d.k * (1 + k * 1.35); this.waterK.value = .42 + .38 * k; }
  restore() { this.hand = false; this.lit = this.s.lit ? 5 : 0; this.vel = this.s.lit ? 3.2 : 0; this.paintLamps(); }
  /** 灯都亮了，碎片才升起来 */
  get shardUp() { return this.lit >= 5; }

  // ---------- 小水车 ----------
  private p(a?: Actor): XZ { const l = this.x.loc(a ?? this.g.leader); return [l.x - CAVE[0], l.z - CAVE[1]]; }
  private d(q: XZ) { const p = this.p(); return Math.hypot(p[0] - q[0], p[1] - q[1]); }
  private flow() { let k = -1, m = 1.9; FLOWS.forEach((q, i) => { const d = this.d(q); if (d < m) { m = d; k = i; } }); return k; }
  private get atExit() { const p = this.p(); return p[1] > EXIT_Z; }
  private wheelAt(): XZ { return this.s.wheel >= 0 ? FLOWS[this.s.wheel] : LIE; }
  interact(): boolean {
    if (!this.inside) return false; const x = this.x, s = this.s, id = x.id; if (this.busy > 0) return true; const k = this.flow();
    if (this.hand) { if (k >= 0) { this.put(k); return true; } if (this.atExit) { this.exit(); return true; } x.say(id, '放到水下面，看看转不转。', 1.8); return true; }
    if (!s.lit && this.d(this.wheelAt()) < 1.55) { this.hand = true; s.wheel = -1; x.progress(); x.sfx('pick'); if (!x.once('mill', () => { x.say(id, '是一个小水车！', 1.6); x.then('hanhan', '有三股水，哪股推得动它？', 2.2); })) x.say(id, '换一股水试试。', 1.4); return true; }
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
  eDo(): string { if (!this.inside || this.busy > 0) return ''; const k = this.flow(); if (this.hand) return k >= 0 ? '放到水下面' : this.atExit ? '走出山洞' : ''; if (!this.s.lit && this.d(this.wheelAt()) < 1.55) return this.s.wheel < 0 ? '抱起小水车' : '拿起来'; if (this.atExit) return '走出山洞'; return ''; }
  task(_next: NextFn): Task | null { if (!this.inside) return null; const s = this.s, k = this.flow(); if (s.lit) return { title: '墙上的画', tip: this.x.has(3) ? '往洞口走，就能出去' : '画前面有东西在发光' }; if (this.hand) return { title: '哪股水推得动它？', tip: k >= 0 ? '按 [E] 放到水下面' : '抱到水下面试一试' }; const n = this.d(this.wheelAt()) < 1.55; return { title: s.wheel < 0 ? '黑黑的山洞' : '哪股水推得动它？', tip: s.wheel < 0 ? (n ? '按 [E] 抱起小水车' : '去看看地上的小水车') : n ? '按 [E] 拿起来，换一股水' : '拿起小水车，换一股水' }; }
  stepName(): string | null { return !this.inside || this.s.lit ? null : this.hand || this.s.wheel >= 0 ? 'mill1' : 'mill0'; }
  spotOf(st: string): [number, number, number] | null { if (st === 'mill0') return [CAVE[0] + LIE[0], 0, CAVE[1] + LIE[1]]; if (st === 'mill1') return [CAVE[0] + FLOWS[2][0], 0, CAVE[1] + FLOWS[2][1]]; return null; }

  // ---------- 每一步 ----------
  private paintLamps() { const C = new THREE.Color(); LAMPS.forEach((_, i) => { const k = ease(Math.max(0, Math.min(1, this.lit - i))); this.U.uK.value[i] = k; this.glass.setColorAt(i, C.setRGB(.10 + 1.55 * k, .12 + 1.05 * k, .11 + .42 * k)); this.halo.setColorAt(i, C.setRGB(k, k, k)); }); if (this.glass.instanceColor) this.glass.instanceColor.needsUpdate = true; if (this.halo.instanceColor) this.halo.instanceColor.needsUpdate = true; }
  update(dt: number) {
    if (!this.inside) return; const s = this.s, x = this.x; this.t += dt; if (this.busy > 0 && this.busy < 90) this.busy = Math.max(0, this.busy - dt); this.torch(dt); if (s.lit && this.lit < 5 && this.busy > 0) { this.lit = Math.min(5, this.lit + dt * .95); this.paintLamps(); } else if (s.lit && this.lit < 5) { this.lit = 5; this.paintLamps(); } this.shadeAll();
    // 水车：滴水推不动；细流推得晃一晃；大水柱推得一直转
    const on = !this.hand && s.wheel >= 0; if (on && s.wheel === 2) this.vel += (3.4 - this.vel) * Math.min(1, dt * 1.1); else this.vel = 0; this.ang -= this.vel * dt; const rock = on && s.wheel === 1 ? Math.sin(this.t * 2.6) * .10 : on && s.wheel === 0 ? Math.sin(this.t * 9) * .012 * Math.max(0, 1 - (this.t % 1.1) * 3) : 0, W = this.wheel;
    if (this.hand) { const a = this.g.leader, r = a.root.position, O = x.origin; W.position.set(r.x - O.x - CAVE[0] + Math.sin(a.yaw) * .40, r.y - O.y + a.def.height * .50, r.z - O.z - CAVE[1] + Math.cos(a.yaw) * .40); W.rotation.set(0, a.yaw, 0, 'YXZ'); } else if (on) { const [a, b] = FLOWS[s.wheel]; W.position.set(a + (s.wheel === 2 ? -.10 : .10), .74, b); W.rotation.set(0, s.wheel === 2 ? .15 : -.12, this.ang + rock, 'YXZ'); } else { W.position.set(LIE[0], .17, LIE[1]); W.rotation.set(-Math.PI / 2 + .12, 0, .3, 'XYZ'); }
    { const m = new THREE.Matrix4(); for (let i = 0; i < 3; i++) { const u = (this.t * .9 + i / 3) % 1, y = 3.1 * (1 - u * u); m.makeTranslation(FLOWS[0][0] - .10, y, FLOWS[0][1] - .02); this.drops.setMatrixAt(i, m); } this.drops.instanceMatrix.needsUpdate = true; }
    // 固定镜头：从洞口往里看，左右跟着主角挪一点
    const p = this.p(); x.fixCam([CAVE[0] + p[0] * .32, 3.75, CAVE[1] + 7.3], [CAVE[0] + p[0] * .45, 1.30, CAVE[1] - 1.0]); if (p[1] > 3.35 && !x.blinking) this.exit();
  }
  /** 抱着小水车的手 */
  bones(keep: (a: Actor) => void) { if (!this.inside || !this.hand) return; const a = this.g.leader, r = a.root.position; if (!a.model) return; keep(a); gripBar(a, new THREE.Vector3(r.x + Math.sin(a.yaw) * .36, r.y + a.def.height * .50, r.z + Math.cos(a.yaw) * .36), .24); }
}

// ---------- 洞壁 ----------
const hash = (x: number, y: number, z: number) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x: number, y: number, z: number) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = (a: number) => a * a * (3 - 2 * a), u = f(x - i), v = f(y - j), w = f(z - k), L = (a: number, b: number, t: number) => a + (b - a) * t, h = (a: number, b: number, c: number) => hash(i + a, j + b, k + c); return L(L(L(h(0, 0, 0), h(1, 0, 0), u), L(h(0, 1, 0), h(1, 1, 0), u), v), L(L(h(0, 0, 1), h(1, 0, 1), u), L(h(0, 1, 1), h(1, 1, 1), u), v), w); };
/** 半圆顶的洞：前面敞开给镜头看；石头一层层的，画的那一块平一点 */
function shellGeo() {
  const NU = 64, NV = 16, P: number[] = [], I: number[] = [], C: number[] = [], sp = (c: number, e: number) => Math.sign(c) * Math.pow(Math.abs(c), 2 / e);
  for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) { const a = Math.PI * (1.34 - 1.68 * i / NU), v = j / NV, s = Math.pow(Math.cos(v * Math.PI / 2), .42), y = 4.7 * Math.pow(Math.sin(v * Math.PI / 2), .86), bx = 5.75 * sp(Math.cos(a), 2.7) * s, bz = -4.45 * sp(Math.sin(a), 2.7) * s, n = noise(bx * .55 + 7, y * 1.5, bz * .55) * .6 + noise(bx * 1.5, y * 3.1, bz * 1.5 + 3) * .4, flat = 1 - .82 * THREE.MathUtils.smoothstep(2.9, 2.2, Math.abs(bx)) * (bz < -2 ? 1 : 0) * THREE.MathUtils.smoothstep(3.5, 2.9, y), d = (n - .5) * 1.25 * flat, l = Math.hypot(bx, bz) || 1; P.push(bx + bx / l * d, y + (v > .8 ? (n - .5) * .5 : 0), bz + bz / l * d); const k = .78 + n * .45, m = THREE.MathUtils.smoothstep(.9, .1, y) * THREE.MathUtils.smoothstep(-1, 3, bz); C.push((.40 - m * .16) * k, (.36 + m * .02) * k, (.32 - m * .14) * k); }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; I.push(a, b, c, b, d, c); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); const o = g.toNonIndexed(); g.dispose(); o.computeVertexNormals(); const nr = o.attributes.normal as THREE.BufferAttribute, p = o.attributes.position as THREE.BufferAttribute; for (let i = 0; i < nr.count; i++) if (nr.getX(i) * -p.getX(i) + nr.getY(i) * (1.6 - p.getY(i)) + nr.getZ(i) * -p.getZ(i) < 0) nr.setXYZ(i, -nr.getX(i), -nr.getY(i), -nr.getZ(i)); return o;
}
/** 地面：略有起伏的石地，三股水下面各有一小摊水 */
function floorGeo() {
  const g = new THREE.PlaneGeometry(15, 13, 46, 40); g.rotateX(-Math.PI / 2); const p = g.attributes.position as THREE.BufferAttribute, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), n = noise(x * .9, 5, z * .9) * .6 + noise(x * 2.6, 9, z * 2.6) * .4; let w = 0; FLOWS.forEach(([a, b], k) => { w = Math.max(w, THREE.MathUtils.smoothstep([.62, .72, 1.25][k], [.40, .48, .85][k], Math.hypot(x - a, (z - b) * 1.15) + (n - .5) * .25)); }); p.setY(i, -.02 + (n - .5) * .05 * (1 - w)); const k = .72 + n * .5; c.set([(.43 * (1 - w) + .10 * w) * k, (.38 * (1 - w) + .26 * w) * k, (.32 * (1 - w) + .33 * w) * k], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.computeVertexNormals(); return g;
}
/** 墙上的画：八个孩子手拉手，围着一棵大树。只有轮廓，没有脸 */
function paint(g: CanvasRenderingContext2D, W: number, H: number) {
  const r = rng(77); g.lineCap = g.lineJoin = 'round'; const tree = '#5a3218', leaf = ['#c9862c', '#d99b3a', '#b56f22', '#e0b050'];
  // 树：粗树干、五根大枝、一团团叶子，树心有一点光
  g.fillStyle = 'rgba(236,214,164,.20)'; g.beginPath(); g.ellipse(W * .5, H * .50, W * .47, H * .46, 0, 0, 7); g.fill();
  for (let i = 0; i < 150; i++) { const a = r() * 6.283, q = Math.sqrt(r()), x = W * .5 + Math.cos(a) * q * W * .30, y = H * .27 + Math.sin(a) * q * H * .215, s = 16 + r() * 24; g.globalAlpha = .55 + r() * .4; g.fillStyle = leaf[Math.floor(r() * 4)]; g.beginPath(); g.ellipse(x, y, s, s * .62, r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1;
  g.strokeStyle = tree; const br = (w: number, ...p: number[]) => { g.lineWidth = w; g.beginPath(); g.moveTo(p[0] * W, p[1] * H); g.bezierCurveTo(p[2] * W, p[3] * H, p[4] * W, p[5] * H, p[6] * W, p[7] * H); g.stroke(); }; br(70, .5, .84, .49, .70, .505, .58, .5, .46); br(34, .5, .52, .47, .42, .40, .38, .335, .30); br(34, .5, .52, .53, .42, .60, .38, .665, .28); br(26, .5, .48, .49, .36, .47, .26, .455, .16); br(24, .5, .48, .52, .36, .55, .26, .565, .17); g.lineWidth = 20; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(W * .5 + s * 20, H * .80); g.quadraticCurveTo(W * .5 + s * 60, H * .86, W * .5 + s * 130, H * .875); g.stroke(); }
  g.fillStyle = 'rgba(255,238,170,.95)'; g.beginPath(); g.ellipse(W * .5, H * .60, 13, 22, 0, 0, 7); g.fill();
  // 八个孩子：左右各四个，手拉着手，个头不一样
  const col = ['#b5402a', '#e6e0cc', '#3f7f8c', '#d9a23a', '#6f8f3a', '#a85a7c', '#e6e0cc', '#4a5f94'], X = [.075, .180, .285, .388, .612, .715, .820, .925], T = [150, 196, 172, 214, 206, 178, 200, 158], base = (x: number) => H * (.955 - .055 * Math.pow(Math.abs(x - .5) * 2, 2)), hand: [number, number][][] = [];
  X.forEach((u, i) => { const x = u * W, y = base(u), h = T[i]; g.fillStyle = g.strokeStyle = col[i]; g.lineWidth = h * .11; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x + s * h * .07, y - h * .36); g.lineTo(x + s * h * .12, y); g.stroke(); } g.beginPath(); g.moveTo(x - h * .10, y - h * .72); g.lineTo(x + h * .10, y - h * .72); g.lineTo(x + h * .21, y - h * .30); g.lineTo(x - h * .21, y - h * .30); g.closePath(); g.fill(); g.beginPath(); g.arc(x, y - h * .87, h * .145, 0, 7); g.fill(); hand.push([[x - h * .10, y - h * .66], [x + h * .10, y - h * .66]]); });
  for (let i = 0; i < 7; i++) { const a = hand[i][1], b = hand[i + 1][0], m: [number, number] = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + 26]; for (const [p, k] of [[a, i], [b, i + 1]] as [[number, number], number][]) { g.strokeStyle = col[k]; g.lineWidth = T[k] * .075; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(m[0], m[1]); g.stroke(); } }
  // 年代久了，掉了一点颜色
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 420; i++) { g.globalAlpha = .12 + r() * .5; g.beginPath(); g.ellipse(r() * W, r() * H, 1 + r() * 7, 1 + r() * 4, r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
}
