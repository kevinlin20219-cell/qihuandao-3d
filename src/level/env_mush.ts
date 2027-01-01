// 野地里的红蘑菇：原来伞是八角的、白斑是方片，近看很假。读进模型以后就地换掉：伞做圆，白斑换成圆圆的小疙瘩。
// 位置、数量、贴图、材质都不变，几章共用（模型由 tools/envart/veg.py 的 mush() 生成，三朵一丛，每朵 72 个点）。
import * as THREE from 'three';
export function roundMush(g: THREE.BufferGeometry | undefined) {
  if (!g || g.attributes.position.count !== 216 || g.index?.count !== 756) return; const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, c = g.attributes.vcol, I = g.index;
  const P: number[] = [], N: number[] = [], U: number[] = [], C: number[] = [], X: number[] = [], V = (i: number) => new THREE.Vector3().fromBufferAttribute(p, i);
  const put = (v: THREE.Vector3, m: THREE.Vector3, like: number, lit = 1) => { P.push(v.x, v.y, v.z); N.push(m.x, m.y, m.z, 0); U.push(u.getX(like), u.getY(like)); C.push(c.getX(like), c.getY(like), Math.min(1, c.getZ(like) * lit), c.getW(like)); return P.length / 3 - 1; };
  for (let k = 0; k < 3; k++) {
    const b = k * 72, o = P.length / 3; for (let i = 0; i < 12; i++) put(V(b + i), new THREE.Vector3(n.getX(b + i), n.getY(b + i), n.getZ(b + i)), b + i); for (let i = 0; i < 30; i++) X.push(I.getX(k * 252 + i) - b + o);
    const ct = new THREE.Vector3(); for (let j = 0; j < 8; j++) ct.add(V(b + 12 + j)); ct.multiplyScalar(1 / 8); const s = V(b + 12 + 8).setY(0).distanceTo(ct.clone().setY(0)) / .085, y0 = ct.y + .012 * s, S = 16, prof = [[.012, -.004], [.080, -.012], [.0865, -.002], [.084, .016], [.073, .037], [.055, .055], [.031, .067], [.0, .0715]], M = b + 20;
    const nr = prof.map((_, i) => { const a = prof[Math.max(0, i - 1)], d = prof[Math.min(prof.length - 1, i + 1)]; return i === 0 ? [0, -1] : i === prof.length - 1 ? [0, 1] : [d[1] - a[1], a[0] - d[0]]; }), q = P.length / 3;
    prof.forEach(([r, h], i) => { for (let j = 0; j < S; j++) { const a = j / S * Math.PI * 2, w = 1 + .025 * Math.sin(a * 3 + k * 2); put(new THREE.Vector3(ct.x + Math.cos(a) * r * s * w, y0 + h * s, ct.z + Math.sin(a) * r * s * w), new THREE.Vector3(Math.cos(a) * nr[i][0], nr[i][1], Math.sin(a) * nr[i][0]).normalize(), M, i < 2 ? .7 : 1); } });
    for (let i = 0; i < prof.length - 1; i++) for (let j = 0; j < S; j++) { const a = q + i * S + j, d = q + i * S + (j + 1) % S; X.push(a, a + S, d, d, a + S, d + S); }
    // 白斑：顶上一颗，四周大小不一
    const W = b + 52, spots: [number, number, number][] = [[.3 + k, .10, .0125], ...Array.from({ length: 9 }, (_, j) => [j * 2.4 + k * 1.3, j % 3 === 0 ? .78 : j % 3 === 1 ? .55 : .36, .0075 + .0045 * ((j * 7 + k * 3) % 5) / 4] as [number, number, number])];
    for (const [a, t, z] of spots) {
      let i = 2; while (i < prof.length - 2 && prof[i + 1][0] / .0865 > t) i++; const f = THREE.MathUtils.clamp((prof[i][0] - t * .0865) / Math.max(1e-5, prof[i][0] - prof[i + 1][0]), 0, 1), r = THREE.MathUtils.lerp(prof[i][0], prof[i + 1][0], f), h = THREE.MathUtils.lerp(prof[i][1], prof[i + 1][1], f), m = new THREE.Vector3(Math.cos(a) * nr[i][0], nr[i][1], Math.sin(a) * nr[i][0]).normalize(), t1 = new THREE.Vector3(-Math.sin(a), 0, Math.cos(a)), t2 = m.clone().cross(t1).normalize(), at = new THREE.Vector3(ct.x + Math.cos(a) * r * s, y0 + h * s, ct.z + Math.sin(a) * r * s), e = put(at.clone().addScaledVector(m, z * s * .42), m, W), rim: number[] = [];
      for (let j = 0; j < 9; j++) { const b1 = j / 9 * Math.PI * 2, w = z * s * (1 + .12 * Math.sin(b1 * 2 + a * 5)), d = t1.clone().multiplyScalar(Math.cos(b1)).addScaledVector(t2, Math.sin(b1)); rim.push(put(at.clone().addScaledVector(d, w).addScaledVector(m, -z * s * .12), d.clone().multiplyScalar(.7).add(m).normalize(), W, .9)); }
      for (let j = 0; j < 9; j++) { const A = new THREE.Vector3().fromArray(P, rim[j] * 3), B = new THREE.Vector3().fromArray(P, rim[(j + 1) % 9] * 3), E = new THREE.Vector3().fromArray(P, e * 3), ok = B.clone().sub(A).cross(E.sub(A)).dot(m) > 0; X.push(...(ok ? [rim[j], rim[(j + 1) % 9], e] : [rim[(j + 1) % 9], rim[j], e])); }
    }
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(N.map((v) => Math.round(v * 127))), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(U.map((v) => Math.round(v * 65535))), 2, true)); g.setAttribute('vcol', new THREE.BufferAttribute(new Uint8Array(C.map((v) => Math.round(v * 255))), 4, true)); g.setIndex(X); g.boundingSphere = g.boundingBox = null;
}
