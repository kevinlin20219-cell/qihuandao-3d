// 第三章正式美术：把夜湖环境装进来，灰盒的地面、挡坎、方块道具全部变透明，会动的道具挂到原来的位置上。
// 只管外观：碰撞、坐标、流程一律不动。网址带 ?ch3art=0（或没有美术资源）时就是原来的灰盒。
import * as THREE from 'three';
import { veil } from '../ui2/chapter_ui';
import type { Ch3Play } from './chapter3_play';
import { CAMPFIRE, PUMP, TABLE, TOWER, WALK } from './ch3_layout';
import { Ch3World, L3, LIGHTS } from './ch3_world';
import { Ch3Fx } from './ch3_fx';
import { belt, carry, gripBar, reach, sit, squat } from './ch3_pose';
import type { Actor } from '../actor';

type V3 = [number, number, number];
const MOON = new THREE.Vector3(-.40, .34, -.85).normalize(), MOONLIGHT = [-20, 26, -21]; // 天上看见的月亮低一点（一抬眼就看得到），打光高一点（影子不会拖太长）
/** 人物朝月亮那一侧的边上描一道冷光：背着光站也看得清轮廓。离开本章时原样还回去 */
type Rimmed = { ob: THREE.MeshStandardMaterial['onBeforeCompile']; ck: THREE.MeshStandardMaterial['customProgramCacheKey'] };
const moonRim = (m: THREE.MeshStandardMaterial) => { if (!m.isMeshStandardMaterial) return; const k: Rimmed = { ob: m.onBeforeCompile, ck: m.customProgramCacheKey }; m.userData.ch3rim = k; const key = k.ck.call(m); m.customProgramCacheKey = () => key + '|ch3rim'; m.onBeforeCompile = (s, r) => { k.ob.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ vec3 rn = normalize(mix(nonPerturbedNormal, normal, .35)), rw = inverseTransformDirection(rn, viewMatrix); float rf = pow(1. - clamp(dot(rn, normalize(vViewPosition)), 0., 1.), 2.6); outgoingLight += vec3(.10, .165, .30) * rf * smoothstep(-.25, .75, dot(rw, vec3(${MOON.x.toFixed(3)}, ${MOON.y.toFixed(3)}, ${MOON.z.toFixed(3)})) + rw.y * .35); }\n#include <opaque_fragment>`); }; m.needsUpdate = true; };
const unRim = (m: THREE.MeshStandardMaterial) => { const k = m.userData.ch3rim as Rimmed | undefined; if (!k) return; m.onBeforeCompile = k.ob; m.customProgramCacheKey = k.ck; delete m.userData.ch3rim; m.needsUpdate = true; };
export class Ch3Art {
  static start(P: Ch3Play): Ch3Art | null {
    const q = new URLSearchParams(location.search), base = q.get('ch3art') ?? (window as any).__DEFAULT_MODELS?.ch3art; if (!base || base === '0' || q.has('gray')) return null;
    const a = new Ch3Art(P, base); void a.load(); return a;
  }
  /** 正在入夜（遮罩还在）：剧情先不走 */
  busy = true; ready = false; private job: Promise<unknown> | null = null; private world: Ch3World | null = null; private fx: Ch3Fx | null = null; private dead = false; private veil: HTMLElement | null = null; private veilT = 0; private un: (() => void)[] = []; private res: { dispose(): void }[] = [];
  private sq1 = 0; private sq2 = 0; /** 传球时下一盏要点的灯：一圈轻轻闪的光 */ private tgt: [number, number, number, number] | null = null; private windows: THREE.Object3D | null = null; private clasp: THREE.Object3D | null = null; private rim: THREE.DirectionalLight | null = null; private hist: number[] = []; private bn = 0; private life: THREE.Object3D | null = null; private hemi: THREE.HemisphereLight | null = null; private warm = new THREE.Color(); private gates: { o: THREE.Object3D; open(): boolean }[] = []; private stars: { m: THREE.Mesh; b: THREE.Mesh }[] = []; private yaw0: number[] = []; private shT = 0; private v = new THREE.Vector3(); private oars: { o: THREE.Object3D; s: number }[] = []; private rowT = 0; private rings: { m: THREE.Mesh; mat: THREE.MeshBasicMaterial; src: THREE.MeshStandardMaterial }[] = [];
  constructor(private P: Ch3Play, private base: string) {}

  private cover(on: boolean) {
    if (on) { this.veil = veil('ch3veil', '星光湖正在入夜……', 'night'); this.veilT = window.setTimeout(() => this.cover(false), 45000); }
    else if (this.veil) { clearTimeout(this.veilT); const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  private async load() {
    const P = this.P, sh = P.sh, Q = (window as any).__qhd; this.cover(true);
    const w = this.world = new Ch3World(this.base, { origin: sh.world(0, 0, 0), water: sh.water });
    try {
      if (!(await w.load()) || this.dead) { w.dispose(); return; } w.detail();
      const fx = this.fx = new Ch3Fx(LIGHTS.length, [CAMPFIRE[0], .12, CAMPFIRE[1]]); this.look();
      try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, Q.scene).catch(() => 0); this.job = job; void job.then(() => { this.job = null; if (this.dead) { w.dispose(); fx.dispose(); } }); /* 编译途中离开：等编完再释放，不然 three 会去查已经释放的着色器 */ R.setRenderTarget(rt); await Promise.race([job, new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
      if (this.dead) return;
      w.attachWater(); P.root.add(w.group, fx.group); (window as any).__qhdPreRender = (c: THREE.PerspectiveCamera) => { if (!w.group.visible) return; const q = (window as any).__qhd; if (this.ready && (q.sun as THREE.DirectionalLight | undefined)?.shadow.map) w.reflectStep(q.renderer, q.scene, [...Object.values(P.g.actors).map((a) => a.root), P.lampMesh, P.boat.boat, P.boat.fish, P.tower.spirit, ...this.towers, ...fx.group.children]); w.cull(c); }; this.un.push(() => { (window as any).__qhdPreRender = undefined; });
      this.dress(w, fx); await this.people(); if (this.dead) return; this.ready = true;
    } catch (e) { console.error('第三章美术加载失败，先用灰盒', e); w.dispose(); this.world = null; }
    this.cover(false); this.busy = false;
  }
  /** 等八位伙伴的模型都套好（最多 12 秒），遮罩拉开时不会先看见灰盒小人 */
  private async people() { const D = (window as any).__DEFAULT_MODELS as Record<string, string> | undefined, A = this.P.g.actors, t0 = performance.now(); while (!this.dead && performance.now() - t0 < 12000 && Object.entries(A).some(([id, a]) => D?.[id] && !a.model)) await new Promise((ok) => setTimeout(ok, 120)); }
  /** 夜晚的光：在 ch3_look.ts 的基础上再调（离开本章时先还原这里，再还原那边） */
  private look() {
    const q = (window as any).__qhd, sc = q.scene as THREE.Scene, r = q.renderer as THREE.WebGLRenderer, f = sc.fog as THREE.Fog | null, un = this.un;
    const so = q.sunOff; q.sunOff = MOONLIGHT.slice(); un.push(() => { (window as any).__qhd.sunOff = so; });
    for (const ps of q.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = .92; b.strength = .42; un.push(() => { b.threshold = a; b.strength = c; }); }
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as THREE.HemisphereLight;
      if (h.isHemisphereLight) { this.hemi = h; h.color.setHex(0x9db9ea); h.groundColor.setHex(0x3c4a66); h.intensity = .78; }
      else if (l.isDirectionalLight && l.castShadow) { const nb = l.shadow.normalBias, sr = l.shadow.radius; l.shadow.normalBias = .05; l.shadow.radius = 2.2; l.color.setHex(0xa8c4f5); l.intensity = 1.75; un.push(() => { l.shadow.normalBias = nb; l.shadow.radius = sr; }); } });
    { const l = q.rim as THREE.DirectionalLight | undefined; if (l) { this.rim = l; l.color.setHex(0x9cc6ff); l.intensity = 1.9; } }
    if (f) { f.color.setRGB(.062, .118, .205); f.near = 26; f.far = 310; } r.toneMappingExposure = 1.22;
  }
  /** 灰盒换成正式模型 */
  private dress(w: Ch3World, fx: Ch3Fx) {
    const P = this.P, sh = P.sh, hide = () => { const m = new THREE.MeshBasicMaterial({ visible: false }); this.res.push(m); return m; }, H = hide(), off = (o: THREE.Object3D) => o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { m.material = H; m.castShadow = false; } });
    const put = (name: string, to: THREE.Object3D, p: V3 = [0, 0, 0], s = 1, ry = 0) => { const o = w.prop(name, 'wood'); if (!o) return null; o.position.set(...p); o.scale.setScalar(s); o.rotation.y = ry; to.add(o); return o; };
    // 灰盒地形、挡坎、塔、树影、星星、航线上的芦苇
    const ids = new Set([...WALK.map((r) => 'ch3_' + r.id), 'ch3_bed', 'ch3_campfire', 'ch3_tower', 'ch3_reeds', 'ch3_trees', 'ch3_stars', 'ch3_clump']); ids.delete('ch3_star_road');
    P.root.traverse((c) => { if (ids.has(c.name) || /^ch3_edge_/.test(c.name)) { if ((c as THREE.Mesh).isMesh) { (c as THREE.Mesh).material = H; c.castShadow = false; } else c.visible = false; } });
    for (const m of P.gray) if (m.position.x < 300 || m.parent !== P.root) { m.material = H; m.castShadow = false; } // 迷宫里的留着（在 600 米外）
    // 会动的道具
    put('pumpA', P.leaves.arm); put('pumpL', P.lantern.lid); P.leaves.hooks.forEach((h) => put('hookA', h)); P.leaves.planks.forEach((p) => put('plankL', p));
    off(P.boat.boat); put('boat3', P.boat.boat); for (const s of [1, -1]) { const h = new THREE.Group(); h.position.set(s * .99, .56, .70); h.rotation.order = 'YXZ'; put('oar3', h, [0, 0, 0], 1, s > 0 ? 0 : Math.PI); P.boat.boat.add(h); this.oars.push({ o: h, s }); } off(P.lantern.kit); put('kit3', P.lantern.kit); P.lampMesh.material = H; put('lanH', P.lampMesh);
    put('boat3', P.root, [TABLE[0], .985, TABLE[1]], .17, 1.2);
    P.leaves.leaves.forEach((L, i) => {
      L.m.material = H; put(['padA', 'padB', 'padC', 'padB', 'padA', 'padC', 'padB', 'padC'][i], L.m, [0, .055, 0], 1, i * 2.1 + (i % 3) * .7); { const o = L.m.children[L.m.children.length - 1], q = [1.05, .84, 1.0, .80, 1.06, .86, .96, .82][i]; o.scale.set(q, 1, q * [1, .93, 1.04, .96][i % 4]); o.rotation.x = [.03, -.045, .02, .05][i % 4]; o.rotation.z = [-.04, .03, .05, -.02][(i * 3) % 4]; } /* 大大小小、歪一点，不是一个模子 */ const g = new THREE.RingGeometry(.70, .84, 40), m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); g.rotateX(-Math.PI / 2); this.res.push(g, m);
      const o = new THREE.Mesh(g, m); o.position.y = .13; o.renderOrder = 6; L.m.add(o); this.rings.push({ m: o, mat: m, src: L.mat }); });
    P.tower.benchLamp.material = H; put('lan3', P.tower.benchLamp, [0, .165, 0], .95);
    // 三块星星木牌：木牌 + 照亮时才发光的星
    { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + Math.PI / 2, r = i % 2 ? .075 : .17; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const g = new THREE.ShapeGeometry(s); this.res.push(g);
      for (const b of P.tower.boards) { b.material = hide(); put('board3', b, [0, -.28, 0]); const m = new THREE.MeshBasicMaterial({ color: 0x6a5a34 }); this.res.push(m); const o = new THREE.Mesh(g, m); o.position.set(-.035, .02, 0); o.rotation.y = -Math.PI / 2; b.add(o); this.stars.push({ m: o, b }); } }
    // 实验桌的铜盆、水泵下的木桶：盛着水
    for (const [x, y, z, rr] of [[TABLE[0], .934, TABLE[1], .555], [PUMP[0], .255, PUMP[1] + 1.02, .235]]) { const g = new THREE.CircleGeometry(rr, 28); g.rotateX(-Math.PI / 2); this.res.push(g); const o = new THREE.Mesh(g, fx.basin); o.position.set(x, y, z); P.root.add(o); } fx.stream.position.set(PUMP[0], 0, PUMP[1]);
    // 灯塔上层的窗：点亮灯塔以后才亮（台词说的是「灯塔没有亮」）
    this.clasp = put('clasp', P.root, [-19.38, .085, 11.24]); if (this.clasp) { /* 扣子在一个小方洞里：深色的洞 + 一圈木框 */ const hg = new THREE.PlaneGeometry(.74, .50), hm = new THREE.MeshBasicMaterial({ color: 0x06090f }), fg = new THREE.BoxGeometry(1, .05, .055), fm = new THREE.MeshLambertMaterial({ color: 0x6a4526 }); hg.rotateX(-Math.PI / 2); this.res.push(hg, hm, fg, fm); const h = new THREE.Mesh(hg, hm); h.position.y = .012; this.clasp.add(h); for (const [x, z, l, r] of [[0, -.27, .84, 0], [0, .27, .84, 0], [-.39, 0, .50, Math.PI / 2], [.39, 0, .50, Math.PI / 2]]) { const f = new THREE.Mesh(fg, fm); f.position.set(x, .03, z); f.scale.x = l; f.rotation.y = r; this.clasp.add(f); } } this.windows = put('towerL', P.root, [TOWER[0], 0, TOWER[1]]); P.root.traverse((o) => { if (/tower3|towerL|lan3|lamp3|glass/.test(o.name)) this.towers.push(o); }); /* 灯塔的倒影另外画，不进环境倒影 */ { const g = w.geo('tower3'); if (g) fx.mirror(g, (w.woodMat as THREE.MeshLambertMaterial | null)?.map ?? null, [TOWER[0], 0, TOWER[1]]); }
    // 没捉的萤火虫：一颗颗小光点，不是白球
    { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!, gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,225,1)'); gr.addColorStop(.18, 'rgba(236,255,140,.95)'); gr.addColorStop(.45, 'rgba(170,230,70,.28)'); gr.addColorStop(1, 'rgba(120,200,40,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); this.res.push(t, m);
      for (const f of P.lantern.flies) for (const k of f.children) { (k as THREE.Mesh).material = H; const sp = new THREE.Sprite(m); sp.scale.setScalar(.34); k.add(sp); } }
    // 拦路绳：点亮提灯前、码头修好前
    { const d = put('gateD', P.root, [0, 0, 28]), l = put('gateL', P.root, [-20, .04, 11.98]); if (d) this.gates.push({ o: d, open: () => sh.gates.dark.open }); if (l) this.gates.push({ o: l, open: () => sh.gates.latch.open }); }
    // 湖灵、大鱼、星光路、光束
    off(P.tower.spirit); P.tower.spirit.add(fx.spirit()); off(P.boat.fish); { const f = fx.fish(); f.renderOrder = 10; P.boat.fish.add(f); }
    sh.starRoad.material = H; { const o = fx.starRoad(); o.position.copy(sh.starRoad.position).negate(); sh.starRoad.add(o); } const bulbG = new THREE.LatheGeometry([[0, -.13], [.045, -.12], [.075, -.05], [.068, .03], [.030, .11], [0, .15]].map(([x, y]) => new THREE.Vector2(x, y)), 14), glassG = new THREE.CylinderGeometry(.115, .135, .42, 16, 1, true), glassM = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: .16, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending });
    const dishG = new THREE.LatheGeometry(Array.from({ length: 9 }, (_, k) => new THREE.Vector2(.215 * k / 8 + .0001, .085 * (1 - (k / 8) ** 2) - .02)), 28), rimG = new THREE.TorusGeometry(.215, .014, 6, 30); rimG.rotateX(Math.PI / 2); rimG.translate(0, -.02, 0); this.res.push(bulbG, glassG, glassM, dishG, rimG);
    for (const l of P.tower.lamps) { l.beam.material = fx.beam(); l.beam.renderOrder = 11; l.beam.rotation.order = 'YXZ'; l.beam.rotation.x = .15; this.yaw0.push(l.beam.rotation.y); { /* 灯头：小小一颗亮灯芯、外面一截玻璃罩、背后一只铜的反光碗 */
        l.bulb.geometry = bulbG; l.bulb.scale.setScalar(1); const gl = new THREE.Mesh(glassG, glassM); gl.renderOrder = 10; l.bulb.add(gl); l.bowl.geometry = dishG; l.bowl.scale.setScalar(1); const m = l.bowl.material as THREE.MeshStandardMaterial; m.color.setHex(0xc98a3c); m.metalness = .35; m.roughness = .32; m.emissive.setHex(0xd08030); const rim = new THREE.Mesh(rimG, m); l.bowl.add(rim); } }
  }
  update(dt: number, t: number) {
    const w = this.world, fx = this.fx, P = this.P; if (!this.ready || !w || !fx) return; const inside = P.maze.inside, s = P.s; w.group.visible = fx.group.visible = !inside; P.lampMesh.visible = !inside; if (inside) P.night.lantern.intensity *= .30; P.sh.water.visible = !inside; { const l = this.life ??= ((window as any).__qhd.scene as THREE.Scene).getObjectByName('life') ?? null; if (l) { l.visible = !inside; const lv = l.getObjectByName('life_leaves'); if (lv) lv.visible = false; } this.nightSkin(); } if (inside) { this.hemi?.color.setHex(0x9db9ea); this.mazeShadow(); return; }
    w.lite = !!(window as any).__qhdLite || w.lite; w.update(dt, MOON, P.sh.water.position.y); fx.update(dt);
    const fl = 1 + Math.sin(t * 9.1) * .06 + Math.sin(t * 14.7 + 1) * .05 + Math.sin(t * 5.3) * .05; w.setLight(L3.fire, fl); fx.setFire(.64 + (fl - 1) * .8);
    this.carryLamp(dt, t); this.extras(dt, t); this.fireLight(t);
    { const h = P.lampMesh.position, n = s.flies.length; w.setLight(L3.hand, P.lampMesh.visible ? .5 + n * .2 : 0, [h.x, h.y - .28, h.z]); }
    { const b = P.boat.boat; b.updateMatrix(); this.v.set(0, 1.27, -2.40).applyMatrix4(b.matrix); w.setLight(L3.boat, 1, [this.v.x, this.v.y, this.v.z]); } // 光晕绑在灯芯上，船歪了也跟着
    P.tower.lamps.forEach((l) => { (l.bowl.material as THREE.MeshStandardMaterial).emissiveIntensity = l.on ? 1.1 : .05; { const m = l.bulb.material as THREE.MeshStandardMaterial, on = !!l.on; if (l.bulb.userData.on !== on) { l.bulb.userData.on = on; l.bulb.userData.c0 ??= m.color.getHex(); m.color.setHex(on ? l.bulb.userData.c0 : 0x3a3a40); for (const c of l.bulb.children) c.visible = on; (l.bowl.material as THREE.MeshStandardMaterial).color.setHex(on ? 0xc98a3c : 0x6e4a26); } } }); { const early = s.stage === 'lantern' ? .30 : 1, far = early < 1 ? .10 : ['maze', 'lamps', 'spirit', 'done'].includes(s.stage) ? 1 : .55; for (let i = 0; i < 10; i++) w.setLight(L3.poles + i, i === 5 ? early : i > 5 ? far : early * (i === 0 && early < 1 ? 1.5 : 1)); for (const i of [L3.pierR, L3.pierB, L3.plat]) w.setLight(i, early); } P.tower.lamps.forEach((l, i) => w.setLight(L3.lamp[i], l.on ? 1.15 : .02)); { const R = P.tower.relay, id = R ? Math.min(2, R.k) : -1, k = id >= 0 && !P.tower.lamps[id]?.on ? .55 + Math.sin(t * 6) * .25 : 0; if (k > 0) { const b = P.tower.lamps[id].bulb.position; this.tgt = [b.x, b.y, b.z, k]; } else this.tgt = null; } w.setLight(L3.top, s.stage === 'spirit' || s.stage === 'done' ? 1.1 : ['lamps'].includes(s.stage) ? .55 : .22); w.setLight(L3.glass, (.8 + Math.sin(t * .8) * .2) * (s.stage === 'lantern' ? .30 : 1)); L3.slamp.forEach((k, i) => w.setLight(k, s.side.lamps.includes(i) ? 1 + Math.sin(t * 7 + i * 2) * .05 : 0)); w.setLight(L3.wreck, .85 + Math.sin(t * 1.1) * .15);
    { const g = P.tower.spirit; w.setLight(L3.spirit, g.visible ? 1 : 0, [g.position.x, g.position.y + .3, g.position.z]); const c = s.stage === 'spirit' ? ((window as any).__qhd.camera as THREE.Camera).position : P.cam?.target, O = P.sh.world(0, 0, 0); if (c && g.visible) g.rotation.y = Math.atan2(c.x - O.x - g.position.x, c.z - O.z - g.position.z); }
    // 离领队 24 米以外的伙伴不投影子（反正在影子范围外），省一遍绘制
    if ((this.shT -= dt) <= 0) { this.shT = .5; const L = P.g.leader.pos; for (const a of Object.values(P.g.actors)) if (a.model) { const on = a === P.g.leader || a.pos.distanceTo(L) < 24; if (a.model.userData.ch3sh !== on) { a.model.userData.ch3sh = on; a.model.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.userData.cs0 ??= m.castShadow; m.castShadow = on && (m.userData.cs0 as boolean); } }); } } }
    // 湖灵过湖时，三盏灯的光束一路跟着照它
    { const g = P.tower.spirit, on = s.stage === 'spirit' && g.visible; let near = 0; P.tower.lamps.forEach((l, i) => { const b = l.beam, e = Math.min(1, dt * 7), u = (b.material as THREE.ShaderMaterial).uniforms?.uK; if (u) u.value += ((on ? (this.bn === i ? 1.25 : .28) : 1) - u.value) * Math.min(1, dt * 3); let y = this.yaw0[i], x = .15, k = 1; if (on) { const dx = g.position.x - b.position.x, dz = g.position.z - b.position.z, d = Math.hypot(dx, dz); y = Math.atan2(dx, dz); x = Math.atan2(b.position.y - g.position.y - .75, d); k = Math.max(.6, Math.min(2.8, (d + 1.2) / 12)); if (d < 26) near = 1; } let q = y - b.rotation.y; q = Math.atan2(Math.sin(q), Math.cos(q)); b.rotation.y += q * e; b.rotation.x += (x - b.rotation.x) * e; b.scale.z += (k - b.scale.z) * e; }); fx.hit.value += (near - fx.hit.value) * Math.min(1, dt * 2); }
    // 灯晕跟着灯走
    w.lights.forEach((l, i) => { const big = i === L3.fire ? 2.3 : i === L3.top ? 4.2 : i === L3.glass ? 7 : i === L3.spirit ? 3.6 : L3.lamp.includes(i) ? 1.7 : i === L3.hand ? .46 : i === L3.wreck ? 0 : .78, k = Math.min(1.6, l.k) * (i === L3.fire ? .17 : i === L3.glass ? .55 : i === L3.spirit ? .22 : i === L3.hand ? .72 : .50); if (i === L3.top && k < .3) { fx.halos.set(i, l.p, 3.8, [.46, .60, .86]); return; } /* 灯塔没亮时，玻璃灯室也映着一点月光 */ fx.halos.set(i, l.p, k > .02 ? big : 0, [l.c[0] * k, l.c[1] * k, l.c[2] * k]); });
    { const f = P.boat.fish; f.position.y += .08; { const R = P.boat.riding, b = P.boat.boat.position; if (!R || R.phase !== 'wait') { const dx = f.position.x - b.x, dz = f.position.z - b.z, d = Math.hypot(dx, dz) || 1; if (d < 5.7) { f.position.x = b.x + dx / d * 5.7; f.position.z = b.z + dz / d * 5.7; } } } /* 平时离船远一点，看得见全身 */ { const dx = f.position.x - 13, dz = f.position.z + 17, d = Math.hypot(dx, dz) || 1; if (d < 8.6) { f.position.x = 13 + dx / d * 8.6; f.position.z = -17 + dz / d * 8.6; } } /* 不钻进芦苇滩 */ fx.glowFish.position.set(f.position.x, P.sh.water.position.y + .02, f.position.z); fx.glowFish.scale.set(5.2, 1, 5.2); }
    { const R = P.boat.riding; this.rowT += dt * (R ? Math.max(-2.6, Math.min(2.8, R.v * 1.7)) : 0); const a = Math.sin(this.rowT), lift = Math.max(0, Math.cos(this.rowT)) * .20; for (const x of this.oars) { if (R) x.o.rotation.set(0, x.s * (-.18 + a * .42), x.s * (lift - .02)); else x.o.rotation.set(0, x.s * -1.36, x.s * .05); x.o.position.set(x.s * (R ? .99 : .70), R ? .60 : .66, R ? .70 : .30); } if (R) for (const id of Object.values(s.seats)) if (id) sit(P.g.actors[id]); if (R) { const tt = P.g.actors.tangtuan; for (const x of this.oars) { x.o.updateWorldMatrix(true, false); reach(tt, x.s > 0 ? 'Right' : 'Left', this.v.set(-x.s * .55, .09, 0).applyMatrix4(x.o.matrixWorld)); } } }
    for (const g of this.gates) g.o.visible = !g.open(); if (this.gates[1] && this.sq2 > .05) this.gates[1].o.visible = false; /* 镜头绕到前面看修扣子：拦路绳正好挡在人前，先收起来 */
    for (const x of this.stars) (x.m.material as THREE.MeshBasicMaterial).color.setHex(0x6a5a34).lerp(this.warm.setRGB(2.4, 1.7, .6), (x.b.material as unknown as { emissiveIntensity?: number }).emissiveIntensity ?? 0);
    for (const x of this.rings) { x.m.visible = x.src.emissiveIntensity > .6; if (x.m.visible) x.mat.color.copy(x.src.emissive).multiplyScalar(1.5 + Math.sin(t * 5) * .3); }
    if (this.hemi) { const p = P.local(); w.warmAt(p.x, p.z, this.warm); this.hemi.color.setHex(0x9db9ea); { const k = .55 / (1 + Math.max(this.warm.r, this.warm.g, this.warm.b) * .9); this.hemi.color.r += this.warm.r * k; this.hemi.color.g += this.warm.g * k; this.hemi.color.b += this.warm.b * k; } } // 人物走近灯，身上也暖起来
  }
  /** 每只鞋底下一小块实影：鞋踩在哪影子就在哪，抬脚时变淡 */
  private feet = new WeakMap<THREE.Object3D, THREE.Object3D[]>();
  private shoes(a: { model?: THREE.Object3D | null; yaw: number; def: { height: number } }, i: number, on: boolean, y: number, O: THREE.Vector3) {
    const fx = this.fx!, m = a.model; let f = m ? this.feet.get(m) : undefined; if (m && !f) { f = []; const F = f; m.traverse((o) => { if ((o as THREE.Bone).isBone && /(Left|Right)Foot$/.test(o.name)) F.push(o); }); this.feet.set(m, f); }
    for (let k = 0; k < 2; k++) { const b = on ? f?.[k] : undefined; if (!b) { fx.blobs.set(9 + i * 2 + k, [0, -9, 0], 0, [0, 0, 0]); continue; } const e = b.matrixWorld.elements, h = a.def.height, up = Math.max(0, e[13] - y - h * .075), s = h * .125; fx.blobs.set(9 + i * 2 + k, [e[12] + Math.sin(a.yaw) * h * .045 - O.x, y - O.y + .050, e[14] + Math.cos(a.yaw) * h * .045 - O.z], s, [Math.max(.15, .98 - up * 5), 0, 0]); }
  }
  private towers: THREE.Object3D[] = [];
  /** 人物的颜色压进夜色：偏冷、暗一成多，不再像贴上去的 */
  private tinted = new Map<THREE.MeshStandardMaterial, THREE.Color>();
  private nightSkin() { for (const a of Object.values(this.P.g.actors)) { const m = a.model; if (!m || m.userData.ch3tint) continue; m.userData.ch3tint = true; m.traverse((o) => { const q = (o as THREE.Mesh).material; for (const t of Array.isArray(q) ? q : q ? [q] : []) { const s = t as THREE.MeshStandardMaterial; if (s.color && !this.tinted.has(s)) { this.tinted.set(s, s.color.clone()); s.color.multiply(new THREE.Color(.58, .66, .84)); s.userData.ch3r = [s.roughness, s.metalness, s.envMapIntensity]; s.roughness = Math.max(.88, s.roughness); s.metalness = 0; s.envMapIntensity *= .45; moonRim(s); } } }); } }
  /** 脚下的影子、湖灵脚下的涟漪和小鱼、足球拖尾、水泵出水、两手握压杆 */
  private camAt = new THREE.Vector3(); private camO: THREE.Camera | null = null;
  private extras(dt: number, t: number) {
    { const c = (window as any).__qhd.camera as THREE.Camera; this.camAt.copy(c.position); this.camO = c; }
    const P = this.P, fx = this.fx!, O = P.sh.world(0, 0, 0), s = P.s, end = s.stage === 'spirit' || s.stage === 'done'; if (this.windows) this.windows.visible = end;
    let n = 0; for (const a of Object.values(P.g.actors)) { if (n > 7) break; const p = a.pos, cd = this.camAt.distanceTo(this.v.set(p.x, p.y + a.def.height * .7, p.z)); let near = a !== P.g.leader && cd < 2.1; if (a !== P.g.leader && !near && cd < 5.2 && this.camO) { /* 只剩半个头卡在画面边上的伙伴也先藏起来 */ this.v.project(this.camO); const m = a.root.visible ? 0 : .10; near = this.v.z > 1 || Math.abs(this.v.x) > .97 - m || this.v.y < -.80 + m; } if (near) (a as unknown as { occT: number }).occT = 1; else if (a === P.g.leader && !a.root.visible) { (a as unknown as { occT: number }).occT = 0; a.root.visible = true; } /* 刚换成领队的人马上出来 */ /* 用角色自己那套「挡镜头就藏」的开关，不和它打架 */ const on = a.root.visible && !near && !P.boat.riding; fx.blobs.set(n++, [p.x - O.x, p.y - O.y + .045, p.z - O.z], on ? .24 + a.def.height * .26 : 0, [.62, 0, 0]); this.shoes(a, n - 1, on, p.y, O); { const lz = p.z - O.z, wet = on && P.sh.starRoad.visible && lz < -64.05 && lz > -78; fx.steps.set(n - 1, [p.x - O.x, p.y - O.y + .06, lz], wet ? 1.05 : 0, [1, n * .37, 0]); } } for (; n < 8; n++) { fx.blobs.set(n, [0, -9, 0], 0, [0, 0, 0]); fx.blobs.set(9 + n * 2, [0, -9, 0], 0, [0, 0, 0]); fx.blobs.set(10 + n * 2, [0, -9, 0], 0, [0, 0, 0]); fx.steps.set(n, [0, -9, 0], 0, [0, 0, 0]); } { const m = P.lampMesh, on = m.visible && this.cw < .4 && !P.boat.riding; fx.blobs.set(8, [m.position.x, m.position.y - .385 * m.scale.x + .02, m.position.z], on ? .24 : 0, [.70, 0, 0]); }
    { const g = P.tower.spirit, v = g.visible; fx.pool.visible = v; const go = s.stage === 'spirit'; if (v) { g.scale.multiplyScalar(go ? 1.32 : 1.12); fx.pool.position.set(g.position.x, P.sh.water.position.y + .03, g.position.z); fx.pool.scale.setScalar(go ? 8.5 : 5.5); } fx.guide.visible = v && go; fx.home.value.set(g.position.x, P.sh.water.position.y + .06, g.position.z);
      { let bx = 0, bz = 0, bd = 1e9; P.tower.lamps.forEach((l, i) => { const dx = l.beam.position.x - g.position.x, dz = l.beam.position.z - g.position.z, d = Math.hypot(dx, dz); if (l.on && d < bd) { bd = d; bx = dx / d; bz = dz / d; this.bn = i; } }); const y = g.rotation.y, c = Math.cos(y), n = Math.sin(y); fx.lampDir.value.set(bx * c - bz * n, .35, bx * n + bz * c).normalize(); if (go && bd < 40) fx.trail.set(16, [g.position.x + bx * 1.9, g.position.y + 1.15, g.position.z + bz * 1.9], 1.7, [.26, .15, .05]); else fx.trail.set(16, [0, -9, 0], 0, [0, 0, 0]); { const q = this.tgt; if (q) fx.trail.set(17, [q[0], q[1], q[2]], .80, [.50 * q[3], .34 * q[3], .12 * q[3]]); else fx.trail.set(17, [0, -9, 0], 0, [0, 0, 0]); } }
      { const on = s.stage === 'latch', k = .55 + Math.sin(t * 3.4) * .18; fx.trail.set(18, [-19.38, .26, 11.24], on ? .36 : 0, [.72 * k, .42 * k, .12 * k]); if (this.clasp) this.clasp.visible = ['lantern', 'meet', 'leaf', 'latch'].includes(s.stage); } }
    { const b = P.ball, on = !!P.tower.relay && b.mode === 'fly' || b.mode === 'fly' && s.stage === 'lamps', h = this.hist; if (on) { h.unshift(b.pos.x, b.pos.y, b.pos.z); if (h.length > 48) h.length = 48; } else if (h.length) h.length = Math.max(0, h.length - 6); for (let i = 0; i < 16; i++) { const k = 1 - i / 16, q = i * 3; if (q + 2 < h.length) fx.trail.set(i, [h[q], h[q + 1], h[q + 2]], (i ? .30 : .52) * (.35 + .65 * k), [1.7 * k * k, 1.05 * k * k, .32 * k * k]); else fx.trail.set(i, [0, -9, 0], 0, [0, 0, 0]); } }
    { let on = 0; const arm = P.leaves.arm; for (const [id, p] of P.posts) if (p.inter === 'pump') { const a = P.g.actors[id]; if (!a.model || P.dist(p.at, a) > .6) continue; on = 1; arm.updateWorldMatrix(true, false); gripBar(a, this.v.set(Math.sign(p.at[0] - PUMP[0]) * 1.52, .03, 0).applyMatrix4(arm.matrixWorld), .17); } { /* 甲寻蹲着两手按住晃动的板子；甲溯按住 E 修的时候蹲到扣子旁边 */
      const p = P.posts.get('jiaxun'), a = P.g.actors.jiaxun, b = P.g.actors.jiashuo, hold = s.stage === 'latch' && p?.inter === 'brace_plank' && a?.model && P.dist(p.at, a) < .5, fixing = hold && P.g.active === 'jiashuo' && b?.model && P.dist([-19.4, 10.8], b) < 1.2 && P.g.input.down('KeyE');
      this.sq1 += ((hold ? 1 : 0) - this.sq1) * Math.min(1, dt * 6); this.sq2 += ((fixing ? 1 : 0) - this.sq2) * Math.min(1, dt * 7);
      if (a?.model && this.sq1 > .03) { const k = this.sq1; squat(a, a.def.height * .29 * k, 1.05 * k, .16, .95); if (k > .5) gripBar(a, this.v.set(p ? p.at[0] + .06 : -20.5, .045, 11.42).add(O), .17); }
      if (b?.model && this.sq2 > .03) { const k = this.sq2; squat(b, b.def.height * .27 * k, 1.0 * k, .22, .70); if (k > .5) gripBar(b, this.v.set(-19.38, .12 + Math.sin(t * 9) * .015, 11.22).add(O), .10); } }
    fx.pump.value += (on - fx.pump.value) * Math.min(1, dt * 3); fx.stream.visible = fx.pump.value > .06; }
  }
  /** 迷宫里：甲溯脚下也有影子；箭头不再是荧光绿 */
  private mzs: THREE.Mesh | null = null;
  private mazeShadow() {
    const P = this.P, a = P.g.actors.jiashuo; if (!this.mzs) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!, g = x.createRadialGradient(32, 32, 2, 32, 32, 32); g.addColorStop(0, 'rgba(6,4,10,.85)'); g.addColorStop(.45, 'rgba(6,4,10,.50)'); g.addColorStop(1, 'rgba(6,4,10,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c), m = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }), pg = new THREE.PlaneGeometry(1.05, .95); pg.rotateX(-Math.PI / 2); this.res.push(t, m, pg); this.mzs = new THREE.Mesh(pg, m); this.mzs.renderOrder = 2; P.root.add(this.mzs);
    }
    const p = P.local(a); this.mzs.position.set(p.x, .012, p.z - .02);
  }
  /** 营地的火光照到人身上：提灯点亮以前，用同一盏点光放在营火上 */
  private fireLight(t: number) { const P = this.P, L = P.night.lantern; L.intensity *= .80; if (P.s.stage === 'latch') L.intensity *= .45 * (1 - .74 * this.sq1); const p = P.local(), d = Math.hypot(p.x - CAMPFIRE[0], p.z - CAMPFIRE[1]); if (P.s.flies.length >= 3 || P.s.stage !== 'lantern' || d > 11) { L.distance = 9; L.color.setHex(0xffc774); return; } L.position.set(CAMPFIRE[0] - .3, 1.35, CAMPFIRE[1] - .2); L.color.setHex(0xffa04a); L.distance = 15; L.intensity = 19 + Math.sin(t * 9.1) * 1.6 + Math.sin(t * 14.7) * 1.1; }
  /** 手里的灯：右手提着，走路时像钟摆一样轻轻晃；两只手都要用（压泵、顶板子、伸手指挥）时挂到腰边；坐船时放在脚边的舱板上 */
  private v2 = new THREE.Vector3(); private cw = 0; private cwho: Actor | null = null; private sw = 0; private swv = 0; private cv = { x: 0, z: 0, s: 0 };
  private carryLamp(dt: number, t: number) {
    const P = this.P, L = P.g.leader, m = P.lampMesh, O = P.sh.world(0, 0, 0); if (!m.visible) return; if (this.cwho !== L) { this.cwho = L; this.cw = 1; this.cv.x = L.pos.x; this.cv.z = L.pos.z; }
    if (P.boat.riding) { const b = P.boat.boat; b.updateMatrix(); this.v.set(-.34, .345, -.62).applyMatrix4(b.matrix); m.position.copy(this.v); m.rotation.set(0, b.rotation.y + .4, b.rotation.z, 'YXZ'); this.cw = 0; return; }
    const I = L.inter, both = L.pose === 'push' || (!!I && I.f > .1) || (!!L.oneShot && L.oneShot.name !== 'cheer') || !!L.cmd?.on || this.sq2 > .05; this.cw += ((both ? 0 : 1) - this.cw) * Math.min(1, dt * 7); const w = this.cw * this.cw * (3 - 2 * this.cw);
    const vx = (L.pos.x - this.cv.x) / Math.max(dt, 1e-3), vz = (L.pos.z - this.cv.z) / Math.max(dt, 1e-3), sp = Math.min(6, vx * Math.sin(L.yaw) + vz * Math.cos(L.yaw)), acc = Math.max(-12, Math.min(12, (sp - this.cv.s) / Math.max(dt, 1e-3))); this.cv.x = L.pos.x; this.cv.z = L.pos.z; this.cv.s += (sp - this.cv.s) * Math.min(1, dt * 10);
    { const h = Math.min(dt, .05); this.swv += (-34 * this.sw - 2.6 * this.swv + acc * .55 + (sp > .5 ? Math.sin(t * (sp > 3 ? 11 : 7.4)) * (sp > 3 ? 5.5 : 2.8) : 0)) * h; this.sw = Math.max(-.7, Math.min(.7, this.sw + this.swv * h)); }
    const hip = belt(L, this.v2), k = m.scale.x; if (w < .999 && Math.abs(sp) < .4) hip.set(L.pos.x - Math.cos(L.yaw) * .58 + Math.sin(L.yaw) * .16, L.pos.y + .392 * k, L.pos.z + Math.sin(L.yaw) * .58 + Math.cos(L.yaw) * .16); /* 站着干活：灯放在脚边地上 */ const ok = w > .02 && carry(L, w, sp > .5 ? Math.sin(t * (sp > 3 ? 22 : 14.8)) : Math.sin(t * 1.6) * .4, this.v); if (ok) hip.lerp(this.v, w);
    m.scale.setScalar(Math.max(.74, Math.min(1.04, L.def.height / 1.42)));
    m.position.set(hip.x - O.x, hip.y - O.y, hip.z - O.z); m.rotation.set(this.sw * w, L.yaw + (1 - w) * .6, 0, 'YXZ');
  }
  dispose() { this.dead = true; for (const [m, c] of this.tinted) { m.color.copy(c); const q = m.userData.ch3r as number[] | undefined; if (q) { [m.roughness, m.metalness, m.envMapIntensity] = q; delete m.userData.ch3r; } unRim(m); } this.tinted.clear(); for (const a of Object.values(this.P.g.actors)) if (a.model) delete a.model.userData.ch3tint; for (const a of Object.values(this.P.g.actors)) a.root.visible = true; for (const a of Object.values(this.P.g.actors)) a.model?.traverse((o) => { if (o.userData.cs0 !== undefined) { (o as THREE.Mesh).castShadow = o.userData.cs0 as boolean; delete o.userData.cs0; } delete o.userData.ch3sh; }); if (this.life) this.life.visible = true; this.cover(false); for (const f of this.un.reverse()) f(); this.un = []; if (!this.job) { this.fx?.dispose(); this.world?.dispose(); } this.world = this.fx = null; for (const r of this.res) r.dispose(); this.res = []; }
}

