// 第五章正式美术：把环境装进来，灰盒的地面、树篱、方块道具换成正式模型。只管外观：碰撞、坐标、流程一律不动。网址带 ?ch5art=0（或没有素材）时就是原来的灰盒。
import * as THREE from 'three';
import { HeroSprout } from './hero_sprout';
import { veil } from '../ui2/chapter_ui';
import type { Ch5Play } from './chapter5_play';
import { Ch5World } from './ch5_world';
import type { KitMat } from './ch5_kit';
import type { Beast } from './ch5_beast';
import { floorY } from './ch5_layout';
import { petalGeo } from './ch5_petals';
import { Kick } from './ch5_kick';
import { Mirror } from './ch5_mirror';
import { Hold } from './ch5_hold';
import { Flute } from './ch5_flute';
import { dressSide } from './ch5_side_art';

/** 太阳：从左后方照过来，人的脸亮、花瓣边上透光 */
const SUN5: [number, number, number] = [-25, 23, 9], SUN = new THREE.Vector3(...SUN5).normalize(); const UP5 = new THREE.Vector3(0, 1, 0);
const ONE = new THREE.Vector3(1, 1, 1);
const beamMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 } },
  vertexShader: 'varying vec3 vN, vV, vP; void main() { vec4 w = modelMatrix * vec4(position, 1.); vP = position; vN = normalize(mat3(modelMatrix) * vec3(normal.xy, 0.)); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `varying vec3 vN, vV, vP; uniform float uT; float h5(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() { float f = abs(dot(normalize(vN), normalize(vV))), core = pow(f, 5.), halo = f * f; float z = vP.z, a = atan(vP.y, vP.x); // 中间亮、两边柔柔地化开；里面一颗颗小光点顺着光往前跑
  vec2 q = vec2(z * 46. - uT * 1.1, a * 2.2), i = floor(q), r = fract(q) - .5; float n = h5(i), dt = smoothstep(.16, .0, length((r - (vec2(h5(i + 7.), h5(i + 3.)) - .5) * .5) * vec2(1., .45))) * step(.62, n) * (.5 + .5 * sin(uT * 3. + n * 40.));
  float k = (.07 * halo + .20 * core) * (.70 + .30 * sin(z * 30. - uT * 2.4)) + dt * 1.25 * halo; /* 主要靠一颗颗跑动的光点，不再是一条硬线 */ k *= smoothstep(0., .012, z) * smoothstep(1., .985, z); gl_FragColor = vec4(mix(vec3(1.0, .56, .12), vec3(1.0, .80, .36), core) * k, k); }` });
const SOLE: Record<string, number> = { hanhan: .012, jiashuo: .012, jiaxun: .020 };
export class Ch5Art {
  static start(P: Ch5Play): Ch5Art | null {
    const q = new URLSearchParams(location.search), base = q.get('ch5art') ?? (window as any).__DEFAULT_MODELS?.ch5art; if (!base || base === '0' || q.has('gray')) return null;
    const a = new Ch5Art(P, base); void a.load(); return a;
  }
  private odd = false; ready = false; world: Ch5World | null = null; private dead = false; private veil: HTMLElement | null = null; private veilT = 0; private un: (() => void)[] = []; private res: { dispose(): void }[] = [];
  constructor(private P: Ch5Play, private base: string) {}
  private own<T extends { dispose(): void }>(x: T): T { this.res.push(x); return x; }
  private cover(on: boolean) {
    if (on) { this.veil = veil('ch5veil', '樱花林正在醒来……', 'house'); this.veilT = window.setTimeout(() => this.cover(false), 180000); }
    else if (this.veil) { clearTimeout(this.veilT); const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  private async load() {
    const P = this.P, sh = P.sh, Q = (window as any).__qhd; this.cover(true); const w = this.world = new Ch5World(this.base, { origin: sh.world(0, 0, 0), water: sh.water });
    try {
      if (!(await w.load()) || this.dead) { w.dispose(); return; } w.sak.bloom.set(sh.blooms); this.look();
      try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, Q.scene).catch(() => 0); void job.then(() => { if (this.dead) w.dispose(); }); R.setRenderTarget(rt); await Promise.race([job, new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
      if (this.dead) return;
      w.attachWater(); P.root.add(w.group);
      (window as any).__qhdPreRender = (c: THREE.PerspectiveCamera) => { if (!w.group.visible) return; const q = (window as any).__qhd; if (this.ready && q.sun?.shadow) { const s = q.sun.shadow; s.autoUpdate = false; if (this.odd = !this.odd) s.needsUpdate = true; } /* 影子隔一帧重画一次：影子占一到三成的时间，差 1/60 秒看不出来 */ if (this.ready && (q.sun as THREE.DirectionalLight | undefined)?.shadow.map) w.reflectStep(q.renderer, q.scene, [...Object.values(P.g.actors).map((a) => a.root), sh.lakeP]); if (this.ready) { this.thin(c); this.carry(); this.pipe(); this.lids(); } if (this.ready) this.mir?.shoot(q.renderer, q.scene, c, P.O); w.cull(c); }; this.un.push(() => { (window as any).__qhdPreRender = undefined; const s = (window as any).__qhd?.sun?.shadow; if (s) s.autoUpdate = true; });
      this.dress(); const X = (n: string) => P.root.getObjectByName(n) ?? null; this.mir = new Mirror(w, ['k5_st_glade', 'k5_st_lake', 'k5_st_tree', 'k5_mhead', 'k5_bpipeL', 'k5_bpipeR'].map(X)); await this.people(); if (this.dead) return; { const g = window as any, nr = g.__qhdNoRender; g.__qhdNoRender = true; /* 遮罩盖着，先不画，省下来的时间拿去预热 */ try { await this.warm(); } finally { if (g.__qhdNoRender === true) g.__qhdNoRender = nr; } } if (this.dead) return; this.ready = true;
    } catch (e) { console.error('第五章美术加载失败，先用灰盒', e); w.dispose(); this.world = null; }
    this.cover(false);
  }
  /** 遮罩还盖着的时候，把着色器、贴图、网格全部备好（连影子用的）。以前是遮罩一拉开、那一帧里现场准备：编 20 个着色器、传 185 MB，画面会顿一大下 */
  private async warm() {
    const P = this.P, Q = (window as any).__qhd, R = Q.renderer as THREE.WebGLRenderer, S = Q.scene as THREE.Scene, cam = Q.camera as THREE.PerspectiveCamera, sun = Q.sun as THREE.DirectionalLight, next = () => new Promise((ok) => setTimeout(ok, 0)), t0 = performance.now(), old = R.getRenderTarget();
    try {
      // 1. 着色器：交给浏览器在后台编；最多等 8 秒
      R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(S, cam).catch(() => 0); R.setRenderTarget(old); await Promise.race([job, new Promise((ok) => setTimeout(ok, 8000))]); if (this.dead) return;
      // 2. 贴图：四张一组地传
      const T = new Set<THREE.Texture>(); S.traverse((o) => { const m = (o as THREE.Mesh).material; for (const k of Array.isArray(m) ? m : m ? [m] : []) for (const v of Object.values(k)) if ((v as THREE.Texture)?.isTexture && ((v as THREE.Texture).image || (v as THREE.CompressedTexture).mipmaps?.length)) T.add(v as THREE.Texture); });
      let n = 0; for (const t of T) { if (!(R.properties.get(t) as { __webglTexture?: unknown }).__webglTexture) { R.initTexture(t); if (++n % 4 === 0) { await next(); if (this.dead) return; } } }
      // 3. 在一张很小的画布上把每样东西都画一次：网格上传、影子用的着色器也编好。本来就藏着的零件（图层关掉的）不碰；不管成不成，最后一定还原，不然会有人缺胳膊少腿
      const rt = this.own(new THREE.WebGLRenderTarget(32, 32, { type: THREE.HalfFloatType, samples: Q.composer?.readBuffer?.samples ?? 0 })), L: { o: THREE.Object3D; f: boolean; m: number }[] = [], parts = 6; for (const r of [P.root, ...Object.values(P.g.actors).map((a) => a.root)]) r.traverse((o) => { if (((o as THREE.Mesh).isMesh || (o as THREE.Sprite).isSprite) && o.layers.mask & 1) L.push({ o, f: o.frustumCulled, m: o.layers.mask }); });
      const life = S.getObjectByName('life'), lv = life?.visible ?? false; // 第一章那群蝴蝶不归这一章管，画它会报错
      const V: { o: THREE.Object3D; v: boolean; n: number }[] = []; P.root.traverse((o) => { V.push({ o, v: o.visible, n: (o as THREE.InstancedMesh).count ?? -1 }); }); // 现在还没轮到出场的（光带、还没入镜的树）也一起备好
      for (let k = 0; k < parts; k++) {
        try { if (life) life.visible = false; for (const q of V) { q.o.visible = true; if (q.n === 0) (q.o as THREE.InstancedMesh).count = 1; } L.forEach((q, i) => { q.o.frustumCulled = i % parts !== k; q.o.layers.mask = i % parts === k ? 1 : 0; }); if (sun?.shadow) sun.shadow.needsUpdate = true; R.setRenderTarget(rt); R.render(S, cam); } catch (e) { console.warn('第五章预热：有一样东西没备好', e); }
        finally { for (const q of L) { q.o.frustumCulled = q.f; q.o.layers.mask = q.m; } for (const q of V) { q.o.visible = q.v; if (q.n === 0) (q.o as THREE.InstancedMesh).count = 0; } if (life) life.visible = lv; R.setRenderTarget(old); }
        await next(); if (this.dead) return;
      }
    } catch (e) { console.warn('第五章预热没做完，边玩边准备', e); R.setRenderTarget(old); }
    (window as any).__qhd.ch5warm = Math.round(performance.now() - t0);
  }
  /** 等八位伙伴的模型都套好（最多 12 秒），遮罩拉开时不会先看见灰盒小人 */
  private async people() { const D = (window as any).__DEFAULT_MODELS as Record<string, string> | undefined, A = this.P.g.actors, t0 = performance.now(); while (!this.dead && performance.now() - t0 < 12000 && Object.entries(A).some(([id, a]) => D?.[id] && !a.model)) await new Promise((ok) => setTimeout(ok, 120)); }
  /** 春天上午的光：在 ch5_look.ts 的基础上再调（离开本章时先还原这里，再还原那边） */
  private sunL: THREE.DirectionalLight | null = null;
  private look() {
    const q = (window as any).__qhd, sc = q.scene as THREE.Scene, r = q.renderer as THREE.WebGLRenderer, un = this.un, L = this.P.look5;
    const so = q.sunOff, ex = r.toneMappingExposure; q.sunOff = SUN5.slice(); r.toneMappingExposure = 1.06; un.push(() => { (window as any).__qhd.sunOff = so; r.toneMappingExposure = ex; });
    L.sky.setRGB(.76, .78, .86); L.mistC.setRGB(.86, .765, .825); L.clear = [60, 430];
    for (const ps of q.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.5; b.strength = .16; un.push(() => { b.threshold = a; b.strength = c; }); }
    for (const ps of q.composer?.passes ?? []) { const u = (ps as { uniforms?: Record<string, { value: any }> }).uniforms; if (!u?.uVig || !u.warmDark) continue; const k = ['uFx', 'sat', 'uContrast', 'uVig'].filter((n) => u[n]).map((n) => [n, u[n].value] as const), a = u.warmDark.value.clone(), b = u.gold.value.clone(); if (u.uFx) u.uFx.value = 1; u.sat.value = 1.06; u.uContrast.value = 1.03; u.uVig.value = .88; u.warmDark.value.set(.002, -.004, .010); u.gold.value.set(1.02, 1.005, .985); un.push(() => { for (const [n, v] of k) u[n].value = v; u.warmDark.value.copy(a); u.gold.value.copy(b); }); }
    (window as any).__qhdMsaa = true; /* 多重采样：花、草、栏杆的边不起锯齿。帧数连续 3 秒低于 45，main.ts 会自己关掉 */ un.push(() => { (window as any).__qhdMsaa = false; });
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as THREE.HemisphereLight; if (!(l as unknown as THREE.Light).isLight) return; const c0 = l.color.clone(), k0 = l.intensity; un.push(() => { l.color.copy(c0); l.intensity = k0; });
      if (h.isHemisphereLight) { const g0 = h.groundColor.clone(); h.color.setHex(0xe8ecfa); h.groundColor.setHex(0xb09a94); h.intensity = 1.15; un.push(() => h.groundColor.copy(g0)); }
      else if (l.isDirectionalLight && l.castShadow) { const nb = l.shadow.normalBias, sr = l.shadow.radius, si = l.shadow.intensity; this.sunL = l; l.shadow.intensity = .77; /* 树荫里也留一点太阳的暖色，不死黑 */ l.shadow.normalBias = .05; l.shadow.radius = 1.9; l.color.setHex(0xffe1ae); l.intensity = 3.15; un.push(() => { l.shadow.normalBias = nb; l.shadow.radius = sr; l.shadow.intensity = si; }); } });
  }
  private track: { k: KitMat; f: () => number }[] = []; private furs: { b: Beast; body: THREE.InstancedMesh; ear: THREE.InstancedMesh; hand: THREE.InstancedMesh; F: KitMat; E: KitMat; H: KitMat; paws: THREE.Mesh[]; eye: THREE.Mesh }[] = [];
  /** 灰盒换成正式模型：灰盒零件变透明，正式模型挂在原来的位置上，跟着原来的动作走 */
  private dress() {
    const P = this.P, sh = P.sh, R = P.root, K = this.world!.kit!, H = this.own(new THREE.MeshBasicMaterial({ visible: false })); sh.art = true; sh.rate = .30;
    const hide = (o: THREE.Object3D) => { const m = o as THREE.Mesh; if (m.isMesh) { m.material = H; m.castShadow = false; } }, off = (o: THREE.Object3D) => o.traverse(hide);
    const put = (n: string, to: THREE.Object3D = R, k?: KitMat, shadow = true) => { const o = K.mesh(n, k, shadow); if (o) to.add(o); return o; };
    /** 会亮的：跟着灰盒那份材质的亮度走 */ const lit = (c: [number, number, number], m: THREE.MeshStandardMaterial, g = 1) => { const k = K.mat(); k.glow.set(c[0], c[1], c[2], 0); this.track.push({ k, f: () => m.emissiveIntensity * g }); return k; }, WARM: [number, number, number] = [1, .70, .36], BAM: [number, number, number] = [.55, .75, .25];
    const ids = new Set(['ch5_land', 'ch5_ground', 'ch5_trunks', 'ch5_crowns', 'ch5_big_trunk', 'ch5_weeping', 'ch5_stills', 'ch5_baked']); R.traverse((o) => { if (ids.has(o.name) && o.parent?.name !== 'ch5_ball') hide(o); });
    for (const n of ['path', 'mist', 'glade', 'lake', 'tree', 'hana', 'sroot', 'sleaf', 'snest', 'sstump']) { const o = put('st_' + n); if (o) { const b = o.geometry.boundingSphere!; this.statics.push({ o, c: b.center.clone().add(P.O), r: b.radius }); } } { const o = put('hana1'); if (o) { const b = o.geometry.boundingSphere!; this.statics.push({ o, c: b.center.clone().add(P.O), r: 4, far: 22 }); } } /* 赏花席桌上的小东西：远了不画 */
    // 风铃、小灯
    const any = (x: unknown) => x as Record<string, any>; for (const b of any(P.bells).g as { all: THREE.Group; swing: THREE.Group; lamp: THREE.MeshStandardMaterial }[]) { const l = b.all.children.find((o) => (o as THREE.Mesh).material === b.lamp)!; off(b.swing); put('furin', b.swing); const g = put('furinG', b.swing, this.glass ??= K.mat({ glass: true }), false); if (g) g.renderOrder = 9; const k = lit(WARM, b.lamp); this.lampAt.push({ x: b.all.position.x, z: b.all.position.z, f: () => b.lamp.emissiveIntensity * .5 }); hide(l); put('bpaper', l, k); }
    (any(P.gate).leaf as THREE.Group[]).forEach((g, i) => put(i ? 'gleafR' : 'gleafL', g));
    // 三根音管、青苔路、掉在地上的竹管
    { const Q = any(P.pipes); ['leaf', 'moon', 'star'].forEach((id, i) => { const q = Q.pipe[id], k = lit(BAM, q.m, .6); q.g.children.forEach((c: THREE.Object3D) => { if (c !== q.lid) hide(c); }); { const p5 = put('pipe' + i, q.g, k); if (p5) p5.castShadow = false; } if (q.lid) { hide(q.lid); put('lidleaf', q.lid); } }); off(Q.moss); const m = K.mat(); m.glow.set(.35, .6, .12, .16); put('mossrow', Q.moss, m, false); put('pipeG', Q.ground); }
    // 石琴
    { const g = P.harp.g, M = any(P.harp).m as THREE.MeshStandardMaterial[]; put('hstand', g); M.forEach((m, i) => { const o = g.children.find((c) => (c as THREE.Mesh).material === m)!; const k = lit([m.emissive.r, m.emissive.g, m.emissive.b], m, .9); hide(o); put('hst' + i, o, k); }); }
    // 湖上的灯、镜子、镜片、树根桥、漂着的花瓣
    { const Q = any(P.path); (Q.lamps as { m: THREE.MeshStandardMaterial; lid: THREE.Mesh | null }[]).forEach((l, i) => { let o: THREE.Mesh | null = null; R.traverse((c) => { if ((c as THREE.Mesh).material === l.m) o = c as THREE.Mesh; }); if (!o) return; const g = (o as THREE.Mesh).parent!; hide(o); this.lampAt.push({ x: g.position.x, z: g.position.z, f: () => l.m.emissiveIntensity * .7 }); const p = put('lpaper', g, lit(WARM, l.m)); if (p) p.rotation.y = .2 * i; if (l.lid) { hide(l.lid); put('lwrap', l.lid); } });
      const head = R.getObjectByName('head'); if (head) put('mhead', head); (Q.glass as THREE.Mesh[]).forEach((g, i) => { hide(g); const o = put('mgl' + i, g, undefined, false); if (o) o.position.copy(g.position).negate(); }); (Q.shards as THREE.Mesh[]).forEach((g, i) => { const k = K.mat(); k.glow.set(1, 1, 1, .35); hide(g); const o = put('shard' + i, g, k, false); if (o) o.scale.set(1 / 1.2, 1 / .35, 1 / .8); });
      for (const b of [Q.beamA, Q.beamB] as THREE.Mesh[]) { b.material = this.beam ??= this.own(beamMat()); b.renderOrder = 11; b.geometry.scale(1.35, 1.35, 1); }
      sh.roots.forEach((g, k) => { off(g); put('rb' + k, g); }); const pg = this.own(petalGeo(.085)); sh.lakeP.geometry = pg; }
    // 小鼓、巨树下的音管、刻字石、花铃、小苗、树枝桥
    { const Q = any(P.isle); put('kdrum', P.isle.drum); hide(Q.skin); const k = put('kskin', Q.skin); if (k) k.scale.set(1, 1, 1); }
    { const Q = any(P.tree); (Q.pm as THREE.MeshStandardMaterial[]).forEach((m, i) => { const g = Q.pipes[i] as THREE.Group, k = lit(BAM, m, .6); off(g); put(i ? 'bpipeR' : 'bpipeL', g, k); }); { let o: THREE.Mesh | null = null; R.traverse((c) => { if ((c as THREE.Mesh).material === Q.stoneM) o = c as THREE.Mesh; }); if (o) { const k = lit([1, .74, .28], Q.stoneM, 2.4); hide(o); put('nstone', o, k); } } off(Q.chime); { const k = K.mat(); k.glow.set(1, .5, .68, .30); put('hchime', Q.chime, k)?.scale.setScalar(1.5); } off(Q.sprout); void HeroSprout.load('young', { origin: 'mid' }).then((s5) => { if (this.dead) { s5.dispose(); return; } this.pot5 = s5; s5.set(this.P.s.sung ? 4 : 3, true); Q.sprout.add(s5.g); this.un.push(() => s5.dispose()); }, (e) => console.warn('小苗没读到', e)); /* 旅行幼苗：通用精修 */ }
    off(sh.exitG); put('exitbr', sh.exitG); dressSide(P.side, { K, hide, off, put, lit });
    // 鼓肚兽：一层层的绒毛；睡着时眼睛是两道弯弯的线；耳朵越听越红
    for (const b of P.beasts) { const B = any(b), body = B.body as THREE.Group, big = b.size > 1.2, F = K.mat({ fur: 1 }), E = K.mat({ fur: 2 }), H2 = K.mat({ fur: 2 }); E.glow.set(.62, .10, .05, 0); if (big) for (const k of [F, E, H2]) k.mul.setRGB(.80, .72, .70); off(body);
      const m = K.fur('bbody', F)!, e = K.fur('bear', E, 9, true)!, h = K.fur('bpaw', H2, 9, true)!; body.add(m, h); B.earG.add(e); b.ears = [new THREE.Object3D(), new THREE.Object3D()]; /* 两只耳朵一次画完：这两个只记位置 */ this.furs.push({ b, body: m, ear: e, hand: h, F, E, H: H2, paws: B.paws, eye: B.eyes[0] }); }
    R.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && (m.geometry.name === 'tiny5' || (m.geometry.type === 'CircleGeometry' && (m.geometry as THREE.CircleGeometry).parameters.segments === 5))) this.tiny.push({ o: m }); });
    for (const l of this.lampAt) this.base5.push([l.x, l.z, 1.15]); { const d = P.isle.drum.position; this.base5.push([d.x, d.z, 1.5], [d.x, d.z, 1.1]); } this.base5.push([-10.6, -83.2, 3.1], [-10.6, -83.2, 2.7], [-18.6, -5.6, 1.7], [-18.6, -5.6, 1.3], [-6.9, -81, 1.3]); /* 支线的窝、叶子堆、圆木片 */
    this.halo(); this.blobs(); { const k = this.kick = new Kick(this.P, this.world!.sak); this.own({ dispose: () => k.dispose() }); } this.own({ dispose: () => { for (const [id, a] of Object.entries(this.P.g.actors)) { const md = a.root.getObjectByName('model_' + id); if (md && md.position.y < 0 && md.position.y > -.04) md.position.y = 0; } } });
  }
  private halos: { s: THREE.Sprite; f: () => number }[] = [];
  /** 雾里的灯：一圈暖光晕开，雾越浓越明显，晴了就没有 */
  private halo() {
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d')!, g = c.createRadialGradient(64, 64, 1, 64, 64, 63); g.addColorStop(0, 'rgba(255,214,150,.95)'); g.addColorStop(.12, 'rgba(255,196,130,.55)'); g.addColorStop(.42, 'rgba(255,176,130,.20)'); g.addColorStop(1, 'rgba(255,160,140,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); const t = this.own(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace;
    for (const b of (this.P.bells as unknown as { g: { all: THREE.Group; lamp: THREE.MeshStandardMaterial }[] }).g) { const l = b.all.children.find((o) => o.children.some((c) => c.name === 'k5_bpaper'))!, m = this.own(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0 })), s = new THREE.Sprite(m); s.position.copy(b.all.position).add(l.position); s.scale.setScalar(6.5); s.renderOrder = 10; s.visible = false; s.raycast = () => {}; this.P.root.add(s); this.halos.push({ s, f: () => .30 + Math.min(1, b.lamp.emissiveIntensity) * .5 }); }
  }
  private beam: THREE.ShaderMaterial | null = null; private m4 = new THREE.Matrix4(); private q4 = new THREE.Quaternion(); private e4 = new THREE.Euler(); private lampAt: { x: number; z: number; f: () => number }[] = []; private mir: Mirror | null = null; private glass: KitMat | null = null; private foot: THREE.InstancedMesh | null = null; private legs: THREE.InstancedMesh | null = null;
  /** 每个人、小兽和足球脚下一小团影子：站在树荫里也看得出踩在地上 */
  private blobs() {
    const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d')!, g = c.createRadialGradient(32, 32, 2, 32, 32, 31); c.fillStyle = '#fff'; c.fillRect(0, 0, 64, 64); g.addColorStop(0, 'rgb(146,144,150)'); g.addColorStop(.35, 'rgb(180,177,183)'); g.addColorStop(.7, 'rgb(243,241,243)'); g.addColorStop(1, 'rgb(255,255,255)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64); const cv2 = document.createElement('canvas'); cv2.width = cv2.height = 64; const c2 = cv2.getContext('2d')!, g2 = c2.createRadialGradient(32, 32, 2, 32, 32, 31); g2.addColorStop(0, 'rgb(190,186,190)'); g2.addColorStop(.6, 'rgb(229,226,229)'); g2.addColorStop(1, 'rgb(255,255,255)'); c2.fillStyle = '#fff'; c2.fillRect(0, 0, 64, 64); c2.fillStyle = g2; c2.fillRect(0, 0, 64, 64); const lin = (q: HTMLCanvasElement) => { const t = this.own(new THREE.CanvasTexture(q)); t.colorSpace = THREE.NoColorSpace; return t; }; /* 相乘：只把地面压暗，土路上是暗土、草上是暗草 */
    const geo = this.own(new THREE.PlaneGeometry(1, 1)); geo.rotateX(-Math.PI / 2); const m = this.foot = new THREE.InstancedMesh(geo, this.own(new THREE.MeshBasicMaterial({ map: lin(cv), transparent: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, toneMapped: false, fog: false, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })), 110); m.frustumCulled = false; m.renderOrder = 6; m.name = 'ch5_blobs'; this.P.root.add(m); this.own(m);
    const m2 = this.legs = new THREE.InstancedMesh(geo, this.own((m.material as THREE.MeshBasicMaterial).clone()), 10); (m2.material as THREE.MeshBasicMaterial).map = lin(cv2); m2.frustumCulled = false; m2.renderOrder = 6; m2.name = 'ch5_legs'; this.P.root.add(m2); this.own(m2);
  }
  /** 灯座、小鼓、石头琴脚下的影子 */ private base5: [number, number, number][] = [];
  private feet = new WeakMap<THREE.Object3D, THREE.Object3D[]>();
  /** 每只鞋底下一小块实影：鞋踩在哪影子就在哪，抬脚时变小 */
  private shoes(a: { root: THREE.Object3D; model?: THREE.Object3D | null; pos: { x: number; z: number }; yaw: number; def: { height: number } }, put: (x: number, y: number, z: number, r: number, rz?: number, ry?: number) => void) {
    const m = a.model, O = this.P.O; if (!m) return; let f = this.feet.get(m); if (!f) { const F: THREE.Object3D[] = f = []; m.traverse((o) => { if ((o as THREE.Bone).isBone && /(Left|Right)Foot$/.test(o.name)) F.push(o); }); this.feet.set(m, f); }
    const q = a.root.matrixWorld.elements; for (const b of f) { const e = b.matrixWorld.elements, h = a.def.height, fx = e[12] - q[12], fz = e[14] - q[14], x = a.pos.x + fx - O.x + Math.sin(a.yaw) * h * .045, z = a.pos.z + fz - O.z + Math.cos(a.yaw) * h * .045, y = floorY(x, z), up = Math.max(0, e[13] - q[13] - h * .075), r = h * .25 * Math.max(0, 1 - up * 2.0); if (r > .02 && Math.hypot(fx, fz) < h * .55) for (let k = 0; k < 4; k++) put(x, y, z, r * [.92, .70, .56, .44][k], r * [1.35, 1.10, .94, .80][k], a.yaw); /* 顺着鞋的方向，贴着鞋底一圈最深 */ }
  }
  private v5 = new THREE.Vector3(); private s5 = new THREE.Vector3();
  private tickBlobs() {
    const m = this.foot; if (!m) return; const P = this.P, O = P.O, M = new THREE.Matrix4(); let i = 0; const put = (x: number, y: number, z: number, r: number, rz = r * .85, ry = 0) => { if (i >= 110) return; const f = floorY(x, z), h = y - f; M.makeRotationY(ry).scale(this.s5.set(r * (1 + h * .5), 1, rz * (1 + h * .5))); M.setPosition(x, f + (r < .5 ? .010 : .03), z); if (h > 1.6 || h < -.12) M.makeScale(0, 0, 0); m.setMatrixAt(i++, M); };
    for (const a of Object.values(P.g.actors)) if (a.root.visible) { put(a.pos.x - O.x, a.pos.y, a.pos.z - O.z, a.def.height * .66); this.shoes(a, put); } for (const b of P.beasts) put(b.at[0], b.g.position.y, b.at[1], 1.5 * b.size); { const q = P.ball.pos; put(q.x, q.y - .17, q.z, .60); put(q.x, q.y - .17, q.z, .40); put(q.x, q.y - .17, q.z, .28); } for (const [x, z, r] of this.base5) put(x, floorY(x, z), z, r); for (const q of P.side.stones) if (q.g.visible) { const p = q.g.position; put(p.x, floorY(p.x, p.z), p.z, 1.25, 1.2); put(p.x, floorY(p.x, p.z), p.z, 1.0, .96); } m.count = i; m.instanceMatrix.needsUpdate = true;
    // 腿太细，影子一柔化就没了，看着像影子和脚断开：从鞋底往影子的方向补一条，接上身体的影子
    const g = this.legs; if (g) { let n = 0; const L = Math.hypot(SUN.x, SUN.z), dx = -SUN.x / L, dz = -SUN.z / L, k = L / SUN.y, yw = Math.atan2(-dz, dx); for (const a of Object.values(P.g.actors)) if (a.root.visible && n < 10) { const h = a.def.height, len = h * .62 * k, x = a.pos.x - O.x + dx * len * .40, z = a.pos.z - O.z + dz * len * .40, y0 = floorY(a.pos.x - O.x, a.pos.z - O.z); if (a.pos.y - y0 > .5 || a.pos.y - y0 < -.12) continue; M.compose(this.v5.set(x, Math.max(y0, floorY(x, z)) + .035, z), this.q4.setFromAxisAngle(UP5, yw), this.s5.set(len, 1, h * .30)); g.setMatrixAt(n++, M); } g.count = n; g.instanceMatrix.needsUpdate = true; }
  }
  private hold: Hold | null = null; private hdt = 0; private flute: Flute | null = null; private fdt = 0;
  /** 吹叶笛：画之前把两只手举到嘴边 */
  private pipe() { const S = this.P.side; S.handled = true; this.flute ??= new Flute(S.blade); this.flute.play(this.P.g.leader, Math.min(.1, this.fdt), S.fluteT > 0, S.puffK); this.fdt = 0; } /** 踢花瓣 */ kick: Kick | null = null;
  private tint = new Map<THREE.MeshStandardMaterial, { c: THREE.Color; id: string }>(); private shade: Record<string, number> = {};
  /** 孩子走进树荫，身上也暗一点、带一点草地的绿；出来再亮回去。只改颜色的倍数，离开这一章全部还原 */
  private shadeKids(dt: number) {
    const O = this.P.O, T = this.world?.sak?.trees ?? [], kx = SUN.x / SUN.y, kz = SUN.z / SUN.y;
    for (const [id, a] of Object.entries(this.P.g.actors)) {
      const m = a.model as THREE.Object3D | null; if (!m || !a.root.visible) continue; const x = a.pos.x - O.x + kx * 3.4, z = a.pos.z - O.z + kz * 3.4; let k = 0;
      for (const [tx, tz, ts, , big] of T) { const R = (big ? 8.5 : 3.2) * ts, X = big ? x + kx * 5 : x, Z = big ? z + kz * 5 : z, d = Math.hypot(X - tx, Z - tz) / R; if (d < 1.15) k = Math.max(k, Math.min(1, (1.15 - d) / .4)); }
      const s = this.shade[id] = (this.shade[id] ?? k) + (k - (this.shade[id] ?? k)) * Math.min(1, dt * 5);
      if (!this.lidDone.has(m) || !m.userData.ch5tint) { m.userData.ch5tint = true; m.traverse((o) => { const q = (o as THREE.Mesh).material; for (const w of (Array.isArray(q) ? q : q ? [q] : []) as THREE.MeshStandardMaterial[]) if (w.color && !this.tint.has(w)) this.tint.set(w, { c: w.color.clone(), id }); }); }
      this.shadeV[id] = s;
    }
    for (const [w, t] of this.tint) { const s = this.shadeV[t.id] ?? 0; w.color.setRGB(t.c.r * (1 - .53 * s), t.c.g * (1 - .45 * s), t.c.b * (1 - .46 * s)); }
  }
  private shadeV: Record<string, number> = {};
  private lidDone = new WeakSet<object>();
  /** 鞋底贴地：量过，涵涵、甲溯比别的孩子高 1.2 厘米，甲寻高 2 厘米；站在草上再陷进去一点。离开这一章还原 */
  private sole(dt: number) {
    const O = this.P.O; for (const [id, a] of Object.entries(this.P.g.actors)) { const md = a.root.getObjectByName('model_' + id); if (!md) continue; const x = a.pos.x - O.x, z = a.pos.z - O.z, to = a.pos.y - floorY(x, z) < .12 ? -(SOLE[id] ?? 0) - (this.world!.sak.petAt(x, z) > .05 ? .012 : .006) : 0; if (Math.abs(md.position.y - to) < .2) md.position.y += (to - md.position.y) * Math.min(1, dt * 8); }
  }
  /** 眼皮不用投影子（八个人省八次绘制） */
  private lids() { for (const a of Object.values(this.P.g.actors)) { const m = a.model as THREE.Object3D | null; if (!m || this.lidDone.has(m)) continue; this.lidDone.add(m); m.traverse((o) => { if (o.name === 'lids') o.castShadow = false; }); } }
  /** 佑佑双手抱着旅行幼苗 */
  private pot5: HeroSprout | null = null;
  private carry() { const T = this.P.tree as unknown as { sprout: THREE.Object3D; held: boolean }, a = this.P.g.actors.youyou; if (!a?.model || !a.root.visible) return; this.hold ??= new Hold(T.sprout, .125, .92); T.held = this.hold.update(a, Math.min(.1, this.hdt), { cheer: a.pose === 'cheer' }); this.pot5?.set(this.P.s.sung ? 4 : 3); this.pot5?.update(Math.min(.1, this.hdt), performance.now() / 1000); this.hdt = 0; }
  private fru = new THREE.Frustum(); private sph = new THREE.Sphere(); private tiny: { o: THREE.Mesh }[] = []; private statics: { o: THREE.Mesh; c: THREE.Vector3; r: number; far?: number }[] = [];
  /** 镜头外面、离得又远的人和小兽先不画；大件静物离远了不投影子；鼓面和花盘上的小花瓣走近才画 */
  private thin(c: THREE.PerspectiveCamera) {
    const P = this.P, O = P.O; this.fru.setFromProjectionMatrix(this.m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); const see = (x: number, y: number, z: number, r: number, near: number) => { this.sph.center.set(x, y, z); this.sph.radius = r; return Math.hypot(c.position.x - x, c.position.z - z) < near || this.fru.intersectsSphere(this.sph); };
    for (const a of Object.values(P.g.actors)) if (a.model) a.model.visible = see(a.pos.x, a.pos.y + .7, a.pos.z, 2.4, 6);
    for (const x of this.furs) { const s = x.b.size, v = see(O.x + x.b.at[0], .6 * s, O.z + x.b.at[1], 2.2 * s, 5 * s) && Math.hypot(c.position.x - O.x - x.b.at[0], c.position.z - O.z - x.b.at[1]) < (c.position.y < 6 ? 58 : 100) * s; const d2 = Math.hypot(c.position.x - O.x - x.b.at[0], c.position.z - O.z - x.b.at[1]); if (d2 < .80 * s + .25 && c.position.y < 1.5 * s + .3) { x.body.visible = x.ear.visible = x.hand.visible = false; continue; } /* 镜头钻进肚子里：先不画 */ x.body.visible = v; x.ear.visible = v && d2 < 36 * s; x.hand.visible = v && d2 < 26 * s; }
    for (const s of this.tiny) { s.o.getWorldPosition(this.sph.center); s.o.layers.mask = this.sph.center.distanceTo(c.position) < 13 ? 1 : 0; }
    for (const s of this.statics) { const d = Math.hypot(c.position.x - s.c.x, c.position.z - s.c.z); s.o.castShadow = d < s.r + 9; s.o.visible = d < (s.far ?? s.r + 104); }
  }
  update(dt: number, _t: number) {
    this.hdt += dt; this.fdt += dt; const w = this.world, P = this.P; if (!this.ready || !w) return; w.sak.bloom.set(P.sh.blooms); w.sak.pit.value = P.side.pits.visible ? 1 : 0; { const p5 = P.local(); w.sak.lead.set(p5.x, p5.y + 1.05, p5.z, 0); } const L = P.look5, q = (window as any).__qhd, f = (q.scene as THREE.Scene).fog as THREE.Fog | null; if (f) w.setFog(f.color, Math.min(1, L.mist * 1.05)); if (this.sunL) this.sunL.shadow.intensity = .82 - .46 * Math.min(1, L.mist); /* 雾浓的时候影子也淡 */
    w.lite = !!(window as any).__qhdLite || w.lite; w.update(dt, SUN, -.28); if (this.beam) this.beam.uniforms.uT.value = _t;
    for (const x of this.track) x.k.glow.w = x.f(); const c = (q.camera as THREE.Camera).position, M = this.m4, Q = this.q4, E = this.e4;
    for (const x of this.furs) {
      const d = Math.hypot(c.x - P.O.x - x.b.at[0], c.z - x.b.at[1]) / x.b.size, n = w.lite ? 3 : d < 8 ? 9 : d < 16 ? 6 : d < 26 ? 3 : 1; x.F.lay.value = x.E.lay.value = x.H.lay.value = n; x.body.count = n; x.ear.count = x.hand.count = n * 2; x.ear.castShadow = x.hand.castShadow = d < 12;
      x.E.glow.w = x.b.mode === 'sleep' ? Math.min(1, x.b.ear) : 0; x.F.glow.w = x.eye.scale.y < .5 ? 1 : 0;
      x.paws.forEach((p, i) => { M.compose(p.position, Q.setFromEuler(E.set(-.25, i ? .45 : -.45, 0)), ONE); for (let k = 0; k < n; k++) x.hand.setMatrixAt(k * 2 + i, M); }); x.hand.instanceMatrix.needsUpdate = true; x.b.ears?.forEach((e, i) => { M.compose(e.position, e.quaternion, ONE); for (let k = 0; k < n; k++) x.ear.setMatrixAt(k * 2 + i, M); }); x.ear.instanceMatrix.needsUpdate = true;
    }
    this.lampAt.forEach((l, i) => w.setLamp(i, l.x, l.z, l.f())); this.tickBlobs(); if (this.ready) this.shadeKids(dt); this.kick?.update(dt, this.shadeV, w.lite); this.sole(dt); for (const h of this.halos) { const o = Math.min(1, L.mist * 1.3) * h.f(); h.s.visible = o > .02; (h.s.material as THREE.SpriteMaterial).opacity = o; }
  }
  dispose() { this.dead = true; for (const [w, t] of this.tint) w.color.copy(t.c); this.tint.clear(); for (const a of Object.values(this.P.g.actors)) if (a.model) delete (a.model as THREE.Object3D).userData.ch5tint; for (const a of Object.values(this.P.g.actors)) if (a.model) a.model.visible = true; if (this.veil) { clearTimeout(this.veilT); this.veil.remove(); this.veil = null; } for (const f of this.un.reverse()) f(); this.un = []; this.mir?.dispose(); this.mir = null; if (this.world?.ready) this.world.dispose(); this.world = null; for (const r of this.res) r.dispose(); this.res = []; }
}
