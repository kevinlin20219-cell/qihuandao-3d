// 第四章正式美术：把温室环境装进来，灰盒的地面、墙、方块道具全部变透明，会动的道具挂到原来的位置上。
// 只管外观：碰撞、坐标、流程一律不动。网址带 ?ch4art=0（或没有美术资源）时就是原来的灰盒。
import * as THREE from 'three';
import type { Ch4Play } from './chapter4_play';
import { BED, BELLY, BUTTON, CABIN, CATCH, DIAL, DRAIN, FLOWERS, GAP, GAUGE, NURSERY, SHADE, STONE, TABLE1, TABLE2, TRAYS, UP_Y, VALVE_D, VALVE_U, WALK } from './ch4_layout';
import { Ch4World } from './ch4_world';
import { Ch4Fx, SUN4 } from './ch4_fx';
import { bellyLook, type BellyLook } from './ch4_belly';

type V3 = [number, number, number];
const SUN = new THREE.Vector3(...SUN4).normalize();
export class Ch4Art {
  static start(P: Ch4Play): Ch4Art | null {
    const q = new URLSearchParams(location.search), base = q.get('ch4art') ?? (window as any).__DEFAULT_MODELS?.ch4art; if (!base || base === '0' || q.has('gray')) return null;
    const a = new Ch4Art(P, base); void a.load(); return a;
  }
  ready = false; private world: Ch4World | null = null; private fx: Ch4Fx | null = null; private belly: BellyLook | null = null; private dead = false; private veil: HTMLElement | null = null; private un: (() => void)[] = []; private res: { dispose(): void }[] = [];
  private life: THREE.Object3D | null = null; private lamps: { l: THREE.Light; k: number }[] = []; private dim = 1; private doors: THREE.Object3D[] = []; private doorK = 0; private gates: { o: THREE.Object3D; k: number; open(): boolean }[] = []; private blooms: { g: THREE.Group; face: THREE.Object3D; head: THREE.Object3D }[] = []; private bed: THREE.Object3D[] = []; private bedF = { value: 1 }; private bedP = { value: 1 }; /** 水里每个人脚下的位置（x、z），水面着色器拿来画涟漪 */ private feet = Array.from({ length: 8 }, () => new THREE.Vector3(9999, 9999, .01)); private wheels: { m: THREE.Object3D; v: number }[] = []; private boil: THREE.Mesh[] = []; private heart: THREE.Group | null = null; private face = { pupils: [] as THREE.Group[], lids: [] as THREE.Mesh[][], lash: [] as THREE.Mesh[], mouths: [] as THREE.Mesh[] }; private jets: { o: THREE.Mesh; yaw: { value: number }; arm: THREE.Object3D; sp: THREE.Group }[] = []; private beam: THREE.ShaderMaterial | null = null; private potSh: THREE.Mesh | null = null; private surge: ReturnType<Ch4Fx['surge']> | null = null; /** 环境和人物模型都到齐了（幕布揭开） */ loaded = false;
  constructor(private P: Ch4Play, private base: string) {}

