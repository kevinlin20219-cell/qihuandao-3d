// 萤火灯（第三章做的那种瓶子灯）：八个人提着它从雪山走下来，右手握住木提把，走路时会晃（用户 12-27 12:36）。
// 腾不出手的时候（双手抱小苗、举苗、挂在树根上、欢呼）灯挂在腰边。分到四座岛之前一直提着。
// 握灯的手势用第三章的 carry / belt；这里只管灯的样子、晃动和谁该腾出手。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { CharId } from '../data/characters';
import type { Actor } from '../actor';
import type { Ch7Play } from './chapter7_play';
import { belt, carry } from './ch3_pose';
import { ALL } from './ch7_layout';

const BODY = -0.285; // 灯身中心在提把下面多少（整盏约 0.4 米高，按个子缩放）
/** 一件零件：上好颜色，挪到位 */
function part(g: THREE.BufferGeometry, col: number, x = 0, y = 0, z = 0, rx = 0, rz = 0) {
  const q = g.index ? g.toNonIndexed() : g; if (q !== g) g.dispose(); q.deleteAttribute('uv'); q.rotateX(rx); q.rotateZ(rz); q.translate(x, y, z); const n = q.attributes.position.count, c = new THREE.Color(col), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); q.setAttribute('color', new THREE.BufferAttribute(a, 3)); return q;
}
const merge = (L: THREE.BufferGeometry[]) => { const g = mergeGeometries(L)!; L.forEach((q) => q.dispose()); return g; };
function frame() {
  const wood = 0x9a6236, brass = 0xb98d45, dark = 0x5d4a35, L = [part(new THREE.CylinderGeometry(0.0125, 0.0125, 0.095, 8), wood, 0, 0, 0, 0, Math.PI / 2)];
  const arc = new THREE.CatmullRomCurve3(Array.from({ length: 11 }, (_, i) => { const a = (i / 10) * Math.PI; return new THREE.Vector3(-Math.cos(a) * 0.06, -0.165 + Math.pow(Math.sin(a), 0.8) * 0.165, 0); })); L.push(part(new THREE.TubeGeometry(arc, 14, 0.0045, 5), brass));
  for (const x of [-0.06, 0.06]) L.push(part(new THREE.SphereGeometry(0.0095, 8, 6), brass, x, -0.166), part(new THREE.CylinderGeometry(0.006, 0.006, 0.05, 6), brass, x, -0.188)); // 提梁两头接到灯盖上
  L.push(part(new THREE.CylinderGeometry(0.045, 0.068, 0.028, 12), brass, 0, BODY + 0.103), part(new THREE.CylinderGeometry(0.07, 0.07, 0.014, 12), dark, 0, BODY + 0.084), part(new THREE.CylinderGeometry(0.066, 0.074, 0.028, 12), wood, 0, BODY - 0.09));
  for (const y of [0.05, -0.05]) L.push(part(new THREE.TorusGeometry(0.0665, 0.0042, 5, 16), brass, 0, BODY + y, 0, Math.PI / 2)); for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2; L.push(part(new THREE.CylinderGeometry(0.0048, 0.0048, 0.155, 5), brass, Math.sin(a) * 0.066, BODY, Math.cos(a) * 0.066)); }
  return merge(L);
}
export class Lamps {
  private im: THREE.InstancedMesh[]; private w: number[] = ALL.map(() => 1); private sw = ALL.map(() => ({ a: 0, v: 0, x: 0, z: 0, s: 0 })); private o = new THREE.Object3D(); private at = new THREE.Vector3(); private hand = new THREE.Vector3(); private glow: THREE.MeshBasicMaterial; /** 领队手里的灯照亮他自己的腿，和脚边一圈地 */ private warm = new THREE.PointLight(0xffab52, 0, 2.2, 1.4); private pool: THREE.Mesh;
  constructor(private P: Ch7Play) {
    const fly = merge([[0, 0.012, 0.016], [-0.026, -0.03, -0.008], [0.024, -0.012, -0.018]].map(([x, y, z], i) => part(new THREE.SphereGeometry([0.021, 0.015, 0.017][i], 8, 6), 0xffffff, x, BODY + y, z)));
    const metal = P.track(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.15, emissive: 0x5a3208, emissiveIntensity: 0.55 })), glass = P.track(new THREE.MeshBasicMaterial({ color: 0xffc873, transparent: true, opacity: 0.30, depthWrite: false })); this.glow = P.track(new THREE.MeshBasicMaterial({ color: 0xffffff }));
    this.im = ([[frame(), metal], [fly, this.glow], [new THREE.CylinderGeometry(0.061, 0.061, 0.15, 14, 1, true).translate(0, BODY, 0), glass]] as [THREE.BufferGeometry, THREE.Material][]).map(([g, m], i) => { const q = new THREE.InstancedMesh(P.track(g), m, ALL.length); q.name = 'ch7_lamp' + i; q.frustumCulled = false; q.castShadow = i === 0; q.renderOrder = i; P.root.add(q); return q; });
    this.warm.name = 'ch7_hand_light'; P.root.add(this.warm); { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.35, 'rgba(255,255,255,.55)'); r.addColorStop(.7, 'rgba(255,255,255,.14)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); const t = P.track(new THREE.CanvasTexture(c)); this.pool = new THREE.Mesh(P.track(new THREE.PlaneGeometry(2.1, 2.1).rotateX(-Math.PI / 2)), P.track(new THREE.MeshBasicMaterial({ map: t, color: 0xd98532, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }))); this.pool.name = 'ch7_hand_pool'; this.pool.renderOrder = 3; P.root.add(this.pool); }
  }
  /** 这个人现在腾不出右手 */
  private busy(id: CharId, a: Actor) {
    const P = this.P, I = a.inter; return (P.sproutAt === 'arms' && P.sproutWho === id && (P.s.stage !== 'lead' || id !== 'youyou' || P.lead.peek > 0)) || P.isFlying(id) || a.pose === 'push' || a.pose === 'hold' || a.pose === 'cheer' || !!a.oneShot || (!!I && I.f > 0.1);
  }
  update(dt: number, t: number) {
    const P = this.P, st = P.s.stage, on = st === 'lead' || st === 'pit' || st === 'pairs', h = Math.min(dt, 0.05); for (const q of this.im) q.visible = on; this.pool.visible = on; if (!on) { this.warm.intensity = 0; return; } this.glow.color.setRGB(2.5, 1.55, 0.55).multiplyScalar(0.92 + Math.sin(t * 5) * 0.08);
    ALL.forEach((id, i) => {
      const a = P.g.actors[id], S = this.sw[i], O = this.o, k = Math.max(0.74, Math.min(1.04, a.def.height / 1.42)); if (!a.model || P.gone.has(id) || !a.root.visible || !a.model.visible) { O.scale.setScalar(0); O.updateMatrix(); for (const q of this.im) q.setMatrixAt(i, O.matrix); return; }
      this.w[i] += ((this.busy(id, a) ? 0 : 1) - this.w[i]) * Math.min(1, dt * 7); const w = this.w[i] * this.w[i] * (3 - 2 * this.w[i]);
      // 晃：起步、停下、迈步都会带着灯摆
      const far = Math.hypot(a.pos.x - S.x, a.pos.z - S.z) > 1.5, sp = far ? 0 : Math.min(6, ((a.pos.x - S.x) * Math.sin(a.yaw) + (a.pos.z - S.z) * Math.cos(a.yaw)) / Math.max(dt, 1e-3)), acc = Math.max(-12, Math.min(12, (sp - S.s) / Math.max(dt, 1e-3))); S.x = a.pos.x; S.z = a.pos.z; S.s += (sp - S.s) * Math.min(1, dt * 10);
      S.v += (-34 * S.a - 2.6 * S.v + acc * 0.55 + (sp > 0.5 ? Math.sin(t * (sp > 3 ? 11 : 7.4) + i) * (sp > 3 ? 5.5 : 2.8) : 0)) * h; S.a = Math.max(-0.7, Math.min(0.7, S.a + S.v * h));
      belt(a, this.at); if (w > 0.02) { P.keepPose(id); if (carry(a, w, sp > 0.5 ? Math.sin(t * (sp > 3 ? 22 : 14.8) + i) : Math.sin(t * 1.6 + i) * 0.4, this.hand)) this.at.lerp(this.hand, w); }
      P.root.worldToLocal(O.position.copy(this.at)); O.rotation.set(S.a * (0.35 + 0.65 * w), a.yaw + (1 - w) * 0.6, 0, 'YXZ'); O.scale.setScalar(k); O.updateMatrix(); for (const q of this.im) q.setMatrixAt(i, O.matrix);
      if (a === P.g.leader) { const f = 0.94 + Math.sin(t * 5) * 0.06, gy = a.groundAt(new THREE.Vector3(this.at.x, a.pos.y + 0.5, this.at.z)) ?? a.pos.y; this.warm.position.copy(O.position).add(new THREE.Vector3(Math.sin(a.yaw) * 0.10, (BODY + 0.02) * k, Math.cos(a.yaw) * 0.10)); this.warm.intensity = 1.0 * f; P.root.worldToLocal(this.pool.position.set(this.at.x, gy + 0.03, this.at.z)); (this.pool.material as THREE.MeshBasicMaterial).opacity = 0.42 * f; }
    }); for (const q of this.im) q.instanceMatrix.needsUpdate = true;
  }
  dispose() { for (const q of this.im) q.dispose(); this.warm.removeFromParent(); this.warm.dispose(); this.pool.removeFromParent(); }
}
