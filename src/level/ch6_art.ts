// 第六章正式美术：把雪山环境装进来，灰盒的地面、墙、方块道具收起来，会动的零件挂到原来的位置上。
// 只管外观：碰撞、坐标、流程一律不动（只给水槽的木架加了几个细碰撞盒）。网址带 ?ch6art=0（或没有美术资源）时就是原来的灰盒。
import * as THREE from 'three';
import { veil } from '../ui2/chapter_ui';
import type { Ch6Play } from './chapter6_play';
import type { GateId } from './chapter6_shell';
import { CABIN, CELL, roomsAt, Y1, Y2 } from './ch6_layout';
import { bootTex } from './ch6_fx';
import { cloudMesh, CLOUD_Y, decalMat, smokeMesh, groundMat, farMat, woodMat, noiseTex, propMat, skyMesh, SUN6, toneTo, uniforms6, waterMat, type Uni, folDepth, folMat, iceMat } from './ch6_mat';

type Rng = [number, number, string]; interface MeshToc { cut?: number[] | null; c: number[]; q: number; n: number; p: Rng; nr: Rng; uv: Rng; col: Rng; bk: Rng; i: Rng }
interface Toc { meshes: Record<string, MeshToc>; inst: Record<string, [number, number, string, number]>; legs: number[][]; dec: Record<string, [number, number, string, number]> }
interface Kind { lv: { m: THREE.InstancedMesh; far: number; ai: THREE.InstancedBufferAttribute }[]; d: Float32Array; n: number; r: number; q: { c: THREE.Vector3; q: number }[] }
const TYPES: Record<string, any> = { i1: Int8Array, u1: Uint8Array, i2: Int16Array, u4: Uint32Array, f4: Float32Array };

const AURORA = new THREE.Color(0.10, 0.62, 0.44), AURORA2 = new THREE.Color(0.10, 0.34, 0.32);
export class Ch6Art {
  static start(P: Ch6Play): Ch6Art | null {
    const q = new URLSearchParams(location.search), base = q.get('ch6art') ?? (window as any).__DEFAULT_MODELS?.ch6art; if (!base || base === '0' || q.has('gray')) return null;
    const a = new Ch6Art(P, base); void a.load(); return a;
  }
  /** 石巨人：八十米外被山和石墙挡着，不画 */ private colossus: THREE.Object3D[] = []; /** 大石门后面的水池：门没开、人在门外，看不见 */ private pool: THREE.Object3D | null = null;
  ready = false; loaded = false; group = new THREE.Group(); U: Uni; private dead = false; private veil: HTMLElement | null = null; private veilT = 0; private un: (() => void)[] = []; private res: { dispose(): void }[] = []; private toc!: Toc; private buf!: ArrayBuffer; private base0 = 0; private kinds: Kind[] = []; private eye = new THREE.Vector3(1e9, 0, 0); private dir = new THREE.Vector3(); private mat!: THREE.MeshStandardMaterial; private H = new THREE.MeshBasicMaterial({ visible: false }); private first = true; private rods: { o: THREE.Mesh; a: THREE.Vector3; b: THREE.Vector3 }[] = []; private bulbs: { m: THREE.MeshStandardMaterial }[] = []; private parts: { b: THREE.Box3; g: THREE.BufferGeometry; far: number[]; all: number }[] = []; private cloths: { value: number }[] = [];
  constructor(private P: Ch6Play, private base: string) { this.U = uniforms6(P.sh.world(0, 0, 0)); this.res.push(this.H); this.group.name = 'ch6_art'; }

