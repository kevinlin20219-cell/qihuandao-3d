// 树顶望远孔里看得见的两样东西：第四章的玻璃房（用岛上那座真玻璃房放大，里面有机器人在浇花）、第二章的木筏（在 ch7_end_props.ts）。
// 原来的两件是烘在远景大网格里的粗模型：不改模型包，进来时把那几块三角面拿掉。
import * as THREE from 'three';
import type { Ch7Play } from './chapter7_play';
import { HOUSE } from './ch7_layout';

const AT = { x: 68, y: 9.98, z: -20, k: 2.5, yaw: -0.62 };
type Keep = (x: number, y: number, z: number) => boolean;

/** 从一件模型里挑出一部分三角面，做成新的一件 */
export function pick(src: THREE.BufferGeometry, keep: Keep, at: readonly number[] = HOUSE) {
  const I = src.index!, P = src.attributes.position, map = new Map<number, number>(), idx: number[] = [], ids: number[] = [];
  for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; let x = 0, y = 0, z = 0; for (const v of t) { x += P.getX(v) / 3; y += P.getY(v) / 3; z += P.getZ(v) / 3; } if (!keep(x, y, z)) continue; for (const v of t) { let n = map.get(v); if (n === undefined) { n = ids.length; map.set(v, n); ids.push(v); } idx.push(n); } }
  const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(src.attributes)) { const b = a as THREE.BufferAttribute, s = b.itemSize, C = b.array.constructor as new (n: number) => THREE.TypedArray, d = new C(ids.length * s); ids.forEach((v, n) => { for (let q = 0; q < s; q++) d[n * s + q] = b.array[v * s + q]; }); g.setAttribute(k, new THREE.BufferAttribute(d, s, b.normalized)); }
  g.setIndex(idx); g.translate(-at[0], 0, -at[1]); g.computeBoundingSphere(); return g;
}
/** 把一块地方的三角面从网格里拿掉（三个角都在里面才拿） */
function cut(m: THREE.Mesh, inside: Keep) { const g = m.geometry, I = g.index!, P = g.attributes.position, L: number[] = []; let n = 0; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (t.every((v) => inside(P.getX(v), P.getY(v), P.getZ(v)))) { n++; continue; } L.push(...t); } if (n) g.setIndex(L); return n; }

