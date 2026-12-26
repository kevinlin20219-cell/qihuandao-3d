// 第七章正式美术的材质：光影提前烘好，存在顶点里（天光、灯光、月亮／朝阳三份），这里只负责按天色和「哪盏灯亮了」把它们加起来。
// 人物的影子还是实时的。注意：着色器代码一行中间不能写 //。
import * as THREE from 'three';

export type Uni = Record<string, { value: any }>;
/** 月亮和朝阳的方向，要和 tools/envart/ch7/kit7.py 里的 SUN 一样 */
export const SUN7 = new THREE.Vector3(-0.62, 0.6, 0.36).normalize();
export interface Tone7 { sky: number; gnd: number; sun: number; sunK: number; lamp: number; fog: number; fogM: number; fog2: [number, number]; mist: number; zen: number; mid: number; hor: number; low: number; stars: number; aurora: number; moon: number; cloud: number; cloudD: number; rim: number }
/** 五种天色。颜色按 sRGB 写，用的时候换成线性 */
export const TONES: Record<'haze' | 'night' | 'white' | 'dawn' | 'gold', Tone7> = {
  haze: { sky: 0x7d94c8, gnd: 0x46536f, sun: 0xa9c0ff, sunK: 0.55, lamp: 0xffb45e, fog: 0x7f93b4, fogM: 0xa9bbd6, fog2: [3, 30], mist: 0.5, zen: 0x5a6e96, mid: 0x7f93b4, hor: 0x7f93b4, low: 0x7f93b4, stars: 0, aurora: 0, moon: 0.4, cloud: 0x8fa3c4, cloudD: 0x5a6c92, rim: 0.25 },
  night: { sky: 0x506eba, gnd: 0x2c3964, sun: 0xaac4ff, sunK: .56, lamp: 0xffb45e, fog: 0x4a6394, fogM: 0x9db2dc, fog2: [30, 420], mist: 0, zen: 0x101c42, mid: 0x33559a, hor: 0x6c8dbf, low: 0x52699a, stars: 1, aurora: 1, moon: 1, cloud: 0xa3b4dc, cloudD: 0x34477c, rim: 0.4 },
  white: { sky: 0xe6edf6, gnd: 0xb9c4d4, sun: 0xffffff, sunK: 0.5, lamp: 0xffd9a0, fog: 0xdfe6ee, fogM: 0xf2f5fa, fog2: [0.6, 6.5], mist: 0, zen: 0xdfe6ee, mid: 0xdfe6ee, hor: 0xdfe6ee, low: 0xdfe6ee, stars: 0, aurora: 0, moon: 0, cloud: 0xdfe6ee, cloudD: 0xdfe6ee, rim: 0 },
  dawn: { sky: 0xc9b6dc, gnd: 0x8c7288, sun: 0xffb48a, sunK: 1.9, lamp: 0xffb45e, fog: 0xc8a4b8, fogM: 0xffc79c, fog2: [22, 260], mist: 0, zen: 0x6f86c4, mid: 0xc7a3cc, hor: 0xffc3a0, low: 0xd9a5b0, stars: 0.12, aurora: 0.12, moon: 1.4, cloud: 0xffd2bd, cloudD: 0x9a86b4, rim: 0.6 },
  gold: { sky: 0xb4c8ee, gnd: 0xb3a283, sun: 0xffc878, sunK: 2.75, lamp: 0xffb45e, fog: 0xe0d3b4, fogM: 0xffe3a6, fog2: [45, 460], mist: 0, zen: 0x3a86dc, mid: 0x7fbdf2, hor: 0xffdc98, low: 0xf0d6a4, stars: 0, aurora: 0, moon: 2.6, cloud: 0xfff0d2, cloudD: 0xa9b8d8, rim: 1.1 },
};
const C = (h: number) => new THREE.Color(h);
export function uniforms7(origin: THREE.Vector3): Uni {
  const T = TONES.night; return { tT: { value: null }, tF: { value: null }, tM: { value: null }, uO: { value: origin.clone() }, uL: { value: SUN7.clone() }, uSky: { value: C(T.sky) }, uGnd: { value: C(T.gnd) }, uSun: { value: C(T.sun) }, uLamp: { value: C(T.lamp) }, uFog: { value: C(T.fog) }, uFogM: { value: C(T.fogM) }, uFog2: { value: new THREE.Vector2(...T.fog2) }, uMist: { value: 0 }, uZen: { value: C(T.zen) }, uHor: { value: C(T.hor) }, uMid: { value: C(T.mid) }, uLow: { value: C(T.low) }, uSkyK: { value: new THREE.Vector4(1, 1, 1, 0) }, uCl: { value: C(T.cloud) }, uClD: { value: C(T.cloudD) }, uRim: { value: T.rim }, uG: { value: new Float32Array(32) }, uT: { value: 0 }, uGold: { value: 0 }, uFeet: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, -99, 0, 0)) }, uCloudY: { value: -24 }, uDown: { value: 0 }, uMe: { value: new THREE.Vector4(0, -99, 0, 0) } };
}
/** 每帧往这种天色靠一点。u=1 就是马上变过去 */
export function toneTo(U: Uni, k: keyof typeof TONES, u: number, thin = 0) {
  const T = TONES[k], c = new THREE.Color(), mix = (n: string, h: number, m = 1) => U[n].value.lerp(c.setHex(h).multiplyScalar(m), u), go = (a: number, b: number) => a + (b - a) * u;
  mix('uSky', T.sky, k === 'gold' ? 1.6 : 1); mix('uGnd', T.gnd); mix('uSun', T.sun, T.sunK); mix('uLamp', T.lamp, k === 'night' ? 2.5 : k === 'gold' ? 1.2 : 1.6); mix('uFog', T.fog); mix('uFogM', T.fogM); mix('uZen', T.zen); mix('uHor', T.hor); mix('uMid', T.mid); mix('uLow', T.low); mix('uCl', T.cloud); mix('uClD', T.cloudD);
  const f = U.uFog2.value as THREE.Vector2; f.x = go(f.x, T.fog2[0]); f.y = go(f.y, T.fog2[1] + (k === 'white' ? thin * 22 : 0)); U.uMist.value = go(U.uMist.value, T.mist); U.uRim.value = go(U.uRim.value, T.rim); const s = U.uSkyK.value as THREE.Vector4; s.set(go(s.x, T.stars), go(s.y, T.aurora), go(s.z, T.moon), go(s.w, k === 'gold' ? 1 : k === 'dawn' ? 0.5 : 0));
}

