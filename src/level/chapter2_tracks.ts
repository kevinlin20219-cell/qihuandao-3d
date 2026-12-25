// C3 追踪水痕：三处线索 + 连起来的一串淡脚印（灰盒）。
// 依据 Codex《第二章落地设计 v002》主线第 1 步：三人从营火追踪水痕，派派 Q 看断枝 / 脚印，固定线索点 (-12,0,15) (-9,0,4) (-10,0,-8)；发现伙伴后进入分队。
// 平时线索和脚印都很淡（地上隐约有痕迹，给孩子方向）；派派举起放大镜时亮起来，看过的线索留一点亮。
// 所有网格挂在第二章的 root 下，跟着 shell.dispose() 一起释放（几何体、材质在这里自己释放）。
import * as THREE from 'three';

export type ClueId = 'twig' | 'prints' | 'water';
export interface Clue {
  id: ClueId; local: THREE.Vector3; radius: number;
  /** 派派看到时说的话（字幕；配音等 X8） */
  line: string;
  group: THREE.Group; mats: THREE.MeshBasicMaterial[]; found: boolean;
}
export interface Ch2Tracks {
  clues: Clue[];
  /** 每帧：observing = 派派举着放大镜 */
  update(dt: number, t: number, observing: boolean): void;
  dispose(): void;
}

export const CLUES: { id: ClueId; x: number; z: number; line: string }[] = [
  { id: 'twig', x: -12, z: 15, line: '这根树枝是新折断的……有人从这里跑过去了。' },
  { id: 'prints', x: -9, z: 4, line: '两种脚印，一大一小——是佑佑和北北！' },
  { id: 'water', x: -10, z: -8, line: '这些水痕一直通到对岸。' },
];

