// 结束动画回顾里的道具：第二章孩子们划的那条木筏（同一个模型）、筏边的水花、第三章夜里的湖面。只在那两个镜头里显示。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Ch7Play } from './chapter7_play';
import type { loadGLB } from '../assets';
import { pick } from './ch7_far';

/** 河面高度（tools/envart/ch7/land7.py 里河的水面） */
const WATER = 10.48, N = 170;
/** 河中心线：和 land7.py 里的弯法一样 */
const mid = (z: number) => 32 + 3.5 * Math.sin(((z + 36) / 21) * 2.4);
const LAKE = { y: 32.05, c: [92, -190] as [number, number], light: [116, -246] as [number, number] };

export class EndProps {
  yaw = 0; private run = false; private raft = new THREE.Group(); private foam: THREE.Mesh; private spray: THREE.Points; private lake: THREE.Mesh; private uT = { value: 0 }; private seats: Partial<Record<CharId, THREE.Object3D>> = {}; private mix: THREE.AnimationMixer | null = null; private state = 0; private dead = false; private v = new THREE.Vector3();
  constructor(private P: Ch7Play) {
    const G = P.group('land'); this.raft.visible = false; this.raft.rotation.order = 'YXZ'; G.add(this.raft);
    // 筏子边上的白浪：一圈不整齐的泡沫，贴着水面
    const ring = P.tex((c) => { const im = c.createImageData(256, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const u = (x - 127.5) / 127.5, v = (y - 127.5) / 127.5, d = Math.pow(Math.pow(Math.abs(u) / 0.62, 4) + Math.pow(Math.abs(v) / 0.66, 4), 0.25), n = Math.sin(x * 0.21 + Math.sin(y * 0.13) * 2.2) * Math.sin(y * 0.17 + Math.sin(x * 0.11) * 2.6), k = Math.max(0, 1 - Math.abs(d - 1.04 - n * 0.1) / (0.2 + 0.1 * n)), i = (y * 256 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = 215 * k * k * (3 - 2 * k) * (0.8 + 0.2 * Math.sin(x * 0.09 + y * 0.05) * Math.sin(y * 0.11 - x * 0.04)); } c.putImageData(im, 0, 0); }, 256, 256);
    this.foam = new THREE.Mesh(P.track(new THREE.PlaneGeometry(4.2, 5.2).rotateX(-Math.PI / 2)), P.track(new THREE.MeshBasicMaterial({ map: ring, transparent: true, depthWrite: false, color: 0xf2f9fb, fog: false }))); this.foam.visible = false; this.foam.renderOrder = 3; G.add(this.foam);
    const geo = P.track(new THREE.BufferGeometry()); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    this.spray = new THREE.Points(geo, P.track(new THREE.PointsMaterial({ size: 0.075, color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false, fog: false, map: P.tex((c) => { const g = c.createRadialGradient(16, 16, 1, 16, 16, 15); g.addColorStop(0, '#fff'); g.addColorStop(0.5, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); }, 32, 32) }))); this.spray.frustumCulled = false; this.spray.visible = false; this.spray.renderOrder = 4; G.add(this.spray);
    // 夜里的湖：映着天光，灯塔的光在水面上拉成一条
    const m = P.track(new THREE.ShaderMaterial({ transparent: true, uniforms: { uT: this.uT, uLight: { value: new THREE.Vector2(P.O.x + LAKE.light[0], P.O.z + LAKE.light[1]) } }, vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform float uT; uniform vec2 uLight; varying vec3 vW;
float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
void main(){
  vec2 d = vW.xz - cameraPosition.xz, l = normalize(uLight - cameraPosition.xz); float r = length(d); vec2 n = d / r;
  float al = dot(d, l), ac = dot(d, vec2(-l.y, l.x)), q = clamp(r / 130., 0., 1.);
  float w1 = vn(vec2(ac * .22, al * .75 - uT * .5)), w2 = vn(vec2(ac * .7 + 9., al * 2.1 + uT * .7)), w = w1 * .6 + w2 * .4;
  vec3 c = mix(vec3(.020, .070, .165), vec3(.115, .250, .430), smoothstep(.0, .75, q + (w - .5) * .30));
  c += vec3(.05, .16, .17) * smoothstep(.52, .78, w) * (1. - q * .6);
  float wid = .030 + .030 * (1. - q), k = exp(-pow(ac / (r * wid), 2.)) * smoothstep(.40, .62, w) * smoothstep(3., 26., r);
  c += vec3(1.0, .60, .20) * k * .8;
  c = mix(c, vec3(.36, .47, .72), smoothstep(.55, 1., q) * .75);
  gl_FragColor = vec4(c, 1.);
}` }));
    this.lake = new THREE.Mesh(P.track(new THREE.CircleGeometry(135, 48).rotateX(-Math.PI / 2)), m); this.lake.position.set(LAKE.c[0], LAKE.y, LAKE.c[1]); this.lake.visible = false; G.add(this.lake);
  }
  /** 点灯以前就开始取木筏，片子放到那里时已经在了 */
  async load(get: typeof loadGLB) {
    if (this.state) return; this.state = 1; const base = new URLSearchParams(location.search).get('ch7art') ?? (window as any).__DEFAULT_MODELS?.ch7art; if (!base || base === '0') return;
    try {
      const L = await get(base + 'end_raft.wasm'), o = L.scene, P = this.P, own = () => o.traverse((c) => { const m = c as THREE.Mesh; if (/^COL_/.test(c.name)) c.visible = false; if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; P.track(m.geometry); for (const k of ([] as THREE.Material[]).concat(m.material)) { P.track(k); for (const x of Object.values(k)) if ((x as THREE.Texture)?.isTexture) P.track(x as THREE.Texture); } });
      if (this.dead) { o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; m.geometry.dispose(); for (const k of ([] as THREE.Material[]).concat(m.material)) { for (const x of Object.values(k)) if ((x as THREE.Texture)?.isTexture) (x as THREE.Texture).dispose(); k.dispose(); } }); return; }
      own(); const b = new THREE.Box3().setFromObject(o), c = b.getCenter(new THREE.Vector3()); o.position.set(-c.x, -0.43 - b.min.y, -c.z); this.raft.add(o);
      let oar: THREE.MeshStandardMaterial | null = null; o.traverse((x) => { const m = x as THREE.Mesh; if (m.isMesh && /^VIS_oar_0/.test(m.parent?.name ?? '')) { if (!oar) { oar = P.track((m.material as THREE.MeshStandardMaterial).clone()); oar.color.setRGB(0.85, 0.72, 0.55); } m.material = oar; } });
      { const red = P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: THREE.DoubleSide, map: P.tex((c) => { c.fillStyle = '#2f9fa6'; c.fillRect(0, 0, 128, 84); c.fillStyle = '#fff1c4'; c.fillRect(0, 0, 128, 9); c.fillRect(0, 75, 128, 9); c.beginPath(); c.moveTo(64, 14); c.quadraticCurveTo(90, 40, 64, 70); c.quadraticCurveTo(38, 40, 64, 14); c.fill(); c.strokeStyle = '#2f9fa6'; c.lineWidth = 3; c.beginPath(); c.moveTo(64, 22); c.lineTo(64, 70); c.stroke(); }, 128, 84) })), wood = P.track(new THREE.MeshStandardMaterial({ color: 0x8a5a30, roughness: 0.85 })), g = P.track(new THREE.PlaneGeometry(0.84, 0.54, 14, 1)), a = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) a.setZ(i, Math.sin((a.getX(i) + 0.5) * 5) * 0.07); g.computeVertexNormals(); const pole = new THREE.Mesh(P.track(new THREE.CylinderGeometry(0.03, 0.04, 2.1, 10)), wood), cloth = new THREE.Mesh(g, red); pole.position.set(0.05, 0.9, -1.5); cloth.position.set(0.5, 1.64, -1.5); pole.castShadow = cloth.castShadow = true; this.raft.add(pole, cloth); }
      for (const id of ['youyou', 'tangtuan', 'hanhan', 'paipai', 'beibei'] as CharId[]) { const s = o.getObjectByName('MK_ch2_seat_' + id); if (s) this.seats[id] = s; }
      for (const [id, n] of [['tangtuan', 1], ['hanhan', 2], ['paipai', 3], ['beibei', 4]] as [CharId, number][]) { const g = ['A', 'B'].map((k) => o.getObjectByName(`MK_oar_grip_0${n}_${k}`)).filter(Boolean) as THREE.Object3D[]; if (g.length === 2) this.grips[id] = g; } this.steer = o.getObjectByName('MK_steer') ?? null;
      const a = L.animations.find((x) => x.name === 'ANIM_raft_row'); if (a) { this.mix = new THREE.AnimationMixer(o); this.mix.clipAction(a).play(); } this.state = 2;
    } catch (e) { console.error('木筏没取到', e); this.state = 0; }
  }
  /** raft：片子里木筏正顺着急流下来；平时在树顶上往外看，它停在河中间 */
  show(raft: boolean, lake: boolean) { this.run = raft; this.spray.visible = raft; this.lake.visible = lake; if (this.bank) this.bank.visible = lake; for (const o of this.trees) { if (lake) o.layers.disableAll(); else o.layers.set(0); } }
  /** 湖边的一小块草地（从小温室那座岛上取一块），两个孩子站在上面；远处山坡上的树先不画，免得从水里长出来 */
  private bank: THREE.Group | null = null; private trees: THREE.Object3D[] = [];
  shore(x: number, y: number, z: number) {
    const P = this.P, A = P.art; if (!this.bank && A?.ready) { const G = (this.bank = new THREE.Group()), c = [-19.2, -9.6]; P.group('land').add(G); for (const n of ['ground_glass', 'leaf_glass']) { const o = A.sky.getObjectByName('c7a_sky.' + n) as THREE.Mesh | undefined; if (!o) continue; G.add(new THREE.Mesh(P.track(pick(o.geometry, (u, v, w) => Math.hypot(u - c[0], w - c[1]) < (n[0] === 'g' ? 2.9 : 1.9) + Math.sin(Math.atan2(u - c[0], w - c[1]) * 5) * 0.25 && v > -0.3 && v < 0.4, c)), o.material)); } G.scale.set(1.75, 1, 1); A.land.traverse((o) => { if (/leaf_far|solid_far|hrock_far/.test(o.name)) this.trees.push(o); }); }
    if (this.bank) this.bank.position.set(x, y, z);
  }
  /** 从树顶看得见的时候：停在河里轻轻晃 */
  rest(on: boolean, t: number) { this.raft.visible = this.foam.visible = this.run || on; if (this.raft.visible && !this.run) this.at(-36, t, 0.5); }
  /** 两只手握在哪：四个人各握自己的桨，佑佑扶舵轮（章节坐标，两个点；靠左的给左手） */
  midHand = 0; private grips: Partial<Record<CharId, THREE.Object3D[]>> = {}; private steer: THREE.Object3D | null = null;
  hands(id: CharId): THREE.Vector3[] {
    const c = Math.cos(this.yaw), s = Math.sin(this.yaw), side = (p: THREE.Vector3) => p.x * c - p.z * s; let L: THREE.Vector3[];
    if (id === 'youyou') { if (!this.steer) return []; const p = this.steer.getWorldPosition(new THREE.Vector3()).sub(this.P.O), w = Math.sin(this.uT.value * 1.6) * 0.06; L = [1, -1].map((k) => p.clone().add(new THREE.Vector3(c * k * 0.17, k * w + 0.05, -s * k * 0.17))); }
    else L = (this.grips[id] ?? []).map((o) => o.getWorldPosition(new THREE.Vector3()).sub(this.P.O).setY(o.getWorldPosition(this.v).y - this.P.O.y - (id === 'hanhan' ? 0.1 : 0)));
    if (L.length === 2) { const q = this.seat(id)!.clone(); this.midHand = (side(L[0]) + side(L[1])) / 2 - side(q); } return L;
  }
  /** 座位在哪（章节坐标） */
  seat(id: CharId) { const s = this.seats[id]; if (this.state !== 2 || !s) return null; this.raft.updateWorldMatrix(true, true); return s.getWorldPosition(this.v).sub(this.P.O); }
  update(dt: number, t: number, u: number, _cam: THREE.Vector3) {
    this.uT.value = t; if (!this.run) return; const z = -49.6 + u * 4.9, x = mid(z); this.at(z, t, 1); this.mix?.update(dt);
    const a = this.spray.geometry.attributes.position as THREE.BufferAttribute, c = Math.cos(this.yaw), s = Math.sin(this.yaw);
    for (let n = 0; n < N; n++) { const h = (k: number) => { const q = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return q - Math.floor(q); }, f = (t * (1.1 + h(1) * 0.7) + h(2)) % 1, side = n % 3, lx = side === 0 ? (h(3) - 0.5) * 2.2 : (side === 1 ? 1 : -1) * (1.1 + f * 0.5), lz = side === 0 ? 1.85 + f * 0.6 : 1.4 - h(4) * 2.6 - f * 0.5, up = (0.35 + h(5) * 0.75) * 4 * f * (1 - f) * (side === 0 ? 0.62 : 0.4); a.setXYZ(n, x + c * lx + s * lz, WATER + 0.04 + up, z - s * lx + c * lz); } a.needsUpdate = true;
  }
  private at(z: number, t: number, k: number) {
    const x = mid(z), y = WATER - 0.02 + Math.sin(t * 2.6) * 0.06 * k; this.yaw = Math.atan2(mid(z + 0.5) - mid(z - 0.5), 1); this.raft.position.set(x, y, z); this.raft.rotation.set(Math.sin(t * 2.6 + 1) * 0.05 * k, this.yaw, Math.sin(t * 1.9) * 0.05 * k);
    this.foam.position.set(x, WATER + 0.05, z); this.foam.rotation.y = this.yaw; this.foam.scale.setScalar(1 + Math.sin(t * 3.1) * 0.04); (this.foam.material as THREE.MeshBasicMaterial).opacity = k < 1 ? 0.55 : 1;
  }
  dispose() { this.dead = true; this.mix?.stopAllAction(); }
}
