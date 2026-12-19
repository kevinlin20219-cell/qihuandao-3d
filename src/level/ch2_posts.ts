// 12-19 第二章两个岗位的美术和握杆：东岸拉杆（佑佑）、西岸撑杆（汤团）。
// 拉杆：程序做的石座 + 铁支架 + 木杆 + 横把手，退水时被佑佑往身边拉；撑杆：Codex brace_v007。
// 两人守岗时用 ch2_grip 把双手实时对到杆上。坐标都是第二章局部坐标（挂在 Ch2Play.root 下）。
import * as THREE from 'three';
import type { Actor } from '../actor';
import { gripBar, releaseGrip, type GripStats } from './ch2_grip';
import { BRACE, LEVER } from './chapter2_rescue_kit';

const PIV = new THREE.Vector3(LEVER.x - 0.62, 0.28, LEVER.z); // 拉杆转轴（佑佑站在 LEVER，面朝 -x）
const POLE_L = 0.72, BAR_L = 0.38, REST = 0.55, PULL = 0.28;    // 杆长、横把手长、静止倾角（离竖直，朝佑佑）、拉到底再多转多少

export class Ch2Posts {
  readonly group = new THREE.Group();
  private pole = new THREE.Group();
  private geos: THREE.BufferGeometry[] = [];
  private mats: THREE.Material[] = [];
  private brace: THREE.Object3D | null = null;
  private braceBar: { a: THREE.Vector3; b: THREE.Vector3 } | null = null; // 撑杆轴线（第二章局部）
  private wL = 0; private wB = 0; private pull = 0;
  stats: { lever: GripStats | null; brace: GripStats | null } = { lever: null, brace: null };
  wood: THREE.Material | null = null; // 拉杆用的木料（练习石船桨也借用）

