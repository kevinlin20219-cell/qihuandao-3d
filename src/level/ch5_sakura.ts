// 第五章的樱花：一片一片地开。花是一张张小卡片：近处一小把一小把，中景一小枝一小枝（顺着真的枝条放），远景一团；到了自己的先后就从花苞弹开。
// 树皮、地上和水上的落花也在这里。模型和贴图由 tools/envart/ch5/sakura.py 生成；引擎 ch5_envbase.ts 负责摆放、三档切换、剔除和影子。
import * as THREE from 'three';

export type U = Record<string, THREE.IUniform>;
type V3 = [number, number, number];
type Sh = { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> };
const f1 = (n: number) => { const t = String(+n.toFixed(5)); return /[.e]/.test(t) ? t : t + '.'; };
/** 每一片从哪里开始开（x、z、最远多少米），编号和灰盒的 ZONES 一致 */
const FROM: V3[] = [[0, 53, 24], [-8, 30, 17], [9, 24, 17], [-4, 16.5, 17], [-20, 1, 20], [19, 1, 20], [-5, -17.5, 20], [0, -30, 62], [0, -77, 28]];
/** 风：木头和花用同一个式子，花不会离开枝条。f = 这一点有多软（粗枝 0，垂下来的枝梢 1） */
const SWAY = `vec3 sway6(vec3 p, float f, vec2 at, float t) { float gw = smoothstep(.1, 1., sin(dot(at, vec2(.105, .060)) - t * .85 + sin(at.y * .09) * .9)) * 1.4 + .35, ph = t * 1.2 + p.x * .5 + p.z * .42 + p.y * .22 + at.x * .3, a = (.055 * f + .20 * f * f) * gw; return vec3(a * (sin(ph) + .28 * sin(t * 2.6 + p.x * 1.4 + p.y)), 0., a * .75 * cos(ph * .83)); }\n`;

/** 修枝：小路上头和镜头跟前的低枝不要。q = 局部坐标里的位置，r = 每片一个随机数；返回 0..1，1 = 剪掉 */
const TRIM = (uv: string) => `uniform sampler2D tSplat; uniform vec4 uLead; float trim6(vec3 q, float r, float near) { vec2 lp = q.xz; float road = smoothstep(.20, .52, textureLod(tSplat, ${uv}, 3.).r), k = road * smoothstep(3.6, 3.1, q.y + (r - .5) * .3); vec3 cw = cameraPosition - vec3(uO.x, 0., uO.y), ab = uLead.xyz - cw; float L2 = max(dot(ab, ab), .01), t = clamp(dot(q - cw, ab) / L2, 0., .86), d = distance(q, cw + ab * t); return max(k, near * (1. - smoothstep(.75, 1.35, d + (r - .5) * .3)) * step(L2, 120.)); }
`;