const FOG = `
uniform vec3 uFog, uFogM, uL; uniform vec2 uFog2; uniform float uMist, uCloudY;
vec3 fogged(vec3 c, vec3 wp) { vec3 v = wp - cameraPosition; float d = length(v); v /= d; float f = clamp((d - uFog2.x) / (uFog2.y - uFog2.x), 0., 1.); f = 1. - pow(1. - f, 1.7); f = max(f, uMist * smoothstep(1.6, -.2, wp.y) * smoothstep(3., 16., d) * .8); vec3 fc = mix(uFog, uFogM, pow(max(dot(v, uL), 0.), 5.) * .75 + .12 * max(v.y, 0.)); return clamp(mix(c, fc, f), 0., 40.); }`;
const VERT = `
attribute vec2 aU; attribute vec4 aM, aC, aL; varying vec2 vU; flat varying vec4 vM; flat varying float vG; varying vec4 vC, vL; varying vec3 vP, vW, vN; varying float vB; uniform float uT;
#ifdef LEAF
uniform vec4 uFeet[8];
#endif
#ifdef INST
attribute vec4 aI;
#endif
#include <common>
#include <shadowmap_pars_vertex>
void main() {
  vU = aU; vM = aM; vC = vec4(aC.rgb * 2., aC.a); vL = aL * aL * vec4(1.25, 4., 1.25, 0.); vL.w = aL.w * 255.; vG = vL.w; vB = aM.z / 255.; vP = position; vec3 p = position; vec3 n = normal;
#ifdef INST
  p = (instanceMatrix * vec4(p, 1.)).xyz; n = normalize(mat3(instanceMatrix) * n); vec4 I = aI * aI; vL.xyz *= vec3(I.x * 1.25, 1., I.z * 1.25); vL.y = I.y * 4.; vL.w = floor(aI.w * 255. / 8. + .5); vG = vL.w; vC.rgb *= .8 + .4 * fract(aI.w * 255. / 8. * 1. + aI.x * 7.);
#endif
#ifdef LEAF
  vec3 bb = vec3(0.); if (aM.w == 9.) { float an = aM.z * .02464, cs = cos(an), sn = sin(an); vec2 k = vec2(aM.y > .5 && aM.y < 2.5 ? 1. : -1., aM.y > 1.5 ? 1. : -1.) * aC.a; k = vec2(k.x * cs - k.y * sn, k.x * sn + k.y * cs); bb = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * k.x + vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) * k.y; vC.a = 0.; }
  if (aM.w == 4.) { vec3 w0 = (modelMatrix * vec4(p, 1.)).xyz; for (int i = 0; i < 8; i++) { vec2 d = w0.xz - uFeet[i].xz; float l = length(d), k = smoothstep(.62, .16, l) * step(abs(w0.y - uFeet[i].y), .9); p.xz += d / (l + .05) * k * .12; p.y *= 1. - .82 * k; } }
  float s = sin(uT * 1.3 + p.x * .7 + p.z * .9) + .5 * sin(uT * 2.7 + p.x * 1.9 + p.y); p += vec3(s, .35 * s, .6 * s) * SWAY;
#endif
  vec4 worldPosition = modelMatrix * vec4(p, 1.);
#ifdef LEAF
  worldPosition.xyz += bb;
#endif
 vec3 transformedNormal = normalMatrix * n; vW = worldPosition.xyz; mat3 mm = mat3(modelMatrix); vN = normalize(mm * (n / vec3(dot(mm[0], mm[0]), dot(mm[1], mm[1]), dot(mm[2], mm[2]))));
  #include <shadowmap_vertex>
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}`;
const NOISE = `
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1., 0.)), f.x), mix(h21(i + vec2(0., 1.)), h21(i + vec2(1., 1.)), f.x), f.y); }
float fb(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + 7.1; a *= .5; } return s; }`;
const FRAG = `
precision highp sampler2DArray; uniform sampler2DArray tT; uniform sampler2D tF; uniform vec3 uSky, uGnd, uSun, uLamp, uO; uniform float uG[32], uRim, uGold, uT, uDown; uniform vec4 uMe; uniform vec4 uFeet[8];
varying vec2 vU; flat varying vec4 vM; flat varying float vG; varying vec4 vC, vL; varying vec3 vP, vW, vN; varying float vB;
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
${FOG}
${NOISE}
float K(float l) { return l < .5 ? .42 : l < 1.5 ? .46 : l < 2.5 ? .27 : l < 5.5 ? .7 : l < 6.5 ? .22 : l < 8.5 ? .5 : .4; }
vec4 tri(float l) { float k = K(l); vec3 q = vP * k, b = pow(abs(vN), vec3(5.)); b /= b.x + b.y + b.z; vec3 dx = dFdx(q) * .72, dy = dFdy(q) * .72; vec4 c = vec4(0.); if (b.y > .04) c += b.y * textureGrad(tT, vec3(q.xz, l), dx.xz, dy.xz); if (b.x > .04) c += b.x * textureGrad(tT, vec3(q.zy * vec2(1., -1.), l), dx.zy, dy.zy); if (b.z > .04) c += b.z * textureGrad(tT, vec3(q.xy * vec2(1., -1.), l), dx.xy, dy.xy); return c / (step(.04, b.x) * b.x + step(.04, b.y) * b.y + step(.04, b.z) * b.z); }
float vBn; vec3 bump(vec3 N, float h, float k) { vec3 sx = dFdx(vW), sy = dFdy(vW), r1 = cross(sy, N), r2 = cross(N, sx); float d = dot(sx, r1), hx = dFdx(h), hy = dFdy(h); vec3 g = sign(d) * (hx * r1 + hy * r2); return abs(d) < 1e-9 ? N : normalize(abs(d) * N - g * k); }
void main() {
  float A = vM.x, B = vM.y, F = vM.w; vec3 N = normalize(vN), V = normalize(cameraPosition - vW); vec3 al; float h = .5, gl = vC.a; vBn = vB; if (F > .5 && vB > .003) { float bn = vn(vP.xz * 2.1) * .55 + vn(vP.xz * 6.3) * .3 + vn(vP.xz * 15.) * .15 - .5; vBn = clamp(vB + bn * 1.5 * min(1., 4. * vB * (1. - vB) + .05), 0., 1.); }
#ifdef LEAF
  vec4 t = texture2D(tF, vU); vec2 fw = fwidth(vU) * 2048.; float lod = max(0., .5 * log2(dot(fw, fw) * .5)); vec3 fn = normalize(cross(dFdx(vW), dFdy(vW))); float edge = F > 7. ? smoothstep(.06, .34, abs(dot(fn, V))) : 1.; if (t.a * (1. + lod * .28) * edge < .45) discard; al = pow(t.rgb, vec3(2.2)) * vC.rgb;
  if (!gl_FrontFacing) al *= .9;
#else
  if (F < .5) { vec4 a = texture(tT, vec3(vU, A)); al = a.rgb; h = a.a; if (vB > .003) { vec4 b = tri(B); float w = smoothstep(.0, .35, vB * 1.35 - .35 + (b.a - a.a) * .35 + .17); al = mix(a.rgb, b.rgb, w); h = mix(a.a, b.a, w); } }
  else { vec4 a = tri(A); al = a.rgb; h = a.a; if (vB > .003 && A != B) { vec4 b = tri(B); float w = smoothstep(.0, .3, vBn * 1.3 - .3 + (b.a - a.a) * .45 + .15); al = mix(a.rgb, b.rgb, w); h = mix(a.a, b.a, w); } }
  al = al * al * (al * .305306011 + .682171111) + al * .012522878; al *= vC.rgb;
  vec2 tx = F < .5 ? fwidth(vU) : fwidth(vP.xz + vP.y) * K(A); float near = (1. - smoothstep(6., 26., length(cameraPosition - vW))) * (1. - smoothstep(.7, 1.7, max(tx.x, tx.y) * 1024.)); if (near > .01) N = bump(N, h, .035 * near);
#endif
  float lampK = uG[int(vG + .5) & 31], sh = 1.; vec4 LT = vL;
#ifdef TREE
  gl = 0.; LT.z *= mix(1., vC.a, uDown); LT.x *= mix(1., .62 + .38 * vC.a, uDown);
#endif
#ifdef RECV
  sh = getShadowMask(); for (int i = 0; i < 8; i++) { vec3 q = vW - uFeet[i].xyz; float d2 = dot(q.xz, q.xz), o = (exp(-d2 * 7.) * .40 + exp(-d2 * 24.) * .42) * smoothstep(.5, .0, abs(q.y)); al *= 1. - o; } LT.x *= mix(.62, 1., sh);
#endif
  float ng = max(dot(normalize(vN), uL), .22), S = LT.z * mix(1., clamp(dot(N, uL) / ng, .25, 1.7), .8) * sh;
  #ifdef LEAF
  if (F == 9.) { LT.x = LT.x * .62 + .42; al *= vec3(1.14, .97, .94); }
#endif
  vec3 c = mix(uGnd, uSky, N.y * .5 + .5) * LT.x + uSun * S + uLamp * pow(max(LT.y, 0.), .82) * lampK;
#ifdef LEAF
  c += uSun * (LT.z * sh * .45 + .05) * pow(max(dot(-V, uL), 0.), 2.);
#endif
  { vec3 q = uMe.xyz - vW; float d2 = dot(q, q); c += mix(uLamp, vec3(1.35), .35) * uMe.w * exp(-d2 * .17) * (.45 + .55 * max(dot(N, q) / sqrt(d2 + .01), 0.)); }
  c *= al; float fr = pow(clamp(1. - dot(N, V), 0., 1.), 4.); c += mix(uSky, uSun * .5, step(1., uRim) * .6) * fr * uRim * LT.x * (.35 + gl * .8) * (1. - .9 * smoothstep(.45, .92, N.y));
  if (gl > .02) { vec3 H = normalize(V + uL); c += uSun * sh * LT.z * gl * pow(max(dot(N, H), 0.), 48.) * 1.2; c += uLamp * al * pow(max(LT.y, 0.), .82) * lampK * gl * 7. * pow(max(dot(N, normalize(V + vec3(0., .55, .35))), 0.), 22.); }
  if (F == 2.) c = vC.rgb * uLamp * (.012 + 1.95 * lampK) * (.42 + .72 * max(dot(N, V), 0.)) + al * (uSky * vL.x + uSun * vL.z) * .16;
  if (F == 8.) { float g = uGold; vec3 y = al * vec3(3.4, 1.75, .42); c = mix(c, y * (LT.x * .9 + LT.z * .7 + .22) * 1.5, g * .8); }
  if (F == 16.) c = al * 2.2;
  if (!(c.r + c.g + c.b < 1e4)) c = uFog;
  gl_FragColor = vec4(fogged(c, vW), 1.);
}`;
export function mat7(U: Uni, o: { leaf?: boolean; inst?: boolean; recv?: boolean; tree?: boolean; sway?: number } = {}) {
  const defines: Record<string, any> = {}; if (o.leaf) { defines.LEAF = 1; defines.SWAY = (o.sway ?? 0.02).toFixed(4); } if (o.inst) defines.INST = 1; if (o.recv) defines.RECV = 1; if (o.tree) defines.TREE = 1;
  return new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U }, defines, vertexShader: VERT, fragmentShader: FRAG, lights: true, side: o.leaf ? THREE.DoubleSide : THREE.FrontSide });
}

