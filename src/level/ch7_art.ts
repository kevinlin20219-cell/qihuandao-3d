// 第七章正式美术：把环境装进来，灰盒的地面、方块道具收起来，会动的零件挂到原来的位置上。
// 只管外观：碰撞、坐标、流程一律不动。网址带 ?ch7art=0（或没有美术资源）时就是原来的灰盒。
import * as THREE from 'three';
import { veil } from '../ui2/chapter_ui';
import type { Ch7Play } from './chapter7_play';
import { Bed7 } from './ch7_bed';
import { Hang7 } from './ch7_hang';
import { dress, live, pitGlow, shafts } from './ch7_dress';
import { ISLES, PIT } from './ch7_layout';
import { HERO_FILES, hero7 } from './ch7_hero';
import { beam7, glass7, mat7, mist7, peak7, peakGeo, river7, PEAKS_LAND, PEAKS_SKY, sea7, sky7, SUN7, toneTo, uniforms7, type Uni } from './ch7_mat';
import type { MistArt } from './ch7_mistart';
import { Petals } from './ch7_petals';
import { water7, type WheelWater } from './ch7_water';

type Rng = [number, number, string]; interface MeshToc { us: number; c: number[]; q: number; n: number; p: Rng; nr: Rng; uv: Rng; m: Rng; col: Rng; l: Rng; i: Rng }
interface Toc { meshes: Record<string, MeshToc>; inst: Record<string, any>; data: Record<string, Rng> }
const TYPES: Record<string, any> = { i1: Int8Array, u1: Uint8Array, i2: Int16Array, u2: Uint16Array, u4: Uint32Array, f4: Float32Array };
const Q7 = () => (window as any).__qhd;
const HIDE = new THREE.MeshBasicMaterial({ visible: false });

export class Ch7Art {
  static start(P: Ch7Play): Ch7Art | null {
    const q = new URLSearchParams(location.search), base = q.get('ch7art') ?? (window as any).__DEFAULT_MODELS?.ch7art; if (!base || base === '0' || q.has('gray')) return null;
    const a = new Ch7Art(P, base); void a.load(); return a;
  }
  ready = false; private pit: THREE.Object3D | null = null; loaded = false; U: Uni; sky = new THREE.Group(); land = new THREE.Group(); both = new THREE.Group(); private dead = false; private veil: HTMLElement | null = null; private veilT = 0; private res: { dispose(): void }[] = []; private un: (() => void)[] = []; private toc!: Toc; private buf!: ArrayBuffer; private b0 = 0; M: Record<string, THREE.ShaderMaterial> = {}; mistOp = { value: 0.5 }; clod: THREE.Object3D | null = null; pre: THREE.Object3D | null = null; petals: Petals | null = null; fog: MistArt | null = null; wet: WheelWater | null = null; shaft: THREE.Object3D | null = null; puffOp = { value: 0.5 }; private lampL: Float32Array | null = null; private pl: THREE.PointLight[] = []; lampAt: [number, number, number, number, number][] = []; private feet = new THREE.Vector3();
  constructor(private P: Ch7Play, private base: string) { this.U = uniforms7(P.sh.world(0, 0, 0)); this.sky.name = 'c7a_sky'; this.land.name = 'c7a_land'; this.both.name = 'c7a_both'; }

