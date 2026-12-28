// 通用精修的樱花树：第五章那八种（A B C 染井吉野、D 垂枝、E 八重深粉、F 山樱、G 斜老树、H 细干小树），只有盛开的样子。
// 自己读模型、自己按远近换三档，不用改各章的引擎。用法：世界类 load() 成功以后 `await addSakura(this, { … })`，原来的 cherry 自动藏起来，位置、大小照旧。
// 模型和花图由 tools/envart/hero/sakura_take.py 从第五章转来，存法见那个文件开头。
import * as THREE from 'three';
type V3 = [number, number, number];
export type SakuraKind = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H';
export interface SakuraTree { x: number; y: number; z: number; yaw: number; s: number }
export interface SakuraOpts {
  /** 每棵用哪种，从西到东数（x 从小到大）；不够就轮着来，不写就 A F B C */ kinds?: SakuraKind[];
  /** 改某一棵：转个方向、放大缩小、挪位置 */ tweak?: (t: SakuraTree, i: number) => void;
  /** 花和树皮的颜色乘多少。夜里压暗、偏蓝；不写就是 .92 .87 .89，大太阳下还亮就再压 */ tint?: V3; /** 环境光乘多少，夜里用小一点 */ amb?: number;
  /** 模型比原来的樱花矮，默认放大到差不多高 */ scale?: number;
  /** 本章自己的光照补丁（灯光、边上的雾……），在最后调 */ patch?: (s: { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> }) => void;
}
type World = { group: THREE.Group; base?: string; U: Record<string, THREE.IUniform>; cherries: Float32Array; geos: THREE.BufferGeometry[]; mats: THREE.Material[]; tex: THREE.Texture[]; dead?: boolean };
/** 花和树干用同一个风，花不会离开枝条 */
const SWAY = 'vec3 swayS(vec3 p, float f, vec2 at, float t) { float gw = smoothstep(.1, 1., sin(dot(at, vec2(.105, .060)) - t * .85 + sin(at.y * .09) * .9)) * 1.4 + .35, ph = t * 1.2 + p.x * .5 + p.z * .42 + p.y * .22 + at.x * .3, a = (.055 * f + .20 * f * f) * gw; return vec3(a * (sin(ph) + .28 * sin(t * 2.6 + p.x * 1.4 + p.y)), 0., a * .75 * cos(ph * .83)); }\n';
const ROWS = 3, HH = 896; // 花图：上面三排小格（128），下面四排大格（256×128）
const vert = (s: { vertexShader: string }, dep: boolean) => {
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 vcol; uniform float uT; uniform vec2 uO; uniform vec3 uSun; varying float vFl, vAo, vRn, vDp, vAr, vRd; varying vec2 vSu, vTh, vLc; varying vec3 vWP; ${SWAY}`)
    .replace('#include <begin_vertex>', `#include <begin_vertex>
  vec2 b0 = floor(uv * 65535. + .5); vec3 iw = modelMatrix[3].xyz; float isc = length(modelMatrix[1].xyz); vFl = step(.25, vcol.a); vAo = vcol.r; vRn = vcol.b; vDp = 0.; vAr = 0.; vRd = 0.; vSu = vTh = vLc = vec2(0.); vec3 ax = vec3(0.), offV = vec3(0.); float cs = 0., along = 0., fx; int ci = gl_VertexID & 3; vec2 co = vec2(ci == 1 || ci == 2 ? .5 : -.5, ci >= 2 ? .5 : -.5);
  if (vFl > .5) { float id = floor(b0.x / 1024.); vDp = mod(floor(b0.x / 512.), 2.); vec2 o = vec2(mod(b0.x, 512.), mod(floor(b0.y / 32.), 512.)) / 511. * 2. - 1.; ax = vec3(o.x, 1. - abs(o.x) - abs(o.y), o.y); if (ax.y < 0.) ax.xz = (1. - abs(ax.zx)) * vec2(ax.x < 0. ? -1. : 1., ax.z < 0. ? -1. : 1.); ax = normalize(ax); along = floor(b0.y / 32768.); float fl = mod(floor(b0.y / 16384.), 2.);
    vec4 c = id < 32. ? vec4(mod(id, 8.) * 128., floor(id / 8.) * 128., 128., 128.) : vec4(mod(id - 32., 4.) * 256., (${ROWS}. + floor((id - 32.) / 4.)) * 128., 256., 128.); vec2 q = co + .5; if (fl > .5) q.x = 1. - q.x; vSu = (c.xy + 1. + vec2(q.x, 1. - q.y) * (c.zw - 2.)) / vec2(1024., ${HH}.); cs = vcol.g * 2.4 * isc; fx = (vcol.a * 255. - 128.) / 127.; vLc = along > .5 ? vec2(0.) : co; cs *= max(smoothstep(.75, 1.0, length(position.xz)), smoothstep(2.0, 2.5, position.y)); /* 贴在树干上的零散小花不要 */ transformed += swayS(position, fx, iw.xz, uT); }
  else { float r = vcol.g * vcol.g * 1.5; vRd = r; vAr = b0.x / 65535. * 30.; vTh = vec2(vcol.b, floor(b0.y / 256.) / 255.) * 2. - 1.; fx = mod(b0.y, 256.) / 255.; transformed += swayS(position, fx, iw.xz, uT); vec3 wp = (modelMatrix * vec4(position, 1.)).xyz; float dc = distance(wp, cameraPosition); float tm = r < .16 ? (r < .022 ? smoothstep(2.45, 1.65, dc) : smoothstep(1.9, 1.2, dc)) : 0.;
    transformed -= normalize(normal) * r * min(1., tm * .9 + smoothstep(.012, .04, r) * .74 * smoothstep(1.9, 3.3, position.y) + smoothstep(.090, .058, r) * smoothstep(2.3, 3.2, position.y)); } /* 伸进花里的大枝越往上越细，像收进花团里，不会齐齐断在花前面 */`)
    .replace('#include <project_vertex>', `#include <project_vertex>
  if (vFl > .5) {
    if (along > .5) { vec3 av = normalize(mat3(modelViewMatrix) * ax), vd = ${dep ? 'vec3(0., 0., -1.)' : 'normalize(mvPosition.xyz)'}, pr = cross(av, vd); float pl = length(pr); pr = pl > 1e-3 ? pr / pl : vec3(1., 0., 0.); offV = cross(vd, pr) * max(pl, .74) * co.x * cs + pr * co.y * cs * .5; }
    else { float an = (vRn - .5) * 1.5 + .05 * sin(uT * 1.6 + position.x * 5. + position.z * 3.); offV = vec3(mat2(cos(an), sin(an), -sin(an), cos(an)) * co * cs, 0.); }
    ${dep ? 'offV *= step(fract(vRn * 7.3), .64); /* 影子里少投三成多的花片，树底下透得下光 */' : 'offV *= smoothstep(1.55, 2.35, length(mvPosition.xyz)); /* 贴到镜头跟前的花缩掉 */'}
    mvPosition.xyz += offV; ${dep ? '' : '{ float ta = fract(vRn * 31.7) * 6.283; mvPosition.xyz *= 1. + cs * ((co.x * cos(ta) + co.y * sin(ta)) * .95 + (vcol.g > .33 ? .42 : 0.) + (fract(vRn * 57.) - .5) * .25) / max(length(mvPosition.xyz), .5); } /* 每张花片前后歪一点，不会一层层像纸 */'}
  } ${dep ? '' : 'else { float b7 = -.42 * smoothstep(.085, .040, vRd) * smoothstep(1.7, 2.4, position.y); /* 细枝往后退，藏进花里：不会一截一截悬在花前面 */ mvPosition.xyz *= 1. - min(.25, b7 / max(1., length(mvPosition.xyz))); } /* 大枝比旁边的花往前让一点，在花里时隐时现 */'}
  gl_Position = projectionMatrix * mvPosition; vWP = (modelMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y);`);
  if (!dep) s.vertexShader = s.vertexShader.replace('#include <worldpos_vertex>', 'vec4 worldPosition = modelMatrix * vec4(transformed, 1.); if (vFl > .5) worldPosition.xyz += uSun * .45 + transpose(mat3(viewMatrix)) * offV * .9;');
};
function material(w: World, map: THREE.Texture, bark: THREE.Texture, o: SakuraOpts) {
  const own = <M extends THREE.Material>(m: M) => { w.mats.push(m); return m; }, t = o.tint ?? [.92, .87, .89], T = `vec3(${t.map((x) => x.toFixed(3)).join(', ')})`, K = (o.amb ?? 1).toFixed(3), key = `heroSak${t}${K}${o.patch ? 'p' : ''}`;
  const uni = (s: { uniforms: Record<string, THREE.IUniform> }) => { for (const k of ['uT', 'uO', 'uSun', 'uSunC', 'uAmbS', 'uAmbG']) s.uniforms[k] = w.U[k]; s.uniforms.tBk = { value: bark }; };
  const m = own(new THREE.MeshLambertMaterial({ map, alphaTest: .42, side: THREE.DoubleSide })); m.shadowSide = THREE.DoubleSide; m.customProgramCacheKey = () => key;
  m.onBeforeCompile = (s) => {
    uni(s); vert(s, false);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tBk; uniform vec3 uSun, uSunC, uAmbS, uAmbG; varying float vFl, vAo, vRn, vDp, vAr, vRd; varying vec2 vSu, vTh, vLc; varying vec3 vWP; float hs(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); } float ns(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hs(i), hs(i + vec2(1., 0.)), f.x), mix(hs(i + vec2(0., 1.)), hs(i + vec2(1., 1.)), f.x), f.y); }`)
      .replace('#include <map_fragment>', `float dv0 = length(vViewPosition), ao = clamp(vAo, 0., 1.), bv = 0.;
  vec2 dsx = dFdx(vSu), dsy = dFdy(vSu); vec4 sx = texture2D(map, vSu, mix(-.4, .5, smoothstep(5., 20., dv0))); vec3 s2 = texture2D(map, vSu, 2.).rgb; /* 树皮：绕一圈是一圈，从角度算，没有接缝 */ vec2 c6 = vTh, cx = dFdx(c6), cy = dFdy(c6); float q6 = max(dot(c6, c6), .02); vec2 bu = vec2(atan(c6.y, c6.x) / 6.2831853, vAr * .5), bdx = vec2((c6.x * cx.y - c6.y * cx.x) / q6 / 6.2831853, dFdx(vAr) * .5), bdy = vec2((c6.x * cy.y - c6.y * cy.x) / q6 / 6.2831853, dFdy(vAr) * .5); vec3 tb = textureGrad(tBk, bu, bdx, bdy).rgb;
  if (vFl > .5) {
    vec2 du = dsx * vec2(1024., ${HH}.), dw = dsy * vec2(1024., ${HH}.); float lo = max(0., .5 * log2(max(dot(du, du), dot(dw, dw)))); sx.a *= 1. + lo * .26; /* 缩小以后花瓣边上变淡，补回来 */
    vec3 sc = mix(sx.rgb, s2, .55 * smoothstep(3.5, 9., dv0)); /* 几米以外花心的小红点收淡，是一团花，不是印花布 */ sc = mix(vec3(.46, .21, .25), sc, smoothstep(.055, .15, dot(sc, vec3(.3, .6, .1))));
    float fn = smoothstep(10., 34., dv0), n1 = ns(vSu * vec2(96., 118.) + vRn * 37.) * .6 + ns(vSu * vec2(41., 47.) + vRn * 11.) * .4; sx.a *= mix(1., 1.02 + .50 * smoothstep(.2, .7, n1), fn); sc *= mix(1., .84 + .38 * n1, fn);
    sc = mix(sc, max(sc, vec3(.60, .40, .46)), smoothstep(3., 7., dv0) * .85); /* 花缝里一条条深色小折线，几米以外像脏点：提成浅粉 */ { float cl = ns(vWP.xz * .62 + vWP.y * .9 + 3.) * .42 + ns(vWP.xz * 1.35 - vWP.y * 1.5) * .28 + ao * .45; sc *= mix(vec3(.90, .67, .76), vec3(1.34, 1.22, 1.13), smoothstep(.36, .74, cl)); } /* 一团团：团里和团底深粉，受光的团顶近白 */ sc = mix(sc, sc * vec3(1., .80, .885), vDp * .85) * mix(vec3(.985, .945, .960), vec3(1.02, 1.015, 1.01), vRn) * mix(vec3(1.), vec3(.965, .865, .905), smoothstep(16., 60., dv0)); diffuseColor.a = sx.a; diffuseColor.rgb = sc * ${T};
  } else { diffuseColor.a = 1.; float thin = smoothstep(.035, .014, vRd), lent = smoothstep(.62, .80, ns(vec2(atan(c6.y, c6.x) * (1.6 + 5. * vRd) + ns(vWP.xz * 4. + vWP.y * 3.) * 1.6, vAr * 74. + ns(vWP.xz * 9.) * 2.))) * smoothstep(.03, .07, vRd); vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix); bv = mix(mix(tb.r, .52, thin), .46, .35); /* 樱树皮：灰褐色，横着一道道皮孔 */
    vec3 c = mix(vec3(.135, .090, .068), vec3(.262, .180, .134), smoothstep(.10, .75, bv)); c = mix(c, vec3(.43, .325, .255), lent * .10 * (1. - thin)); c *= .80 + .40 * ns(vWP.xz * 2.3 + vWP.y * 1.1); c = mix(c, vec3(.34, .225, .20), thin * .8); c = mix(c, vec3(.60, .40, .42), max(thin * smoothstep(6., 24., dv0), smoothstep(.13, .06, vRd) * smoothstep(24., 46., dv0)) * .92); c *= mix(.62, 1., ao);
    float mk = smoothstep(.55, .80, nW.y * .5 + ns(vWP.xz * 3.1 + vWP.y * 2.) * .55 + smoothstep(.55, 0., vAr) * .10); c = mix(c, mix(vec3(.045, .075, .018), vec3(.17, .225, .060), tb.r), mk * .7 * (1. - thin) * smoothstep(.05, .12, vRd)); diffuseColor.rgb = c * ${T}; }`)
      // 花瓣薄，不分正反面：先按正对太阳算出照到多少光、有没有影子，再按花在树冠哪一面分明暗
      .replace('#include <normal_fragment_begin>', `vec3 cn6 = normalize(vNormal), normal = cn6; if (vFl > .5) normal = normalize((viewMatrix * vec4(uSun, 0.)).xyz); else { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, cn6), r2 = cross(cn6, px); float de = dot(px, r1); vec3 gd = sign(de) * (dFdx(bv) * r1 + dFdy(bv) * r2) * .016; normal = normalize(max(abs(de), 1e-8) * cn6 - gd * smoothstep(22., 5., dv0)); } vec3 nonPerturbedNormal = normal;`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 nw = inverseTransformDirection(cn6, viewMatrix), amb = mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * ${K}; if (vFl > .5) { vec3 tn = mix(vec3(1.02, .87, .93), vec3(1.), smoothstep(.10, .70, ao)); diffuseColor.rgb *= tn; float nl = dot(cn6, normal), wl = smoothstep(-.42, .78, nl), bk = pow(clamp(dot(normalize(vViewPosition), -normal) * .5 + .5, 0., 1.), 2.); vec3 S6 = reflectedLight.directDiffuse * tn;
      reflectedLight.directDiffuse = S6 * (.86 * wl * mix(.50, 1., ao) + (.11 + .36 * bk) * mix(.42, 1., ao)) * mix(vec3(1.03, .94, 1.10), vec3(.965, 1., 1.13), wl * ao); amb = mix(uAmbG, uAmbS, clamp(nw.y * .4 + .72, 0., 1.)) * ${K}; reflectedLight.indirectDiffuse = diffuseColor.rgb * amb * (1.22 + .62 * ao) * mix(vec3(1.20, .97, 1.14), vec3(1.10, 1.04, 1.13), ao); }
    else { reflectedLight.indirectDiffuse = diffuseColor.rgb * amb * (.35 + .85 * ao); reflectedLight.directDiffuse *= mix(.45, 1., ao); } }`);
    o.patch?.(s);
  };
  const d = own(new THREE.MeshDepthMaterial({ map, alphaTest: .45, side: THREE.DoubleSide, depthPacking: THREE.RGBADepthPacking })); d.customProgramCacheKey = () => 'heroSakD';
  d.onBeforeCompile = (s) => { uni(s); vert(s, true); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFl; varying vec2 vSu, vLc;').replace('#include <map_fragment>', 'if (vFl > .5) diffuseColor.a *= texture2D(map, vSu, -1.).a * smoothstep(.56, .42, length(vLc));'); };
  return [m, d] as const;
}
/** 读模型包，只展开用得到的那几种 */
function read(mb: ArrayBuffer, want: Set<string>) {
  const hl = new Uint32Array(mb, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(mb, 4, hl))) as Record<string, [number, number, number]>, out = new Map<string, THREE.BufferGeometry>();
  const part = (k: string) => { const [off, n, ni] = H[k]; let p = 4 + hl + off; return { n, P: new Float32Array(mb.slice(p, p += n * 12)), N: new Int8Array(mb.slice(p, p += n * 4)), U: new Uint16Array(mb.slice(p, p += n * 4)), C: new Uint8Array(mb.slice(p, p += n * 4)), I: new Uint16Array(mb.slice(p, p + ni * 2)) }; };
  for (const k of want) {
    const f = part(k), t = part(k + '_t'), nf = f.n * 4, n = nf + t.n, P = new Float32Array(n * 3), N = new Int8Array(n * 4), U = new Uint16Array(n * 2), C = new Uint8Array(n * 4), I = new (n > 65535 ? Uint32Array : Uint16Array)(f.n * 6 + t.I.length);
    for (let i = 0; i < f.n; i++) { for (let j = 0; j < 4; j++) { const e = i * 4 + j; for (let d = 0; d < 3; d++) P[e * 3 + d] = f.P[i * 3 + d]; for (let d = 0; d < 4; d++) { N[e * 4 + d] = f.N[i * 4 + d]; C[e * 4 + d] = f.C[i * 4 + d]; } U[e * 2] = f.U[i * 2]; U[e * 2 + 1] = f.U[i * 2 + 1]; } const e = i * 4; I.set([e, e + 1, e + 2, e, e + 2, e + 3], i * 6); }
    P.set(t.P, nf * 3); N.set(t.N, nf * 4); U.set(t.U, nf * 2); C.set(t.C, nf * 4); for (let i = 0; i < t.I.length; i++) I[f.n * 6 + i] = t.I[i] + nf;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setAttribute('vcol', new THREE.BufferAttribute(C, 4, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.boundingSphere!.radius += .8; out.set(k, g);
  }
  return out;
}
/** 把这一章的樱花换成新的。w = 本章的世界（load() 已经成功）。读不到就保留旧树，只在控制台提醒 */
export async function addSakura(world: unknown, o: SakuraOpts = {}): Promise<THREE.Group | null> {
  const w = world as World, A = w.cherries, n = A.length / 5 | 0; if (!n || w.dead) return null;
  const hd = (w.base ?? 'models/').replace(/models\/.*$/, 'models/hero_v1/'), K = o.kinds ?? ['A', 'F', 'B', 'C'], L = new THREE.TextureLoader(), list = Array.from({ length: n }, (_, i) => i).sort((a, b) => A[a * 5] - A[b * 5]).map((q, i) => ({ k: K[i % K.length], t: { x: A[q * 5], y: A[q * 5 + 1], z: A[q * 5 + 2], yaw: A[q * 5 + 4] * 6.2832, s: A[q * 5 + 3] * (o.scale ?? 1.3) } }));
  list.forEach((q, i) => o.tweak?.(q.t, i));
  let mb: ArrayBuffer, map: THREE.Texture, bark: THREE.Texture;
  try { [mb, map, bark] = await Promise.all([fetch(hd + 'sakura.wasm').then((r) => { if (!r.ok) throw new Error('sakura.wasm ' + r.status); return r.arrayBuffer(); }), L.loadAsync(hd + 'hero_sakura.webp'), L.loadAsync(hd + 'hero_bark.webp')]); } catch (e) { console.warn('樱花没读到，先用旧的', e); return null; }
  if (w.dead) { map.dispose(); bark.dispose(); return null; }
  map.flipY = bark.flipY = false; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4; bark.wrapS = bark.wrapT = THREE.RepeatWrapping; bark.anisotropy = 4; w.tex.push(map, bark);
  const geo = read(mb, new Set(list.flatMap(({ k }) => ['', 'M', 'F'].map((s) => 'sak' + k + s)))); w.geos.push(...geo.values()); const [m, d] = material(w, map, bark, o), g = new THREE.Group(); g.name = 'hero_sakura';
  for (const { k, t } of list) {
    const lod = new THREE.LOD(); lod.position.set(t.x, t.y, t.z); lod.rotation.y = t.yaw; lod.scale.setScalar(t.s);
    for (const [s, at] of [['', 0], ['M', 7.5], ['F', 36]] as const) { const o3 = new THREE.Mesh(geo.get('sak' + k + s)!, m); o3.name = 'hero_sak' + k + s; o3.castShadow = o3.receiveShadow = true; o3.customDepthMaterial = d; lod.addLevel(o3, at * t.s, .06); } g.add(lod);
  }
  w.group.traverse((x) => { if (/cherry(_[bc])?$/.test(x.name) && (x as THREE.Mesh).isMesh) { (x as THREE.Mesh).geometry.setDrawRange(0, 0); x.castShadow = false; } }); // 旧樱花：不画，花瓣还从原来的位置往下飘
  w.group.add(g); return g;
}
