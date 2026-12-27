// 第五章的草坪：镜头周围 20 米长满一根一根的真草叶，越远越稀、越宽，到边上缩短消失，不会突然冒出来。落花躺在草尖上。
// 全部由显卡摆：处理器每次只挑出看得见的一米小格（两三百个），不逐根算。颜色和地面用同一套算法，接缝看不出来。
import * as THREE from 'three';

type U = Record<string, THREE.IUniform>;
type Sh = { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> };
/** 草坪范围（局部坐标）和高度图的格子 */
const X0 = -34, Z0 = -94, W = 68, H = 156, CELL = .2, NX = W / CELL, NZ = H / CELL, R1 = 3.4, R2 = 9, R3 = 20;
const D1 = 2400, D2 = 800, D3 = 230, PET = 90;
export interface LawnEnv { U: U; T: U; cloud: string; amb: string; soft: (s: Sh, k?: number) => void; ambient: (ao: string, cs?: string) => string; grass: string; uv: string; bloom: string; level: number }
export class Lawn {
  readonly group = new THREE.Group(); private ims: THREE.InstancedMesh[] = []; private tex: THREE.DataTexture; private res: { dispose(): void }[] = []; private lp = new THREE.Vector3(1e9, 0, 0); private lq = new THREE.Quaternion(); private fr = new THREE.Frustum(); private sp = new THREE.Sphere(new THREE.Vector3(), .95); private hasLawn: Uint8Array; private lastLite = false;
  /** V、I：地形；low：贴着地面的石板、地板（草不能从里面钻出来） */
  constructor(E: LawnEnv, V: Float32Array, tris: Uint32Array, low: { p: ArrayLike<number>; i: ArrayLike<number> }[]) {
    const h = new Float32Array(NX * NZ).fill(-9), m = new Uint8Array(NX * NZ);
    const ras = (ax: number, ay: number, az: number, bx: number, by: number, bz: number, cx: number, cy: number, cz: number, f: (k: number, y: number) => void) => {
      const g = (x: number, o: number) => (x - o) / CELL - .5, x1 = g(ax, X0), z1 = g(az, Z0), x2 = g(bx, X0), z2 = g(bz, Z0), x3 = g(cx, X0), z3 = g(cz, Z0), i0 = Math.max(0, Math.ceil(Math.min(x1, x2, x3))), i1 = Math.min(NX - 1, Math.floor(Math.max(x1, x2, x3))), j0 = Math.max(0, Math.ceil(Math.min(z1, z2, z3))), j1 = Math.min(NZ - 1, Math.floor(Math.max(z1, z2, z3))), D = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3); if (Math.abs(D) < 1e-9) return;
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const u = ((z2 - z3) * (i - x3) + (x3 - x2) * (j - z3)) / D, v = ((z3 - z1) * (i - x3) + (x1 - x3) * (j - z3)) / D, w = 1 - u - v; if (u >= -1e-4 && v >= -1e-4 && w >= -1e-4) f(j * NX + i, u * ay + v * by + w * cy); }
    };
    for (let t = 0; t < tris.length; t += 3) { const a = tris[t] * 3, b = tris[t + 1] * 3, c = tris[t + 2] * 3; ras(V[a], V[a + 1], V[a + 2], V[b], V[b + 1], V[b + 2], V[c], V[c + 1], V[c + 2], (k, y) => { if (y > h[k]) h[k] = y; }); }
    for (const { p, i } of low) for (let t = 0; t < i.length; t += 3) { const a = i[t] * 3, b = i[t + 1] * 3, c = i[t + 2] * 3; if (Math.min(p[a + 1], p[b + 1], p[c + 1]) > .7) continue; ras(p[a], p[a + 1], p[a + 2], p[b], p[b + 1], p[b + 2], p[c], p[c + 1], p[c + 2], (k, y) => { if (y > h[k] - .01 && y < h[k] + .7) m[k] = 255; }); }
    const A = new Uint16Array(NX * NZ * 4), hf = THREE.DataUtils.toHalfFloat; for (let k = 0; k < NX * NZ; k++) { A[k * 4] = hf(h[k]); A[k * 4 + 1] = hf(m[k] / 255); }
    const T = this.tex = new THREE.DataTexture(A, NX, NZ, THREE.RGBAFormat, THREE.HalfFloatType); T.minFilter = T.magFilter = THREE.LinearFilter; T.needsUpdate = true;
    this.hasLawn = new Uint8Array(W * H); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = j * NX + i; if (h[k] > E.level + .1 && !m[k]) this.hasLawn[Math.floor(j * CELL) * W + Math.floor(i * CELL)] = 1; }
    const mat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide }); this.res.push(mat, T); mat.customProgramCacheKey = () => 'ch5lawn';
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, E.T, { tHt: { value: T } }); E.soft(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 aR; attribute vec3 aS; varying vec3 vGC; varying float vGA, vCS, vTp, vDap; uniform sampler2D tTint, tNao, tSplat, tHt, tPet, tD1; uniform float uT; uniform vec2 uO; uniform vec3 uCamL; ${E.bloom} ${E.cloud} ${E.grass}`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec3(normal.x, 1.6, normal.z));')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
  { vec2 lp = (instanceMatrix * vec4(aR.x, 0., aR.y, 1.)).xz, uv = ${E.uv}; vec4 ht = textureLod(tHt, (lp - vec2(${X0}., ${Z0}.)) / vec2(${W}., ${H}.), 0.); vec3 nao = textureLod(tNao, uv, 0.).rgb, sp = textureLod(tSplat, uv, 0.).rgb;
    float d = distance(vec3(lp.x, ht.r, lp.y), uCamL), mac = textureLod(tD1, lp / 47., 2.).g, mac2 = textureLod(tD1, (mat2(.8, .6, -.6, .8) * lp) / 17., 2.).g, rh = fract(aR.z * 7.13 + .37), pet = textureLod(tPet, uv, 0.).r; pet *= pet > .02 ? bloomSoft(lp, vec2(0.)) : 0.; vDap = pet < .02 ? 0. : pet * smoothstep(.505, .575, textureLod(tD1, lp / 4.1 + vec2(sin(uT * .35), cos(uT * .29)) * .012, 1.).g * .6 + textureLod(tD1, (mat2(.8, .6, -.6, .8) * lp) / 1.9 + vec2(cos(uT * .31), sin(uT * .4)) * .02, 1.).g * .4) * .92; /* 树底下漏下来的光斑，和地面用同一张图 */
    vec2 nx = nao.rg * 2. - 1.; float up = 1. - dot(nx, nx);
    // 哪里长草：避开小路、沙地、石头、水边、石板；路边参差不齐
    float g = (1. - smoothstep(.30, .56, sp.r + (mac2 - .5) * .30 + (rh - .5) * .22)) * (1. - smoothstep(.16, .42, sp.b + (rh - .5) * .2)) * (1. - smoothstep(.30, .60, sp.g)) * smoothstep(.42, .62, up) * smoothstep(${(E.level + .14).toFixed(2)}, ${(E.level + .30).toFixed(2)}, ht.r) * step(ht.g, .02);
    float dens = d < ${R1.toFixed(1)} ? mix(1., ${(D2 / D1).toFixed(3)}, d / ${R1.toFixed(1)}) : d < ${R2.toFixed(1)} ? mix(${(D2 / D1).toFixed(3)}, ${(D3 / D1).toFixed(3)}, (d - ${R1.toFixed(1)}) / ${(R2 - R1).toFixed(1)}) : ${(D3 / D1).toFixed(3)} * (1. - smoothstep(${(R2 + 3).toFixed(1)}, ${(R3 - .8).toFixed(1)}, d));
    float tuft = .62 + .60 * smoothstep(.30, .70, textureLod(tD1, lp / 3.1, 0.).g) , k; vTp = aR.w; vec3 q = transformed - vec3(aR.x, 0., aR.y);
    if (aR.w < .5) { k = smoothstep(0., .10, dens * g * mix(1., .72, smoothstep(.2, .7, pet)) - aR.z) * tuft * mix(.72, 1., g); float wd = 1. + d * .125; q *= vec3(wd, k, wd); if (k < .01) q = vec3(0.); }
    else { k = step(aR.z, pet * 1.15) * step(.25, g) * (1. - smoothstep(6.5, 9., d)); vec3 wk = wakeAt(lp); k *= 1. - step(fract(aR.z * 13.7 + rh * 3.1), wk.x * .90); q *= k * (1. + d * .06); q.y += k * (.022 + .050 * rh) * tuft; q += transpose(mat3(instanceMatrix)) * vec3(wk.y, 0., wk.z) * wk.x * k * .30; } /* 踢开的花瓣：一多半飞走，剩下的往两边挪 */
    float gw = smoothstep(.1, 1., sin(dot(lp, vec2(.105, .060)) - uT * .85 + sin(lp.y * .09) * .9)) * 1.6 + .25, ph = uT * 1.9 + lp.x * 1.3 + lp.y * .9 + aR.z * 5.; float am = aS.x * aS.x * (.010 + .016 * gw); q.x += am * sin(ph); q.z += am * .7 * cos(ph * .83);
    transformed = vec3(aR.x, 0., aR.y) + q; transformed.y += ht.r - .008; vCS = cloudS(tD1, lp, uT); vGA = nao.b;
    vec3 tin = textureLod(tTint, uv, 0.).rgb * 2.; vGC = grassCol(tin, mac, mac2, .42 + aS.x * (.18 + .20 * aS.y)) * mix(mix(.40, 1.04, smoothstep(.0, .95, aS.x)), mix(.62, 1., smoothstep(3., 10., d)) * (.96 + .14 * aS.x), smoothstep(2.6, 7., d)) * (.90 + .20 * aS.z) * mix(vec3(.50, .58, .46), vec3(1.), smoothstep(.22, .86, vGA)); vGC = mix(vGC, vGC * vec3(1.22, 1.10, .74), step(.86, aS.z) * aS.x * .40 * (1. - smoothstep(3., 9., d)));
    if (aR.w > .5) vGC = mix(vec3(.80, .50, .58), vec3(1., .86, .90), aS.y) * mix(.62, 1., smoothstep(.22, .86, vGA)); }`);
      s.fragmentShader = s.fragmentShader.replace(/return mix\( 1\.0, shadow,/g, 'shadow = max( shadow, vDap ); return mix( 1.0, shadow,').replace('#include <common>', `#include <common>\nvarying vec3 vGC; varying float vGA, vCS, vTp, vDap; ${E.amb} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', 'diffuseColor.rgb = clamp(vGC, 0., .95);')
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); if (dot(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz) < 0.) normal = -normal; vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', E.ambient('vGA') + `
  { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); float lit5 = clamp(dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb, vec3(.333)), 1e-3) * 1.1, 0., 1.); /* 树荫里不透光，草尖不再是一颗颗亮点 */ reflectedLight.directDiffuse += lit5 * diffuseColor.rgb * vec3(1.0, 1.12, .55) * uSunC * (.03 + .32 * bk) * step(vTp, .5) * mix(1., .20, smoothstep(2.5, 9., length(vViewPosition))); }`);
    };
    const mk = (n: number, seg: number, pets: number, cap: number, name: string) => { const im = new THREE.InstancedMesh(Lawn.patch(n, seg, pets), mat, cap); this.res.push(im.geometry); im.name = name; im.count = 0; im.frustumCulled = false; im.receiveShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(im); this.ims.push(im); };
    mk(D1, 2, PET, 70, 'ch5w_lawn_a'); mk(D2, 1, PET >> 1, 300, 'ch5w_lawn_b'); mk(D3, 1, 0, 1100, 'ch5w_lawn_c');
  }
  /** 一米见方的一块草：草叶按「先后」排好，稀疏时先去掉后面的。远处那几档就是前面这些叶子，所以换档看不出来 */
  private static patch(n: number, seg: number, pets: number): THREE.BufferGeometry {
    let sd = 7; const r = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; }; const P: number[] = [], N: number[] = [], R: number[] = [], S: number[] = [], I: number[] = [];
    for (let i = 0; i < n; i++) {
      const x = r() - .5, z = r() - .5, a = r() * 6.2832, L = .040 + .062 * r() ** 1.6, w = .0040 + .0030 * r(), ln = L * (.08 + .55 * r()), b = r(), c = r(), rk = (i + .5) / D1, ca = Math.cos(a), sa = Math.sin(a), v0 = P.length / 3; const pt = (o: number, h: number) => { const f = ln * h * h; P.push(x + ca * o - sa * f, L * h * (1 - .18 * h * h), z + sa * o + ca * f); N.push(-sa * .8 * h, 1, ca * .8 * h); R.push(x, z, rk, 0); S.push(h, b, c); };
      pt(-w, 0); pt(w, 0); if (seg > 1 && L > .062) { pt(-w * .82, .52); pt(w * .82, .52); pt(0, 1); I.push(v0, v0 + 1, v0 + 3, v0, v0 + 3, v0 + 2, v0 + 2, v0 + 3, v0 + 4); } else { pt(0, 1); I.push(v0, v0 + 1, v0 + 2); }
    }
    for (let i = 0; i < pets; i++) { // 花瓣：前面宽、后面尖，稍稍翘着
      const x = r() - .5, z = r() - .5, a = r() * 6.2832, L = .0145 + .0075 * r(), t1 = (r() - .5) * 1.1, t2 = (r() - .5) * 1.1, b = r(), rk = (i + .5) / pets, ca = Math.cos(a), sa = Math.sin(a), v0 = P.length / 3; for (const [u, v] of [[-1, 0], [.15, -.62], [.85, -.34], [.85, .34], [.15, .62]]) { P.push(x + (ca * u - sa * v) * L, (u * t1 + v * t2) * L * .6, z + (sa * u + ca * v) * L); N.push(t1 * -.5, 1, t2 * -.5); R.push(x, z, rk, 1); S.push(.6, b * (.7 + .3 * (u + 1) / 2), 0); } I.push(v0, v0 + 1, v0 + 4, v0 + 1, v0 + 2, v0 + 4, v0 + 2, v0 + 3, v0 + 4);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aR', new THREE.Float32BufferAttribute(R, 4)); g.setAttribute('aS', new THREE.Float32BufferAttribute(S, 3)); g.setIndex(I); return g;
  }
  /** 挑出镜头里的小格子；镜头几乎没动就不重挑 */
  update(cam: THREE.PerspectiveCamera, pm: THREE.Matrix4, O: THREE.Vector3, lite: boolean) {
    const p = cam.position; if (lite === this.lastLite && this.lp.distanceToSquared(p) < .06 && Math.abs(this.lq.dot(cam.quaternion)) > .9997) return; this.lastLite = lite; this.lp.copy(p); this.lq.copy(cam.quaternion); this.fr.setFromProjectionMatrix(pm);
    const cx = p.x - O.x, cy = p.y - O.y, cz = p.z - O.z, far = lite ? R2 + 2 : R3, n = [0, 0, 0], y2 = Math.max(0, cy) ** 2; for (let k = 0; k < 3; k++) if (this.ims[k].count === undefined) return;
    for (let j = Math.max(0, Math.floor(cz - far - Z0)); j < Math.min(H, cz + far - Z0); j++) for (let i = Math.max(0, Math.floor(cx - far - X0)); i < Math.min(W, cx + far - X0); i++) {
      if (!this.hasLawn[j * W + i]) continue; const x = X0 + i + .5, z = Z0 + j + .5, dx = Math.max(0, Math.abs(x - cx) - .5), dz = Math.max(0, Math.abs(z - cz) - .5), d = Math.sqrt(dx * dx + dz * dz + y2); if (d > far) continue; this.sp.center.set(x + O.x, O.y, z + O.z); if (d > 1.2 && !this.fr.intersectsSphere(this.sp)) continue;
      const k = lite ? (d < R1 ? 1 : 2) : d < R1 ? 0 : d < R2 ? 1 : 2, im = this.ims[k], q = n[k]; if (q >= im.instanceMatrix.count) continue; n[k]++; const h = ((i * 73856093) ^ (j * 19349663)) >>> 0, A = im.instanceMatrix.array as Float32Array, o = q * 16, c = [1, 0, -1, 0][h & 3], s = [0, 1, 0, -1][h & 3], f = h & 4 ? -1 : 1; // 转四个方向再加镜像：看不出是同一块
      A[o] = c * f; A[o + 1] = 0; A[o + 2] = s * f; A[o + 3] = 0; A[o + 4] = 0; A[o + 5] = 1; A[o + 6] = 0; A[o + 7] = 0; A[o + 8] = -s; A[o + 9] = 0; A[o + 10] = c; A[o + 11] = 0; A[o + 12] = x; A[o + 13] = 0; A[o + 14] = z; A[o + 15] = 1;
    }
    this.ims.forEach((im, k) => { im.count = n[k]; im.visible = n[k] > 0; im.instanceMatrix.clearUpdateRanges(); im.instanceMatrix.addUpdateRange(0, n[k] * 16); im.instanceMatrix.needsUpdate = true; });
  }
  dispose() { this.group.removeFromParent(); this.ims.forEach((i) => i.dispose()); this.res.forEach((r) => r.dispose()); }
}