  private cover(on: boolean) {
    if (on) { this.veil = veil('ch7veil', '雾慢慢散开……', 'theme'); this.veilT = window.setTimeout(() => this.cover(false), 180000); }
    else if (this.veil) { clearTimeout(this.veilT); const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  private async load() {
    const P = this.P, Q = (window as any).__qhd; this.cover(true);
    try {
      const img = (f: string) => fetch(this.base + f).then((r) => { if (!r.ok) throw new Error(f + ' ' + r.status); return r.blob(); }).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
      const data = async () => { const r = await fetch(this.base + 'ch7.wasm'); if (!r.ok) throw new Error('ch7.wasm ' + r.status); const b = new Uint8Array(await r.arrayBuffer()); return b[0] === 0x1f && b[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b.buffer; };
      const HK = Object.entries(HERO_FILES), hb = this.base.replace(/ch7_env\/$/, 'hero_v1/'), himg = (f: string) => fetch(hb + f + '.webp').then((r) => { if (!r.ok) throw new Error(f + ' ' + r.status); return r.blob(); }).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
      const [heroB, raw, col, hgt, leaf, seaB, pkC, pkL] = await Promise.all([Promise.all(HK.map(([, f]) => himg(f))), data(), img('tiles.webp'), img('tiles_h.webp'), img('leaf.webp'), img('sea.webp'), img('peak.webp'), img('peak_l.webp')]); if (this.dead) return;
      const h = new Uint32Array(raw, 0, 2); if (h[0] !== 0x37484351) throw new Error('ch7.wasm 不是第七章的模型包'); this.buf = raw; this.b0 = 8 + h[1]; this.toc = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 8, h[1])));
      this.textures(col, hgt, leaf); this.heroTex(heroB); this.seaTex(seaB); this.peakTex(pkC, pkL); this.build(); this.tone(true); P.root.add(this.sky, this.land, this.both); this.root0(); this.ready = true; this.buf = null as unknown as ArrayBuffer;
      try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(P.root, Q.camera, Q.scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
    } catch (e) { console.error('第七章美术加载失败，先用灰盒', e); if (!this.ready) for (const g of [this.sky, this.land, this.both]) g.removeFromParent(); }
    this.loaded = true; this.cover(false);
  }
  private own<T extends { dispose(): void }>(x: T) { this.res.push(x); return x; }
  /** 传到显卡以后，内存里这份就不留了 */
  private free(t: THREE.Texture) { t.onUpdate = () => { (t.image as { data: any }).data = null; }; }
  private textures(col: ImageBitmap, hgt: ImageBitmap, leaf: ImageBitmap) {
    const px = (b: ImageBitmap, k: number, h: number) => { const c = document.createElement('canvas'); c.width = c.height = h; const x = c.getContext('2d', { willReadFrequently: true })!; x.drawImage(b, (k % 4) * (h + 32) + 16, (k >> 2) * (h + 32) + 16, h, h, 0, 0, h, h); return x.getImageData(0, 0, h, h).data; }, w = col.width / 4 - 32, n = 16, d = new Uint8Array(w * w * n * 4);
    for (let k = 0; k < n; k++) { const a = px(col, k, w), b = px(hgt, k, w), o = k * w * w * 4; for (let i = 0; i < a.length; i += 4) { d[o + i] = a[i]; d[o + i + 1] = a[i + 1]; d[o + i + 2] = a[i + 2]; d[o + i + 3] = b[i]; } } col.close(); hgt.close();
    const an = Math.min(8, (window as any).__qhd?.renderer?.capabilities?.getMaxAnisotropy?.() ?? 1), t = this.own(new THREE.DataArrayTexture(d, w, w, n)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.needsUpdate = true; this.U.tT.value = t; this.free(t);
    const f = this.own(new THREE.Texture(leaf as unknown as HTMLImageElement)); f.flipY = false; f.premultiplyAlpha = false; f.magFilter = THREE.LinearFilter; f.minFilter = THREE.LinearMipmapLinearFilter; f.generateMipmaps = true; f.anisotropy = Math.min(4, an); f.needsUpdate = true; this.U.tF.value = f;
  }
  /** 通用精修的贴图：石头颜色、法线、细节，三张叶子，一张树皮 */
  private heroTex(L: ImageBitmap[]) { const an = Math.min(4, (window as any).__qhd?.renderer?.capabilities?.getMaxAnisotropy?.() ?? 1); Object.keys(HERO_FILES).forEach((k, i) => { const t = this.own(new THREE.Texture(L[i] as unknown as HTMLImageElement)); t.flipY = false; t.premultiplyAlpha = false; if (k === 'tHD' || k === 'tBk') t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.needsUpdate = true; this.U[k].value = t; }); }
  /** 云海贴图：三张灰度图横着排（高低、受光、透气） */
  private seaTex(b: ImageBitmap) {
    const n = b.height, c = document.createElement('canvas'); c.width = b.width; c.height = n; const x = c.getContext('2d', { willReadFrequently: true })!; x.drawImage(b, 0, 0); b.close(); const a = x.getImageData(0, 0, c.width, n).data, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let i = 0; i < n; i++) { const o = (y * n + i) * 4; for (let k = 0; k < 3; k++) d[o + k] = a[(y * c.width + i + k * n) * 4]; d[o + 3] = 255; }
    const t = this.own(new THREE.DataTexture(d, n, n)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; this.free(t); this.U.tS.value = t;
  }
  /** 石峰：半大的一张（左边颜色、右边自己发亮），足尺的一张（受光、透气、朝上、轮廓，四张灰度图横着排） */
  private peakTex(c: ImageBitmap, l: ImageBitmap) {
    const rd = (b: ImageBitmap, k: number, n: number) => { const e = document.createElement('canvas'); e.width = b.width / n; e.height = b.height; const x = e.getContext('2d', { willReadFrequently: true })!; x.drawImage(b, -k * e.width, 0); return x.getImageData(0, 0, e.width, e.height).data; };   // 一格一格读，整张太大有的平板画布装不下
    const w = c.width / 2, h = c.height, W = l.width / 4, H = l.height, p = new Uint8Array(rd(c, 0, 2)), q = new Uint8Array(W * H * 4); { const e = rd(c, 1, 2); for (let i = 0; i < e.length; i += 4) p[i + 3] = e[i]; } for (let k = 0; k < 4; k++) { const g = rd(l, k, 4); for (let i = 0; i < g.length; i += 4) q[i + k] = g[i]; } c.close(); l.close();
    for (const [n, d, x, y] of [['tP', p, w, h], ['tQ', q, W, H]] as const) { const t = this.own(new THREE.DataTexture(d, x, y)); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; this.free(t); this.U[n].value = t; }
  }
  private arr(r: Rng) { const T = TYPES[r[2]]; return new T(this.buf.slice(this.b0 + r[0], this.b0 + r[0] + r[1] * T.BYTES_PER_ELEMENT)); }
  has(n: string) { return !!this.toc.meshes[n]; }
  geo(name: string) {
    const t = this.toc.meshes[name]; if (!t) throw new Error('没有这件模型：' + name); const g = this.own(new THREE.BufferGeometry()), d = this.arr(t.i) as Uint32Array; for (let i = 1; i < d.length; i++) d[i] = (d[i] + d[i - 1]) >>> 0; g.setIndex(new THREE.BufferAttribute(t.n < 65536 ? Uint16Array.from(d) : d, 1));
    const p = this.arr(t.p) as Int16Array, f = new Float32Array(t.n * 3); for (let i = 0; i < t.n; i++) for (let k = 0; k < 3; k++) f[i * 3 + k] = (p[i * 4 + k] / 32767) * t.q + t.c[k]; g.setAttribute('position', new THREE.BufferAttribute(f, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(this.arr(t.nr), 4, true)); { const u = this.arr(t.uv) as Int16Array, k = t.us / 32767, v = new Float32Array(u.length); for (let i = 0; i < u.length; i++) v[i] = u[i] * k; g.setAttribute('aU', new THREE.BufferAttribute(v, 2)); } g.setAttribute('aM', new THREE.BufferAttribute(this.arr(t.m), 4)); g.setAttribute('aC', new THREE.BufferAttribute(this.arr(t.col), 4, true)); g.setAttribute('aL', new THREE.BufferAttribute(this.arr(t.l), 4, true)); g.computeBoundingSphere(); return g;
  }
  /** 做好的一件：solid 实心、ground 能接住人物影子的地面、leaf 叶子 */
  mesh(name: string, m: string, parent?: THREE.Object3D) { const o = new THREE.Mesh(this.geo(name), this.M[m]); o.name = 'c7a_' + name; o.receiveShadow = m.startsWith('ground'); if (m === 'glass') o.renderOrder = 2; o.castShadow = false; parent?.add(o); return o; }
  private build() {
    const U = this.U; this.M = { solid: this.own(mat7(U)), ground: this.own(mat7(U, { recv: true })), leaf: this.own(mat7(U, { leaf: true, sway: 0.018 })), crown: this.own(mat7(U, { leaf: true, sway: 0.05 })), solidT: this.own(mat7(U, { tree: true })), groundT: this.own(mat7(U, { recv: true, tree: true })), leafT: this.own(mat7(U, { leaf: true, sway: 0.018, tree: true })), water: this.own(water7(U)), river: this.own(river7(U)), hrock: this.own(hero7(U, 'rock')), hrockT: this.own(hero7(U, 'rock', true)), hleaf: this.own(hero7(U, 'leaf')), hleafT: this.own(hero7(U, 'leaf', true)), beam: this.own(beam7(U)), glass: this.own(glass7(U)), mist: this.own(mist7(U, this.mistOp)), puff: this.own(mist7(U, this.puffOp)) };
    const s = sky7(U); this.own(s.geometry); this.own(s.material as THREE.Material); this.both.add(s); { const low = new URLSearchParams(location.search).get('quality') === 'low', o = sea7(U, low ? 13 : 26); this.own(o.geometry); this.own(o.material as THREE.Material); this.sky.add(o); const T = this.arr(this.toc.data.peaks) as Float32Array, pm = this.own(peak7(U)); for (const [to, list, x, z, y] of [[this.sky, PEAKS_SKY, 0, -30, -24], [this.land, PEAKS_LAND, PIT[0], PIT[1], -3]] as const) { const p = new THREE.Mesh(this.own(peakGeo(T, list, x, z, y)), pm); p.name = 'c7a_peaks'; p.frustumCulled = false; p.renderOrder = -8; to.add(p); } }
    for (const n of Object.keys(this.toc.meshes)) { const [z, k] = n.split('.'); if (!k) continue; this.mesh(n, k.split('_')[0] + (k.includes('_pit') ? 'T' : ''), z.startsWith('land') ? this.land : z.startsWith('all') ? this.both : this.sky); }
    // 两盏跟着主角走的点光：最近的两盏亮着的灯，照在人身上（场景自己的灯光是烘好的，不受影响）
    if (this.toc.data.lamps) this.lampL = this.arr(this.toc.data.lamps) as Float32Array; for (let i = 0; i < 2; i++) { const l = new THREE.PointLight(0xffb066, 0, 9, 1.6); l.name = 'c7a_lamp'; this.both.add(l); this.pl.push(l); }
    // 辉光：灯、月亮、极光边上化开一点
    for (const ps of Q7()?.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { ps.threshold = 1.02; ps.strength = 0.34; ps.radius = 0.7; this.glare.push(ps); }
    // 边缘平滑：第二、四章用的同一个公用开关，帧数不够时公用那边会先关它
    const w = window as any; w.__qhdMsaa = true; this.un.push(() => { w.__qhdMsaa = false; }); for (const ps of Q7()?.composer?.passes ?? []) { const u = ps.uniforms; if (u?.uFx) { const v = u.uFx.value; u.uFx.value = 1; this.un.push(() => { u.uFx.value = v; }); } }
  }
  /** 把灰盒的一件藏起来，换上做好的模型；keep = 里面还要留着的 */
  skin(o: THREE.Object3D, list: [string, string][], keep: (THREE.Object3D | null)[] = []) { const L: THREE.Mesh[] = []; const walk = (q: THREE.Object3D) => { if (keep.includes(q)) return; if ((q as THREE.Mesh).isMesh && !q.name.startsWith('c7a_') && !((q as THREE.Mesh).material as THREE.MeshBasicMaterial).map) (q as THREE.Mesh).material = HIDE; for (const c of q.children) walk(c); }; walk(o); for (const [n, m] of list) if (this.has(n)) L.push(this.mesh(n, m, o)); return L; }
  hide(...L: (THREE.Object3D | null | undefined)[]) { for (const o of L) if (o) this.skin(o, []); }
  /** 灰盒里被换掉的东西藏起来 */
  private root0() { const P = this.P; P.root.traverse((q) => { if (/^(ch7_)?ch7_(sky|ground|props_sky|props_land|aurora)$/.test(q.name) && (q as THREE.Mesh).isMesh) (q as THREE.Mesh).material = HIDE; }); this.hide(...P.sh.lumps); dress(this, P); this.bed = this.own(new Bed7(this, P)); if (this.clod) this.hang = new Hang7(this, P); this.shaft = shafts(this, P); this.pit = pitGlow(this, P); { const g = this.sky.getObjectByName('c7a_sky.ground_cherry') as THREE.Mesh | undefined; if (g) { this.petals = new Petals(this.U, P, g.geometry, (o) => this.own(o)); this.sky.add(this.petals.mesh); } } }
  private bed: Bed7 | null = null; private hang: Hang7 | null = null; private inside = false; private glare: { threshold: number; strength: number }[] = [];
  tone(now = false, dt = 0) { const P = this.P, L = P.look7; { const hi = L.sky === 'gold' && (P.sh.place === 'sky' || P.side.crown.up); for (const g of this.glare) { g.threshold = hi ? 1.7 : 1.02; g.strength = hi ? 0.2 : 0.34; } } toneTo(this.U, L.sky, now || L.jump ? 1 : Math.min(1, dt * 0.8), L.thin, L.sky === 'gold' && P.sh.place === 'sky'); }
  update(dt: number, t: number) {
    if (!this.ready) return; const U = this.U, P = this.P; U.uT.value = t; this.tone(false, dt); if (this.pit) this.pit.visible = P.s.stage !== 'done'; { const off = P.side.indoor; if (off !== this.inside) { this.inside = off; for (const o of this.sky.children) if (/^c7a_(sky\.(ground|solid|leaf)(_(glass|wheel|cherry|pipe))?|petals)$/.test(o.name)) o.visible = !off; P.sh.tree.visible = !off; for (const k of ISLES) P.sh.span(k).visible = !off; } } const top = P.side.crown.up; U.uTop.value = top ? 1 : 0; if (P.sh.place !== 'sky' && P.look7.sky === 'night') { const f = U.uFog2.value; f.x = top ? 34 : 13; f.y = top ? 330 : 105; } live(this, P, dt, t); this.bed?.update(dt); this.hang?.update(); this.near(dt); if (Q7()) Q7().sunOff = [SUN7.x * 38, SUN7.y * 38, SUN7.z * 38]; const s = P.sh.place === 'sky'; this.sky.visible = s; this.land.visible = !s; U.uCloudY.value = s ? -24 : -3; let i = 0; for (const a of Object.values(P.g.actors)) if (i < 8 && a.root.visible) { a.root.getWorldPosition(this.feet); U.uFeet.value[i++].set(this.feet.x, this.feet.y, this.feet.z, 1); this.sole(a.root, U.uSole.value, i - 1); } for (; i < 8; i++) { U.uFeet.value[i].y = -99; U.uSole.value[i * 2].y = U.uSole.value[i * 2 + 1].y = -99; } U.uA2C.value = Q7()?.composer?.readBuffer?.samples > 0 ? 1 : 0; if (s) this.petals?.update(dt, t);
  }
  private bones = new WeakMap<THREE.Object3D, THREE.Object3D[]>();
  /** 两只脚各在哪、朝哪：脚底下单独压一块影子 */
  private sole(root: THREE.Object3D, out: THREE.Vector4[], k: number) {
    let b = this.bones.get(root); if (!b) { b = []; for (const s of ['Left', 'Right']) for (const n of ['Foot', 'Toe_End']) { const o = root.getObjectByName(s + n); if (o) b.push(o); } if (b.length === 4) this.bones.set(root, b); else return void (out[k * 2].y = out[k * 2 + 1].y = -99); }
    for (const o of b) o.updateWorldMatrix(true, false); // 先把骨头摆到这一帧的位置再读，不然影子落在上一步踩过的地方
    for (let i = 0; i < 2; i++) { const p = b[i * 2].matrixWorld.elements, q = b[i * 2 + 1].matrixWorld.elements; out[k * 2 + i].set((p[12] + q[12]) / 2, q[13] - 0.04, (p[14] + q[14]) / 2, Math.atan2(q[12] - p[12], q[14] - p[14])); }
  }
  /** 离主角最近的两盏亮着的灯 */
  private near(dt: number) {
    const L = this.lampL; if (!L) return; const p = this.P.local(), G = this.U.uG.value as Float32Array, B: { d: number; i: number }[] = [{ d: 1e9, i: -1 }, { d: 1e9, i: -1 }], N = L.length / 5; for (let i = 0; i < N; i++) { const g = G[L[i * 5 + 4]]; if (g < 0.3) continue; const d = ((L[i * 5] - p.x) ** 2 + (L[i * 5 + 1] - p.y - 0.8) ** 2 + (L[i * 5 + 2] - p.z) ** 2 + 0.4) / (L[i * 5 + 3] * g); if (d < B[0].d) { B[1] = B[0]; B[0] = { d, i }; } else if (d < B[1].d) B[1] = { d, i }; }
    B.forEach((b, k) => { const l = this.pl[k], on = b.i >= 0 && b.d < 40, to = on ? L[b.i * 5 + 3] * G[L[b.i * 5 + 4]] * 4.2 : 0; if (on && l.userData.i !== b.i) { if (l.intensity < 0.15) { l.position.set(L[b.i * 5], L[b.i * 5 + 1], L[b.i * 5 + 2]); l.userData.i = b.i; } else l.intensity += (0 - l.intensity) * Math.min(1, dt * 9); } else l.intensity += (to - l.intensity) * Math.min(1, dt * 5); });
  }
  /** 一组灯亮不亮：0 平台 1–4 四座岛 5–8 四座桥 9–11 路灯 12 石座 13 大圆坑 … */
  lamp(i: number, k: number) { this.U.uG.value[i] = k; }
  dispose() { this.dead = true; for (const f of this.un.reverse()) f(); this.un = []; this.cover(false); this.veil?.remove(); for (const g of [this.sky, this.land, this.both]) g.removeFromParent(); for (const r of this.res) r.dispose(); this.res = []; }
}
