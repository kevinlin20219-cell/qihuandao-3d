// 12-19 石龟池围石：把灰盒池边矮坎换成一圈不规则石头。
// 只改外观，不改碰撞和池子大小——石头都摆在池壁线外侧（池内 10×8 m 不动），所以不会和摇晃的石龟穿插
// （Codex 0421 否掉的方案是把岸地往池里挤了 30%）。北边中间那段是 turtle_rim 门，门前的石头单独一组，门开时一起藏起来。
// 12-19 美术评审后重做：三档大小（四角和边上用外包大石做锚、中石、小卵石），间距和离池边距离随机，拐角走圆弧，
// 石头下沉、倾斜更多；顶面带青苔、底部压暗成湿土色；材质整体压暗偏冷（原来和小路同色，像一圈面包）。
import * as THREE from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const X0 = 34, X1 = 44, Z0 = 52, Z1 = 60, GATE: [number, number] = [37.4, 40.6];

function rand(seed: number) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
const hash3 = (x: number, y: number, z: number) => { const h = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return h - Math.floor(h); };

/** 一块圆钝的石头：二十面体（detail 2），按位置哈希起伏，底部压平；顶点色：朝上的面带青苔，底部湿土色。
 *  先删掉 uv 和法线再合并顶点（UV 接缝处不合并会断法线、出硬边），最后按法线方向做盒投影 UV */
