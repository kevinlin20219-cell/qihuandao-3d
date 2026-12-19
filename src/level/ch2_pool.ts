// 12-19 石龟池围石：把灰盒池边矮坎换成一圈不规则石头。
// 只改外观，不改碰撞和池子大小——石头全部摆在池壁线外侧（池内 10×8 m 不动），所以不会和摇晃的石龟穿插
// （Codex 0421 否掉的方案是把岸地往池里挤了 30%）。北边中间那段是 turtle_rim 门，石头单独一组，门开时一起藏起来。
import * as THREE from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const X0 = 34, X1 = 44, Z0 = 52, Z1 = 60, GATE: [number, number] = [37.5, 40.5];

function rand(seed: number) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
const hash3 = (x: number, y: number, z: number) => { const h = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return h - Math.floor(h); };

/** 一块圆钝的石头：二十面体细分一次，按位置哈希起伏，再压扁 */
function rockGeo(seed: number) {
  let g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(1, 2);
  g.deleteAttribute('normal'); g = mergeVertices(g);
  const p = g.getAttribute('position') as THREE.BufferAttribute, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = 0.82 + 0.3 * hash3(v.x * 1.7 + seed, v.y * 1.7, v.z * 1.7) + 0.1 * hash3(v.x * 4.1, v.y * 4.1 + seed, v.z * 4.1);
    v.multiplyScalar(n); if (v.y < -0.35) v.y = -0.35 + (v.y + 0.35) * 0.3; // 底部压平，放在地上不悬空
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}

export function buildPoolRim(root: THREE.Object3D, stone: THREE.Material) {
  const geos = [0, 1, 2].map((k) => rockGeo(k * 13.7 + 2));
  const R = rand(20261219);
  type Pl = { x: number; z: number; sx: number; sy: number; sz: number; ry: number; k: number; gate: boolean };
  const pl: Pl[] = [];
  // 沿四条边走，石头中心在池壁外 0.32 m；朝池里最多伸进 0.1 m（石龟摇到最边上离北/南壁还有约 0.22 m）
  const edge = (ax: number, az: number, bx: number, bz: number, ox: number, oz: number) => {
    const len = Math.hypot(bx - ax, bz - az); let t = 0;
    while (t < len) {
      const r = 0.3 + R() * 0.16, u = (t + r * 0.6) / len; if (u > 1) break;
      const x = ax + (bx - ax) * u + ox * (0.32 + R() * 0.1), z = az + (bz - az) * u + oz * (0.32 + R() * 0.1);
      const gate = oz > 0 && Math.abs(z - Z1) < 1 && x > GATE[0] - 0.05 && x < GATE[1] + 0.05;
      pl.push({ x, z, sx: r * (1 + R() * 0.25), sy: 0.22 + R() * 0.16, sz: r * (0.85 + R() * 0.2), ry: R() * Math.PI * 2, k: Math.floor(R() * 3), gate });
      t += r * 1.25;
    }
  };
  edge(X0 - 0.3, Z0, X1 + 0.3, Z0, 0, -1); edge(X0 - 0.3, Z1, X1 + 0.3, Z1, 0, 1);
  edge(X0, Z0, X0, Z1, -1, 0); edge(X1, Z0, X1, Z1, 1, 0);
  // 第二圈：外侧零散小一些的石头，接到草地上不那么整齐
  const n0 = pl.length;
  for (let i = 0; i < n0; i += 2) { const a = pl[i]; if (a.gate) continue; const ox = a.x < X0 ? -1 : a.x > X1 ? 1 : 0, oz = a.z < Z0 ? -1 : a.z > Z1 ? 1 : 0;
    pl.push({ x: a.x + ox * (0.45 + R() * 0.3) + (R() - 0.5) * 0.3, z: a.z + oz * (0.45 + R() * 0.3) + (R() - 0.5) * 0.3, sx: a.sx * 0.55, sy: a.sy * 0.6, sz: a.sz * 0.55, ry: R() * 6.28, k: Math.floor(R() * 3), gate: false }); }

  const group = new THREE.Group(); group.name = 'ch2_pool_rim'; root.add(group);
  const gateGroup = new THREE.Group(); gateGroup.name = 'ch2_pool_rim_gate'; group.add(gateGroup);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (const gateSet of [false, true]) for (let k = 0; k < 3; k++) {
    const list = pl.filter((p) => p.k === k && p.gate === gateSet); if (!list.length) continue;
    const im = new THREE.InstancedMesh(geos[k], stone, list.length);
    list.forEach((p, i) => { e.set((R() - 0.5) * 0.2, p.ry, (R() - 0.5) * 0.2); q.setFromEuler(e); m4.compose(new THREE.Vector3(p.x, p.sy * 0.55, p.z), q, new THREE.Vector3(p.sx, p.sy, p.sz)); im.setMatrixAt(i, m4); });
    im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
    (gateSet ? gateGroup : group).add(im);
  }
  return {
    group, count: pl.length,
    setGateOpen(open: boolean) { gateGroup.visible = !open; },
    dispose() { group.removeFromParent(); for (const g of geos) g.dispose(); group.traverse((o) => { if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose(); }); },
  };
}