  private cover(on: boolean) {
    if (on) { const d = document.createElement('div'); d.id = 'ch4veil'; d.style.cssText = 'position:fixed;inset:0;z-index:20;pointer-events:none;display:grid;place-items:center;background:radial-gradient(circle at 50% 36%,#fff3c4,#cfe6b8 48%,#7fae86);transition:opacity .8s;font:700 22px/1.6 "PingFang SC","Microsoft YaHei",sans-serif;color:#2f5a3a;text-align:center'; d.innerHTML = '<div>🌱<br>温室里的植物正在长……</div>'; document.body.appendChild(d); this.veil = d; setTimeout(() => this.cover(false), 45000); }
    else if (this.veil) { const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  private async load() {
    const P = this.P, sh = P.sh, Q = (window as any).__qhd; this.cover(true);
    const w = this.world = new Ch4World(this.base, { origin: sh.world(0, 0, 0), foam: [[BED[0] + .2, BED[2] + .2, .32], [BED[1] - .2, BED[2] + .2, .32], [BED[0] + .2, BED[3] - .2, .32], [BED[1] - .2, BED[3] - .2, .32], [NURSERY[0], NURSERY[1], 1.72], [DIAL[0], DIAL[1], 1.02], [VALVE_D[0], VALVE_D[1], .5], ...FLOWERS.map(([x, z]) => [x, z, .62])].map(([x, z, r]) => new THREE.Vector3(x, z, r)).concat(this.feet) });
    try {
      if (!(await w.load()) || this.dead) { w.dispose(); return; }
      const fx = this.fx = new Ch4Fx(); this.belly = bellyLook(sh.world(0, 0, 0)); this.glass(w, fx); this.look();
      try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, Q.scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
      if (this.dead) { w.dispose(); fx.dispose(); return; }
      P.root.add(w.group, fx.group); (window as any).__qhdPreRender = (c: THREE.PerspectiveCamera) => { if (w.group.visible) w.cull(c); }; this.un.push(() => { (window as any).__qhdPreRender = undefined; });
      this.dress(w, fx); this.ready = true;
      // 五个新角色的正式模型也到了再揭幕布，不让孩子看见替身小人（最多再等 15 秒）
      const DM = (window as any).__DEFAULT_MODELS ?? {}, ids = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'].filter((id) => DM[id] && P.g.actors[id as 'oudi']); for (let i = 0; i < 100 && !this.dead && ids.some((id) => !P.g.actors[id as 'oudi']?.root.getObjectByName('model_' + id)); i++) await new Promise((ok) => setTimeout(ok, 150));
    } catch (e) { console.error('第四章美术加载失败，先用灰盒', e); w.dispose(); this.world = null; }
    this.loaded = true; this.cover(false);
  }
  private glass(w: Ch4World, fx: Ch4Fx) { for (const [n, o, b] of [['gdome', 8, .12], ['ghall', 8.2, .05], ['gwalls', 8.4, .035]] as const) { const g = w.shape(n), m = fx.glass(this.P.sh.world(0, 0, 0), b); if (!g) continue; const s = new THREE.Mesh(g, m); s.name = 'ch4_glass_' + n; s.frustumCulled = false; s.renderOrder = o; w.group.add(s); } }
  /** 上午的光：在 ch4_look.ts 的基础上再调（离开本章时先还原这里，再还原那边） */
  private look() {
    const q = (window as any).__qhd, sc = q.scene as THREE.Scene, r = q.renderer as THREE.WebGLRenderer, f = sc.fog as THREE.Fog | null, un = this.un;
    const so = q.sunOff, ex = r.toneMappingExposure; q.sunOff = [...SUN4]; un.push(() => { (window as any).__qhd.sunOff = so; r.toneMappingExposure = ex; });
    for (const ps of q.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.9; b.strength = .16; un.push(() => { b.threshold = a; b.strength = c; }); }
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as THREE.HemisphereLight; if (!(l as unknown as THREE.Light).isLight) return; const c0 = l.color.clone(), k0 = l.intensity;
      if (h.isHemisphereLight) { const g0 = h.groundColor.clone(); h.color.setHex(0xdcebe8); h.groundColor.setHex(0x74804a); h.intensity = 1.08; un.push(() => h.groundColor.copy(g0)); }
      else if (l.isDirectionalLight && l.castShadow) { const nb = l.shadow.normalBias, sr = l.shadow.radius; l.shadow.normalBias = .05; l.shadow.radius = 1.8; l.color.setHex(0xffdca2); l.intensity = 3.1; un.push(() => { l.shadow.normalBias = nb; l.shadow.radius = sr; }); }
      this.lamps.push({ l, k: l.intensity }); un.push(() => { l.color.copy(c0); l.intensity = k0; }); });
    if (f) { f.color.setRGB(.60, .73, .69); f.near = 24; f.far = 290; } r.toneMappingExposure = 1.12;
  }
  /** 灰盒换成正式模型 */
  private dress(w: Ch4World, fx: Ch4Fx) {
    const P = this.P, sh = P.sh, H = new THREE.MeshBasicMaterial({ visible: false }); this.res.push(H);
    const hide = (m: THREE.Mesh) => { m.material = H; m.castShadow = false; }, off = (o: THREE.Object3D) => o.traverse((c) => { if ((c as THREE.Mesh).isMesh && !P.isKept(c)) hide(c as THREE.Mesh); });
    const put = (name: string, to: THREE.Object3D, p: V3 = [0, 0, 0], s = 1, ry = 0, kind: 'wood' | 'leaf' = 'wood') => { const o = w.prop(name, kind); if (!o) { console.warn('第四章：没有道具', name); return null; } o.geometry.computeBoundingSphere(); o.computeBoundingSphere(); o.frustumCulled = true; o.position.set(...p); o.scale.setScalar(s); o.rotation.y = ry; to.add(o); return o; };
    const ids = new Set([...WALK.map((r) => 'ch4_' + r.id), 'ch4_posts', 'ch4_legs', 'ch4_dome', 'ch4_ring', 'ch4_bush', 'ch4_ground', 'ch4_under_stairs', 'ch4_planter']);
    P.root.traverse((c) => { if ((ids.has(c.name) || /^ch4_edge_/.test(c.name)) && (c as THREE.Mesh).isMesh) hide(c as THREE.Mesh); }); for (const m of P.gray) if (!P.isKept(m)) hide(m);
    for (const s of sh.stairs.children) { hide(s as THREE.Mesh); put('step4', s); }
    for (const m of sh.water) { m.material = w.waterMat!; m.receiveShadow = true; m.renderOrder = 7; }
    // 正门两扇、拦路的藤墙
    for (const [n, x] of [['doorL', -1.5], ['doorR', 1.5]] as const) { const d = put(n, P.root, [x, 0, 36.05]); if (d) this.doors.push(d); }
    { const a = put('gateS', P.root, [14.1, 0, 2], 1, Math.PI / 2, 'leaf'), b = put('gateX', P.root, [8.05, UP_Y, -18], 1, Math.PI / 2, 'leaf'); if (a) this.gates.push({ o: a, k: 1, open: () => sh.gates.seed.open }); if (b) this.gates.push({ o: b, k: 1, open: () => sh.gates.exit.open }); }
    put('latch4', P.gate.latch); hide(P.gate.wave); this.surge = fx.surge(); fx.group.add(this.surge.G);
    // 喷嚏花
    for (const f of [P.gate.flower, ...P.flower.flowers]) { const b = fx.bloom(f.size); b.position.y = .06 * f.size; b.children[0].castShadow = false; f.head.add(b); this.blooms.push({ g: f.g, face: b, head: f.head }); put('pot4', f.g, [0, 0, 0], 1.9 * f.size); }
    // 排水口一段
    const cx = (BED[0] + BED[1]) / 2, cz = (BED[2] + BED[3]) / 2; put('bed4', P.root, [cx, 0, cz]); for (const [n, k] of [['bedT', 'wood'], ['bedP', 'leaf']] as const) { const o = put(n, P.root, [cx, 0, cz], 1, 0, k); if (o) { o.material = this.own(w.fader(k, k === 'leaf' ? this.bedP : this.bedF)); this.bed.push(o); } }
    P.drain.piles.forEach((g, i) => { put('leafp4', g, [0, 0, 0], 1.35, i * 2); put('leafp4', g, [.16, .06, .1], .9, i * 2 + 2); }); put('bhead', P.drain.head); put('rack4', P.drain.rack); put('pipe4', P.drain.pipe); put('brush4', P.drain.brush); put('drain4', P.root, [DRAIN[0], 0, DRAIN[1]]); put('mark4', P.root, [CATCH[0], 0, CATCH[1]]); put('gap4', P.root, [GAP[0] + .5, UP_Y, GAP[1]]);
    // 水阀一段
    put('vstU', P.root, [VALVE_U[0], UP_Y, VALVE_U[1]]); put('wheel4', P.valves.wu); put('vstD', P.root, [VALVE_D[0], 0, VALVE_D[1]]); put('wheel4', P.valves.wd); put('dial4', P.root, [DIAL[0], 0, DIAL[1]]); put('need4', P.valves.needle); for (const i of [-1, 0, 1]) put('sock4', P.root, [DIAL[0] - Math.sin(i * 1.1) * 1.15, .24, DIAL[1] - Math.cos(i * 1.1) * 1.15]);
    put('gauge4', P.root, [GAUGE[0] - .1, UP_Y + 1.15, GAUGE[1]]); put('tab1', P.root, [TABLE1[0], 0, TABLE1[1]]);
    // 种子库、苗床
    put('drawer4', P.root, [18.95, 0, -3.75]); TRAYS.forEach(([x, z], i) => put(i === 2 ? 'tray4a' : 'tray4', P.root, [x, 0, z])); put('seed4', P.seeds.seed); put('tab2', P.root, [TABLE2[0], 0, TABLE2[1] + .5]); P.seeds.cups.forEach((c, i) => put('cup' + i, c));
    put('nurs4', P.root, [NURSERY[0], 0, NURSERY[1]]); put('nursP', P.root, [NURSERY[0], 0, NURSERY[1]], 1, 0, 'leaf'); put('cage4', P.root, [NURSERY[0], 0, NURSERY[1]]); put('cageP', P.root, [NURSERY[0], 0, NURSERY[1]], 1, 0, 'leaf'); put('wire4', P.root, [NURSERY[0], 6.4, NURSERY[1]]); put('bellk', P.seeds.bell); { const m = P.seeds.bell.material as THREE.MeshStandardMaterial; m.opacity = .13; m.color.setHex(0xd8f2f0); m.roughness = .12; } put('pot4', P.seeds.plant);
    { const g = this.own(new THREE.SphereGeometry(.15, 16, 10)), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / .15, z = p.getZ(i) / .15; p.setXYZ(i, x * .20, p.getY(i) + (1 - z * z) * .02 - Math.abs(z) * .02, z * .13 * (1 - .55 * Math.max(0, Math.abs(x)) ** 2)); } g.computeVertexNormals(); for (const o of P.seeds.plant.children) if (o.name === 'leaf') { (o as THREE.Mesh).geometry = g; o.scale.set(1.25, .45, 1.1); o.position.x *= 1.9; } else if (o.name === 'stem') o.scale.x = o.scale.z = 1.8; } put('cloth4', P.seeds.cloth); put('shade4', P.root, [SHADE[0], UP_Y, SHADE[1]]); put('handle4', P.root, [SHADE[0] + .15, UP_Y + .98, SHADE[1]]);
    // 机器人、红按钮、笔记石
    const R = P.robot; put('bot4', R.bot); put('botP', R.bot, [0, 0, 0], 1, 0, 'leaf'); for (const a of R.arms) put('arm4', a); put('lid4', R.lid); put('bpost4', P.root, [BUTTON[0], UP_Y, BUTTON[2] - .25]); { const b = put('btn4', R.btn, [0, .12, 0]); if (b) b.rotation.set(-Math.PI / 2, 0, 0); } put('stone4', P.root, [STONE[0], UP_Y, STONE[1]], 1.05);
    // 机器人的脸：眼珠、高光、五档眼皮、三种嘴（乱转时发晕、睡着、醒来笑）
    { const face = new THREE.Group(); R.bot.add(face); const dk = this.own(new THREE.MeshBasicMaterial({ color: 0x1c1512 })), wh = this.own(new THREE.MeshBasicMaterial({ color: 0xffffff })), skin = this.own(new THREE.MeshStandardMaterial({ color: 0x5fa3a0, roughness: .8 })), c = this.own(new THREE.CircleGeometry(1, 24)); const add = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, to: THREE.Object3D = face) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); to.add(o); return o; };
      const lidG = [.17, .02, -.14, -.36].map((h) => { const s = new THREE.Shape(), r = .335; if (h <= -r) s.absarc(0, 0, r, 0, Math.PI * 2, false); else { const a = Math.asin(h / r); s.absarc(0, 0, r, a, Math.PI - a, false); s.closePath(); } return this.own(new THREE.ShapeGeometry(s, 24)); });
      for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * .65, 4.4, 1.412); face.add(p); const a = add(c, dk, 0, 0, 0, p); a.scale.setScalar(.14); const b = add(c, wh, -.05, .06, .004, p); b.scale.setScalar(.05); this.face.pupils.push(p); this.face.lids.push(lidG.map((g) => { const o = add(g, skin, s * .65, 4.4, 1.424); o.visible = false; return o; })); const ls = this.own(new THREE.TorusGeometry(.24, .028, 6, 18, Math.PI)); const l = add(ls, dk, s * .65, 4.44, 1.432); l.rotation.z = Math.PI; l.scale.y = .55; this.face.lash.push(l); }
      const tube = (pts: [number, number][], r = .034) => { const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, y, 0))), 30, r, 6); this.own(g); return add(g, dk, 0, 4.06, 1.372); }; const open = new THREE.Shape(); open.moveTo(-.34, .08); open.quadraticCurveTo(0, .02, .34, .08); open.quadraticCurveTo(.28, -.24, 0, -.25); open.quadraticCurveTo(-.28, -.24, -.34, .08); const tg = add(this.own(new THREE.ShapeGeometry(open, 14)), dk, 0, 4.06, 1.372), pk = this.own(new THREE.MeshBasicMaterial({ color: 0xf07a7a })), to = add(c, pk, 0, -.15, .004, tg); to.scale.set(.14, .075, 1); this.face.mouths = [tube([[-.30, 0], [-.18, .07], [-.06, -.06], [.06, .07], [.18, -.06], [.30, .02]]), tube([[-.14, 0], [0, -.02], [.14, 0]], .03), tg]; }
    { const m = R.jets[0].material as THREE.MeshStandardMaterial; m.color.setHex(0xf2fbff); m.emissive.setHex(0x9fd4e2); m.emissiveIntensity = .75; m.opacity = .5; for (const j of R.jets) j.castShadow = false; m.roughness = .15; }
    R.arms.forEach((a) => this.jets.push({ ...fx.jet([R.bot.position.x + a.position.x, R.bot.position.y + a.position.y, R.bot.position.z + a.position.z]), arm: a, sp: fx.splash() }));
    { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d')!, gr = c.createRadialGradient(32, 32, 6, 32, 32, 32); gr.addColorStop(0, 'rgba(20,12,6,.75)'); gr.addColorStop(.45, 'rgba(20,12,6,.45)'); gr.addColorStop(1, 'rgba(20,12,6,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64); const tx = this.own(new THREE.CanvasTexture(cv)), g = this.own(new THREE.PlaneGeometry(1, .8)); g.rotateX(-Math.PI / 2); const o = this.potSh = new THREE.Mesh(g, this.own(new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }))); o.position.set(NURSERY[0] + .12, .452, NURSERY[1] - .06); o.renderOrder = 6; P.root.add(o); }
    // 照幼苗的光顺着太阳斜下来
    { const b = P.seeds.beam; this.beam = fx.beam(); b.material = this.beam; b.renderOrder = 11; b.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), SUN); b.position.set(NURSERY[0] + SUN.x * 3.1, .5 + SUN.y * 3.1, NURSERY[1] + SUN.z * 3.1); }
    // 歌声：飘起来的音符（八分音符、连着的两个），一直朝着镜头
    { const s = new THREE.Shape(); s.absellipse(-.05, -.12, .075, .055, 0, Math.PI * 2, false, .4); const st = new THREE.Shape([[.005, -.11], [.03, -.11], [.03, .17], [.005, .17]].map(([x, y]) => new THREE.Vector2(x, y))), fl = new THREE.Shape(); fl.moveTo(.03, .17); fl.quadraticCurveTo(.06, .07, .14, .04); fl.quadraticCurveTo(.13, .10, .03, .08); const g = this.own(new THREE.ShapeGeometry([s, st, fl], 8)), C = [0xffd84a, 0xff9ab8, 0x8fe08a, 0x8fd4ff].map((c) => this.own(new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }))); R.notes.forEach((o, i) => { o.geometry = g; o.material = C[i % 4]; o.scale.setScalar(.95 + (i % 3) * .22); }); }
    this.inside(w);
  }
  private own<T extends { dispose(): void }>(x: T): T { this.res.push(x); return x; }
  /** 机器人肚子里面 */
  private inside(w: Ch4World) {
    const P = this.P, R = P.robot, L = this.belly!, g = R.room, [bx, bz] = BELLY; const M = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, to: THREE.Object3D = g) => { const o = new THREE.Mesh(this.own(geo), m); o.position.set(x, y, z); to.add(o); return o; };
    const flat = (o: THREE.Object3D) => { o.castShadow = o.receiveShadow = false; };
    g.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; flat(m); if (c.name === 'wall') m.material = L.mat('wall'); else if (c.name === 'floor') m.material = L.mat('floor'); else if (c.name === 'safe') m.material = L.mat('safe'); else if (c.name === 'void') m.material = L.mat('void'); });
    for (const p of R.pistons) { p.m.material = L.mat('hazard'); M(new THREE.CylinderGeometry(.13, .13, 2.4, 14), L.mat('metal', 0xb9c4c6), 0, 1.7, 0, p.m); for (const y of [-.62, .62]) M(new THREE.BoxGeometry((p.m.geometry as THREE.BoxGeometry).parameters.width * 1.12, .12, 1.0), L.mat('metal', 0x59666b), 0, y, 0, p.m); }
    for (const b of R.bulk) b.m.material = L.mat('door');
    for (const row of R.pipes) for (const p of row) { const c = p.children[0] as THREE.Mesh; c.material = L.mat('pipe', 0x3f8fc4); for (const y of [.35, 1.9, 2.5]) M(new THREE.CylinderGeometry(.18, .18, .09, 16), L.mat('metal', 0xd9a441), 0, y, 0, p); }
    // 后墙：齿轮、横管、表盘、顶上的灯
    const brass = L.mat('metal', 0xd09a40), dark = L.mat('metal', 0x4a5a5e), cop = L.mat('metal', 0xb8693a), G = [L.gear(.62, 14, .10), L.gear(.40, 10, .10), L.gear(.26, 8, .10)];
    for (let i = 0; i < 3; i++) { const x0 = bx + i * CABIN; for (const [x, y, k, v] of ([[4.98, 2.18, 1, -.8], [.35, 2.0, 1, .8], [.38, 1.30, 2, -1.2], [2.16, 2.32, 2, 1.2]] as [number, number, number, number][]).concat(i === 0 ? [[1.2, .92, 0, .5]] : i === 2 ? [[1.2, .92, 0, -.5]] : [])) { const o = new THREE.Mesh(G[k], k === 1 ? cop : brass); o.position.set(x0 + x, y, bz - .80); g.add(o); this.wheels.push({ m: o, v }); M(new THREE.CylinderGeometry(.06, .06, .16, 12), dark, x0 + x, y, bz - .72).rotation.x = Math.PI / 2; }
      for (const [y, r, m] of [[2.52, .085, cop], [.42, .06, dark], [.27, .05, cop]] as const) { const o = M(new THREE.CylinderGeometry(r, r, 5.0, 12), m, x0 + 2.5, y, bz - .70); o.rotation.z = Math.PI / 2; }
      const lamp = M(new THREE.SphereGeometry(.13, 16, 12), this.own(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.9, 1.35, .7) })), x0 + 3.3, 2.44, bz + .02); flat(lamp); M(new THREE.CylinderGeometry(.06, .22, .16, 16, 1, true), brass, x0 + 3.3, 2.56, bz + .02);
      const dial = M(new THREE.CylinderGeometry(.2, .2, .05, 22), this.own(new THREE.MeshBasicMaterial({ color: 0xd9ccaa })), x0 + 6.72, 1.62, bz - .76); dial.rotation.x = Math.PI / 2; const rim = M(new THREE.TorusGeometry(.21, .035, 8, 26), brass, x0 + 6.72, 1.62, bz - .74); flat(rim); const nd = M(new THREE.BoxGeometry(.02, .16, .02), this.own(new THREE.MeshBasicMaterial({ color: 0xb03020 })), x0 + 6.72, 1.67, bz - .72); this.boil.push(nd); }
    { const hull = L.mat('door', 0x0000ff); for (const [x, w] of [[bx - 4.1, 7], [bx + 3 * CABIN + 3.4, 6.4]]) flat(M(new THREE.BoxGeometry(w, 3.15, .5), hull, x, 1.32, bz - .55)); for (const [x, y, r] of [[bx - 1.5, 1.3, .52], [bx - 3.2, 2.1, .38], [bx - 3.0, .72, .44]] as const) { const o = new THREE.Mesh(this.own(L.gear(r, 12, .12)), brass); o.position.set(x, y, bz - .28); g.add(o); this.wheels.push({ m: o, v: r > .5 ? .5 : -.7 }); } for (const y of [2.55, .18]) { const o = M(new THREE.CylinderGeometry(.10, .10, 6.6, 14), cop, bx - 4, y, bz - .22); o.rotation.z = Math.PI / 2; } }
    const FY = .84; // 放低一点：活塞升上去的时候露出来
    // 第 1 舱：锅炉，炉门里烧着火；第 2 舱：水箱，两个大圆窗里冒泡；第 3 舱：机器人的心，跟着歌声跳
    { const x = bx + 3.3, z = bz - .77; const door = M(new THREE.CylinderGeometry(.62, .62, .08, 30), L.mat('metal', 0x3a3532), x, FY, z); door.rotation.x = Math.PI / 2; const fire = M(new THREE.CircleGeometry(.50, 30), L.mat('fire'), x, FY, z + .05); flat(fire); const rim = M(new THREE.TorusGeometry(.56, .07, 10, 34), cop, x, FY, z + .06); flat(rim); for (let k = -2; k <= 2; k++) M(new THREE.CylinderGeometry(.022, .022, 1.0 - Math.abs(k) * .12, 8), dark, x + k * .19, FY, z + .09); const ch = M(new THREE.CylinderGeometry(.16, .22, .8, 16), dark, x, FY + .75, z); flat(ch); }
    for (const dx of [1.2, 3.3]) { const x = bx + CABIN + dx, z = bz - .77, w0 = M(new THREE.CircleGeometry(.52, 34), L.mat('water'), x, FY, z + .03); flat(w0); const rim = M(new THREE.TorusGeometry(.56, .075, 10, 36), brass, x, FY, z + .05); flat(rim); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + .39; const o = M(new THREE.SphereGeometry(.035, 8, 6), dark, x + Math.cos(a) * .56, FY + Math.sin(a) * .56, z + .12); flat(o); } }
    { const s = new THREE.Shape(); s.moveTo(0, -.52); s.bezierCurveTo(-.20, -.26, -.62, -.02, -.56, .28); s.bezierCurveTo(-.50, .54, -.14, .56, 0, .28); s.bezierCurveTo(.14, .56, .50, .54, .56, .28); s.bezierCurveTo(.62, -.02, .20, -.26, 0, -.52); const h = this.heart = new THREE.Group(); h.position.set(bx + 2 * CABIN + 3.3, FY + .02, bz - .74); h.scale.setScalar(.82); g.add(h); const m = M(new THREE.ExtrudeGeometry(s, { depth: .10, bevelEnabled: true, bevelSize: .07, bevelThickness: .08, bevelSegments: 4, curveSegments: 14 }), L.mat('heart'), 0, 0, 0, h); flat(m); for (const [px, py, r, a] of [[-.30, .62, .07, .25], [.02, .66, .085, 0], [.30, .62, .07, -.25]] as const) { const o = M(new THREE.CylinderGeometry(r, r, .55, 12), cop, px, py, 0, h); o.rotation.z = a; } const ringg = M(new THREE.TorusGeometry(.66, .05, 10, 40), brass, bx + 2 * CABIN + 3.3, FY, bz - .78); flat(ringg); }
    for (const [x, s] of [[.1, .5], [6.9, .42], [13.4, .5], [15.4, .4], [21.6, .5]]) { const o = w.prop('hang_b', 'leaf'); if (o) { o.position.set(bx + x, 2.66, bz - .45); o.scale.setScalar(s); flat(o); g.add(o); } }
  }
  update(dt: number, t: number) {
    const w = this.world, fx = this.fx, P = this.P; if (!this.ready || !w || !fx) return; const inside = P.robot.inside, s = P.s; w.group.visible = fx.group.visible = !inside; if (inside) for (const m of P.sh.water) m.visible = false; { const l = this.life ??= ((window as any).__qhd.scene as THREE.Scene).getObjectByName('life') ?? null; if (l) l.visible = !inside; }
    // 肚子里暗下来，甲溯身上的光也跟着变暖变暗
    const want = inside ? .42 : 1; if (this.dim !== want) { this.dim = want; for (const x of this.lamps) x.l.intensity = x.k * want; }
    if (inside) { const sing = P.robot.songT < 4 ? 1 : 0; this.belly?.tick(t, sing); if (this.heart) { const b = Math.max(0, Math.sin(t * (sing ? 5.2 : 11))) ** 6 * .16; this.heart.scale.setScalar(.82 * (1 + b)); } for (const g of this.wheels) g.m.rotation.z += dt * g.v * (sing ? .7 : 3.4); this.boil.forEach((n, i) => { const a = (sing ? .5 : -1.0) + Math.sin(t * 7 + i) * .10; n.rotation.z = a; n.position.x = BELLY[0] + i * CABIN + 6.72 - Math.sin(a) * .06; n.position.y = 1.62 + Math.cos(a) * .06; }); return; }
    w.lite = !!(window as any).__qhdLite || w.lite; w.update(dt, SUN, P.sh.waterY); fx.update(dt, P.seeds.light); this.surge?.set(P.gate.waveT); for (const m of P.sh.water) m.visible = P.sh.waterY > .02 && s.stage !== 'gate';
    // 门往里推开；藤墙让开时缩下去
    this.doorK += ((P.sh.gates.door.open ? 1 : 0) - this.doorK) * Math.min(1, dt * 2.6); this.doors.forEach((d, i) => { d.rotation.y = (i ? -1 : 1) * this.doorK * 1.75; }); for (const g of this.gates) { g.k += ((g.open() ? 0 : 1) - g.k) * Math.min(1, dt * 2.2); g.o.visible = g.k > .03; g.o.scale.set(1, g.k, 1); }
    // 花脸慢慢转向镜头这一边
    { const c = (window as any).__qhd.camera as THREE.Camera, O = P.sh.world(0, 0, 0); for (const b of this.blooms) { const a = Math.atan2(c.position.x - O.x - b.g.position.x, c.position.z - O.z - b.g.position.z); let d = a - b.face.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); b.face.rotation.y += d * Math.min(1, dt * 1.6); const k = 1 + Math.max(0, b.head.scale.y - 1) * .30; b.face.scale.set(k, 1, k); /* 憋气时整朵花跟着胀大 */ } }
    // 水枪的水：近处细、越远越散，大大小小的水珠
    P.robot.jets.forEach((o, i) => { if (!o.visible) return; const u = (t * .9 + i / 44) % 1, j = u * .55; o.position.x += Math.sin(i * 12.9) * j; o.position.y += Math.sin(i * 7.7) * j * .8; o.position.z += Math.cos(i * 5.3) * j; o.scale.setScalar(.14 + ((i * 37) % 10) * .026); if (i % 3 === 0) o.visible = false; }); { const on = !P.past('robot') && !s.red; for (const j of this.jets) { j.o.visible = on; j.yaw.value = j.arm.rotation.y; const y = j.arm.rotation.y, z = P.robot.bot.position.z + j.arm.position.z + Math.cos(y) * 7.2; j.sp.visible = on && z < -12.4; j.sp.position.set(P.robot.bot.position.x + j.arm.position.x + Math.sin(y) * 7.2, UP_Y + .01, z); } }
    { const q = (window as any).__qhd.camera.quaternion as THREE.Quaternion; P.robot.notes.forEach((o, i) => { if (o.visible) { o.quaternion.copy(q); o.rotateZ(Math.sin(t * 2 + i) * .25); } }); }
    { // 表情：乱喷水时眼珠打转、嘴巴哆嗦；停下来睡着；一起唱歌后眼皮一点点抬起来，笑了
      const F = this.face, wild = !P.past('robot'), aw = P.robot.awake, st = wild ? 0 : aw > .72 ? 2 : 1, lv = wild ? (Math.sin(t * .9) > .93 ? 1 : -1) : aw <= .02 ? 3 : aw < .35 ? 2 : aw < .6 ? 1 : aw < .85 ? 0 : -1; F.mouths.forEach((m, i) => { m.visible = i === st; }); F.lids.forEach((L) => L.forEach((o, i) => { o.visible = i === lv; })); F.lash.forEach((o) => { o.visible = lv === 3; }); F.pupils.forEach((p, i) => { const a = t * 7 * (i ? -1 : 1), r = wild ? .11 : 0; p.visible = lv < 3; p.position.x = (i ? .65 : -.65) + Math.cos(a) * r; p.position.y = 4.4 + Math.sin(a) * r - (lv === 1 || lv === 2 ? .12 : 0); }); if (wild) F.mouths[0].scale.y = 1 + Math.sin(t * 19) * .35; }
    // 花盆底下的影子
    { const q = P.seeds.plant, on = q.visible && Math.hypot(q.position.x - NURSERY[0], q.position.z - NURSERY[1]) < .5; if (this.potSh) this.potSh.visible = on; }
    if (this.beam) this.beam.uniforms.uK.value = P.seeds.light;
    // 甲溯钻进花台底下时，台面和花淡成半透明；镜头自己钻进花台里时全部让开
    { const m = P.drain.slab, c = (window as any).__qhd.camera.position as THREE.Vector3, O = P.sh.world(0, 0, 0), cx = c.x - O.x, cz = c.z - O.z, inn = cx > BED[0] - .7 && cx < BED[1] + .7 && cz > BED[2] - .7 && cz < BED[3] + .7 && c.y < 2.9, under = m.opacity < .75; m.visible = P.drain.bush.visible = false; const k = Math.min(1, dt * 7); this.bedF.value += ((inn ? 0 : under ? .30 : 1) - this.bedF.value) * k; this.bedP.value += ((inn || under ? 0 : 1) - this.bedP.value) * k; this.bed.forEach((o, i) => { const v = (i ? this.bedP : this.bedF).value; o.visible = v > .02; ((o as THREE.Mesh).material as THREE.Material).depthWrite = v > .97; o.renderOrder = v > .97 ? 0 : 12; }); }
    { const O = P.sh.world(0, 0, 0), wet = P.sh.waterY > .02; let i = 0; for (const a of Object.values(P.g.actors)) { if (i >= 8) break; const x = a.pos.x - O.x, z = a.pos.z - O.z, on = wet && a.pos.y < .5 && x > -11 && x < 24 && z > -9 && z < 24; this.feet[i++].set(on ? x : 9999, on ? z : 9999, .01); } while (i < 8) this.feet[i++].set(9999, 9999, .01); }
  }
  dispose() { this.dead = true; if (this.life) this.life.visible = true; this.cover(false); for (const f of this.un.reverse()) f(); this.un = []; this.fx?.dispose(); this.belly?.dispose(); this.world?.dispose(); this.world = this.fx = this.belly = null; for (const r of this.res) r.dispose(); this.res = []; }
}
