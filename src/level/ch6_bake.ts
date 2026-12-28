// 把一堆不会动的小零件合成一个网格（颜色写进顶点），少画很多次。会动的、发光的、透明的不合。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

/** 合并 list 里的网格，挂到 parent 上；原来的零件拿掉。几何体和材质由调用的人负责释放 */
export function bake(parent: THREE.Object3D, list: THREE.Mesh[], name: string, shadow = true): THREE.Mesh | null {
  if (!list.length) return null; parent.updateWorldMatrix(true, false); const inv = parent.matrixWorld.clone().invert(), M = new THREE.Matrix4(), out: THREE.BufferGeometry[] = [];
  for (const o of list) {
    o.updateWorldMatrix(true, false); const src = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(), g = new THREE.BufferGeometry(); g.setAttribute('position', src.getAttribute('position').clone()); g.setAttribute('normal', src.getAttribute('normal').clone()); src.dispose(); g.applyMatrix4(M.multiplyMatrices(inv, o.matrixWorld));
    const n = g.getAttribute('position').count, c = (o.material as THREE.MeshStandardMaterial).color, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); out.push(g); o.removeFromParent();
  }
  const geo = mergeGeometries(out)!; for (const g of out) g.dispose(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 })); m.name = name; m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m;
}
/** 一组东西里能合的都合掉；keep 里的（和它们下面的）留着 */
export function bakeGroup(g: THREE.Object3D, keep: (THREE.Object3D | null)[] = [], name = 'ch6_baked') {
  const L: THREE.Mesh[] = [], K = new Set(keep.filter(Boolean)), go = (o: THREE.Object3D) => { if (K.has(o)) return; const m = o as THREE.Mesh, s = m.material as THREE.MeshStandardMaterial; if (m.isMesh && s?.isMeshStandardMaterial && !s.transparent && s.side === THREE.FrontSide && s.emissive.getHex() === 0) L.push(m); for (const c of [...o.children]) go(c); };
  for (const c of [...g.children]) go(c); return bake(g, L, name);
}