  constructor(private root: THREE.Object3D, wood: THREE.Material | null, iron: THREE.Material | null) {
    this.group.name = 'ch2_posts'; root.add(this.group);
    // 借来的材质可能开了顶点色（我们的几何体没有颜色属性会变黑），复制一份关掉
    const fix = (m: THREE.Material | null) => { if (!m) return null; const c = this.own(m.clone()) as THREE.MeshStandardMaterial; c.vertexColors = false; return c; };
    wood = fix(wood); iron = fix(iron); this.wood = wood;
    const W = wood ?? this.own(new THREE.MeshStandardMaterial({ color: 0x8a6440, roughness: 0.85 }));
    const I = iron ?? this.own(new THREE.MeshStandardMaterial({ color: 0x4a4c50, roughness: 0.55, metalness: 0.6 }));
    const S = this.own(new THREE.MeshStandardMaterial({ color: 0x8d8778, roughness: 0.95 }));
    const mesh = (g: THREE.BufferGeometry, m: THREE.Material, parent: THREE.Object3D) => { this.geos.push(g); const o = new THREE.Mesh(g, m); o.castShadow = true; o.receiveShadow = false; parent.add(o); return o; }; // 细杆收自身阴影会整根发黑
    // 石座：两块叠起来的方石，上面一对铁耳夹住转轴
    const base = new THREE.Group(); base.position.copy(PIV); base.position.y = 0; this.group.add(base);
    const b1 = mesh(new THREE.BoxGeometry(0.56, 0.2, 0.5), S, base); b1.position.y = 0.1; b1.rotation.y = 0.06;
    const b2 = mesh(new THREE.BoxGeometry(0.36, 0.1, 0.34), S, base); b2.position.y = 0.25; b2.rotation.y = -0.04;
    for (const z of [-0.075, 0.075]) { const ear = mesh(new THREE.BoxGeometry(0.14, 0.16, 0.025), I, base); ear.position.set(0, 0.33, z); }
    const axle = mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.22, 10), I, base); axle.rotation.x = Math.PI / 2; axle.position.y = PIV.y;
    // 杆：绕 z 轴转（正角 = 顶端朝 +x，也就是朝佑佑）
    this.pole.position.copy(PIV); this.group.add(this.pole);
    const shaft = mesh(new THREE.CylinderGeometry(0.03, 0.036, POLE_L, 10), W, this.pole); shaft.position.y = POLE_L / 2;
    const band = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.05, 10), I, this.pole); band.position.y = POLE_L - 0.06;
    const bar = mesh(new THREE.CylinderGeometry(0.026, 0.026, BAR_L, 10), W, this.pole); bar.rotation.x = Math.PI / 2; bar.position.y = POLE_L;
    for (const s of [-1, 1]) { const cap = mesh(new THREE.SphereGeometry(0.032, 10, 8), W, this.pole); cap.position.set(0, POLE_L, s * BAR_L / 2); }
    this.setPull(0);
  }
  private own<T extends THREE.Material>(m: T) { this.mats.push(m); return m; }

  private setPull(p: number) { this.pole.rotation.z = -(REST + PULL * p); }

  /** 撑杆模型（Codex brace_v007）：根放在 BRACE。杆轴线从模型里的 VIS_brace_pole 取 */
  setBrace(scene: THREE.Object3D) {
    this.brace = scene; scene.position.copy(BRACE); scene.position.y = 0; scene.position.x += 0.32; this.group.add(scene); // 杆尾原本伸到汤团身体中间，整体往闸门挪 0.32 m
    this.root.updateWorldMatrix(true, true);
    const pole = scene.getObjectByName('VIS_brace_pole') as THREE.Mesh | undefined;
    let mesh: THREE.Mesh | undefined = pole; if (pole && !pole.isMesh) pole.traverse((c) => { if (!mesh?.isMesh && (c as THREE.Mesh).isMesh) mesh = c as THREE.Mesh; });
    if (!mesh || !mesh.isMesh) return;
    mesh.geometry.computeBoundingBox(); const bb = mesh.geometry.boundingBox!;
    // 圆柱最长的那根轴就是杆的方向
    const ext = bb.getSize(new THREE.Vector3()); const ax = ext.x >= ext.y && ext.x >= ext.z ? 'x' : ext.y >= ext.z ? 'y' : 'z';
    const c = bb.getCenter(new THREE.Vector3()), h = ext[ax] / 2;
    const a = c.clone(), b = c.clone(); a[ax] -= h; b[ax] += h;
    const inv = new THREE.Matrix4().copy(this.root.matrixWorld).invert();
    a.applyMatrix4(mesh.matrixWorld).applyMatrix4(inv); b.applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);
    // a 取离闸门侧板远的一端（汤团手里那头）
    if (a.x > b.x) this.braceBar = { a: b, b: a }; else this.braceBar = { a, b };
  }

  /** 每帧在角色动作更新之后调用 */
  update(dt: number, o: { youyou?: Actor; tangtuan?: Actor; lever: boolean; brace: boolean; drain: number }) {
    const k = Math.min(1, dt * 6);
    this.pull += (o.drain - this.pull) * Math.min(1, dt * 8); this.setPull(this.pull);
    const near = (a: Actor | undefined, at: THREE.Vector3, clip: string) => !!a && a.inter?.cur === clip && a.inter.state !== 'off' && a.inter.state !== 'exit'
      && (() => { const w = this.root.localToWorld(at.clone()); return Math.hypot(a.pos.x - w.x, a.pos.z - w.z) < 0.45; })();
    this.wL += ((o.lever && near(o.youyou, LEVER, 'pry') ? 1 : 0) - this.wL) * k;
    this.wB += ((o.brace && near(o.tangtuan, BRACE, 'brace_door') && this.braceBar ? 1 : 0) - this.wB) * k;
    this.group.updateMatrixWorld(true);
    if (o.youyou) {
      if (this.wL > 0.002) {
        const a = new THREE.Vector3(0, POLE_L, -BAR_L / 2), b = new THREE.Vector3(0, POLE_L, BAR_L / 2);
        this.pole.localToWorld(a); this.pole.localToWorld(b);
        this.stats.lever = gripBar(o.youyou, { a, b, radius: 0.026 }, this.smooth(this.wL), { pin: { Left: 0.25, Right: 0.75 } });
      } else { releaseGrip(o.youyou); this.stats.lever = null; }
    }
    if (o.tangtuan) {
      if (this.wB > 0.002 && this.braceBar) {
        const a = this.root.localToWorld(this.braceBar.a.clone()), b = this.root.localToWorld(this.braceBar.b.clone());
        // 只握手边那一截（离端头 0.05–0.40 m）
        const L = a.distanceTo(b), d = b.clone().sub(a).normalize();
        const s = a.clone().addScaledVector(d, Math.min(0.05, L * 0.1)), e = a.clone().addScaledVector(d, Math.min(0.4, L * 0.6));
        this.stats.brace = gripBar(o.tangtuan, { a: s, b: e, radius: 0.045 }, this.smooth(this.wB), { gap: 0.16 });
      } else { releaseGrip(o.tangtuan); this.stats.brace = null; }
    }
  }
  private smooth(u: number) { return u * u * (3 - 2 * u); }

  dispose() {
    this.group.removeFromParent();
    for (const g of this.geos) g.dispose(); for (const m of this.mats) m.dispose();
  }
}