/** 天空：渐变、星星、月亮（或太阳）、极光、几层薄云 */
export function sky7(U: Uni) {
  const m = new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, depthTest: true, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `
uniform vec3 uZen, uMid, uHor, uLow, uSun, uL, uCl, uClD, uFog, uFogM; uniform vec4 uSkyK; uniform float uT, uMist; varying vec3 vD;
#define uSkyClr (1. - clamp(uMist * 2., 0., 1.))
 ${NOISE}
void main() {
  vec3 d = normalize(vD); float y = d.y; vec3 c = mix(uHor, uMid, smoothstep(-.02, .24, y)); c = mix(c, uZen, smoothstep(.10, .85, y)); c = mix(c, uLow, smoothstep(.02, -.22, y)); float md = max(dot(d, uL), 0.);
  c += uSun * (.16 * pow(md, 6.) + .22 * pow(md, 40.)) * (.35 + .65 * min(uSkyK.z, 1.4));
  if (uSkyK.x > .01 && y > 0.) { vec3 a = abs(d); vec2 q = a.y > .5 ? d.xz / a.y : a.x > a.z ? d.zy / a.x : d.xy / a.z; q = q * 60.; vec2 i = floor(q); float r = h21(i); vec2 o = vec2(h21(i + 3.), h21(i + 9.)) * .7 + .15; float s = smoothstep(.09 * (.4 + r), 0., length(fract(q) - o)) * step(.80, r); float tw = .65 + .35 * sin(uT * (1. + 3. * h21(i + 5.)) + r * 40.); vec3 sc = mix(vec3(.7, .85, 1.), vec3(1., .88, .7), h21(i + 7.)); c += sc * s * tw * uSkyK.x * smoothstep(.02, .3, y) * (.5 + 2.2 * pow(h21(i + 11.), 6.)); float mw = exp(-pow((d.x * .72 + d.z * .28 + d.y * .35 - .12) * 3.4, 2.)); c += vec3(.16, .2, .34) * mw * (fb(q * .12 + 3.) - .25) * uSkyK.x * smoothstep(.05, .45, y); }
  if (uSkyK.y > .01 && y > .02) for (int k = 0; k < 3; k++) { float f = float(k); vec2 g = d.xz / (y + .22); float w = g.y + 1.15 + f * .62 + .42 * sin(g.x * 1.25 + f * 2.1 + uT * .05) + .20 * sin(g.x * 3.1 - uT * .08 + f); float up = -w; float fold = .30 + .55 * vn(vec2(g.x * 9. + f * 7. + sin(w * 3.) * .6, uT * .22)) + .30 * vn(vec2(g.x * 26. + f * 3., uT * .3 + 9.)); float band = smoothstep(-.16, .14, up) * exp(-max(up, 0.) * (3.4 - f * .5)); float e = smoothstep(2.6, .5, abs(g.x - .1 + f * .3)); vec3 ac = mix(vec3(.12, .95, .55), vec3(.30, .42, 1.), clamp(up * 1.5, 0., 1.)); ac = mix(ac, vec3(.75, .28, .85), clamp(up * 1.3 - .75, 0., 1.)); c += ac * band * fold * e * (.50 - f * .11) * uSkyK.y * smoothstep(.02, .16, y); }
  float disc = smoothstep(.99905, .99935, dot(d, uL)); if (uSkyK.w < .25) { vec3 u = normalize(cross(uL, vec3(0., 1., 0.))), v = cross(u, uL); vec2 mp = vec2(dot(d, u), dot(d, v)) * 27.; float cr = vn(mp * 2.2 + 4.) * .5 + vn(mp * 5. + 9.) * .25; c = mix(c, vec3(1.35, 1.42, 1.55) * (1.12 - .42 * cr), disc * min(uSkyK.z, 1.)); } else c += uSun * disc * 1.6;
  { vec2 g = d.xz / (abs(y) + .16); float n = fb(g * vec2(.9, 2.1) + vec2(uT * .004, 0.)); float m2 = smoothstep(.52, .78, n) * smoothstep(.03, .2, y) * smoothstep(.95, .35, y) * .55; c = mix(c, mix(uClD, uCl, .35 + .65 * pow(md, 2.)), m2 * (.35 + .4 * uSkyK.w) * uSkyClr); }
  gl_FragColor = vec4(c, 1.);
}` }); const o = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m); o.frustumCulled = false; o.renderOrder = -10; return o;
}
/** 云海、远山：明暗已经烘好，这里按天色上色。aL：天光、（不用）、直射、种类（0 云 1 雪山 2 近处的浮石） */
export function far7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'attribute vec4 aL, aC; attribute vec2 aU; varying vec2 vU; varying vec4 vL, vC; varying vec3 vW, vN; uniform float uT; void main(){ vU = aU; vL = aL; vC = aC; vec3 p = position; if (aL.w * 255. < .5) p.y += sin(uT * .22 + p.x * .05 + p.z * .031) * .35; vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSky, uGnd, uSun, uCl, uClD, uHor, uLow, uMid; uniform sampler2D tM; uniform float uT; varying vec2 vU; varying vec4 vL, vC; varying vec3 vW, vN; ${FOG} ${NOISE}
vec3 puff(vec2 p) { vec2 i = floor(p), f = fract(p), b = vec2(0.); float m = 0., ws = 1e-4; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)), o = vec2(h21(i + g), h21(i + g + 7.7)) * .8 + .1, d = g + o - f; float r = .72 + .45 * h21(i + g + 3.3), q = dot(d, d) / (r * r), w = exp(-7. * q); ws += w; b -= d / r * w; m += w * sqrt(max(0., 1. - q)); } return vec3(b, m) / ws; }
void main() { vec3 N = normalize(vN), V = normalize(cameraPosition - vW); float A = vL.x * vL.x * 1.25, S = vL.z * vL.z * 1.25, k = vL.w * 255.; vec3 c;
  if (k < .5 || k > 2.5) { float dn = fb(vW.xz * .085 + vW.y * .05) - .5, d2 = fb(vW.xz * .33 + 5.) - .5; float w = S * S * 1.5; w = clamp(w + dn * .9 + d2 * .35 + (k > 2.5 ? .42 + .3 * N.y : 0.), 0., 1.6); A = clamp(A + dn * .35, 0., 1.3); c = mix(uClD, uCl, clamp(A * A * .5 + w * .62, 0., 1.1)) + uSun * w * .10; float fr = pow(clamp(1. - dot(N, V), 0., 1.), 3.); c = mix(c, uCl * 1.04, fr * .35);
    float ds = length(cameraPosition - vW), nr = smoothstep(300., 40., ds); if (nr > .01 && k < .5) { vec3 a1 = puff(vW.xz * .075 + vec2(uT * .003, 0.)), a2 = puff(vW.xz * .20 + a1.xy * .4); vec3 n2 = normalize(vec3(a1.x * .9 + a2.x * .45, .55 + a1.z * .5, a1.y * .9 + a2.y * .45)); float lt = clamp(dot(n2, uL) * .75 + .35, 0., 1.), cv = clamp(a1.z * .75 + a2.z * .35, 0., 1.); vec3 pc = mix(uClD * .92, uCl * 1.06, clamp(lt * .72 + cv * .42 - .08, 0., 1.)); pc += uSun * .05 * pow(lt, 3.); c = mix(c, pc * (.82 + .18 * clamp(w, 0., 1.)), nr * .72); } }
  else if (k < 1.5) { vec4 t = texture2D(tM, vU); vec3 n = normalize(vec3(t.r * 2. - 1., .001, t.g * 2. - 1.)); n = normalize(vec3(t.r * 2. - 1., sqrt(max(0., 1. - dot(t.rg * 2. - 1., t.rg * 2. - 1.))), t.g * 2. - 1.)); float sn = smoothstep(.42, .56, t.b), ao = t.a; vec3 rk = mix(vec3(.060, .068, .100), vec3(.160, .172, .220), ao), al = mix(rk, vec3(.86, .90, .98), sn); float s2 = max(dot(n, uL), 0.) * mix(.35, 1., smoothstep(.02, .25, S)); c = al * (mix(uGnd, uSky, n.y * .5 + .5) * (.35 + .65 * ao) + uSun * s2 * 1.15); }
  else c = vC.rgb * vC.rgb * 1.2 * (mix(uGnd, uSky, N.y * .5 + .5) * A + uSun * S);
  if (k > 2.5) c = mix(c, mix(uClD, uCl, .75), smoothstep(uCloudY + 26., uCloudY - 2., vW.y) * .8);
  if (k > .5 && k < 1.5) { float b = smoothstep(uCloudY + 34., uCloudY + 2., vW.y); c = mix(c, mix(uClD, uCl, .55), b * .75); c = mix(c, mix(uHor, uMid, .35) * 1.02, .70); }
  if (k > 1.5 && k < 2.5) c = mix(c, uHor, .06 + .34 * smoothstep(18., 90., length(cameraPosition - vW)));
  gl_FragColor = vec4(fogged(c, vW), 1.); }` });
}

/** 水：顺着沟流，亮纹一条条往前跑 */
export function water7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, vertexShader: 'varying vec3 vW, vN; void main(){ vec4 p = vec4(position, 1.); vec3 n = normal;\n#ifdef USE_INSTANCING\n p = instanceMatrix * p; n = mat3(instanceMatrix) * n;\n#endif\n vec4 w = modelMatrix * p; vW = w.xyz; vN = normalize(mat3(modelMatrix) * n); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSky, uSun, uO, uHor; uniform float uT; varying vec3 vW, vN; ${FOG} ${NOISE}
void main() { vec3 V = normalize(cameraPosition - vW), p = vW - uO; vec2 q = abs(vN.y) > .5 ? p.xz : vec2(p.x + p.z, p.y); float a = vn(q * vec2(5., 5.) + vec2(uT * 1.1, uT * 1.7)), b = vn(q * vec2(9., 9.) - vec2(uT * 1.9, uT * .8)), r = pow(clamp(1. - abs(a - b), 0., 1.), 22.); float fr = pow(clamp(1. - dot(normalize(vN), V), 0., 1.), 3.); vec3 c = mix(vec3(.04, .17, .26), vec3(.12, .36, .48), a * .7 + .15) * (uSky * .9 + uSun * .5 + .12); c = mix(c, uHor * 1.1, fr * .6); c += (uSky * .5 + uSun * .7 + .1) * r * .30 * clamp(uSun.g * 1.1, 0., 1.); gl_FragColor = vec4(fogged(c, vW), .93); }` });
}
/** 玻璃：正面几乎看不见，斜着看映一点天光，有几道斜斜的亮痕；里面的灯把它照暖 */
export function glass7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'varying vec3 vW, vN; varying vec2 vU; attribute vec2 aU; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vU = aU; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSky, uSun, uHor, uLamp, uO; uniform float uG[32]; varying vec3 vW, vN; varying vec2 vU; ${FOG} ${NOISE}
void main() { vec3 V = normalize(cameraPosition - vW), N = normalize(vN), p = vW - uO; float nv = abs(dot(N, V)), fr = pow(clamp(1. - nv, 0., 1.), 3.); float s = (p.x + p.z) * .9 + p.y * .75 + dot(V, vec3(1.3, .4, .9)); float st = smoothstep(.62, .7, fract(s * .55)) * smoothstep(.96, .8, fract(s * .55)); float w = uG[14]; vec3 c = mix(uHor, uSky, .4) * (.35 + fr) + uSun * st * .34 + uLamp * w * .16 + vec3(.10, .22, .18) * (.25 + fr); float al = .15 + .55 * fr + st * .24 + w * .05; gl_FragColor = vec4(fogged(c, vW), al); }` });
}
/** 大灯的光束：中间亮、边上化开，越远越淡 */
export function beam7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec3 vW, vN; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; mat3 m = mat3(modelMatrix); vN = normalize(m * (normal / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])))); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uLamp; uniform float uT; varying vec3 vW, vN; varying vec2 vU; ${NOISE}
void main() { vec3 V = normalize(cameraPosition - vW); float nv = abs(dot(normalize(vN), V)); float k = vU.y; float a = pow(nv, 2.2) * mix(.30, .05, k) * smoothstep(1., .5, k) * smoothstep(.5, 3.5, length(cameraPosition - vW)); a *= .8 + .4 * fb(vec2(k * 6. - uT * .15, vU.x * 9.)); gl_FragColor = vec4(uLamp * a, 1.); }` });
}
/** 软软的雾团：边上化开，朝月亮的一面亮 */
export function mist7(U: Uni, op: { value: number }) {
  return new THREE.ShaderMaterial({ uniforms: { ...U, uOp: op }, transparent: true, depthWrite: false, vertexShader: `uniform float uT; varying vec3 vW, vN; ${NOISE}
void main(){ vec3 p = position; vec3 c = (instanceMatrix * vec4(0., 0., 0., 1.)).xyz; float n = fb(p.xy * 1.6 + c.xz + vec2(uT * .10, 0.)) + fb(p.zy * 1.6 + c.zx - vec2(0., uT * .08)); p *= .80 + .24 * n; vec4 w = modelMatrix * instanceMatrix * vec4(p, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * mat3(instanceMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`, fragmentShader: `
uniform vec3 uSky, uGnd, uSun, uCl, uClD, uLamp; uniform float uOp, uG[32]; varying vec3 vW, vN; ${FOG}
void main() { vec3 V = normalize(cameraPosition - vW), N = normalize(vN); float nv = max(dot(N, V), 0.), k = clamp(dot(N, uL) * .5 + .5, 0., 1.); vec3 c = mix(uClD, uCl, .25 + .75 * k) * 1.02 + uSun * .10 * k * k + uLamp * uG[0] * .05 * max(-N.y + .3, 0.); gl_FragColor = vec4(fogged(c, vW), clamp(uOp * 1.25, 0., 1.) * smoothstep(.0, .75, nv)); }` });
}