export class Sakura {
  /** 每一片开了几成 */ readonly bloom = new Float32Array(9);
  Z: U = {}; private readonly trim: string; readonly lead = new THREE.Vector4(0, -99, 0, 0); mat!: THREE.MeshLambertMaterial; depth!: THREE.MeshDepthMaterial; bark!: THREE.MeshLambertMaterial; readonly glB: string;
  constructor(private map: { x0: number; z0: number; span: number }, uv: string, private pre: string) {
    this.trim = TRIM(uv);
    this.glB = `uniform sampler2D tZone; uniform float uB[9]; uniform vec3 uZc[9]; uniform sampler2D tWk; uniform vec4 uWk; vec3 wakeAt(vec2 lp) { vec4 w = textureLod(tWk, lp / 16., 0.); vec2 q = abs(lp - uWk.xy); return vec3(w.r * smoothstep(7.4, 6.4, max(q.x, q.y)), w.gb * 2. - 1.); } /* 脚拨开的印子（ch5_kick.ts）：拨开多少、往哪边 */ float bloomAt(vec2 lp) { int i = int(textureLod(tZone, ${uv}, 0.).r * 255. + .5); return clamp(uB[i] * 1.7 - .7 * min(1., distance(lp, uZc[i].xy) / uZc[i].z), 0., 1.); }\nfloat bloomSoft(vec2 lp, vec2 w) { vec2 q = lp + w; return .25 * (bloomAt(q + vec2(1.1, .5)) + bloomAt(q + vec2(-.5, 1.1)) + bloomAt(q + vec2(-1.1, -.5)) + bloomAt(q + vec2(.5, -1.1))); }\n`;
  }
  /** 读 sak5.bin。花：一张卡存一份，展开成四个点（都在花的中心，着色器里再撑开）；木头：点 + 枝的走向 + 沿枝长度，树皮顺着枝条贴 */
  read(mb: ArrayBuffer, geo: Map<string, THREE.BufferGeometry>, own: THREE.BufferGeometry[]) {
    const hl = new Uint32Array(mb, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(mb, 4, hl))) as Record<string, unknown>, base = 4 + hl, cell = H.cell as number[][], pq = H.pq as number, sz = H.sz as number, m = 2 / 2048, wh = (H.wh as number[] | undefined)?.[1] ?? 2048, mv = 2 / wh; this.sz = sz;
    for (const [k, v] of Object.entries(H)) {
      if (!Array.isArray(v) || (v[0] !== 'c' && v[0] !== 'w')) continue; const [t, off, n, ni] = v as [string, number, number, number]; let p = base + off; const g = new THREE.BufferGeometry(), pad = (x: number) => (x + 3) & ~3, w = t === 'c' ? 3 : 4, P = new Int16Array(mb.slice(p, p + n * w * 2)); p += pad(n * w * 2); const A = new Int8Array(mb.slice(p, p += n * 4)), X = new Int8Array(mb.slice(p, p += n * 4)), C = new Uint8Array(mb.slice(p, p += n * 4)), S = (nm: string, a: THREE.TypedArray, s: number, nn: boolean) => { g.setAttribute(nm, new THREE.BufferAttribute(a, s, nn)); };
      if (t === 'c') {
        const T = new Uint8Array(mb.slice(p, p + n * 2)), pos = new Float32Array(n * 12), a4 = new Int8Array(n * 16), x4 = new Int8Array(n * 16), c4 = new Uint8Array(n * 16), uv = new Uint16Array(n * 16), I = new (n * 4 > 65535 ? Uint32Array : Uint16Array)(n * 6);
        for (let i = 0; i < n; i++) {
          const q = cell[T[i * 2] & 63], b = cell[T[i * 2 + 1]], fl = T[i * 2] & 64, u = (c: number[], x: number, y: number, e: number) => { uv[e] = ((c[0] + (x ? c[2] : 0)) / 2048 + (x ? -m : m)) * 65535; uv[e + 1] = ((c[1] + (y ? 0 : c[3])) / wh + (y ? mv : -mv)) * 65535; };
          for (let j = 0; j < 4; j++) { const e = i * 4 + j, x = j === 1 || j === 2 ? 1 : 0, y = j >= 2 ? 1 : 0; for (let d = 0; d < 3; d++) pos[e * 3 + d] = P[i * 3 + d] * pq; for (let d = 0; d < 4; d++) { a4[e * 4 + d] = A[i * 4 + d]; x4[e * 4 + d] = X[i * 4 + d]; c4[e * 4 + d] = C[i * 4 + d]; } u(q, fl ? 1 - x : x, y, e * 4); u(b, x, y, e * 4 + 2); }
          I.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
        }
        S('position', pos, 3, false); S('normal', a4, 4, true); g.setAttribute('nrm6', g.getAttribute('normal')); S('aax', x4, 4, true); S('vcol', c4, 4, true); S('uvz', uv, 4, true); g.setIndex(new THREE.BufferAttribute(I, 1));
      } else {
        const pos = new Float32Array(n * 3), arc = new Float32Array(n); for (let i = 0; i < n; i++) { for (let d = 0; d < 3; d++) pos[i * 3 + d] = P[i * 4 + d] * pq; arc[i] = P[i * 4 + 3] / 1000; }
        S('position', pos, 3, false); S('normal', A, 4, true); g.setAttribute('nrm6', g.getAttribute('normal')); S('aax', X, 4, true); S('vcol', C, 4, true); S('arc', arc, 1, false); g.setIndex(new THREE.BufferAttribute(new Uint16Array(mb.slice(p, p + ni * 2)), 1));
      }
      own.push(g); geo.set(k, g);
    }
  }
  private sz = 2.4;
  /** 离哪棵树近就归哪一片；树底下落花多。T：x、z、大小、片区、是不是巨树 */
  trees: number[][] = []; private den: { a: Uint8Array; b: Uint8Array; N: number } | null = null;
  /** 脚拨开花瓣的印子图和它跟着谁走，由 ch5_kick.ts 填 */ readonly wake = (() => { const t = new THREE.DataTexture(new Uint8Array(128 * 128 * 4) as unknown as Uint8Array<ArrayBuffer>, 128, 128, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t; })(); readonly wakeAt = new THREE.Vector4(1e4, 1e4, 0, 0);
  /** (x, z) 的地上有多少落花，0–1：和地面着色器用同一张图，树还没开花就没有 */
  petAt(x: number, z: number) { const d = this.den; if (!d) return 0; const { x0, z0, span } = this.map, i = Math.floor((x - x0) / span * d.N), j = Math.floor((z - z0) / span * d.N); if (i < 0 || j < 0 || i >= d.N || j >= d.N) return 0; const o = (j * d.N + i) * 4, k = Math.min(8, d.a[o]), q = FROM[k]; return d.b[o] / 255 * Math.max(0, Math.min(1, this.bloom[k] * 1.7 - .7 * Math.min(1, Math.hypot(x - q[0], z - q[1]) / q[2]))); }
  zones(T: number[][]): THREE.Texture[] {
    this.trees = T;
    const { x0, z0, span } = this.map, N = 128, a = new Uint8Array(N * N * 4), b = new Uint8Array(N * N * 4), c = span / N;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const x = x0 + (i + .5) * c, z = z0 + (j + .5) * c, o = (j * N + i) * 4; let m = 1e9, k = 0, d = 0;
      for (const [tx, tz, ts, zo, big] of T) { const q = (x - tx) ** 2 + (z - tz) ** 2; if (q < m) { m = q; k = zo; } const R = (big ? 8.2 : 3.4) * ts; if (q < R * R * 7) d += Math.exp(-q / (R * R)) * (big ? 1.1 : .85); }
      a[o] = k; b[o] = Math.min(255, d * 235);
    }
    this.den = { a, b, N }; const mk = (A: Uint8Array, f: THREE.MagnificationTextureFilter) => { const t = new THREE.DataTexture(A as unknown as Uint8Array<ArrayBuffer>, N, N, THREE.RGBAFormat); t.magFilter = f; t.minFilter = f; t.needsUpdate = true; return t; };
    const z = mk(a, THREE.NearestFilter), p = mk(b, THREE.LinearFilter); this.Z = { tZone: { value: z }, tPet: { value: p }, uB: { value: this.bloom }, uZc: { value: FROM.map((q) => new THREE.Vector3(...q)) }, tWk: { value: this.wake }, uWk: { value: this.wakeAt } }; return [z, p, this.wake];
  }
  private vert(s: Sh, dep: boolean, cloud: string) {
    // vcol：明暗、大小、开花先后、转角；nrm6.w = 有多软（负的是垂枝樱，颜色深一点）；aax = 顺着哪根枝（全 0 = 正对镜头的一小把）；uvz = 花的格子、花苞的格子
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 vcol, nrm6, aax, uvz; uniform sampler2D tD1; uniform float uT; uniform vec2 uO; varying vec4 vC; varying float vCS, vOp, vDp, vRn, vLf, vTi, vBd; varying vec3 vWP; varying vec2 vSu, vLc; ${this.glB}${SWAY}${this.trim}${dep ? '' : cloud + 'uniform vec3 uSun;'}`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = nrm6.xyz;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
  vC = vcol; vec3 iw = (modelMatrix * instanceMatrix[3]).xyz - vec3(uO.x, 0., uO.y); vCS = ${dep ? '1.' : 'cloudS(tD1, iw.xz, uT)'}; float isc = length(instanceMatrix[1].xyz); vDp = nrm6.w < 0. ? 1. : 0.; vRn = fract(vcol.b * 17.3 + vcol.a * 5.1);
  vLf = step(.995, vcol.b); vTi = fract(sin(dot(floor(iw.xz * 4.), vec2(12.99, 78.23))) * 437.58); if (vLf > .5) vRn = fract(vcol.a * 5.1 + vcol.g * 9.7);
  float ev = vLf > .5 ? 1. : clamp((bloomAt(iw.xz) * 1.24 - vcol.b) / .24, 0., 1.); vOp = step(.42, ev);
  float pop = vOp > .5 ? .45 + .55 * (1. + .32 * sin(min(1., (ev - .42) / .58) * 3.1416)) * smoothstep(.42, .80, ev) : 1. - .45 * smoothstep(0., .42, ev);
  float bh = fract(vcol.a * 41.3 + vcol.b * 23.9), shut = vOp < .5 && vLf < .5 ? 1. : 0.; vBd = shut > .5 && vDp < .5 && bh > .78 ? 1. : 0.; if (vBd > .5) pop = .25; else if (shut > .5) pop = bh < (vDp > .5 ? .22 : mix(.54, .64, smoothstep(9., 24., length((modelViewMatrix * instanceMatrix[3]).xyz)))) ? 0. : .86 - .30 * smoothstep(0., .42, ev); /* 没开的：一半多（远处六成多）先不画，露出枝条；两成多是带小花苞的细枝；两成是收得很紧的小花苞簇 */
  int ci = gl_VertexID & 3; vec2 co = vec2(ci == 1 || ci == 2 ? .5 : -.5, ci >= 2 ? .5 : -.5); bool along = dot(aax.xyz, aax.xyz) > .2; float cs = vcol.g * ${f1(this.sz)} * isc * pop; { vec3 q6 = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz - vec3(uO.x, 0., uO.y); cs *= 1. - trim6(q6, fract(vcol.b * 7.7 + vcol.a * 3.3), ${dep ? '0.' : '1.'}); } vLc = along ? vec2(0.) : co;
  transformed += sway6(position, abs(nrm6.w), iw.xz, uT);`)
      .replace('#include <project_vertex>', `vec4 mvPosition = modelViewMatrix * (instanceMatrix * vec4(transformed, 1.)); vec3 offV;
  if (along) { vec3 av = normalize(mat3(modelViewMatrix) * mat3(instanceMatrix) * aax.xyz), vd = ${dep ? 'vec3(0., 0., -1.)' : 'normalize(mvPosition.xyz)'}, pr = cross(av, vd); float pl = length(pr); pr = pl > 1e-3 ? pr / pl : vec3(1., 0., 0.); offV = cross(vd, pr) * max(pl, .74) * co.x * cs + pr * co.y * cs * .5; } /* 枝条冲着镜头时也不压扁：至少七成多长 */
  else { float an = (vcol.a - .5) * 1.5 + .05 * sin(uT * 1.6 + position.x * 5. + position.z * 3.); offV = vec3(mat2(cos(an), sin(an), -sin(an), cos(an)) * co * cs, 0.); }
  ${dep ? 'offV *= step(fract(vcol.a * 7.3 + vcol.b * 3.7), .64); /* 影子里少投三成多的花片，树底下透得下光 */ ' : 'offV *= smoothstep(1.55, 2.35, length(mvPosition.xyz)); '}mvPosition.xyz += offV; ${dep ? '' : '{ float ta = fract(vcol.b * 31.7 + vcol.a * 13.1) * 6.283; mvPosition.xyz *= 1. + cs * ((co.x * cos(ta) + co.y * sin(ta)) * .95 + (vcol.g > .33 ? .42 : 0.) + (fract(vcol.a * 57.) - .5) * .25) / max(length(mvPosition.xyz), .5); }'} gl_Position = projectionMatrix * mvPosition; vWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y); vSu = vOp + vBd > .5 ? uvz.xy : uvz.zw;`);
    if (!dep) s.vertexShader = s.vertexShader.replace('#include <worldpos_vertex>', 'vec4 worldPosition = modelMatrix * (instanceMatrix * vec4(transformed, 1.)); worldPosition.xyz += uSun * .45 + transpose(mat3(viewMatrix)) * offV * .9;');
  }
  /** own = 登记要释放的材质；E = 引擎里共用的着色器片段 */
  build(t: THREE.Texture, own: <M extends THREE.Material>(m: M) => M, E: { U: U; T: U; cloud: string; amb: string; soft: (s: Sh, k?: number) => void; ambient: (ao: string, cs?: string) => string }) {
    const m = this.mat = own(new THREE.MeshLambertMaterial({ map: t, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); m.shadowSide = THREE.DoubleSide; m.customProgramCacheKey = () => this.pre + 'sak';
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, this.Z, { tD1: E.T.tD1, tSplat: E.T.tSplat, uLead: { value: this.lead } }); this.vert(s, false, E.cloud); E.soft(s, .55);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\nvarying float vCS, vOp, vDp, vRn, vLf, vTi, vBd; varying vec3 vWP; varying vec2 vSu, vLc; ${E.amb} uniform sampler2D tD1; uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', `  vec4 sx = texture2D(map, vSu, mix(.10, .80, smoothstep(5., 20., length(vViewPosition)))); { vec2 du = dFdx(vSu) * 2048., dv = dFdy(vSu) * 2048.; float lo6 = max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))); sx.a *= 1. + lo6 * (vLf > .5 ? .06 : vOp > .5 ? .24 : .42); } /* 缩小以后花瓣边上变淡，补回来，远处的树不会变秃 */
  vec3 sc = sx.rgb; if (vLf < .5 && vOp > .5) sc = mix(sc, texture2D(map, vSu, 2.4).rgb, .55 * smoothstep(3.5, 9., length(vViewPosition))); /* 几米以外花心的小红点收淡，看到的是一团花，不是印花布 */
  if (vLf < .5 && vOp + vBd > .5) sc = mix(vec3(.40, .165, .19), sc, smoothstep(.055, .15, dot(sc, vec3(.3, .6, .1)))); /* 花簇里露出来的黑枝条染成暗粉，不像一个个小黑钩 */
  if (vBd > .5) sc = mix(sc, texture2D(map, vSu, 3.5).rgb, .60) * vec3(.43, .235, .27), sc = mix(vec3(dot(sc, vec3(.3, .6, .1))) * vec3(1.26, .98, .95), sc, .22); else if (vLf < .5 && vOp < .5) { float g6 = dot(sc, vec3(.3, .6, .1)); sc = mix(vec3(g6) * vec3(1.14, 1., .90), sc, .25) * vec3(.62, .54, .51); } /* 花苞：灰褐里带一点粉，不像秋天的红叶，和开了的浅粉一眼分得开 */
  if (vLf > .5) { float fn = smoothstep(12., 38., length(vViewPosition)) * step(sx.r, sx.g), n1 = texture2D(tD1, vSu * vec2(1.1, 1.37) + vRn * 3.7).r; sx.a *= mix(1., .60 + .95 * smoothstep(.16, .52, n1), fn); sc *= mix(1., .72 + .66 * n1, fn); } /* 远处的绿树：小叶子糊成一片以后，用细点补出一簇簇的叶子 */
  if (vLf < .5 && vOp > .5) { float fn = smoothstep(10., 34., length(vViewPosition)), n1 = texture2D(tD1, vSu * vec2(1.5, 1.87) + vRn * 5.3).r; sx.a *= mix(1., 1.02 + .50 * smoothstep(.16, .50, n1), fn); sc *= mix(1., .84 + .38 * n1, fn); }
  diffuseColor.a *= sx.a; sc = mix(sc, sc * vec3(1., .80, .885), vDp * .85); if (vLf > .5) { sc *= mix(vec3(.72, .80, .74), vec3(1.02, .96, .90), vRn) * mix(vec3(.80, .90, .92), vec3(1.10, .98, .82), vTi); sc = mix(vec3(dot(sc, vec3(.30, .60, .10))), sc, .86); } else sc *= mix(vec3(.985, .945, .960), vec3(1.02, 1.015, 1.01), vRn); diffuseColor.rgb = sc;`)
        // 花瓣薄，不分正反面：先按正对太阳算出「照到多少光、有没有影子」，再按花在树冠哪一面分明暗
        .replace('#include <normal_fragment_begin>', 'vec3 cn6 = normalize(vNormal); vec3 normal = normalize((viewMatrix * vec4(uSun, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { float ao = vC.r; vec3 tn6 = vLf > .5 ? vec3(1.) : mix(vec3(1.02, .87, .93), vec3(1.), smoothstep(.10, .70, ao)); diffuseColor.rgb *= tn6; /* 花团底下和缝里的花更粉更深 */ float nl = dot(cn6, normal), wl = smoothstep(-.42, .78, nl), bk = pow(clamp(dot(normalize(vViewPosition), -normal) * .5 + .5, 0., 1.), 2.); vec3 nw = inverseTransformDirection(cn6, viewMatrix), S6 = reflectedLight.directDiffuse * vCS * tn6;
    if (vLf > .5) { /* 绿叶：向阳亮、背阴偏蓝绿，逆着光的叶子透出黄绿 */ reflectedLight.directDiffuse = S6 * (.92 * smoothstep(-.35, .85, nl) * mix(.42, 1., ao) + (.10 + .55 * bk) * mix(.30, 1., ao) * vec3(1.10, 1.12, .55)); reflectedLight.indirectDiffuse = diffuseColor.rgb * mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * (.30 + .85 * ao) * mix(vec3(.88, 1.02, 1.05), vec3(1.), ao); } else {
    reflectedLight.directDiffuse = S6 * (.86 * wl * mix(.50, 1., ao) + (.11 + .36 * bk) * mix(.42, 1., ao)) * mix(vec3(1.03, .94, 1.10), vec3(.965, 1., 1.13), wl * ao);
    reflectedLight.indirectDiffuse = diffuseColor.rgb * mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * (.76 + .76 * ao) * mix(vec3(1.20, .97, 1.14), vec3(1.10, 1.04, 1.13), ao); } }`);
    };
    const d = this.depth = own(new THREE.MeshDepthMaterial({ map: t, alphaTest: .45, side: THREE.DoubleSide })); d.customProgramCacheKey = () => this.pre + 'sakd';
    d.onBeforeCompile = (s) => { Object.assign(s.uniforms, E.U, this.Z, { tD1: E.T.tD1, tSplat: E.T.tSplat, uLead: { value: this.lead } }); this.vert(s, true, ''); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vSu, vLc;').replace('#include <map_fragment>', 'diffuseColor.a *= texture2D(map, vSu, -1.6).a * smoothstep(.56, .42, length(vLc)); /* 影子图粗，取细一档的花图，影子里才有光斑 */'); };
    // 树皮顺着枝条贴：绕一圈是一圈，不会斜着拉；灰褐色，横着一道道皮孔，根上和朝天的一面长青苔
    const b = this.bark = own(new THREE.MeshLambertMaterial({ color: 0xffffff })); b.customProgramCacheKey = () => this.pre + 'bark';
    b.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, E.T, { uB: this.Z.uB, uLead: { value: this.lead } }); E.soft(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 vcol, nrm6, aax; attribute float arc; varying vec4 vC; varying float vCS, vAr; varying vec3 vWP; varying vec2 vTh; uniform sampler2D tD1; uniform float uT; uniform vec2 uO; ${E.cloud}${SWAY}${this.trim}${this.glB}varying float vTm, vBl;`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = nrm6.xyz;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvC = vcol; vTh = vec2(aax.w, vcol.a * 2. - 1.); vAr = arc; { vec3 iw = (modelMatrix * instanceMatrix[3]).xyz - vec3(uO.x, 0., uO.y); vCS = cloudS(tD1, iw.xz, uT); transformed += sway6(position, nrm6.w, iw.xz, uT); float r6 = vcol.g * vcol.g * 1.5; vec3 q6 = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz - vec3(uO.x, 0., uO.y); float dc6 = distance(q6 + vec3(uO.x, 0., uO.y), cameraPosition); vTm = r6 < .046 ? trim6(q6, .5, 1.) : 0.; if (r6 < .16) vTm = max(vTm, r6 < .022 ? smoothstep(2.45, 1.65, dc6) : smoothstep(1.9, 1.2, dc6)); transformed -= normalize(nrm6.xyz) * r6 * vTm * .9; vBl = smoothstep(.35, .8, bloomAt(iw.xz)); { float bg6 = step(.5, vcol.b); transformed -= normalize(nrm6.xyz) * r6 * vBl * step(vcol.b * (1. - bg6), .1) * smoothstep(.012, .04, r6) * mix(.74 * smoothstep(1.9, 3.3, position.y), .42 * smoothstep(7.0, 10.0, position.y), bg6); } /* 开花以后，伸进花里的大枝越往上越细，像收进花团里，不会齐齐断在花前面 */ }')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y); if (vcol.b < .1) { float r7 = vcol.g * vcol.g * 1.5, b7 = (vcol.b > .02 ? .10 : .34) * smoothstep(.012, .045, r7) * (1. - smoothstep(.13, .19, r7)) * smoothstep(1.2, 2., position.y); mvPosition.xyz *= 1. - min(.25, b7 / max(1., length(mvPosition.xyz))); gl_Position = projectionMatrix * mvPosition; } /* 大枝比旁边的花往前让半米（屏幕上位置不变）：在花里时隐时现，越细让得越少，不会齐刷刷断掉 */');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\nvarying float vCS, vAr, vTm, vBl; varying vec3 vWP; varying vec2 vTh; ${E.amb} uniform sampler2D tBk, tD0, tD1; uniform vec3 uSun, uSunC;
vec3 bark6(float an, vec2 dx, vec2 dy, float k, float s) { vec2 S = vec2(k, s); return textureGrad(tBk, vec2(an, vAr) * S, dx * S, dy * S).rgb; }`)
        .replace('#include <map_fragment>', `if (vTm > .55) discard; vec2 c6 = vTh, cx = dFdx(c6), cy = dFdy(c6); float q6 = max(dot(c6, c6), .02), an = atan(c6.y, c6.x) / 6.2831853; vec2 dx = vec2((c6.x * cx.y - c6.y * cx.x) / q6 / 6.2831853, dFdx(vAr)), dy = vec2((c6.x * cy.y - c6.y * cy.x) / q6 / 6.2831853, dFdy(vAr)); float rad = vC.g * vC.g * 1.5, big = vC.b, grn = step(.1, big) * step(big, .4); if (grn > .5) big = 0.;
  vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix), a3 = pow(abs(nW) + 1e-3, vec3(4.)); a3 /= a3.x + a3.y + a3.z;
  #define TB6(s, sy) (texture2D(tBk, vec2(vWP.z, vWP.y * sy) * s).rgb * a3.x + texture2D(tBk, vec2(vWP.x + .37, vWP.y * sy) * s).rgb * a3.z + texture2D(tBk, vWP.xz * s).rgb * a3.y)
  float vs = big > .5 ? .27 : 1., kb = big > .5 ? 8. : 6.; /* 大树老皮：竖着的长沟，少横裂 */ vec3 bk = rad < .13 ? bark6(an, dx, dy, 1., 1.35) : rad > .50 ? bark6(an, dx, dy, kb, .80 * vs) : mix(bark6(an, dx, dy, 1., 1.35), bark6(an, dx, dy, 3., big > .5 ? 1.05 * vs : .52), smoothstep(.13, .19, rad)); if (rad > .40 && rad <= .50) bk = mix(bk, bark6(an, dx, dy, kb, .80 * vs), smoothstep(.40, .50, rad));
  /* 粗树干和树根：从三个方向贴，树杈、根部都没有接缝 */ if (big < .5) { if (rad > .12) bk = mix(bk, TB6(2.0, .42), smoothstep(.045, .075, rad)); }
  if (big > .5) { float b2 = bark6(an, dx, dy, 3., .10).r, w2 = smoothstep(.12, .5, rad); bk.r *= mix(1., .42 + .58 * smoothstep(.14, .46, b2), w2); bk.g = mix(bk.g, bark6(an, dx, dy, 5., .7).g * .45, w2); float lw = smoothstep(2.9, 1.5, vWP.y); if (lw > 0.) bk = mix(bk, TB6(.85, .55), lw); }
  float mo = texture2D(tD1, vWP.xz * .31 + vWP.y * .17).g, gr = texture2D(tD0, vec2(vWP.x + vWP.y * .6, vWP.z - vWP.y * .5) / 1.3).r, thin = smoothstep(.035, .014, rad), far6 = length(vViewPosition); float bv = mix(bk.r, .52, thin); if (big < .5) bv = mix(bv, .40, .52 * smoothstep(.09, .18, rad)); /* 粗树干的裂纹收淡，像画出来的，不像砌的砖 */
  vec3 c = big > .5 ? mix(vec3(.056, .037, .029), vec3(.212, .150, .118), smoothstep(.16, .50, bv)) : mix(vec3(.142, .094, .069), vec3(.245, .168, .124), smoothstep(.10, .56, bv)); c = mix(c, vec3(.395, .305, .230), smoothstep(.48, .80, bv)); c = mix(c, vec3(.45, .335, .265), bk.g * (big > .5 ? .55 : .30) * (1. - thin)); if (big < .5) c *= 1.14; c *= .74 + .52 * bk.b; c = mix(c, vec3(.34, .37, .28) * (.7 + .6 * bv), smoothstep(.56, .78, bk.b * .55 + mo * .60 + nW.y * .12) * .42 * (1. - thin)); c = mix(c, vec3(.34, .225, .20), thin * .8); c = mix(c, vec3(.60, .40, .42), max(thin * smoothstep(6., 24., far6), smoothstep(.13, .06, rad) * smoothstep(24., 46., far6)) * vBl * .92 * (1. - grn)); c = mix(c, vec3(.56, .37, .37), vBl * smoothstep(big > .5 ? 7.2 : 2.1, big > .5 ? 9.0 : 3.3, vWP.y) * (big > .5 ? .50 : .70) * (1. - grn)); c *= mix(big > .5 ? .50 : .66, 1., vC.r);
  float mk5 = smoothstep(.52, .74, nW.y * .55 + mo * .62 + (gr - .5) * .35 + smoothstep(1.4, 0., vWP.y) * (.24 + .16 * step(.5, big)) - .03 - .34 * smoothstep(1.0, 2.2, vWP.y)); c = mix(c, mix(vec3(.045, .075, .018), vec3(.215, .285, .075), gr), mk5 * .85 * (1. - thin)); diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal; { vec3 n0 = normalize(vNormal), px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, n0), r2 = cross(n0, px); float de = dot(px, r1); vec3 gd = sign(de) * (dFdx(bv) * r1 + dFdy(bv) * r2) * (big > .5 ? .050 : .016); normal = normalize(max(abs(de), 1e-8) * n0 - gd * smoothstep(22., 5., length(vViewPosition))); } vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', E.ambient('vC.r'));
    };
  }
  /** 地面着色器里加的一段：开了的树底下一层花瓣，越靠近树越密 */
  ground(level: number, uv: string) { return `  { float pd5 = texture2D(tPet, ${uv}).r * bs5; if (pd5 > .01 && vP.y > ${f1(level)}) { float cd5 = length(vViewPosition), fw5 = max(length(dFdx(lp)), length(dFdy(lp))) * 260.; cd5 = max(cd5, fw5); pd5 = clamp(pd5 * mix(.72, 1., smoothstep(3., 14., cd5)) * smoothstep(.34, .14, gSl) * smoothstep(.06, .55, pd5) * (.42 + .95 * smoothstep(.30, .72, mac2 * .55 + mac * .45)) * mix(1., .38, sp.r) * (1. + .55 * smoothstep(.60, .95, texture2D(tPet, ${uv}).r)), 0., .74) * (1. - st); { float w5 = wakeAt(lp).x; pd5 *= mix(1., .06, smoothstep(.05, .50, w5)) * (1. + 1.9 * w5 * (1. - w5)); pd5 = min(pd5, .80); } /* 走过的地方拨开，两边堆多一点 */ vec3 p5 = texture2D(tPetal, rp / .66).rgb, p6 = texture2D(tPetal, lp / .92 + .37).rgb, p7 = texture2D(tPetal, rp.yx / .43 + .13).rgb; /* 大中小三种花瓣，压在草下的暗一点 */ float un5 = mix(.50, 1., smoothstep(.34, .60, d0.r)), m5 = p5.r * smoothstep(p5.g - .02, p5.g + .02, pd5 * .80), m6 = p6.r * smoothstep(p6.g - .02, p6.g + .02, pd5 * .42), m7 = p7.r * smoothstep(p7.g - .02, p7.g + .02, pd5 * .74); float n6 = texture2D(tD1, lp / 5.3).g * .45 + texture2D(tD1, rp / 1.73).r * .30 + texture2D(tD0, rp / .97).g * .25, k5 = mix(max(max(m5, m6), m7 * .92), pd5 * (.30 + 1.05 * smoothstep(.34, .66, n6)), smoothstep(6., 17., cd5)), bb5 = m6 >= max(m5, m7) ? p6.b : m5 > m7 ? p5.b : p7.b * .92; vec3 pc5 = mix(vec3(.72, .40, .46), vec3(1.22, .98, 1.03), bb5) * mix(1., un5, m6 >= max(m5, m7) ? .35 : 1.); c = mix(c, mix(pc5, vec3(1.12, .74, .82), smoothstep(6., 17., cd5)), clamp(k5, 0., 1.) * .94); } }\n`; }
  /** 白砂：绕着石琴一圈圈耙过的沟，太阳那边亮、背面暗 */
  sand(x: number, z: number) { return `  { vec2 d5 = lp - vec2(${f1(x)}, ${f1(z)}); float r5 = length(d5), w5 = fwidth(r5) * 9., k5 = smoothstep(.55, .85, sp.b) * smoothstep(3.75, 3.45, r5) * smoothstep(.10, .28, r5); if (k5 > 0.) { float p5 = r5 * 25. + (texture2D(tD1, lp / 3.7).g - .5) * 1.6, fd = 1. - smoothstep(1.2, 3., w5 * 2.8); c = mix(c, mix(vec3(.60, .57, .52), vec3(.80, .775, .72), so) , k5 * .75); gN = normalize(gN + vec3(d5.x, 0., d5.y) / max(r5, .1) * cos(p5) * .36 * k5 * fd); c *= 1. + (sin(p5) * .11 - .02) * k5 * fd; } }\n`; }
  /** 水面着色器里加的一段：一条条漂着的花瓣带，岸边多 */
  lake() { return `  { vec2 dr = vec2(uT * .021, uT * .013); float bn = smoothstep(.46, .66, texture2D(tD1, lp / 23. + uT * .0011).g * .62 + texture2D(tD1, lp / 8.3 - uT * .0016).g * .38) * .60 + (1. - smoothstep(.04, .55, dep)) * .34; float pd5 = clamp(bn * (.20 + .80 * uB[7]), 0., .8); vec3 p5 = texture2D(tPetal, (lp - dr) / 1.35 + sl * .03).rgb, p6 = texture2D(tPetal, (lp.yx + dr * 1.3) / 1.9).rgb; float cd5 = length(vViewPosition), k5 = mix(max(p5.r * smoothstep(p5.g - .02, p5.g + .02, pd5), p6.r * smoothstep(p6.g - .02, p6.g + .02, pd5)), pd5 * .60, smoothstep(12., 34., cd5)); gPt = k5; gPc = mix(vec3(.62, .30, .38), vec3(.96, .72, .78), mix(max(p5.b, p6.b), .6, smoothstep(10., 28., cd5))); }\n`; }
}