function rockGeo(seed: number) {
  let g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(1, 2);
  g.deleteAttribute('normal'); g.deleteAttribute('uv'); g = mergeVertices(g);
  const p = g.getAttribute('position') as THREE.BufferAttribute, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = 0.8 + 0.32 * hash3(v.x * 1.3 + seed, v.y * 1.3, v.z * 1.3) + 0.12 * hash3(v.x * 3.7, v.y * 3.7 + seed, v.z * 3.7);
    v.multiplyScalar(n); if (v.y < -0.35) v.y = -0.35 + (v.y + 0.35) * 0.3;
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  const nrm = g.getAttribute('normal') as THREE.BufferAttribute, col = new Float32Array(p.count * 3);
  const moss = new THREE.Color(0x6f7d3c), mud = new THREE.Color(0x5a4a38), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const ny = nrm.getY(i), y = p.getY(i), h = hash3(p.getX(i) * 2.1, y * 2.1, p.getZ(i) * 2.1 + seed);
    c.setRGB(1, 1, 1);
    if (ny > 0.55) c.lerp(moss, Math.min(0.6, (ny - 0.55) * 1.6) * (0.6 + 0.4 * h));
    if (y < -0.2) c.lerp(mud, Math.min(0.7, (-0.2 - y) * 3));
    col.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { const ax = Math.abs(nrm.getX(i)), ay = Math.abs(nrm.getY(i)), az = Math.abs(nrm.getZ(i)), x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const [u, v] = ay > ax && ay > az ? [x, z] : ax > az ? [z, y] : [x, y]; uv[i * 2] = u * 0.5 + 0.5; uv[i * 2 + 1] = v * 0.5 + 0.5; }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

/** 沿着往外扩 d、四角圆弧半径 rc 的圆角矩形走，返回位置和向外的法线 */
function rimPoint(s: number, d: number, rc: number) {
  const cx0 = X0 - d + rc, cx1 = X1 + d - rc, cz0 = Z0 - d + rc, cz1 = Z1 + d - rc;
  const lx = cx1 - cx0, lz = cz1 - cz0, arc = Math.PI / 2 * rc, total = 2 * (lx + lz) + 4 * arc;
  let t = ((s % total) + total) % total;
  const seg: [number, (u: number) => [number, number, number, number]][] = [
    [lx, (u) => [cx0 + u, Z0 - d, 0, -1]],                                                        // 南边，往 +x
    [arc, (u) => { const a = -Math.PI / 2 + u / rc; return [cx1 + Math.cos(a) * rc, cz0 + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]; }],
    [lz, (u) => [X1 + d, cz0 + u, 1, 0]],                                                         // 东边，往 +z
    [arc, (u) => { const a = u / rc; return [cx1 + Math.cos(a) * rc, cz1 + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]; }],
    [lx, (u) => [cx1 - u, Z1 + d, 0, 1]],                                                         // 北边，往 -x
    [arc, (u) => { const a = Math.PI / 2 + u / rc; return [cx0 + Math.cos(a) * rc, cz1 + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]; }],
    [lz, (u) => [X0 - d, cz1 - u, -1, 0]],                                                        // 西边，往 -z
    [arc, (u) => { const a = Math.PI + u / rc; return [cx0 + Math.cos(a) * rc, cz0 + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]; }],
  ];
  for (const [len, f] of seg) { if (t <= len) return f(t); t -= len; }
  return seg[0][1](0);
}
const EXT = 1.26; // 石头几何的最大半径（单位球起伏后），× 横向缩放 = 实际外沿
// 门组：石头外沿和门洞（x 37.5–40.5，往北 1.6 m 的通道）有重叠就归门组，门开时一起藏
const inGate = (x: number, z: number, w: number) => z + w * EXT > Z1 - 0.05 && z - w * EXT < Z1 + 1.6 && x + w * EXT > GATE[0] && x - w * EXT < GATE[1];
// 站位：推石龟、看石龟、摸石龟的三个点（和 chapter2_play 里 PUSH_ST / LOOK_ST / TOUCH_ST 一致），1 m 内不放石头（缺口正好告诉孩子站哪儿）
const STANDS: [number, number][] = [[39, 50.9], [43.8, 50.9], [32.9, 56]], LOOK_E: [number, number] = [46.2, 56]; // 12-30 看石龟的站位从 (43.8, 50.9) 挪到正东；旧的留着，随机数的次序不变，别处的石头就不会跟着换位置
const nearStand = (x: number, z: number, w: number) => STANDS.some(([sx, sz]) => Math.hypot(x - sx, z - sz) < 1.05 + w * EXT);

export function buildPoolRim(root: THREE.Object3D, stone: THREE.Material, boulder: THREE.Object3D | null) {
  const geos = [0, 1, 2].map((k) => rockGeo(k * 13.7 + 2));
  const mat = (stone as THREE.MeshStandardMaterial).clone(); mat.color.set(0xb4bcc2); mat.vertexColors = true; // 比原贴图暗一点、略偏灰，又不至于比周围的暖色环境冷太多
  const R = rand(20261219);
  type Pl = { x: number; z: number; sx: number; sy: number; sz: number; ry: number; rx: number; rz: number; k: number; gate: boolean };
  const pl: Pl[] = [];
  const add = (x: number, z: number, w: number, h: number) => { const sx = w * (1 + R() * 0.25), sz = w * (0.8 + R() * 0.25), ext = Math.max(sx, sz);
    if (nearStand(x, z, ext)) return; pl.push({ x, z, sx, sy: h, sz, ry: R() * 6.28, rx: (R() - 0.5) * 0.5, rz: (R() - 0.5) * 0.5, k: Math.floor(R() * 3), gate: inGate(x, z, ext) }); };
  // 中石：一圈，偶尔留空
  const RC = 1.2;
  { let s = 0; const dAvg = 0.45, total = 2 * ((X1 - X0 + 2 * dAvg - 2 * RC) + (Z1 - Z0 + 2 * dAvg - 2 * RC)) + 4 * (Math.PI / 2 * RC) - 0.3; // 按平均离池壁距离算的一圈长度
    while (s < total) {
      const w = 0.25 + R() * 0.15, d = w * 1.25 * EXT - 0.08 + R() * 0.12, [x, z] = rimPoint(s, d, RC); // 外沿（≤ 1.25w × 1.26）最多伸进池里 8 cm
      if (R() < 0.12) { s += 0.3 + R() * 0.2; continue; } // 留空塞草
      add(x, z, w, 0.22 + R() * 0.1); s += w * (1.6 + R() * 1.2);
    } }
  // 外圈：随机 40% 的位置再放一块小一点的
  const mid = pl.length;
  for (let i = 0; i < mid; i++) { if (R() > 0.4) continue; const a = pl[i]; const ox = a.x < X0 ? -1 : a.x > X1 ? 1 : 0, oz = a.z < Z0 ? -1 : a.z > Z1 ? 1 : 0;
    add(a.x + ox * (0.45 + R() * 0.35) + (R() - 0.5) * 0.3, a.z + oz * (0.45 + R() * 0.35) + (R() - 0.5) * 0.3, a.sx * 0.6, a.sy * 0.7); }
  // 小卵石：散在外侧 0.2–1.2 m
  for (let i = 0; i < 44; i++) { const s = R() * 60, [x0, z0, nx, nz] = rimPoint(s, 0.6 + R() * 1.0, RC); add(x0 + nx * R() * 0.2, z0 + nz * R() * 0.2, 0.08 + R() * 0.08, 0.07 + R() * 0.05); }

  for (let i = pl.length - 1; i >= 0; i--) if (Math.hypot(pl[i].x - LOOK_E[0], pl[i].z - LOOK_E[1]) < 1.05 + Math.max(pl[i].sx, pl[i].sz) * EXT) pl.splice(i, 1);
  const group = new THREE.Group(); group.name = 'ch2_pool_rim'; root.add(group); const extraMats: THREE.Material[] = [];
  const gateGroup = new THREE.Group(); gateGroup.name = 'ch2_pool_rim_gate'; group.add(gateGroup);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (const gateSet of [false, true]) for (let k = 0; k < 3; k++) {
    const list = pl.filter((p) => p.k === k && p.gate === gateSet); if (!list.length) continue;
    const im = new THREE.InstancedMesh(geos[k], mat, list.length);
    list.forEach((p, i) => { e.set(p.rx, p.ry, p.rz); q.setFromEuler(e); m4.compose(new THREE.Vector3(p.x, p.sy * 0.35, p.z), q, new THREE.Vector3(p.sx, p.sy, p.sz)); im.setMatrixAt(i, m4); });
    im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
    (gateSet ? gateGroup : group).add(im);
  }
  // 大锚石：四个角 + 南边中间 + 北边门东侧，用河边那种带青苔的外包大石，和整章的石头连成一体
  if (boulder) {
    const bb = new THREE.Box3().setFromObject(boulder), size = bb.getSize(new THREE.Vector3()), base = Math.max(size.x, size.z) / boulder.scale.x;
    const spots: [number, number, number][] = [[X0 - 0.55, Z0 - 0.5, 1.3], [X1 + 0.55, Z0 - 0.5, 1.1], [X1 + 0.6, Z1 + 0.5, 1.25], [X0 - 0.6, Z1 + 0.55, 1.0], [36.6, Z0 - 0.75, 1.15], [42.6, Z1 + 0.75, 0.95]]; // 南边那块避开推石龟的站位 (39, 50.9)
    let anchorMat: THREE.MeshStandardMaterial | null = null; // 环境评审：外包大石偏橙像海绵，和灰色中石混在一起不统一 → 压暗偏灰
    for (const [x, z, w] of spots) {
      const o = boulder.clone(); o.position.set(x, -0.12, z); o.rotation.set(0, R() * 6.28, 0); o.scale.setScalar(w / Math.max(base, 1e-3));
      o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; if (!anchorMat) { anchorMat = (m.material as THREE.MeshStandardMaterial).clone(); anchorMat.color.multiply(new THREE.Color(0.78, 0.76, 0.72)); } m.material = anchorMat; } }); group.add(o);
    }
    if (anchorMat) extraMats.push(anchorMat);
  }
  return {
    group, count: pl.length,
    setGateOpen(open: boolean) { gateGroup.visible = !open; },
    // 锚石的几何体和材质是和河边大石共用的，不在这里释放
    dispose() { group.removeFromParent(); for (const g of geos) g.dispose(); mat.dispose(); for (const m of extraMats) m.dispose(); group.traverse((o) => { if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose(); }); },
  };
}