/** 从水车送到大树的水：一串大大小小的水珠，沿着一道弧往上走 */
export function drops7(U: Uni, L: number) {
  const n = 110, seg = [6, 5], g0 = new THREE.SphereGeometry(1, seg[0], seg[1]), g = new THREE.InstancedBufferGeometry(); g.index = g0.index; g.setAttribute('position', g0.getAttribute('position')); g.setAttribute('normal', g0.getAttribute('normal')); const A = new Float32Array(n * 4), q = (i: number) => { const v = Math.sin(i * 73.1 + 2.7) * 4375.85; return v - Math.floor(v); }; for (let i = 0; i < n; i++) { A[i * 4] = i / n + q(i) * 0.012; A[i * 4 + 1] = 0.035 + 0.11 * q(i + 300) ** 2.2; A[i * 4 + 2] = (q(i + 600) - 0.5) * 0.30; A[i * 4 + 3] = (q(i + 900) - 0.5) * 0.26; } g.setAttribute('aS', new THREE.InstancedBufferAttribute(A, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ uniforms: { ...U, uLen: { value: L } }, transparent: true, vertexShader: 'attribute vec4 aS; uniform float uT, uLen; varying vec3 vW, vN; void main(){ float u = fract(aS.x + uT * .11); vec3 c = vec3(aS.z * (1. + u), aS.w + sin(3.1416 * u) * 1.5 + sin(uT * 2. + aS.x * 60.) * .04, (u - .5) * uLen); vec4 w = modelMatrix * vec4(c + position * vec3(1., 1., 1.6) * aS.y * smoothstep(0., .04, u) * smoothstep(1., .95, u), 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSky, uSun, uHor; varying vec3 vW, vN; ${FOG}
void main() { vec3 V = normalize(cameraPosition - vW), N = normalize(vN); float fr = pow(1. - max(dot(N, V), 0.), 2.), s = pow(max(dot(N, normalize(V + uL)), 0.), 40.); vec3 c = mix(vec3(.10, .38, .56), vec3(.55, .82, .95), fr) * (uSky * 1.1 + uSun * .5 + .1) + uSun * s * 1.4; gl_FragColor = vec4(fogged(c, vW), .55 + .4 * fr); }` });
  g0.dispose(); const o = new THREE.Mesh(g, m); o.frustumCulled = false; return o;
}
/** 天亮时从树缝里斜斜照下来的光 */
export function shaft7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec3 vW, vN; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.); vW = w.xyz; mat3 m = mat3(instanceMatrix); vN = normalize(m * (normal / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])))); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSun; uniform vec4 uSkyK; uniform float uT; varying vec3 vW, vN; varying vec2 vU; ${NOISE}
void main() { vec3 V = normalize(cameraPosition - vW); float nv = abs(dot(normalize(vN), V)), a = pow(nv, 3.4) * smoothstep(0., .35, vU.y) * smoothstep(1., .7, vU.y) * smoothstep(1., 5., length(cameraPosition - vW)) * (.6 + .5 * vn(vec2(vU.x * 7., uT * .15))); gl_FragColor = vec4(mix(uSun, vec3(2.3, 2.1, 1.7), .6) * a * .040 * uSkyK.w, 1.); }` });
}