export class Far7 {
  ready = false; private bot = new THREE.Group(); private arm = new THREE.Group(); private head = new THREE.Group(); private drops: THREE.Points | null = null;
  constructor(private P: Ch7Play) {}
  /** 上树顶时做一次 */
  build() {
    const P = this.P, A = P.art; if (this.ready || !A?.ready) return; this.ready = true; const G = P.group('land'), find = (n: string) => A.sky.getObjectByName('c7a_' + n) as THREE.Mesh | undefined;
    // 旧的玻璃房和旧木筏
    const c = Math.cos(0.5), s = Math.sin(0.5); A.land.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || !/solid_far/.test(m.name)) return; cut(m, (x, y, z) => { const dx = x - 68, dz = z + 20, u = dx * c - dz * s, v = dx * s + dz * c; return (Math.abs(u) < 5.1 && Math.abs(v) < 3.8 && y > 9.7) || (x > 30.3 && x < 33.7 && z > -38 && z < -34 && y > 8.5 && y < 14.6); }); });
    // 新的玻璃房：屋子、里面的花架和盆栽、门前屋后的花草
    const H = new THREE.Group(); H.position.set(AT.x, AT.y, AT.z); H.rotation.y = AT.yaw; H.scale.setScalar(AT.k); G.add(H);
    const [hx, hz] = HOUSE, room: Keep = (x, y, z) => Math.abs(x - hx) < 1.95 && z > hz - 1.75 && z < hz + 2.1 && y > -0.2, yard: Keep = (x, y, z) => y > -0.05 && Math.hypot(x - hx, z - hz) < 4.4 && !(Math.abs(x - hx) < 1.8 && Math.abs(z - hz) < 1.6 && y > 1.3);
    for (const [n, k] of [['sky.solid_glass', room], ['sky.glass_house', () => true], ['sky.leaf_glass', yard], ['sky.hleaf_glass', yard]] as [string, Keep][]) { const o = find(n); if (!o) continue; const g = pick(o.geometry, k); P.track(g); const m = new THREE.Mesh(g, o.material); m.renderOrder = o.renderOrder; m.name = 'c7far_' + n; H.add(m); }
    // 浇花的机器人：圆身子、绿叶帽子、一只手提着水壶
    const std = (c: number, r = 0.55, e = 0) => P.track(new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.1, emissive: e, emissiveIntensity: e ? 1.6 : 0 })), body = std(0x9fbfc2), dark = std(0x4d666c), leaf = std(0x6fa04e), eye = std(0xfff0b0, 0.4, 0xffc94d), brass = std(0xd9a441, 0.35);
    const put = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, to: THREE.Object3D) => { const o = new THREE.Mesh(P.track(g), m); o.position.set(x, y, z); o.castShadow = true; to.add(o); return o; };
    put(new THREE.CapsuleGeometry(0.2, 0.2, 6, 18), body, 0, 0.46, 0, this.bot); put(new THREE.TorusGeometry(0.205, 0.022, 8, 24).rotateX(Math.PI / 2), brass, 0, 0.5, 0, this.bot); put(new THREE.CylinderGeometry(0.17, 0.215, 0.17, 20), dark, 0, 0.09, 0, this.bot); for (const q of [-1, 1]) put(new THREE.CylinderGeometry(0.085, 0.085, 0.07, 14).rotateZ(Math.PI / 2), dark, q * 0.17, 0.085, 0, this.bot);
    this.head.position.y = 0.86; this.bot.add(this.head); put(new THREE.SphereGeometry(0.19, 22, 16).scale(1.12, 0.86, 1), body, 0, 0, 0, this.head); put(new THREE.SphereGeometry(0.165, 20, 14).scale(1.08, 0.72, 0.7), dark, 0, -0.005, 0.085, this.head); for (const q of [-1, 1]) { put(new THREE.SphereGeometry(0.036, 12, 10), eye, q * 0.072, 0.012, 0.192, this.head); put(new THREE.CylinderGeometry(0.045, 0.045, 0.05, 12).rotateZ(Math.PI / 2), brass, q * 0.215, 0, 0, this.head); }
    put(new THREE.CylinderGeometry(0.008, 0.008, 0.12, 6), dark, 0, 0.2, 0, this.head); for (const q of [-1, 1]) { const o = put(new THREE.SphereGeometry(0.075, 12, 8).scale(1, 0.25, 0.55), leaf, q * 0.065, 0.27, 0, this.head); o.rotation.z = q * 0.5; }
    put(new THREE.CapsuleGeometry(0.035, 0.2, 4, 10), dark, -0.24, 0.45, 0.02, this.bot).rotation.z = -0.25; this.arm.position.set(0.22, 0.58, 0.02); this.bot.add(this.arm); put(new THREE.CapsuleGeometry(0.035, 0.22, 4, 10).rotateX(Math.PI / 2), dark, 0, 0, 0.13, this.arm); put(new THREE.CylinderGeometry(0.075, 0.085, 0.13, 16), brass, 0, -0.03, 0.31, this.arm); put(new THREE.CylinderGeometry(0.014, 0.02, 0.17, 8).rotateX(0.95), brass, 0, 0.0, 0.44, this.arm); put(new THREE.CylinderGeometry(0.035, 0.018, 0.03, 12).rotateX(0.95), brass, 0, 0.05, 0.515, this.arm);
    this.bot.scale.setScalar(1.25); this.bot.position.set(-0.24, 0.045, 0.62); this.bot.rotation.y = 0.8; H.add(this.bot);
    // 脚下的影子，和它正在浇的一大盆花
    const shade = P.track(new THREE.MeshBasicMaterial({ color: 0x2a2c22, transparent: true, opacity: 0.2, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })), flat = (r: number, x: number, z: number) => { for (let k = 0; k < 4; k++) { const o = put(new THREE.CircleGeometry(r * (0.62 + k * 0.17), 28).rotateX(-Math.PI / 2), shade, x + 0.03 * k, 0.055 + k * 0.002, z - 0.02 * k, H); o.castShadow = false; o.renderOrder = 1; } }; flat(0.36, -0.24, 0.62); flat(0.26, 0.3, 0.98);
    const pot = std(0xc9784a, 0.8), soil = std(0x5b4030, 0.95), stem = std(0x5d9440, 0.8), hue = [std(0xf26d85, 0.7), std(0xffc342, 0.7), std(0xf4f0ff, 0.7), std(0xb18cf0, 0.7)], bed = new THREE.Group(); bed.position.set(0.3, 0.045, 0.98); H.add(bed);
    put(new THREE.CylinderGeometry(0.2, 0.145, 0.24, 20), pot, 0, 0.12, 0, bed); put(new THREE.TorusGeometry(0.2, 0.022, 8, 24).rotateX(Math.PI / 2), pot, 0, 0.235, 0, bed); put(new THREE.CylinderGeometry(0.185, 0.185, 0.02, 18), soil, 0, 0.225, 0, bed);
    for (let i = 0; i < 9; i++) { const a = i * 2.4, r = 0.045 + 0.105 * Math.sqrt(i / 9), h = 0.24 + ((i * 5) % 4) * 0.045, x = Math.sin(a) * r, z = Math.cos(a) * r, o = put(new THREE.CylinderGeometry(0.008, 0.01, h, 5), stem, x, 0.23 + h / 2, z, bed), top = new THREE.Group(); o.castShadow = false; top.position.set(x * 1.15, 0.23 + h, z * 1.15); top.rotation.set(Math.cos(a) * 0.5 + 0.25, 0, -Math.sin(a) * 0.5); bed.add(top); for (let k = 0; k < 5; k++) { const b = (k / 5) * Math.PI * 2; put(new THREE.SphereGeometry(0.032, 8, 6).scale(1, 0.4, 1), hue[i % 4], Math.sin(b) * 0.04, 0, Math.cos(b) * 0.04, top); } put(new THREE.SphereGeometry(0.022, 8, 6), brass, 0, 0.012, 0, top); const l = put(new THREE.SphereGeometry(0.05, 8, 6).scale(1, 0.2, 0.5), leaf, x * 1.5, 0.27 + (i % 3) * 0.04, z * 1.5, bed); l.rotation.y = a; }
    const g = P.track(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(44 * 3), 3)); this.drops = new THREE.Points(g, P.track(new THREE.PointsMaterial({ color: 0xd8f3ff, size: 0.075, fog: false, transparent: true, opacity: 0.9, depthWrite: false }))); this.drops.frustumCulled = false; this.bot.add(this.drops);
  }
  update(t: number) {
    if (!this.drops) return; const k = Math.sin(t * 0.7); this.bot.rotation.y = 0.8 + k * 0.12; this.bot.position.y = 0.045 + Math.abs(Math.sin(t * 2.4)) * 0.003; this.head.rotation.set(0.16, k * 0.2, Math.sin(t * 1.3) * 0.06); this.arm.rotation.x = 0.28 + Math.sin(t * 1.6) * 0.1;
    const a = this.drops.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) { const f = (t * 1.7 + i / a.count) % 1, j = ((i * 7) % 5 - 2) * 0.014; a.setXYZ(i, 0.22 + j * (1 + f * 2), 0.56 - f * f * 0.3, 0.54 + f * 0.2 + j * 0.6); } a.needsUpdate = true;
  }
}