  private cover(on: boolean) {
    if (on) { this.veil = veil('ch6veil', '雪正在落下来……', 'house'); this.veilT = window.setTimeout(() => this.cover(false), 180000); }
    else if (this.veil) { clearTimeout(this.veilT); const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  private async load() {
    const P = this.P, Q = (window as any).__qhd; this.cover(true);
    try {
      const img = (f: string) => fetch(this.base + f).then((r) => { if (!r.ok) throw new Error(f + ' ' + r.status); return r.blob(); }).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
      const data = async () => { const r = await fetch(this.base + 'ch6.wasm'); if (!r.ok) throw new Error('ch6.wasm ' + r.status); const b = new Uint8Array(await r.arrayBuffer()); return b[0] === 0x1f && b[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b.buffer; };
      const hero = this.heroLoad(), [raw, alb, nrm, orh, gnd, gnl, fn, fm] = await Promise.all([data(), ...['alb', 'nrm', 'orh', 'gnd', 'gnl', 'farn', 'farm'].map((f) => img(f + '.webp'))]) as [ArrayBuffer, ...ImageBitmap[]]; if (this.dead) return;
      const h = new Uint32Array(raw, 0, 2); if (h[0] !== 0x36484351) throw new Error('ch6.wasm 不是第六章的模型包'); this.buf = raw; this.base0 = 8 + h[1]; this.toc = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 8, h[1])));
      this.textures(alb, nrm, orh, gnd, gnl, fn, fm); await hero; if (this.dead) return; this.build(); this.group.updateMatrixWorld(true);
      try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); this.group.position.copy(P.root.position); const job = R.compileAsync(this.group, Q.camera, Q.scene); R.setRenderTarget(rt); this.group.position.set(0, 0, 0); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
      if (this.dead) return; P.root.add(this.group); this.look(); this.dress(); this.ready = true; this.buf = this.hbuf = null as unknown as ArrayBuffer;
      const DM = (window as any).__DEFAULT_MODELS ?? {}, ids = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'].filter((id) => DM[id] && P.g.actors[id as 'oudi']); for (let i = 0; i < 100 && !this.dead && ids.some((id) => !P.g.actors[id as 'oudi']?.root.getObjectByName('model_' + id)); i++) await new Promise((ok) => setTimeout(ok, 150));
    } catch (e) { console.error('第六章美术加载失败，先用灰盒', e); if (!this.ready) this.group.removeFromParent(); }
    this.loaded = true; this.cover(false);
  }
  // ======================= 通用精修的石头 =======================
  /** 各章共用的模型包和贴图（site/models/hero_v1，格式见 tools/envart/hero/heropack.py），原样读，不另存一份；读不到就用本章原来的石头 */
  private hero: Record<string, [number, number, number]> | null = null; private hbuf!: ArrayBuffer; private hoff = 0;
  private async heroLoad() {
    try {
      const b = this.base.replace(/[^/]+\/$/, 'hero_v1/'), L = new THREE.TextureLoader(), tx = async (n: string, srgb: boolean) => { const t = this.own(await L.loadAsync(b + n + '.webp')); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; return t; };
      const [d, c, n] = await Promise.all([fetch(b + 'hero.wasm').then((r) => { if (!r.ok) throw new Error('hero.wasm ' + r.status); return r.arrayBuffer(); }), tx('hero_rock_c', true), tx('hero_rock_n', false)]);
      const h = new DataView(d).getUint32(0, true); this.hero = JSON.parse(new TextDecoder().decode(new Uint8Array(d, 4, h))); this.hbuf = d; this.hoff = 4 + h; this.U.tHC.value = c; this.U.tHN.value = n;
    } catch (e) { console.warn('通用石头没读到，先用原来的', e); this.hero = null; }
  }
  private heroGeo(name: string) {
    const [o, nv, ni] = this.hero![name], at = this.hoff + o, B = this.hbuf, g = this.own(new THREE.BufferGeometry()), u = new Uint16Array(B.slice(at + nv * 16, at + nv * 20)), c = new Uint8Array(B, at + nv * 20, nv * 4), uv = new Float32Array(nv * 2), aC = new Uint8Array(nv * 4), aB = new Uint8Array(nv * 4), pos = new Float32Array(B.slice(at, at + nv * 12)), wall = name.startsWith('wall');
    for (let i = 0; i < nv; i++) { uv[i * 2] = (u[i * 2] / 65535) * 512; uv[i * 2 + 1] = (u[i * 2 + 1] / 65535) * 512; aC[i * 4] = c[i * 4 + 3] > 127 ? 255 : 0; aC[i * 4 + 1] = wall ? 202 : 0; aC[i * 4 + 3] = 235; const dp = wall ? 1 - 0.62 * Math.min(1, Math.max(0, (-0.6 - pos[i * 3 + 1]) / 9)) : 1; /* 谷壁越往下越暗 */ aB[i * 4] = c[i * 4] * dp * (wall ? 0.8 : 1); aB[i * 4 + 2] = 255 * dp * (wall ? 0.6 : 1); aB[i * 4 + 3] = 1; }
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(B.slice(at + nv * 24, at + nv * 24 + ni * 2)), 1)); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(B.slice(at + nv * 12, at + nv * 16)), 4, true)); g.setAttribute('aU', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aC', new THREE.BufferAttribute(aC, 4, true)); g.setAttribute('aB', new THREE.BufferAttribute(aB, 4, true)); return g;
  }
  private own<T extends { dispose(): void }>(x: T) { this.res.push(x); return x; }

  // ======================= 数据 =======================
  private textures(alb: ImageBitmap, nrm: ImageBitmap, orh: ImageBitmap, gnd: ImageBitmap, gnl: ImageBitmap, fn: ImageBitmap, fm: ImageBitmap) {
    const px = (b: ImageBitmap) => { const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const x = c.getContext('2d', { willReadFrequently: true })!; x.drawImage(b, 0, 0); b.close(); return x.getImageData(0, 0, c.width, c.height); }, A = px(alb), N = px(nrm), O = px(orh), w = A.width, n = A.height / w, a = A.data, b = N.data, o = O.data, D1 = new Uint8Array(a.length), D2 = new Uint8Array(a.length);
    for (let i = 0; i < a.length; i += 4) { D1[i] = a[i]; D1[i + 1] = a[i + 1]; D1[i + 2] = a[i + 2]; D1[i + 3] = o[i]; D2[i] = b[i]; D2[i + 1] = b[i + 1]; D2[i + 2] = o[i + 2]; D2[i + 3] = o[i + 1]; }
    const an = Math.min(8, (window as any).__qhd?.renderer?.capabilities?.getMaxAnisotropy?.() ?? 1), arr = (d: Uint8Array) => { const t = new THREE.DataArrayTexture(d as unknown as Uint8Array<ArrayBuffer>, w, w, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.needsUpdate = true; return this.own(t); };
    this.U.tA.value = arr(D1); this.U.tB.value = arr(D2); this.U.tN.value = this.own(noiseTex());
    const map = (m: ImageBitmap) => { const d = px(m), t = new THREE.DataTexture(new Uint8Array(d.data.buffer), d.width, d.height); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.needsUpdate = true; return this.own(t); }; this.U.tG.value = map(gnd); this.U.tL.value = map(gnl); for (const [k, m] of [['tF', fn], ['tM', fm]] as const) { const t = map(m); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; this.U[k].value = t; }
  }
  private arr(r: Rng | [number, number, string, number]) { const T = TYPES[r[2]]; return new T(this.buf.slice(this.base0 + r[0], this.base0 + r[0] + r[1] * T.BYTES_PER_ELEMENT)); }
  /** 原样的几何体：坐标是压过的，挂上去时用 c 和 q 还原 */
  private geo(name: string, real = false) {
    const t = this.toc.meshes[name], g = this.own(new THREE.BufferGeometry()), d = this.arr(t.i) as Uint32Array; for (let i = 1; i < d.length; i++) d[i] = (d[i] + d[i - 1]) >>> 0;
    g.setIndex(new THREE.BufferAttribute(t.n < 65536 ? Uint16Array.from(d) : d, 1)); const p = this.arr(t.p) as Int16Array;
    if (real) { const f = new Float32Array(t.n * 3); for (let i = 0; i < t.n; i++) for (let k = 0; k < 3; k++) f[i * 3 + k] = (p[i * 4 + k] / 32767) * t.q + t.c[k]; g.setAttribute('position', new THREE.BufferAttribute(f, 3)); } else g.setAttribute('position', new THREE.BufferAttribute(p, 4, true));
    g.setAttribute('normal', new THREE.BufferAttribute(this.arr(t.nr), 4, true)); g.setAttribute('aU', new THREE.BufferAttribute(this.arr(t.uv), 2)); g.setAttribute('aC', new THREE.BufferAttribute(this.arr(t.col), 4, true)); g.setAttribute('aB', new THREE.BufferAttribute(this.arr(t.bk), 4, true)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
  }
  private mesh(name: string, m: THREE.Material = this.mat, cast = true) { const t = this.toc.meshes[name], g = this.geo(name), o = new THREE.Mesh(g, m), cut = t.cut; if (cut && cast) { const st = { a: 0, n: Infinity }; o.onBeforeShadow = () => g.setDrawRange(cut[0], cut[1]); o.onAfterShadow = () => g.setDrawRange(st.a, st.n); if (cut.length > 4) { g.computeBoundingBox(); this.big.push({ o, g, st, cut }); } } o.name = 'c6a_' + name; o.position.set(t.c[0], t.c[1], t.c[2]); o.scale.setScalar(t.q); o.castShadow = cast; o.receiveShadow = true; o.updateMatrix(); return o; }

  // ======================= 搭起来 =======================
  private build() {
    const U = this.U, G = this.group; this.mat = this.own(propMat(U)); const gm = this.own(groundMat(U)), fm = this.own(farMat(U));
    for (const n of ['camp', 'snow', 'court', 'towers', 'bridge', 'cliff', 'gate', 'pool', 'way']) { const o = this.mesh(n, this.mat, n !== 'cliff'), cut = this.toc.meshes[n].cut; /* 谷壁不投影子：它自己的明暗是烘好的 */ o.matrixAutoUpdate = false; G.add(o); this.icicles(n, G); if (cut) { const g = o.geometry, all = g.index!.count, b = g.boundingBox!.clone().applyMatrix4(o.matrix); /* 影子只画大件（在 mesh 里）；离远了不画小零件 */ this.parts.push({ b, g, far: cut, all }); o.onBeforeRender = () => { const p = this.parts.find((q) => q.g === g)!; const d = p.b.distanceToPoint(this.eye); if (n === 'cliff' && d > 40 && this.eye.y < 9) g.setDrawRange(0, 0); /* 站在营地那边看不见谷底 */ else { const ride = this.P.sled.riding && n !== 'way' && n !== 'gate'; /* 坐雪橇一晃而过，小零件更早收起来 */ if (ride && d > 44 && (n === 'camp' || n === 'snow')) g.setDrawRange(0, 0); else if (d > (ride ? (n === 'towers' ? 9 : 22) : 48)) g.setDrawRange(p.far[2], p.far[3]); else g.setDrawRange(0, ride || d > 22 ? p.far[4] : p.all); } }; } if (n === 'pool') this.pool = o; }
    const gr = this.mesh('ground', gm, false); gr.matrixAutoUpdate = false; G.add(gr); if (this.toc.meshes.bed) { const o = this.mesh('bed', this.mat, false); o.matrixAutoUpdate = false; G.add(o); } for (let j = 0; j < 4; j++) { const mt = this.mesh('mountains' + j, fm, false); mt.receiveShadow = false; mt.matrixAutoUpdate = false; G.add(mt); }
    const sky = skyMesh(U), cl = cloudMesh(U), sm0 = smokeMesh(U, new THREE.Vector3(CABIN[0] - 1, 5.2, CABIN[1] - 0.7)); cl.position.y = CLOUD_Y; for (const o of [sky, cl, sm0]) { this.own(o.geometry); this.own(o.material as THREE.Material); G.add(o); }
    this.marks();
    // 树、石头、草：按远近换细的、粗的，太远的不画
    const low = new URLSearchParams(location.search).get('quality') === 'low', K = low ? 0.6 : 1, sm = this.own(propMat(U, '#define SCAT')), sw = this.own(propMat(U, '#define SCAT\n#define SWAY')), fo = this.own(folMat(U, true)), fd = this.own(folDepth(U)), hm = this.own(propMat(U, '#define SCAT\n#define HERO')), hw = this.own(propMat(U, '#define SCAT\n#define HERO\n#define WALL')), isH = (m: THREE.Material) => m === hm || m === hw, HR: Record<string, [string, number]> | null = this.hero ? { rock0: ['pebA', 18], rock1: ['pebB', 18], rock2: ['pebC', 18], rock3: ['pebA', 18], rock4: ['pebB', 18], crag0: ['rockB', 17], crag1: ['rockF', 17], col0: ['rockB', 13], col1: ['rockF', 13], col2: ['rockD', 13], col3: ['rockC', 13] } : null;
    const add = (inst: string, lv: [string, number][], m: THREE.Material, cast: boolean, r: number) => { const t = this.toc.inst[inst]; if (!t) return; if (HR?.[inst]) { const [n, f] = HR[inst]; lv = [[n, f * K], [n + '_f', lv[lv.length - 1][1]]]; m = hm; } const d = this.arr(t) as Float32Array, n = t[3], L = lv.map(([name, far]) => { const g = isH(m) ? this.heroGeo(name) : this.geo(name), ai = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); ai.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aI', ai); const o = new THREE.InstancedMesh(g, m, n); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.name = 'c6i_' + name.replace('tuft', 'dry'); /* 名字里不能有 tuft、grass_blade 这些：main.ts 装完第一章环境会按名字给草换材质（grassUp），机器慢、第六章先进来时枯草会被误换成白的 */ o.frustumCulled = false; o.castShadow = cast && far < 45;  o.receiveShadow = true; o.count = 0; if (m === fo) o.customDepthMaterial = fd; const cut = isH(m) ? null : this.toc.meshes[name].cut; if (cut) { o.onBeforeShadow = () => g.setDrawRange(cut[0], cut[1]); o.onAfterShadow = () => g.setDrawRange(0, Infinity); } G.add(o); this.own(o); return { m: o, far, ai }; }); this.kinds.push({ lv: L, d, n, r, q: lv.map(([name]) => { if (isH(m)) return { c: new THREE.Vector3(), q: 1 }; const q = this.toc.meshes[name]; return { c: new THREE.Vector3(...(q.c as [number, number, number])), q: q.q }; }) }); };
    if (this.hero) for (const k of ['A', 'B', 'C', 'D', 'E']) for (const x of ['', 'x']) add('hw' + k + x, [['wall' + k + x, 34 * K], ['wall' + k + x + '_f', 170]], hw, true, 12);
    for (let i = 0; i < 5; i++) add('spruce' + i, [[`spruce${i}_0`, 6 * K], [`spruce${i}_1`, 13 * K], [`spruce${i}_2`, 46], [`spruce${i}_3`, 260]], fo, true, 5);
    for (let i = 0; i < 2; i++) add('sap' + i, [[`sapm${i}_1`, 12 * K], [`sapm${i}_2`, 30 * K], [`sapm${i}_3`, 75]], fo, true, 0.8); // 半埋在雪里的小树苗
    for (let i = 0; i < 2; i++) add('birch' + i, [['birch' + i, 49]], sw, true, 4); for (let i = 0; i < 5; i++) add('rock' + i, [['rock' + i, 26 * K], [`rock${i}_1`, 120 * K]], sm, true, 1.2); for (let i = 0; i < 4; i++) add('col' + i, [['col' + i, 22 * K], [`col${i}_1`, 160]], sm, true, 2); for (let i = 0; i < 2; i++) add('crag' + i, [['crag' + i, 26 * K], [`crag${i}_1`, 200]], sm, true, 3); add('bush', [['bush', 26 * K]], sw, false, 0.7); add('wood', [['wood', 330]], this.own(woodMat(U)), false, 9); add('tuft', [['tuft', 24 * K]], sw, false, 0.4); for (const [k, f] of [['clod0', 17], ['clod1', 17], ['litter', 15], ['skirt', 27]] as const) add(k, [[k, f * K]], sm, false, 0.6);
  }
  /** 冰柱单独一层，透明的；走远了不画 */
  private ices: { o: THREE.Mesh; b: THREE.Box3; far: number }[] = [];
  private icicles(name: string, g: THREE.Object3D) { if (!this.toc.meshes['ic_' + name]) return; this.iceM ??= this.own(iceMat(this.U)); const o = this.mesh('ic_' + name, name === 's_ice' ? this.own(iceMat(this.U, '#define BLOCK')) : this.iceM, false); o.receiveShadow = false; o.renderOrder = 4; g.add(o); if (g === this.group) this.ices.push({ o, b: o.geometry.boundingBox!.clone().applyMatrix4(o.matrix), far: this.toc.meshes['ic_' + name].cut?.[0] ?? Infinity }); } private iceM: THREE.Material | null = null;
  /** 雪橇印、鹿蹄印、靴子印、兔子印：软软的压痕贴在雪面上 */
  private marks() {
    const W = (c: CanvasRenderingContext2D, w: number, h: number) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); }, soft = (c: CanvasRenderingContext2D, col: string, glow: string, b: number, f: () => void) => { c.save(); c.shadowColor = glow; c.shadowBlur = b; c.fillStyle = col; f(); c.restore(); };
    const T: Record<string, () => THREE.Texture> = {
      line: () => this.paint(64, 16, (c) => { const g = c.createLinearGradient(0, 0, 64, 0); [[0, '#fff'], [0.14, '#fff'], [0.24, '#e9f1fa'], [0.33, '#7094c4'], [0.44, '#8aa9d2'], [0.60, '#b4cae6'], [0.70, '#dbe7f5'], [0.80, '#fff'], [1, '#fff']].forEach(([o, k]) => g.addColorStop(o as number, k as string)); c.fillStyle = g; c.fillRect(0, 0, 64, 16); }),
      hoof: () => this.paint(64, 72, (c) => { W(c, 64, 72); for (const s of [-1, 1]) soft(c, '#7f9ec8', '#8fadd4', 5, () => { c.beginPath(); c.moveTo(32 + s * 3, 58); c.quadraticCurveTo(32 + s * 24, 52, 32 + s * 19, 30); c.quadraticCurveTo(32 + s * 13, 12, 32 + s * 5, 13); c.quadraticCurveTo(32 + s * 6, 34, 32 + s * 3, 58); c.fill(); }); }),
      boot: () => this.paint(128, 320, (c) => { W(c, 128, 320); bootTex(c, 42, 52, 0.92, -1); bootTex(c, 86, 160, 0.92, 1); bootTex(c, 42, 268, 0.92, -1); }),
      hare: () => this.paint(64, 256, (c) => { W(c, 64, 256); for (let i = 0; i < 3; i++) { const y = 40 + i * 86, x = 32 + (i % 2 ? 5 : -5); for (const [dx, dy, a, b] of [[-8, -12, 3.6, 9], [8, -10, 3.6, 9], [-3, 10, 3, 3.8], [4, 20, 3, 3.8]]) soft(c, '#a5bfe0', '#b4cae6', 3, () => { c.beginPath(); c.ellipse(x + dx, y + dy, a, b, 0, 0, 7); c.fill(); }); } }),
    };
    const SZ: Record<string, [number, number]> = { boot: [0.52, 1.30], hare: [0.42, 1.68] }, g = this.own(new THREE.PlaneGeometry(1, 1)); g.rotateX(-Math.PI / 2);
    for (const k in this.toc.dec) { const r = this.toc.dec[k], d = this.arr(r) as Float32Array, n = r[3], t = T[k](); t.colorSpace = THREE.NoColorSpace; const m = this.own(decalMat(this.U, t)), o = new THREE.InstancedMesh(g, m, n); for (let i = 0; i < n; i++) { const a = i * 6, z = SZ[k]; o.setMatrixAt(i, this.M.compose(this.v.set(d[a], d[a + 1] + (i % 7) * 0.0007, d[a + 2]), this.Qt.setFromAxisAngle(this.up, d[a + 3]), this.s.set(z ? z[0] * d[a + 4] : k === 'line' ? 0.2 : d[a + 4], k === 'line' ? Math.max(0.01, d[a + 4] / 0.2) : 1 /* 雪橇辙两头慢慢变淡，不是变窄 */, z ? z[1] * d[a + 5] : d[a + 5]))); } o.name = 'c6d_' + k; o.frustumCulled = false; o.renderOrder = 2; this.own(o); this.group.add(o); }
  }
  /** 两只脚的中间离身子的原点多远：脚下那圈暗影要跟着脚，不然人像浮着 */
  private toes = new Map<string, THREE.Object3D[]>(); private fv = new THREE.Vector3();
  private foot(id: string, a: { root: THREE.Object3D }, ax: 0 | 1) { let q = this.toes.get(id); if (!q || !q.length) { q = []; a.root.traverse((o) => { if ((o as THREE.Bone).isBone && /^(Left|Right)(Foot|ToeBase)$/.test(o.name)) q!.push(o); }); this.toes.set(id, q); } if (!q.length) return 0; let v = 0; for (const o of q) { this.fv.setFromMatrixPosition(o.matrixWorld).sub(a.root.position); v += ax ? this.fv.z : this.fv.x; } v /= q.length; return Math.abs(v) < 0.4 ? v : 0; }
  /** 支线的大件：离远了不画 */ private afar: { o: THREE.Mesh; x: number; z: number; r: number }[] = [];
  /** 合并好的大件：离得远时，钉子、小冰柱这些零碎不画 */
  private big: { o: THREE.Mesh; g: THREE.BufferGeometry; st: { a: number; n: number }; cut: number[] }[] = [];
  private M = new THREE.Matrix4(); private T = new THREE.Matrix4(); private Qt = new THREE.Quaternion(); private v = new THREE.Vector3(); private s = new THREE.Vector3(); private up = new THREE.Vector3(0, 1, 0);
  /** 镜头走远了、转头了，重新挑一遍要画哪些树；身边 24 米内的一直留着（影子会落进画面） */
  private sort(cam: THREE.PerspectiveCamera) {
    cam.getWorldDirection(this.v); const O = this.P.O, ex = cam.position.x - O.x, ey = cam.position.y, ez = cam.position.z; if (this.eye.distanceToSquared(this.s.set(ex, ey, ez)) < 1 && this.dir.dot(this.v) > 0.995) return; this.eye.set(ex, ey, ez); this.dir.copy(this.v); for (const q of this.ices) { const d = q.b.distanceToPoint(this.eye); q.o.visible = d < (this.P.sled.riding ? 5 : 38); q.o.geometry.setDrawRange(0, d > 2 || q.b.getCenter(this.s).distanceTo(this.eye) > 9 ? q.far : Infinity); } for (const b of this.big) { const q = b.g.boundingBox!, c = b.o.position, r = b.o.scale.x, D = (e: number, l: number, h: number, o: number) => Math.max(l * r + o - e, 0, e - h * r - o), e = Math.hypot(D(ex, q.min.x, q.max.x, c.x), D(ez, q.min.z, q.max.z, c.z)), n = e > 40 ? b.cut[3] : e > 26 ? b.cut[4] : Infinity; if (n !== b.st.n) { b.st.n = n; b.st.a = e > 40 ? b.cut[2] : 0; b.g.setDrawRange(b.st.a, n); } if (b.o.name === 'c6a_pool') b.o.visible = ez < -38 || ey > 13; /* 隔着大门看不见水源池 */ } const dx = this.v.x, dy = this.v.y, dz = this.v.z, half = Math.atan(Math.tan((cam.fov * Math.PI) / 360) * Math.hypot(1, cam.aspect)) + 0.14, ct = Math.cos(half), st = Math.sin(half);
    const near = this.P.sled.riding ? 0.58 : this.P.g.cinematic ? 0.8 : 1; /* 坐雪橇跑得快，粗模型早一点换上 */ for (const k of this.kinds) { const cnt = k.lv.map(() => 0);
      for (let i = 0; i < k.n; i++) { const a = i * 8, D = k.d, sc = D[a + 4], x = D[a] - ex, y = D[a + 1] + k.r * 0.5 * sc - ey, z = D[a + 2] - ez, d = Math.hypot(x, y, z); if (d > 24) { const al = x * dx + y * dy + z * dz, pr = Math.sqrt(Math.max(0, d * d - al * al)); if (al * st < pr * ct - k.r * sc) continue; }
        let l = 0; while (l < k.lv.length && d > k.lv[l].far * (l < k.lv.length - 1 && l < 2 ? near : 1)) l++; if (l >= k.lv.length) continue; const L = k.lv[l], q = k.q[l], n = cnt[l]++; this.M.compose(this.v.set(D[a], D[a + 1], D[a + 2]), this.Qt.setFromAxisAngle(this.up, D[a + 3]), this.s.setScalar(sc)); this.T.makeScale(q.q, q.q, q.q).setPosition(q.c); this.M.multiply(this.T).toArray(L.m.instanceMatrix.array as Float32Array, n * 16); L.ai.setXYZ(n, D[a + 5], D[a + 6], D[a + 7]); }
      k.lv.forEach((L, j) => { L.m.count = cnt[j]; L.m.visible = cnt[j] > 0; L.m.instanceMatrix.needsUpdate = true; L.ai.needsUpdate = true; }); }
  }

  // ======================= 灰盒换成正式模型 =======================
  private hide(m: THREE.Mesh) { m.material = this.H; m.castShadow = false; }
  /** 把一组灰盒零件收起来，挂上美术；keep 里的留着 */
  private swap(g: THREE.Object3D, name: string, keep: THREE.Object3D[] = [], m?: THREE.Material) { const L: THREE.Mesh[] = [], go = (o: THREE.Object3D) => { if (keep.includes(o)) return; if ((o as THREE.Mesh).isMesh) L.push(o as THREE.Mesh); for (const c of o.children) go(c); }; for (const c of [...g.children]) go(c); if ((g as THREE.Mesh).isMesh) L.push(g as THREE.Mesh); for (const q of L) this.hide(q); const o = this.mesh(name, m); g.add(o); this.icicles(name, g); return o; }
  private dress() {
    const P = this.P, R = P.root, U = this.U, p = P as any;
    for (const o of [...R.children]) if (/^ch6_(land|stills|ground|cloud|peaks|trunks|spruce|spruce_snow|sled_road|win|aurora)$/.test(o.name)) { o.visible = false; if ((o as THREE.Mesh).isMesh) { this.hide(o as THREE.Mesh); } }
    const GT: Record<GateId, string> = { yard: 'gate_yard', wheel1: 'gate_w1', court: 'gate_court', wheel2: 'gate_w2', bridge: 'gate_bridge', door: 'door' }, dm = this.own(propMat(U, `#define CLIPY ${(Y2 + 6.1).toFixed(2)}`)); for (const id in GT) this.swap(P.sh.group(id as GateId), GT[id as GateId], [], id === 'door' ? dm : undefined);
    this.swap(p.arrive.rim, 'mill'); this.swap(p.arrive.book, 'book'); { const q = this.toc.meshes.deer, f = (v: number) => v.toFixed(5); this.swap(p.arrive.deer, 'deer', [], this.own(propMat(U, `#define GALLOP vec4(${q.c.map(f).join(',')},${f(q.q)})`))); } p.towers.wheels.forEach((g: THREE.Object3D, i: number) => this.swap(g, 'valve' + i)); p.towers.sheets.forEach((o: THREE.Object3D) => { const a = this.swap(o, 'sheet'); a.position.y -= 0.01; });
    this.colossus.push(this.swap(p.giant.body, 'giantB', [p.giant.head, ...p.giant.arms]), this.swap(p.giant.head, 'giantH')); { const o = this.mesh('gsap', this.own(folMat(U, false))); o.customDepthMaterial = this.own(folDepth(U)); p.giant.body.add(o); this.colossus.push(o); } p.giant.arms.forEach((g: THREE.Object3D, i: number) => { const a = this.swap(g, 'giantA'); this.colossus.push(a); if (i === 0) { a.scale.x *= -1; a.position.x *= -1; } }); this.swap(p.sled.body, 'sled'); this.ropes(); p.carry.pot.add(this.mesh('seed')); p.carry.bud.add(this.mesh('bud')); for (const o of R.children.filter((q) => q.name === 'ch6_ramp') as THREE.Mesh[]) this.swap(o, 'snowlump').castShadow = false;
    for (const [o, c] of [[p.court.lever, 0xd23a2a], [p.court.lever2, 0xf0b52a]] as [THREE.Mesh, number][]) { this.swap(o, 'lever'); const k = new THREE.Mesh(this.own(new THREE.SphereGeometry(0.085, 14, 10)), this.own(new THREE.MeshStandardMaterial({ color: c, roughness: 0.35, emissive: c, emissiveIntensity: 0.18 }))); k.position.y = 0.37; k.castShadow = true; o.add(k); }
    { const b = p.locks.btn as THREE.Mesh, c = this.mesh('cup'); c.position.y -= 0.02; b.add(c); }
    this.swap(p.locks.shell, 'iceshell'); const lump = (o: THREE.Mesh, r: number) => { const a = this.swap(o, 'snowlump'); a.castShadow = false; a.scale.multiplyScalar(r); a.position.multiplyScalar(r); }; p.locks.snow.forEach((o: THREE.Mesh) => lump(o, (o.geometry as THREE.SphereGeometry).parameters.radius * 1.02));
    { // 支线：吊架和倒挂的小木屋、吊篮、倒过来的屋子、检修台、风口、小风车、路灯
      const S = p.side, T = S.store, W = S.wind, L = S.lamps, far = (o: THREE.Mesh, x: number, z: number, r: number) => { this.afar.push({ o, x, z, r }); return o; };
      far(this.swap(T.rig, 's_rig'), 8.2, -26, 74); far(this.swap(T.basket, 's_basket'), 8.2, -22, 60); far(this.swap(T.sack, 's_sack'), 8.2, -14, 30); this.swap(T.box, 's_box'); const rm = this.own(propMat(U, '#define BAKESUN')); { const o = this.swap(T.room, 's_room', [T.drw, T.aim, T.good, T.junk.o, T.key_, T.box], rm); o.castShadow = false; } this.swap(S.mill.ice, 's_ice'); if (this.toc.meshes.s_sheath) { const o = this.mesh('s_sheath'); o.matrixAutoUpdate = false; this.group.add(o); far(o, 8.5, 43, 70); } /* 水车上冻住的水 */
      W.mounds.forEach((o: THREE.Mesh) => lump(o, 0.64)); L.piles.forEach((o: THREE.Mesh) => lump(o, (o.geometry as THREE.SphereGeometry).parameters.radius * 1.02)); W.finds.forEach((g: THREE.Group, i: number) => this.swap(g, ['s_hare', 's_hat', 's_cone'][i])); this.swap(W.vent, 's_vent'); far(this.swap(W.deck, 's_deck'), -7.5, -10, 60); this.swap(W.toy, 's_stick', [W.blades]); this.swap(W.blades, 's_wheel');
      const re = (o: THREE.InstancedMesh, name: string) => { o.geometry = this.geo(name, true); o.material = this.mat; o.receiveShadow = true; }; re(T.drw, 's_drawer'); T.drw.material = rm; re(L.posts, 's_post');
    }
    for (const o of [...p.towers.lights, ...p.locks.lamps] as THREE.Mesh[]) this.bulb(o); this.names(p.towers); this.cage(p.windows.g); for (const g of p.crack.jars) this.glass(g);
    this.frost(p.windows.frost, p.locks.frost); this.bars(p.mend.bars);
    // 广场的冰砖、小风车、小旗：矩阵和颜色是玩法在写，几何体用还原过坐标的
    const re = (o: THREE.InstancedMesh, name: string, k = 1) => { const g = this.geo(name, true); if (k !== 1) g.scale(k, k, k); o.geometry = g; o.material = this.mat; o.castShadow = name !== 'tile'; o.receiveShadow = true; }; void CELL; re(p.court.tiles, 'tile'); re(p.court.poles, 'pinpole'); re(p.court.blades, 'pinwheel'); re(p.court.flags, 'flag');
    // 云桥石墙上的旗子
    p.bridge.poles.forEach((g: THREE.Object3D, i: number) => { const c = p.bridge.cloth[i] as THREE.Mesh; this.swap(g, 'pole', [c, ...(i === 1 ? g.children.filter((o) => ((o as THREE.Mesh).geometry as THREE.BufferGeometry)?.type === 'ConeGeometry') : [])]); this.cloth(c, i === 1); });
    // 水
    const run = this.own(waterMat(U, 1)), pool = this.own(waterMat(U, 0)); for (const r of p.water.runs) r.o.material = run; p.water.falls.material = run; for (const q of p.towers.pipes) q.on.material = run; p.water.pool.material = pool; p.water.pool.castShadow = false; for (const o of [...p.water.runs.map((r: any) => r.o), ...p.towers.pipes.map((q: any) => q.on), p.water.falls]) o.castShadow = false;
    for (const [x, y, z] of this.toc.legs) if (roomsAt(x, z, 0).length) P.col(x, y > 3 && z < -20 ? Y2 + 1.1 : Y1 + 1.1, z, 0.2, 2.2, 0.2);
  }
  /** 所有雪松的位置（雪橇经过时，要把枝上的雪震下来） */
  trees() { return this.kinds.filter((k) => k.r === 5).map((k) => k.d); }
  private ropes() {
    const wood = this.own(new THREE.MeshStandardMaterial({ color: 0x6b4c3a, roughness: 0.85 })), red = this.own(new THREE.MeshStandardMaterial({ color: 0xb7352a, roughness: 0.9 })), g = this.own(new THREE.CylinderGeometry(1, 1, 1, 7)); g.translate(0, 0.5, 0);
    for (const s of [-1, 1]) for (const [m, r, a, b] of [[wood, 0.030, [s * 0.42, 0.52, 1.30], [s * 0.252, 0.963, 0.285]], [red, 0.014, [s * 0.19, 0.76, 1.14], [s * 0.300, 1.100, 0.285]]] as [THREE.Material, number, number[], number[]][]) { const o = new THREE.Mesh(g, m); o.scale.set(r, 1, r); o.castShadow = true; o.visible = false; this.group.add(o); this.rods.push({ o, a: new THREE.Vector3(...(a as [number, number, number])), b: new THREE.Vector3(...(b as [number, number, number])) }); }
  }
  private pa = new THREE.Vector3(); private pb = new THREE.Vector3();
  private tie() { const S = this.P.sled as any, on = S.riding; for (const { o, a, b } of this.rods) { o.visible = on; if (!on) continue; S.body.updateMatrix(); this.P.arrive.deer.updateMatrix(); this.pa.copy(a).applyMatrix4(S.body.matrix); this.pb.copy(b).applyMatrix4(this.P.arrive.deer.matrix); o.position.copy(this.pa); this.pb.sub(this.pa); const L = this.pb.length(); o.scale.y = L; o.quaternion.setFromUnitVectors(this.up, this.pb.divideScalar(L)); } }
  /** 塔和锁上的小灯：灭着是磨砂玻璃泡，亮了自己发光。玩法改的还是同一个 color */
  private bulb(o: THREE.Mesh) {
    const old = o.material as THREE.MeshBasicMaterial, m = this.own(new THREE.MeshStandardMaterial({ color: old.color.getHex(), roughness: 0.18 })); o.material = m; o.geometry = this.own(new THREE.SphereGeometry(0.135, 18, 14)); o.castShadow = true; this.bulbs.push({ m });
    const cap = new THREE.Mesh(this.own(new THREE.CylinderGeometry(0.075, 0.095, 0.10, 14)), this.own(new THREE.MeshStandardMaterial({ color: 0x59646c, roughness: 0.5, metalness: 0.3 }))); cap.position.y = 0.15; cap.castShadow = true; o.add(cap); const arm = new THREE.Mesh(this.own(new THREE.BoxGeometry(0.035, 0.035, 0.42)), cap.material as THREE.Material), hook = new THREE.Mesh(this.own(new THREE.BoxGeometry(0.03, 0.12, 0.03)), cap.material as THREE.Material); arm.position.set(0, 0.29, -0.18); hook.position.set(0, 0.23, 0); arm.castShadow = true; o.add(arm, hook);
  }
  /** 塔名：原来是飘在屋顶上的白牌子，换成挂在檐口的木牌 */
  private names(T: any) {
    const N = ['鹿塔', '熊塔', '狐狸塔']; const old = this.P.root.children.filter((o) => (o as THREE.Sprite).isSprite && Math.abs(o.position.y - (Y1 + 6)) < 0.01); old.forEach((o) => { o.visible = false; (o as THREE.Sprite).material = this.own(new THREE.SpriteMaterial({ visible: false })); });
    const wood = this.own(new THREE.MeshStandardMaterial({ color: 0x5d4433, roughness: 0.9 })), bg = this.own(new THREE.BoxGeometry(1.42, 0.54, 0.07)), rg = this.own(new THREE.BoxGeometry(0.03, 0.22, 0.03));
    T.lights.forEach((l: THREE.Mesh, i: number) => { const t = this.paint(384, 128, (c) => { const g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#e9cf9f'); g.addColorStop(1, '#d6b47c'); c.fillStyle = g; c.fillRect(0, 0, 384, 128); let s = 3 + i; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647); for (let k = 0; k < 46; k++) { c.strokeStyle = `rgba(120,80,40,${0.05 + r() * 0.14})`; c.lineWidth = 0.6 + r() * 1.8; const y = r() * 128; c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(120, y + r() * 8 - 4, 260, y + r() * 8 - 4, 384, y + r() * 6 - 3); c.stroke(); } c.strokeStyle = '#8a5c34'; c.lineWidth = 7; c.strokeRect(5, 5, 374, 118); c.fillStyle = '#4a2c18'; c.font = '700 80px "QHD Round", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(N[i], 192, 70); });
      const g = new THREE.Group(), face = new THREE.Mesh(this.own(new THREE.PlaneGeometry(1.34, 0.46)), this.own(new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 }))), b = new THREE.Mesh(bg, wood); face.position.z = 0.037; b.castShadow = true; face.receiveShadow = true; g.add(b, face); for (const s of [-1, 1]) { const q = new THREE.Mesh(rg, wood); q.position.set(s * 0.5, 0.36, 0); g.add(q); } g.position.set(l.position.x, Y1 + 3.72, l.position.z + 0.42); g.rotation.x = -0.05; this.group.add(g); });
  }
  /** 拼水管的格子：调试线换成细铜杆 */
  private cage(g: THREE.Object3D) {
    const l = g.children.find((o) => (o as THREE.LineSegments).isLineSegments) as THREE.LineSegments | undefined; if (!l) return; const p = l.geometry.getAttribute('position'), n = p.count / 2, o = new THREE.InstancedMesh(this.own(new THREE.CylinderGeometry(1, 1, 1, 6)), this.own(new THREE.MeshStandardMaterial({ color: 0xc08a3e, roughness: 0.35, metalness: 0.45 })), n), a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), M = new THREE.Matrix4(); let ext = 0; for (let i = 0; i < p.count; i++) ext = Math.max(ext, Math.abs(p.getX(i)));
    for (let i = 0; i < n; i++) { a.fromBufferAttribute(p, i * 2); b.fromBufferAttribute(p, i * 2 + 1); d.subVectors(b, a); const L = d.length(); q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); const m = a.clone().add(b).multiplyScalar(0.5), edge = [m.x, m.z].filter((v) => Math.abs(Math.abs(v) - ext) < 0.01).length + (m.y < 0.01 || m.y > ext * 2 - 0.01 ? 1 : 0), r = edge >= 2 ? 0.014 : 0.0055; o.setMatrixAt(i, M.compose(m, q, new THREE.Vector3(r, L, r))); }
    o.castShadow = true; this.own(o); l.visible = false; (l.material as THREE.Material).visible = false; g.add(o);
  }
  /** 玻璃瓶：正面透、边上亮 */
  private glass(g: THREE.Object3D) { g.traverse((o) => { const q = o as THREE.Mesh, m = q.material as THREE.MeshStandardMaterial; if (!q.isMesh || !m.transparent) return; const n = this.own(new THREE.MeshStandardMaterial({ color: 0xeaf7fc, transparent: true, opacity: 1, roughness: 0.08, depthWrite: false })); n.customProgramCacheKey = () => 'ch6_glass'; n.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float gf=pow(1.-abs(dot(normalize(normal),normalize(vViewPosition))),2.2); diffuseColor.a=mix(.10,.88,gf); outgoingLight+=vec3(.55,.72,.80)*gf*.5;\n#include <opaque_fragment>'); }; q.material = n; q.castShadow = false; }); }
  private paint(w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d')!); const t = this.own(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
  /** 结在窗上的霜：四角往里长的冰花 */
  private frost(win: THREE.Mesh[], lock: THREE.Mesh) {
    const t = this.paint(512, 512, (c) => { const g = c.createRadialGradient(256, 256, 40, 256, 256, 360); g.addColorStop(0, '#cfe3f1'); g.addColorStop(0.55, '#dcebf6'); g.addColorStop(1, '#f7fbff'); c.fillStyle = g; c.fillRect(0, 0, 512, 512); let s = 9; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647); c.lineCap = 'round';
      const fern = (x: number, y: number, a: number, L: number, w: number, d: number) => { const n = 7; for (let i = 0; i < n; i++) { const nx = x + Math.cos(a) * (L / n), ny = y + Math.sin(a) * (L / n); c.strokeStyle = `rgba(255,255,255,${0.55 + 0.4 * r()})`; c.lineWidth = w * (1 - (i / n) * 0.7); c.beginPath(); c.moveTo(x, y); c.lineTo(nx, ny); c.stroke(); if (d > 0) for (const k of [-1, 1]) fern(nx, ny, a + k * (0.85 + r() * 0.2), L * 0.42 * (1 - (i / n) * 0.75), w * 0.55, d - 1); x = nx; y = ny; a += (r() - 0.5) * 0.24; } };
      for (let i = 0; i < 18; i++) { const q = r() * 4, e = Math.floor(q), f = (q - e) * 512, [x, y, a] = [[f, 0, Math.PI / 2], [512, f, Math.PI], [f, 512, -Math.PI / 2], [0, f, 0]][e]; fern(x, y, a + (r() - 0.5) * 0.9, 120 + r() * 170, 5, 2); } for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(255,255,255,${r() * 0.6})`; c.beginPath(); c.arc(r() * 512, r() * 512, 0.6 + r() * 1.8, 0, 7); c.fill(); } });
    const m = this.own(new THREE.MeshStandardMaterial({ map: t, roughness: 0.45, emissive: 0xaac4da, emissiveIntensity: 0.12, emissiveMap: t })); for (const o of [...win, lock]) o.material = m;
  }
  /** 三根试验用的冰条：纯冰、掺了雪、掺了木屑 */
  private bars(L: THREE.Mesh[]) {
    L.forEach((o, i) => { let s = 5 + i; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647), t = this.paint(512, 64, (c) => { c.fillStyle = ['#bfe2f3', '#dfe3cf', '#d6bd92'][i]; c.fillRect(0, 0, 512, 64); for (let k = 0; k < (i ? 900 : 60); k++) { c.save(); c.translate(r() * 512, r() * 64); c.rotate(r() * 6.3); c.fillStyle = i === 0 ? `rgba(255,255,255,${r() * 0.5})` : i === 1 ? `rgba(${r() < 0.5 ? '255,255,250' : '176,172,130'},.5)` : `rgba(${r() < 0.5 ? '240,214,160' : '140,98,56'},.7)`; c.fillRect(0, 0, i ? 3 + r() * 9 : 18 + r() * 40, i ? 1.6 + r() * 2 : 1); c.restore(); } }); (o.material as THREE.Material) = this.own(new THREE.MeshStandardMaterial({ map: t, roughness: i ? 0.5 : 0.18 })); });
  }
  /** 红旗：会飘的布，中间一朵雪花 */
  private cloth(o: THREE.Mesh, frozen: boolean) {
    const g = this.own(new THREE.PlaneGeometry(0.86, 0.46, 14, 4)), t = P_tex(this), w = { value: 0 }, m = this.own(new THREE.MeshStandardMaterial({ map: t, side: THREE.DoubleSide, roughness: 0.85 })); m.customProgramCacheKey = () => 'ch6_cloth'; m.onBeforeCompile = (s) => { s.uniforms.uW = w; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uW;').replace('#include <beginnormal_vertex>', 'float kx=position.x+.43; vec3 objectNormal=normalize(vec3(-cos(kx*9.-uW)*.55*kx,0.,1.));').replace('#include <begin_vertex>', 'vec3 transformed=position; transformed.z+=sin(kx*9.-uW)*.085*kx; transformed.y-=kx*kx*.06; transformed.y*=1.-kx*.22;'); };
    o.geometry = g; o.material = m; o.castShadow = true; o.receiveShadow = true; if (!frozen) this.cloths.push(w);
  }

  // ======================= 光 =======================
  private look() {
    const q = (window as any).__qhd, un = this.un, r = q.renderer as THREE.WebGLRenderer, U = this.U; q.sunOff = SUN6.clone().multiplyScalar(40).toArray(); // SnowLook 离开时会还原
    for (const ps of q.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.12; b.strength = 0.20; un.push(() => { b.threshold = a; b.strength = c; }); }
    for (const ps of q.composer?.passes ?? []) { const u = (ps as { uniforms?: Record<string, { value: any }> }).uniforms; if (!u?.uVig || !u.warmDark) continue; const k = ['uFx', 'sat', 'uContrast', 'uVig'].filter((n) => u[n]).map((n) => [n, u[n].value] as const), a = u.warmDark.value.clone(), b = u.gold.value.clone(); if (u.uFx) u.uFx.value = 1; u.sat.value = 1.04; u.uContrast.value = 1.05; u.uVig.value = 0.88; u.warmDark.value.set(-0.006, 0.0, 0.012); u.gold.value.set(1.02, 1.005, 0.98); un.push(() => { for (const [n, v] of k) u[n].value = v; u.warmDark.value.copy(a); u.gold.value.copy(b); }); }
    (window as any).__qhdMsaa = true; un.push(() => { (window as any).__qhdMsaa = false; }); void r; toneTo(U, this.P.look6.sky, 1);
    q.scene.traverse((o: THREE.Object3D) => { const l = o as THREE.DirectionalLight; if (l.isDirectionalLight && l.castShadow) { const nb = l.shadow.normalBias, sr = l.shadow.radius; l.shadow.normalBias = 0.022; l.shadow.radius = 1.1; un.push(() => { l.shadow.normalBias = nb; l.shadow.radius = sr; }); } });
    (window as any).__qhdPreRender = (c: THREE.PerspectiveCamera) => this.sort(c); un.push(() => { (window as any).__qhdPreRender = undefined; });
  }
  update(dt: number, t: number) {
    if (!this.ready) return; const U = this.U; toneTo(U, this.P.look6.sky, this.first ? 1 : Math.min(1, dt * 0.55)); this.first = false; U.uT.value = t; { const a = this.P.water.aur, q = U.uAurP.value; q.set(a.gain, a.rise, q.z + dt * a.run, a.pink); /* 极光亮起来，雪地和山也染上一层绿 */ const w = Math.max(0, a.gain * a.rise - 1) * U.uAur.value; if (w > 0.01) { U.uHi.value.lerp(AURORA, Math.min(1, dt * w * 0.45)); U.uLo.value.lerp(AURORA2, Math.min(1, dt * w * 0.35)); } } const st = this.P.look6.sky === 'storm' ? 1 : 0.12; U.uGust.value += (Math.max(st, (this.P.sled.rush()?.k ?? 0) * 0.8) - U.uGust.value) * Math.min(1, dt * 1.5); U.uRun.value.set(this.P.sled.gait.ph, this.P.sled.gait.k); this.tie(); { const g = this.P.giant.body.position, x = g.x - this.eye.x, z = g.z - this.eye.z, v = x * x + z * z < 6400; for (const o of this.colossus) o.visible = v; for (const q of this.afar) q.o.visible = Math.hypot(q.x - this.eye.x, q.z - this.eye.z) < q.r; if (this.pool) this.pool.visible = (!!this.P.s.open && this.P.s.stage !== 'sled') || this.eye.z < -70 || this.eye.y > 26; } for (const { m } of this.bulbs) { const off = m.color.getHex() === 0x9aa7b2; m.emissive.copy(m.color); m.emissiveIntensity = off ? 0.03 : 1.25; } let ni = 0; for (const id in this.P.g.actors) { const a = this.P.g.actors[id as 'oudi']; if (ni < 8) U.uFt.value[ni++].set(a.pos.x - this.P.O.x + this.foot(id, a, 0), a.pos.y, a.pos.z - this.P.O.z + this.foot(id, a, 1)); const m = a?.root.getObjectByName('model_' + id); if (m) m.visible = id === this.P.g.active || (() => { const x = a.pos.x - this.P.O.x - this.eye.x, z = a.pos.z - this.eye.z; return x * x + z * z < (this.P.sled.riding ? 676 : 2116) && x * this.dir.x + z * this.dir.z > -6; })(); /* 隔着半座山的人、在镜头背后很远的人不用画 */ } for (const w of this.cloths) w.value += dt * (5 + U.uGust.value * 13);
  }
  /** 进了倒挂的小屋：外面的雪山先收起来 */
  indoor(on: boolean) { this.group.visible = !on; this.first = true; const c = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined; if (c) { if (on && !this.far0) { this.far0 = c.far; c.far = 34; } else if (!on && this.far0) { c.far = this.far0; this.far0 = 0; } c.updateProjectionMatrix(); } } private far0 = 0;
  /** 跳到某一段：天色马上换好 */
  snap() { this.first = true; }
  dispose() { if (this.far0) this.indoor(false); this.dead = true; for (const id in this.P.g.actors) { const m = this.P.g.actors[id as 'oudi']?.root.getObjectByName('model_' + id); if (m) m.visible = true; } for (const f of this.un.reverse()) f(); this.un = []; if (this.veil) { clearTimeout(this.veilT); this.veil.remove(); this.veil = null; } this.group.removeFromParent(); for (const x of this.res) x.dispose(); this.res = []; this.kinds = []; }
}
let cv: HTMLCanvasElement | null = null;
function P_tex(a: Ch6Art) {
  if (!cv) { cv = document.createElement('canvas'); cv.width = 256; cv.height = 136; const c = cv.getContext('2d')!; c.fillStyle = '#c23126'; c.fillRect(0, 0, 256, 136); c.fillStyle = 'rgba(255,248,236,.95)'; c.fillRect(0, 12, 256, 7); c.fillRect(0, 117, 256, 7); c.strokeStyle = '#fff6e8'; c.lineWidth = 8; c.lineCap = 'round'; c.translate(118, 68); for (let i = 0; i < 6; i++) { c.rotate(Math.PI / 3); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -36); c.moveTo(0, -22); c.lineTo(-10, -31); c.moveTo(0, -22); c.lineTo(10, -31); c.stroke(); } }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; (a as any).res.push(t); return t;
}