export function buildTracks(root: THREE.Group): Ch2Tracks {
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [];
  const basic = (c: number, o: number, map: THREE.Texture | null = null) => { const m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, map, side: THREE.DoubleSide }); mats.push(m); return m; };
  // 12-25 美术评审：原来是同形的椭圆点，看不出「一大一小两种脚印」→ 画成两种鞋印（大的：横条防滑纹；小的：圆点纹），脚尖朝画布下边（= 模型 +z）
  const shoe = (big: boolean) => {
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128; const c = cv.getContext('2d')!; c.fillStyle = '#fff';
    c.beginPath(); c.ellipse(34, 92, 23, 31, 0.06, 0, 6.3); c.fill(); c.beginPath(); c.ellipse(29, 26, 17, 20, 0, 0, 6.3); c.fill(); c.globalAlpha = 0.55; c.fillRect(20, 40, 22, 28); c.globalAlpha = 1;
    c.globalCompositeOperation = 'destination-out'; if (big) for (const y of [74, 84, 94, 104, 114, 18, 28]) { c.fillRect(8, y, 50, 3.6); } else { for (let y = 70; y < 122; y += 11) for (let x = 16; x < 58; x += 11) { c.beginPath(); c.arc(x + ((y / 11) % 2 ? 5 : 0), y, 2.8, 0, 6.3); c.fill(); } c.beginPath(); c.arc(29, 26, 7, 0, 6.3); c.fill(); }
    const t = new THREE.CanvasTexture(cv); t.anisotropy = 4; texs.push(t); return t;
  };
  const texs: THREE.Texture[] = [], shoeBig = shoe(true), shoeSmall = shoe(false);
  const g = (x: THREE.BufferGeometry) => { geos.push(x); return x; };
  const footGeo = g(new THREE.PlaneGeometry(0.17, 0.36)); footGeo.rotateX(-Math.PI / 2);
  const footSmall = g(new THREE.PlaneGeometry(0.115, 0.235)); footSmall.rotateX(-Math.PI / 2);

  // 连起来的淡脚印：营火 → 断枝 → 脚印 → 水痕 → 河边（两种大小交替：佑佑大一点，北北小一点）
  const path = [new THREE.Vector2(-13.5, 23), new THREE.Vector2(-12, 15), new THREE.Vector2(-9, 4), new THREE.Vector2(-10, -8), new THREE.Vector2(-6.8, -8)];
  // 大小两种鞋印各一次实例化绘制（原来每个脚印一个网格一份材质，多出 80 次绘制）
  const trail = new THREE.Group(); trail.name = 'ch2_trail'; root.add(trail); const pts: THREE.Matrix4[][] = [[], []], ims: THREE.InstancedMesh[] = [];
  for (let s = 0; s < path.length - 1; s++) {
    const a = path[s], b = path[s + 1], d = b.clone().sub(a), len = d.length(), n = Math.max(2, Math.floor(len / 0.9)), yaw = Math.atan2(d.x, d.y), side = new THREE.Vector2(d.y, -d.x).normalize();
    for (let i = 0; i < n; i++) { const p = a.clone().addScaledVector(d, (i + 0.5) / n), k = i % 2 ? 1 : -1;
      [0.16, -0.22].forEach((off, w) => pts[w].push(new THREE.Matrix4().compose(new THREE.Vector3(p.x + side.x * off * k, 0.022, p.y + side.y * off * k), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(k, 1, 1)))); }
  }
  const trailMats = [basic(0x2a1a0e, 0.42, shoeBig), basic(0x2a1a0e, 0.42, shoeSmall)];
  pts.forEach((l, w) => { const im = new THREE.InstancedMesh(w ? footSmall : footGeo, trailMats[w], l.length); l.forEach((m, i) => im.setMatrixAt(i, m)); im.renderOrder = 2; im.computeBoundingSphere(); im.name = 'ch2_trail_' + w; trail.add(im); ims.push(im); });

  // 三处线索
  const clues: Clue[] = CLUES.map((c) => {
    const grp = new THREE.Group(); grp.name = 'ch2_clue_' + c.id; grp.position.set(c.x, 0, c.z); root.add(grp);
    const cm: THREE.MeshBasicMaterial[] = [];
    const ring = new THREE.Mesh(g(new THREE.RingGeometry(0.9, 1.05, 32)), basic(0xffd27a, 0)); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.015; grp.add(ring); cm.push(ring.material as THREE.MeshBasicMaterial);
    if (c.id === 'twig') { // 折断的树枝：一根躺在地上，断口朝北
      const wood = new THREE.MeshStandardMaterial({ color: 0x6b4a2c, roughness: 0.9 }); mats.push(wood);
      const a = new THREE.Mesh(g(new THREE.CylinderGeometry(0.035, 0.045, 1.1, 6)), wood); a.rotation.set(Math.PI / 2, 0, 0.5); a.position.set(0.1, 0.05, 0); a.castShadow = true; grp.add(a);
      const b = new THREE.Mesh(g(new THREE.CylinderGeometry(0.02, 0.03, 0.45, 5)), wood); b.rotation.set(Math.PI / 2.4, 0.9, 0); b.position.set(-0.25, 0.07, -0.35); grp.add(b);
      const snap = new THREE.Mesh(g(new THREE.SphereGeometry(0.06, 6, 4)), basic(0xe8d3a0, 0.15)); snap.position.set(0.35, 0.06, -0.48); grp.add(snap); cm.push(snap.material as THREE.MeshBasicMaterial);
    } else if (c.id === 'prints') { // 一大一小两串清楚的脚印，朝北（上游）
      for (let i = 0; i < 4; i++) for (const [geo, x] of [[footGeo, 0.2], [footSmall, -0.25]] as const) {
        const m = basic(0x3b2a1a, 0.3, geo === footGeo ? shoeBig : shoeSmall); cm.push(m); const fp = new THREE.Mesh(geo, m); fp.position.set(x + (i % 2 ? 0.1 : -0.1), 0.024, 0.6 - i * 0.45); fp.rotation.y = Math.PI; fp.scale.x = i % 2 ? 1 : -1; fp.renderOrder = 2; grp.add(fp);
      }
    } else { // 水痕：一道湿印从岸上拖到河边
      const wet = (() => { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 48; const c = cv.getContext('2d')!; let v = 9; const r = () => { v = (v * 16807) % 2147483647; return v / 2147483647; }; for (let i = 0; i < 150; i++) { const u = r(), x = 10 + u * 236, y = 24 + (r() - 0.5) * (10 + 18 * u) + Math.sin(u * 7) * 4, q = 4 + r() * 9; const gr = c.createRadialGradient(x, y, 0, x, y, q); gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.beginPath(); c.ellipse(x, y, q * 1.7, q * 0.8, 0, 0, 6.3); c.fill(); } const t = new THREE.CanvasTexture(cv); texs.push(t); return t; })(); // 边缘发虚的湿印
      const soft = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 32; const c = cv.getContext('2d')!, gr = c.createRadialGradient(16, 16, 2, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.55, 'rgba(255,255,255,.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 32, 32); const t = new THREE.CanvasTexture(cv); texs.push(t); return t; })();
      const m = basic(0x4a3522, 0.55, wet); cm.push(m);
      const sg = g(new THREE.PlaneGeometry(3.4, 1.0, 22, 1)); { const a = sg.getAttribute('position') as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) { const x = a.getX(i), u = (x + 1.7) / 3.4, w = (0.55 + 0.35 * Math.sin(x * 4.1) + 0.22 * Math.sin(x * 9.7 + 1)) * Math.min(1, u * 5) * (0.55 + 0.6 * u); a.setY(i, a.getY(i) * w + 0.12 * Math.sin(x * 2.2)); } } // 12-25：原来是一条直边长方形 → 弯弯的、宽窄不匀的拖拽湿印
      const streak = new THREE.Mesh(sg, m); streak.rotation.x = -Math.PI / 2; streak.position.set(1.6, 0.023, 0); streak.renderOrder = 2; grp.add(streak);
      for (const [dx, dz, r0] of [[-0.35, 0.3, 0.16], [-0.8, -0.2, 0.11], [-1.15, 0.22, 0.13], [-1.5, -0.1, 0.08], [0.5, 0.62, 0.1], [1.1, -0.6, 0.13], [2.0, 0.66, 0.09], [2.7, -0.62, 0.11], [3.1, 0.5, 0.07]]) { const dm = basic(0x4a3522, 0.35, soft); cm.push(dm); const drop = new THREE.Mesh(g(new THREE.PlaneGeometry(r0 * 2.6, r0 * 2.6)), dm); drop.rotation.x = -Math.PI / 2; drop.scale.set(1.25, 0.8, 1); drop.position.set(dx, 0.022, dz); drop.renderOrder = 2; grp.add(drop); }
    }
    return { id: c.id, local: new THREE.Vector3(c.x, 0, c.z), radius: 2.6, line: c.line, group: grp, mats: cm, found: false };
  });

  let glow = 0;
  return {
    clues,
    update(dt, t, observing) {
      glow += ((observing ? 1 : 0) - glow) * Math.min(1, dt * 6);
      for (const m of trailMats) { m.opacity = 0.42 + glow * 0.5; m.color.setHex(observing ? 0xffd27a : 0x2a1a0e); }
      for (const c of clues) c.mats.forEach((m, i) => {
        const base = i === 0 ? 0 : (c.id === 'twig' ? 0.15 : c.id === 'prints' ? 0.72 : 0.58);
        const pulse = 0.75 + Math.sin(t * 3 + i) * 0.25;
        if (i === 0) m.opacity = c.found ? 0.25 + glow * 0.35 : glow * 0.8 * pulse; // 光圈：看过的留一点亮
        else { m.opacity = base + glow * 0.6; m.color.setHex(observing ? 0xffd27a : c.id === 'water' ? 0x4a3522 : c.id === 'twig' ? 0xe8d3a0 : 0x2a1a0e); }
      });
    },
    dispose() { for (const x of geos) x.dispose(); for (const m of mats) m.dispose(); for (const t of texs) t.dispose(); for (const im of ims) im.dispose(); },
  };
}
