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
  night: { sky: 0x506eba, gnd: 0x2c3964, sun: 0xaac4ff, sunK: .56, lamp: 0xffb45e, fog: 0x4a6394, fogM: 0x9db2dc, fog2: [30, 420], mist: 0, zen: 0x122250, mid: 0x3b62aa, hor: 0x9fb0d2, low: 0x52699a, stars: 1, aurora: 0.8, moon: 1, cloud: 0xdccbd4, cloudD: 0x4a62a2, rim: 0.4 },
  white: { sky: 0xe6edf6, gnd: 0xb9c4d4, sun: 0xffffff, sunK: 0.5, lamp: 0xffd9a0, fog: 0xdfe6ee, fogM: 0xf2f5fa, fog2: [0.6, 6.5], mist: 0, zen: 0xdfe6ee, mid: 0xdfe6ee, hor: 0xdfe6ee, low: 0xdfe6ee, stars: 0, aurora: 0, moon: 0, cloud: 0xdfe6ee, cloudD: 0xdfe6ee, rim: 0 },
  dawn: { sky: 0xc9b6dc, gnd: 0x8c7288, sun: 0xffb48a, sunK: 1.9, lamp: 0xffb45e, fog: 0xc8a4b8, fogM: 0xffc79c, fog2: [22, 260], mist: 0, zen: 0x6f86c4, mid: 0xc7a3cc, hor: 0xffc3a0, low: 0xd9a5b0, stars: 0.12, aurora: 0.12, moon: 1.4, cloud: 0xffd2bd, cloudD: 0x9a86b4, rim: 0.6 },
  gold: { sky: 0xb4c8ee, gnd: 0xb3a283, sun: 0xffd698, sunK: 2.55, lamp: 0xffb45e, fog: 0xe6cba6, fogM: 0xffd794, fog2: [45, 460], mist: 0, zen: 0x2f78d8, mid: 0x78b2f4, hor: 0xffc07a, low: 0xf6bf86, stars: 0, aurora: 0, moon: 2.6, cloud: 0xffdcae, cloudD: 0xc49fb4, rim: 1.1 },
};
const C = (h: number) => new THREE.Color(h);
export function uniforms7(origin: THREE.Vector3): Uni {
  const T = TONES.night; return { tT: { value: null }, tF: { value: null }, tS: { value: null }, tP: { value: null }, tQ: { value: null }, tHC: { value: null }, tHN: { value: null }, tHD: { value: null }, tHL: { value: null }, tHP: { value: null }, tHW: { value: null }, tBk: { value: null }, uFar: { value: new THREE.Vector2(0, 0) }, uO: { value: origin.clone() }, uL: { value: SUN7.clone() }, uSky: { value: C(T.sky) }, uGnd: { value: C(T.gnd) }, uSun: { value: C(T.sun) }, uLamp: { value: C(T.lamp) }, uFog: { value: C(T.fog) }, uFogM: { value: C(T.fogM) }, uFog2: { value: new THREE.Vector2(...T.fog2) }, uMist: { value: 0 }, /** 站在树顶上：远山的山脚慢慢化进天边，不露底 */ uTop: { value: 0 }, uZen: { value: C(T.zen) }, uHor: { value: C(T.hor) }, uMid: { value: C(T.mid) }, uLow: { value: C(T.low) }, uSkyK: { value: new THREE.Vector4(1, 1, 1, 0) }, uCl: { value: C(T.cloud) }, uClD: { value: C(T.cloudD) }, uRim: { value: T.rim }, uG: { value: new Float32Array(32) }, uT: { value: 0 }, uGold: { value: 0 }, uFeet: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, -99, 0, 0)) }, uSole: { value: Array.from({ length: 16 }, () => new THREE.Vector4(0, -99, 0, 0)) }, uA2C: { value: 0 }, uCloudY: { value: -24 }, uDown: { value: 0 }, uMe: { value: new THREE.Vector4(0, -99, 0, 0) }, tW: { value: null }, uWa: { value: new THREE.Vector4(0, 0, 1, 0) } };
}
/** 每帧往这种天色靠一点。u=1 就是马上变过去 */
export function toneTo(U: Uni, k: keyof typeof TONES, u: number, thin = 0, /** 白天在天上：云海和雪地太亮，太阳收一点 */ high = false) {
  const T = TONES[k], c = new THREE.Color(), mix = (n: string, h: number, m = 1) => U[n].value.lerp(c.setHex(h).multiplyScalar(m), u), go = (a: number, b: number) => a + (b - a) * u;
  mix('uSky', T.sky, k === 'gold' ? (high ? 1.02 : 1.6) : 1); mix('uGnd', T.gnd); mix('uSun', T.sun, T.sunK * (high ? 0.62 : 1)); mix('uLamp', T.lamp, k === 'night' ? 2.5 : k === 'gold' ? 1.2 : 1.6); mix('uFog', T.fog); mix('uFogM', T.fogM); mix('uZen', T.zen); mix('uHor', T.hor); mix('uMid', T.mid); mix('uLow', T.low); mix('uCl', T.cloud); mix('uClD', T.cloudD);
  const f = U.uFog2.value as THREE.Vector2; f.x = go(f.x, T.fog2[0]); f.y = go(f.y, T.fog2[1] + (k === 'white' ? thin * 22 : 0)); U.uMist.value = go(U.uMist.value, T.mist); U.uRim.value = go(U.uRim.value, T.rim); const s = U.uSkyK.value as THREE.Vector4; s.set(go(s.x, T.stars), go(s.y, T.aurora), go(s.z, T.moon), go(s.w, k === 'gold' ? 1 : k === 'dawn' ? 0.5 : 0));
}

export const FOG = `
uniform vec3 uFog, uFogM, uL; uniform vec2 uFog2; uniform float uMist, uCloudY;
vec3 fogged(vec3 c, vec3 wp) { vec3 v = wp - cameraPosition; float d = length(v); v /= d; float f = clamp((d - uFog2.x) / (uFog2.y - uFog2.x), 0., 1.); f = 1. - pow(1. - f, 1.7); f = max(f, uMist * smoothstep(1.6, -.2, wp.y) * smoothstep(3., 16., d) * .8); vec3 fc = mix(uFog, uFogM, pow(max(dot(v, uL), 0.), 5.) * .75 + .12 * max(v.y, 0.)); return clamp(mix(c, fc, f), 0., 40.); }`;
const VERT = `
attribute vec2 aU; attribute vec4 aM, aC, aL; varying vec2 vU; flat varying vec4 vM; flat varying float vG; varying float vGk; uniform float uG[32]; varying vec4 vC, vL; varying vec3 vP, vW, vN; varying float vB; uniform float uT;
#ifdef LEAF
uniform vec4 uFeet[8];
#endif
#ifdef INST
attribute vec4 aI;
#endif
#include <common>
#include <shadowmap_pars_vertex>
void main() {
  vU = aU;
#ifdef LEAF
  vU.y *= .66667;
#endif
  vM = aM; vC = vec4(aC.rgb * 2., aC.a); vL = aL * aL * vec4(1.25, 4., 1.25, 0.); vL.w = aL.w * 255.; vG = vL.w; vGk = uG[int(vG + .5) & 31]; /* 灯亮不亮在顶点上取，中间平滑过渡：旁边的灯没亮时，地面不露方格 */ vB = aM.z / 255.; vP = position; vec3 p = position; vec3 n = normal;
#ifdef INST
  p = (instanceMatrix * vec4(p, 1.)).xyz; n = normalize(mat3(instanceMatrix) * n); vec4 I = aI * aI; vL.xyz *= vec3(I.x * 1.25, 1., I.z * 1.25); vL.y = I.y * 4.; vL.w = floor(aI.w * 255. / 8. + .5); vG = vL.w; vGk = uG[int(vG + .5) & 31]; vC.rgb *= .8 + .4 * fract(aI.w * 255. / 8. * 1. + aI.x * 7.);
#endif
#ifdef LEAF
  vec3 bb = vec3(0.); if (aM.w == 9.) { float an = aM.z * .02464, cs = cos(an), sn = sin(an); vec2 k = vec2(aM.y > .5 && aM.y < 2.5 ? 1. : -1., aM.y > 1.5 ? 1. : -1.) * aC.a; k = vec2(k.x * cs - k.y * sn, k.x * sn + k.y * cs); bb = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * k.x + vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) * k.y; vC.a = 0.; }
  if (aM.w == 10.) { vec2 k = vec2(aM.y > .5 && aM.y < 2.5 ? 1. : -1., aM.y > 1.5 ? 1. : -1.) * aC.a; bb = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * k.x + normalize(vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) + vec3(0., .9, 0.)) * k.y;
#ifdef TREE
    vC.a = 1.;
#else
    vC.a = 0.;
#endif
  }
  if (aM.w == 4. || aM.w == 10.) { vec3 w0 = (modelMatrix * vec4(p, 1.)).xyz; for (int i = 0; i < 8; i++) { vec2 d = w0.xz - uFeet[i].xz; float l = length(d), k = smoothstep(.62, .16, l) * step(abs(w0.y - uFeet[i].y), .9); p.xz += d / (l + .05) * k * .12; p.y *= 1. - .82 * k; } }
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
export const NOISE = `
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1., 0.)), f.x), mix(h21(i + vec2(0., 1.)), h21(i + vec2(1., 1.)), f.x), f.y); }
float fb(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + 7.1; a *= .5; } return s; }`;
export const SHADE = `
/* 人影：十二个固定的点一起取，边上软、没有网点 */
float shade7() {
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0 && defined( SHADOWMAP_TYPE_PCF )
  if (!receiveShadow) return 1.; DirectionalLightShadow d = directionalLightShadows[0]; vec3 s = vDirectionalShadowCoord[0].xyz / vDirectionalShadowCoord[0].w; s.z += d.shadowBias; if (s.x < 0. || s.y < 0. || s.x > 1. || s.y > 1. || s.z > 1.) return 1.; float r = 2.4 / d.shadowMapSize.x, a = 0.;
  for (int i = 0; i < 12; i++) a += texture(directionalShadowMap[0], vec3(s.xy + vogelDiskSample(i, 12, .7) * r, s.z)); return a / 12.;
#else
  return getShadowMask();
#endif
}`;
const FRAG = `
precision highp sampler2DArray; uniform sampler2DArray tT; uniform sampler2D tF; uniform vec3 uSky, uGnd, uSun, uLamp, uO; uniform float uG[32], uRim, uGold, uT, uDown, uA2C; uniform vec4 uMe, uWa; uniform sampler2D tW; uniform vec4 uFeet[8], uSole[16];
varying vec2 vU; flat varying vec4 vM; flat varying float vG; varying float vGk; varying vec4 vC, vL; varying vec3 vP, vW, vN; varying float vB;
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
${FOG}
${NOISE}
/* 整数格子用的随机数：不会一排排重复 */
float h12(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float K(float l) { return l < .5 ? .42 : l < 1.5 ? .46 : l < 2.5 ? .27 : l < 5.5 ? .7 : l < 6.5 ? .22 : l < 8.5 ? .5 : .4; }
vec4 tri(float l) { float k = K(l); vec3 q = vP * k, b = pow(abs(vN), vec3(5.)); b /= b.x + b.y + b.z; vec3 dx = dFdx(q) * .72, dy = dFdy(q) * .72; vec4 c = vec4(0.); if (b.y > .04) c += b.y * textureGrad(tT, vec3(q.xz, l), dx.xz, dy.xz); if (b.x > .04) c += b.x * textureGrad(tT, vec3(q.zy * vec2(1., -1.), l), dx.zy, dy.zy); if (b.z > .04) c += b.z * textureGrad(tT, vec3(q.xy * vec2(1., -1.), l), dx.xy, dy.xy); return c / (step(.04, b.x) * b.x + step(.04, b.y) * b.y + step(.04, b.z) * b.z); }
${SHADE}
/* 石子：散在泥地上。lo = 多稀，R = 最大多大（格子里的比例）。返回：法线往哪歪 xy、盖住多少、深浅（没盖住时是石头四周压暗多少） */
vec4 grit(vec2 p, float lo, float R) { vec2 i = floor(p), f = fract(p); vec4 o = vec4(0.); float ring = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); float k = h21(i + g + 2.7); if (k < lo) continue; vec2 c = g + .5 + (vec2(h21(i + g), h21(i + g + 9.1)) - .5) * .8 - f; float an = k * 40., a2 = atan(c.y, c.x), r = R * (.28 + .72 * h21(i + g + 5.3) * h21(i + g + 1.9)) * (1. + .13 * sin(a2 * 3. + an) + .08 * sin(a2 * 5. - an)); vec2 q = vec2(c.x * cos(an) + c.y * sin(an), (c.y * cos(an) - c.x * sin(an)) * 1.45); float d = length(q) / r; if (d < 1.) o = vec4(-c / r * smoothstep(.30, 1., d), smoothstep(1., .90, d), .7 + .6 * h21(i + g + 7.7)); ring = max(ring, smoothstep(1.45, .95, d)); } if (o.z < .01) o.w = ring; return o; }
float vBn; vec3 bump(vec3 N, float h, float k) { vec3 sx = dFdx(vW), sy = dFdy(vW), r1 = cross(sy, N), r2 = cross(N, sx); float d = dot(sx, r1), hx = dFdx(h), hy = dFdy(h); vec3 g = sign(d) * (hx * r1 + hy * r2); return abs(d) < 1e-9 ? N : normalize(abs(d) * N - g * k); }
void main() {
  float A = vM.x, B = vM.y, F = vM.w, w0 = vB;
#ifdef RECV
  if (A == 8. && uWa.w > 0.) w0 = max(w0, texture2D(tW, (vP.xz - uWa.xy) * uWa.z + .5).r * uWa.w);
#endif
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW); vec3 al; float h = .5, gl = vC.a, cover = 1.; vBn = w0; if (F > .5 && w0 > .003) { float bn = vn(vP.xz * 2.1) * .55 + vn(vP.xz * 6.3) * .3 + vn(vP.xz * 15.) * .15 - .5; vBn = clamp(w0 + bn * 1.5 * min(1., 4. * w0 * (1. - w0) + .05), 0., 1.); }
#ifdef LEAF
  vec4 t = texture2D(tF, vU); vec2 fw = fwidth(vU) * vec2(2048., 3072.); float lod = max(0., .5 * log2(dot(fw, fw) * .5)); vec3 fn = normalize(cross(dFdx(vW), dFdy(vW))); float edge = F > 7. ? smoothstep(.06, .34, abs(dot(fn, V))) : 1.; { float q = t.a * (1. + lod * .28) * edge; if (uA2C > .5) { cover = clamp((q - .45) / max(fwidth(q), .02) + .5, 0., 1.); if (cover < .06) discard; } else if (q < .45) discard; } al = pow(t.rgb, vec3(2.2)) * vC.rgb;
  if (!gl_FrontFacing) al *= .9;
  if (F == 4.) { float hz = vn(vP.xz * .23) * .6 + vn(vP.xz * .07 + 5.) * .4; al *= mix(vec3(.72, .94, 1.04), vec3(1.20, 1.05, .74), smoothstep(.28, .72, hz)); }
#else
  float wB = 0., dv = length(cameraPosition - vW), dk = 1. - smoothstep(3., 13., dv);
  if (F < .5) { vec4 a = texture(tT, vec3(vU, A)); if (A == 10.) a.rgb = mix(a.rgb, vec3(.50, .42, .40), .74); /* 樱花树皮的横纹收淡，只收树皮，不收苔 */ if (A == 9.) { a.rgb = mix(a.rgb, vec3(.60, .50, .36) * (.86 + .28 * vn(vU * 3.)), .94); a.a = .5; } if (A == 4.) { vec3 av = textureLod(tT, vec3(vU, A), 5.5).rgb; vec4 g1 = texture(tT, vec3(vU * vec2(1.3, 2.9) + .37, A)); a.rgb = max(mix(av, a.rgb, .40), av * .86) * (1. + (g1.a - .5) * .24); a.a = mix(.5, a.a * .6 + g1.a * .4, .8); } /* 木板的黑节疤收淡 */ al = a.rgb; h = a.a; if (w0 > .003) { vec4 b = tri(B); float w = smoothstep(.0, .35, w0 * 1.35 - .35 + (b.a - a.a) * .35 + .17); al = mix(a.rgb, b.rgb, w); h = mix(a.a, b.a, w); } }
  else { vec4 a = tri(A); if (A == 10.) a.rgb = mix(a.rgb, vec3(.50, .42, .40), .74); if (A == 9.) { a.rgb = mix(a.rgb, vec3(.60, .50, .36), .94); a.a = .5; } al = a.rgb; h = a.a; if (w0 > .003 && A != B) { vec4 b = tri(B); float w = smoothstep(.0, .3, vBn * 1.3 - .3 + (b.a - a.a) * .45 + .15); al = mix(a.rgb, b.rgb, w); h = mix(a.a, b.a, w); wB = w; } }
  if (A == 2. && vP.x > 290. && vP.y > -.5) { al = mix(al, vec3(.40, .435, .51) * (.88 + .24 * vn(vP.xy * 1.3 + vP.z)), .60); h = mix(.5, h, .4); }
  al = al * al * (al * .305306011 + .682171111) + al * .012522878; al *= vC.rgb;
  vec2 tx = F < .5 ? fwidth(vU) : fwidth(vP.xz + vP.y) * K(A); float near = (1. - smoothstep(6., 26., dv)) * (1. - smoothstep(.7, 1.7, max(tx.x, tx.y) * 1024.));
#ifdef RECV
  float lay = wB > .5 ? B : A; if (dk > .01) { float dl = lay == 7. ? 2. : lay, dt = texture(tT, vec3(vP.xz * K(lay) * 4.3 + 3.1, dl)).a - .5, d2 = texture(tT, vec3(vP.zx * K(lay) * 9.7, dl)).a - .5; al *= 1. + (dt * .62 + d2 * .34) * dk; h += (dt * .42 + d2 * .22) * dk; }
  if (lay == 0.) { { vec3 av = textureLod(tT, vec3(.5, .5, 0.), 8.).rgb; av = av * av * (av * .305306011 + .682171111) * vC.rgb; al = mix(al, av, .62 * smoothstep(9., 26., dv)); } /* 远处不要一格一格的 */ float m0 = textureLod(tT, vec3(vP.xz * .07 + .2, 0.), 3.6).a; al = mix(al, vec3(dot(al, vec3(.33))) * vec3(.62, 1.10, .42), .30) * (.60 + .42 * m0); float hz = vn(vP.xz * .23) * .6 + vn(vP.xz * .07 + 5.) * .4; al *= mix(vec3(.72, .94, 1.04), vec3(1.20, 1.05, .74), smoothstep(.28, .72, hz)); }
  if (lay == 1.) { float fr1 = 1. - smoothstep(12., 30., dv); { vec3 av = textureLod(tT, vec3(.5, .5, 1.), 8.).rgb; av = av * av * (av * .305306011 + .682171111) * vC.rgb; al = mix(al, av, .58); } /* 大片发糊的云斑收掉大半 */
    if (fr1 > .01) { vec2 p1 = vP.xz; vec2 lo = vec2(.62, -.78); float b0 = vn(p1 * vec2(1.2, 1.5) + 7.), b1 = vn((p1 + lo * .12) * vec2(1.2, 1.5) + 7.); al *= clamp(1. + (b1 - b0) * 2.0 * fr1, .78, 1.22) * mix(1., mix(.84, 1.08, smoothstep(.30, .62, b0)), fr1); float f2 = 1. - smoothstep(6., 15., dv); if (f2 > .01) { vec4 k1 = grit(p1 * 4.1 + 11., .30, .47), k2 = grit(p1.yx * 8.7 + 2., .22, .47); al *= mix(1., k1.z > .01 ? clamp(1.02 + dot(k1.xy, lo) * .42, .62, 1.42) : 1. - .30 * k1.w, f2 * .85) * mix(1., k2.z > .01 ? clamp(1.02 + dot(k2.yx, lo) * .34, .68, 1.34) : 1. - .22 * k2.w, (1. - smoothstep(4., 9., dv)) * .8); } } /* 压实的泥：一颗颗小土块、一个个浅坑，一边受光一边背光 */
    float c1 = vn(vP.xz * 5.3) * .5 + vn(vP.zx * 13.) * .3 + vn(vP.xz * 31.) * .2, cr = smoothstep(.055, .0, abs(vn(vP.xz * 2.7 + 9.) - .5)) * smoothstep(.35, .7, vn(vP.zx * .9 + 3.)); al *= mix(1.42, 1.06, uGold) * mix(1., (.66 + .68 * c1) * (1. - .30 * cr), 1. - smoothstep(9., 24., dv)); h += (c1 - .5) * .8 * dk - cr * .35 * dk; float in1 = smoothstep(.45, .85, A == 1. ? 1. : wB), dm = 1. - smoothstep(16., 34., dv), big = textureLod(tT, vec3(vP.xz * .031 + .3, 1.), 3.6).a, mid = textureLod(tT, vec3(vP.zx * .11 + .7, 1.), 3.).a, wet = smoothstep(.50, .60, big + (mid - .5) * .35); al *= mix(1., mix(1.08, .84, wet) * (.82 + .36 * mid), in1 * dm);
    if (dm > .01) { vec4 g = grit(vP.xz * 2.6 + 3.3, .66, .36); float gk = g.z * dm * in1; al = mix(al * (1. - .42 * g.w * (1. - g.z) * dm * in1), vec3(.235, .215, .19) * g.w * (.80 + .5 * h) * clamp(1.05 + dot(g.xy, vec2(.62, -.78)) * .75, .45, 1.6), gk * .94); N = normalize(N + vec3(g.x, 0., g.y) * gk * .62); }
    if (dk > .01) { vec4 g = grit(vP.xz * 7., .66, .36); float gk = g.z * dk * in1; al = mix(al * (1. - .25 * g.w * (1. - g.z) * dk * in1), vec3(.17, .155, .14) * g.w * 1.5 * clamp(1.05 + dot(g.xy, vec2(.62, -.78)) * .8, .45, 1.6), gk * .88); N = normalize(N + vec3(g.x, 0., g.y) * gk * .75); } }
  if (lay == 6.) { float g1 = vn(vP.xz * 1.1) * .6 + vn(vP.xz * 3.1) * .4, g2 = vn(vP.xz * 34.) * .5 + vn(vP.zx * 71.) * .5; float d0 = vn(vP.xz * vec2(.55, .95)), dx = vn(vP.xz * vec2(.55, .95) + vec2(.12, .10)) - d0; al = mix(al, vec3(.80, .845, .92) * vC.rgb, .82) * (.95 + .10 * g1 + (g2 - .5) * .12 * dk) * clamp(1. + dx * 2.6, .78, 1.12); al = mix(al, al * vec3(.86, .93, 1.08), smoothstep(.55, .2, d0) * .7); h = .5 + (g1 - .5) * .9 + (g2 - .5) * .10 * dk; }
  if (A == 6. && lay == 6. && dv < 26. && vP.z < -30. && vP.x < -8.) { /* 雪岛上的脚印：几串，一左一右，脚跟深、边上挤起一圈亮雪 */
    float ft = 0., rm = 0., sl4 = 0.; for (int i = 0; i < 4; i++) { vec4 s4 = i == 0 ? vec4(-17.0, -42.9, -20.6, -46.9) : i == 1 ? vec4(-23.6, -43.2, -21.6, -46.6) : i == 2 ? vec4(-18.4, -44.2, -15.2, -47.2) : vec4(-25.6, -45.0, -22.8, -44.0); vec2 d4 = s4.zw - s4.xy; float L4 = length(d4); d4 /= L4; vec2 q4 = vP.xz - s4.xy; float u4 = dot(q4, d4), v4 = dot(q4, vec2(-d4.y, d4.x)) + .10 * sin(u4 * 1.7 + float(i) * 2.); if (u4 < 0. || u4 > L4 || abs(v4) > .4) continue; float k4 = floor(u4 / .36), sd = mod(k4, 2.) < .5 ? -1. : 1.; vec2 e4 = vec2((fract(u4 / .36) - .5) * .36, v4 - sd * .080); float r4 = min(length(e4 * vec2(1. / .080, 1. / .046)), length((e4 + vec2(.070, 0.)) * vec2(1. / .046, 1. / .040))); ft = max(ft, smoothstep(1.10, .80, r4)); sl4 += smoothstep(1.15, .9, r4) * dot(e4.x * d4 + e4.y * vec2(-d4.y, d4.x), vec2(.62, -.78)) * 9.; rm = max(rm, smoothstep(1.75, 1.25, r4) * smoothstep(1.0, 1.25, r4)); }
    al *= mix(vec3(1.), vec3(.58, .69, .90), ft * .78) * clamp(1. + sl4 * .55, .72, 1.35) * (1. + .15 * rm); h += rm * .5 - ft * 1.2; }
  if (A == 6. && B == 1.) { float sl = wB * smoothstep(.66, .26, vBn) * smoothstep(.34, .60, vn(vP.xz * 8.3) * .55 + vn(vP.zx * 21.) * .45); al = mix(al, vec3(.46, .51, .61) * vC.rgb, sl * .72); /* 雪化到泥里的薄边 */ h += smoothstep(.62, .12, wB) * 3.2; al *= 1. + .10 * smoothstep(.02, .20, wB) * smoothstep(.55, .30, wB); al *= 1. - .34 * smoothstep(.45, .75, wB) * smoothstep(1., .8, wB); }
  if (lay == 6. && dk > .01) { float sp = h12(floor(vP.xz * 120.)); al *= 1. + step(.988, sp) * smoothstep(.55, 1., sin(sp * 9000. + dot(V, vec3(31., 17., 23.)))) * dk * .8; }
#endif
  if (near > .01) N = bump(N, h, .035 * near);
#endif
#if !defined(RECV) && !defined(LEAF)
  if (F > .5 && A == 0. && w0 < .5) { float m0 = vn(vP.xz * .10), m1 = vn(vP.xz * .37 + 4.), m2 = vn(vP.xz * vec2(1.7, 2.3)); vec3 av = textureLod(tT, vec3(.5, .5, 0.), 8.).rgb; av = av * av * (av * .305306011 + .682171111) * vC.rgb; al = mix(al, av, .55) * mix(vec3(.72, .92, .86), vec3(1.20, 1.06, .74), smoothstep(.28, .72, m0 * .6 + m1 * .4)) * (.88 + .24 * m2); }
#endif
  float lampK = vGk, sh = 1.; vec4 LT = vL; if (A == 10.) LT.y *= .30;
#ifdef TREE
  gl = 0.; LT.z *= mix(1., vC.a, uDown); LT.x *= mix(1., .62 + .38 * vC.a, uDown);
#endif
#ifdef RECV
  sh = shade7(); for (int i = 0; i < 8; i++) { vec3 q = vW - uFeet[i].xyz; float d2 = dot(q.xz, q.xz), o = exp(-d2 * 8.) * .42 * smoothstep(.5, .0, abs(q.y)); al *= 1. - o; }
  for (int i = 0; i < 16; i++) { vec3 q = vW - uSole[i].xyz; if (abs(q.x) + abs(q.z) < .55 && abs(q.y) < .4) { float cs = cos(uSole[i].w), sn = sin(uSole[i].w), u = q.x * cs - q.z * sn, v = q.x * sn + q.z * cs; float ft = smoothstep(.17, .03, -q.y); al *= (1. - .50 * exp(-(u * u * 24. + v * v * 10.)) * ft) * (1. - .72 * exp(-(u * u * 74. + v * v * 27.)) * ft); } } LT.x *= mix(mix(.54, .82, uGold), 1., sh);
#endif
  if (F < 1.5 && vP.z < 32. && vP.x < 290.) { float un = smoothstep(-.35, -2.6, vP.y); LT.x = mix(LT.x, LT.x * .62 + .40, un); al *= mix(vec3(1.), mix(vec3(.88, .96, 1.08), vec3(1.26, 1.10, .88), smoothstep(.30, .70, vn(vec2(vP.x * .31 + vP.z * .27, vP.y * .55)))) * 1.18, un); }
  LT.x = max(LT.x, .34 * uGold);
  float ng = max(dot(normalize(vN), uL), .22), S = LT.z * mix(1., clamp(dot(N, uL) / ng, .25, 1.7), .8) * sh;
  #ifdef LEAF
  if (F == 8.) LT.x = LT.x * .80 + .16;
  if (F == 9.) { LT.x = LT.x * .62 + .42; al *= vec3(1.14, .97, .94); }
#endif
  vec3 c = mix(uGnd, uSky, N.y * .5 + .5) * LT.x + uSun * S + uLamp * pow(max(LT.y, 0.), .82) * lampK;
#ifdef LEAF
  c += uSun * (LT.z * sh * .45 + .05) * pow(max(dot(-V, uL), 0.), 2.);
#endif
  { vec3 q = uMe.xyz - vW; float d2 = dot(q, q); c += mix(uLamp, vec3(1.35), .35) * uMe.w * exp(-d2 * .17) * (.45 + .55 * max(dot(N, q) / sqrt(d2 + .01), 0.)); }
#ifdef LEAF
  if (F == 9.) c = mix(c, vec3(dot(c, vec3(.30, .55, .15))) * vec3(1.10, 1., 1.02), .58 * (1. - .6 * uGold)) * mix(1.30, 1., uGold);
#endif
  c *= al; float fr = pow(clamp(1. - dot(N, V), 0., 1.), 4.);
#ifdef LEAF
  fr *= mix(1., .22, uGold);
#endif
  c += mix(uSky, uSun * .5, step(1., uRim) * .6) * fr * uRim * (vP.x > 290. ? 0. : 1.) * LT.x * (.35 + gl * .8) * (1. - .9 * smoothstep(.45, .92, N.y));
  if (gl > .02) { vec3 H = normalize(V + uL); c += uSun * sh * LT.z * gl * pow(max(dot(N, H), 0.), 48.) * 1.2; c += uLamp * al * pow(max(LT.y, 0.), .82) * lampK * gl * 7. * pow(max(dot(N, normalize(V + vec3(0., .55, .35))), 0.), 22.); }
  if (A == 9. && F < 1.5) { vec3 R = reflect(-V, N); float up = smoothstep(-.35, .75, R.y), ln = exp(-pow((R.y - .10) * 4.2, 2.)), l2 = pow(max(LT.y, 0.), .82) * lampK, fm = .30 + .70 * pow(1. - max(dot(N, V), 0.), 2.5); vec3 env = mix(uGnd * .5, uSky * 1.1, up) * LT.x + uSun * S * .5 + (uLamp * .9 + .25) * l2 * (.25 + .95 * up); env += (uSky * LT.x * .9 + (uLamp * .7 + .5) * l2 * 1.3) * ln; vec3 tn = al / max(max(al.r, max(al.g, al.b)), .02); c = c * .58 + env * mix(tn, vec3(1.), .30 + .4 * fm) * fm * (.42 + .5 * gl); }
  if (F == 2.) c = vC.rgb * uLamp * (.010 + 1.40 * lampK * mix(.38, 1., smoothstep(.7, 3.2, length(cameraPosition - vW)))) * (.34 + .66 * max(dot(N, V), 0.)) * (.84 - .40 * N.y) + al * (uSky * vL.x + uSun * vL.z) * .16;
  if (F == 8.) { float g = uGold; vec3 y = al * vec3(2.9, 1.80, .55); c = mix(c, y * (LT.x * .85 + LT.z * .95 + .04) * 1.42, g * .62); }
  if (F == 16.) c = al * 2.2;
  if (!(c.r + c.g + c.b < 1e4)) c = uFog;
  c = fogged(c, vW);
#ifdef RECV
  if (uMist > .01) { float rd = A == 1. ? 1. : B == 1. ? smoothstep(.30, .75, vBn) : 0.; c = mix(c, uFogM * vec3(.98, .90, .80) + uLamp * .03, rd * uMist * .34 * smoothstep(4., 14., dv) * (1. - smoothstep(18., 34., dv))); } /* 雾里远处的路面比两旁亮一点，看得出往哪走；每条岔路都一样 */
#endif
  gl_FragColor = vec4(c, cover);
}`;
export function mat7(U: Uni, o: { leaf?: boolean; inst?: boolean; recv?: boolean; tree?: boolean; sway?: number } = {}) {
  const defines: Record<string, any> = {}; if (o.leaf) { defines.LEAF = 1; defines.SWAY = (o.sway ?? 0.02).toFixed(4); } if (o.inst) defines.INST = 1; if (o.recv) defines.RECV = 1; if (o.tree) defines.TREE = 1;
  return new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U }, defines, vertexShader: VERT, fragmentShader: FRAG, lights: true, side: o.leaf ? THREE.DoubleSide : THREE.FrontSide, alphaToCoverage: !!o.leaf });
}

/** 从高处看的小河：岸边一圈清楚的水花，中间一道道水纹往下流，越往中间越深。aU = (横着 -1..1, 顺水多少米)；横着 2..3 是石头脚下的水圈 */
export function river7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'attribute vec2 aU; varying vec3 vW; varying vec2 vU; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vU = aU; gl_Position = projectionMatrix * viewMatrix * w; if (aU.x > 1.5) gl_Position.z -= gl_Position.w * .00003; }', fragmentShader: `
uniform vec3 uSky, uSun, uHor, uMid; uniform float uT; varying vec3 vW; varying vec2 vU; ${FOG} ${NOISE}
void main() {
  vec3 V = normalize(cameraPosition - vW); float ring = step(1.5, vU.x), s = vU.y - uT * .9, x = vU.x * 3.8;
  float n1 = vn(vec2(x * 1.9, s * .55)), n2 = vn(vec2(x * 4.6 + 3., s * 1.5)), n3 = vn(vec2(x * 9., s * 3.1 + 7.));
  float e = 1. - abs(vU.x), wob = (vn(vec2(vU.y * .9, 3.)) - .5) * .10 + (n3 - .5) * .07;
  float dep = smoothstep(.02, .62, e + (n1 - .5) * .10);
  vec3 c = mix(vec3(.30, .66, .62), vec3(.075, .40, .55), dep); c = mix(c, vec3(.035, .24, .43), smoothstep(.55, 1., e) * .8); c *= .86 + .34 * n2;
  float shore = smoothstep(.075, .045, e + wob) + .75 * smoothstep(.022, .0, abs(e + wob * 1.5 - .16)) * smoothstep(.35, .6, n1);
  float streak = smoothstep(.73, .82, n2 * .55 + n3 * .45) * .6 * smoothstep(.10, .3, e) * smoothstep(.50, .72, vn(vec2(x * .5 + 9., s * .20)));
  float f = clamp(max(shore, streak), 0., 1.);
  if (ring > .5) { float k = 3. - vU.x; f = smoothstep(.42, .60, k * .9 + (vn(vW.xz * 1.6 + uT * .15) - .5) * .7 + .10 * sin(uT * 1.6 + vU.y)); if (f < .5) discard; }
  vec3 N = normalize(vec3((n2 - .5) * .5, 1., (n3 - .5) * .5)); float fr = pow(1. - max(dot(N, V), 0.), 3.), gl = pow(max(dot(reflect(-V, N), uL), 0.), 60.);
  vec3 L = uSky * .72 + uSun * .34; c = mix(c * L * 1.25, mix(uHor, uMid, .5) * .9, fr * .55) + uSun * gl * .8; c = mix(c, vec3(.93, .97, .98) * (uSky * .62 + uSun * .30), f * .92);
  gl_FragColor = vec4(fogged(c, vW), 1.);
}` });
}
/** 天空：渐变、星星、月亮（或太阳）、极光、几层薄云 */
export function sky7(U: Uni) {
  const m = new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, depthTest: true, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `
uniform vec3 uZen, uMid, uHor, uLow, uSun, uL, uCl, uClD, uFog, uFogM; uniform vec4 uSkyK; uniform float uT, uMist; varying vec3 vD;
#define uSkyClr (1. - clamp(uMist * 2., 0., 1.))
 ${NOISE}
void main() {
  vec3 d = normalize(vD); float y = d.y; vec3 c = mix(uHor, uMid, smoothstep(-.02, .24, y)); c = mix(c, uZen, smoothstep(.10, .85, y)); c = mix(c, uLow, smoothstep(.02, -.22, y)); float md = max(dot(d, uL), 0.);
  { float az = max(dot(normalize(d.xz + 1e-5), normalize(uL.xz)), 0.); c += mix(vec3(.30, .15, .10), vec3(.34, .22, .10), uSkyK.w) * exp(-abs(y) * 10.) * (.25 + .75 * az * az) * step(.01, uSkyK.x + uSkyK.w) * uSkyClr; }
  { float dy = smoothstep(.6, 1., uSkyK.w); c += uSun * (.16 * pow(md, 6.) + .22 * pow(md, 40.)) * (.35 + .65 * min(uSkyK.z, 1.4)) * (1. - .85 * dy); c = mix(c, vec3(1.02, .80, .50), clamp(.42 * pow(md, 5.) + .45 * pow(md, 36.), 0., .9) * dy); }
  if (uSkyK.x > .01 && y > 0.) { vec3 a = abs(d); vec2 q = a.y > .5 ? d.xz / a.y : a.x > a.z ? d.zy / a.x : d.xy / a.z; q = q * 60.; vec2 i = floor(q); float r = h21(i); vec2 o = vec2(h21(i + 3.), h21(i + 9.)) * .7 + .15; float s = smoothstep(.09 * (.4 + r), 0., length(fract(q) - o)) * step(.80, r); float tw = .65 + .35 * sin(uT * (1. + 3. * h21(i + 5.)) + r * 40.); vec3 sc = mix(vec3(.7, .85, 1.), vec3(1., .88, .7), h21(i + 7.)); c += sc * s * tw * uSkyK.x * smoothstep(.02, .3, y) * (.5 + 2.2 * pow(h21(i + 11.), 6.)); float mw = exp(-pow((d.x * .72 + d.z * .28 + d.y * .35 - .12) * 3.4, 2.)); c += vec3(.16, .2, .34) * mw * (fb(vec2(d.x * 7. + d.y * 3., d.z * 7. - d.y * 2.) + 3.) - .25) * uSkyK.x * smoothstep(.05, .45, y); }
  if (uSkyK.y > .01 && y > .02) for (int k = 0; k < 3; k++) { float f = float(k); vec2 g = d.xz / (y + .22); float w = g.y + 1.15 + f * .62 + .42 * sin(g.x * 1.25 + f * 2.1 + uT * .05) + .20 * sin(g.x * 3.1 - uT * .08 + f); float up = -w; float fold = .30 + .55 * vn(vec2(g.x * 9. + f * 7. + sin(w * 3.) * .6, uT * .22)) + .30 * vn(vec2(g.x * 26. + f * 3., uT * .3 + 9.)); float band = smoothstep(-.16, .14, up) * exp(-max(up, 0.) * (3.4 - f * .5)); float e = smoothstep(2.6, .5, abs(g.x - .1 + f * .3)); vec3 ac = mix(vec3(.12, .95, .55), vec3(.30, .42, 1.), clamp(up * 1.5, 0., 1.)); ac = mix(ac, vec3(.75, .28, .85), clamp(up * 1.3 - .75, 0., 1.)); c += ac * band * fold * e * (.50 - f * .11) * uSkyK.y * smoothstep(.02, .16, y); }
  float disc = smoothstep(.99905, .99935, dot(d, uL)); if (uSkyK.w < .25) { vec3 u = normalize(cross(uL, vec3(0., 1., 0.))), v = cross(u, uL); vec2 mp = vec2(dot(d, u), dot(d, v)) * 27.; float cr = vn(mp * 2.2 + 4.) * .5 + vn(mp * 5. + 9.) * .25; c = mix(c, vec3(1.35, 1.42, 1.55) * (1.12 - .42 * cr), disc * min(uSkyK.z, 1.)); } else c += uSun * disc * 1.6;
  { vec2 g = d.xz / (abs(y) + .16); float n = fb(g * vec2(.9, 2.1) + vec2(uT * .004, 0.)); float m2 = smoothstep(.52, .78, n) * smoothstep(.03, .2, y) * smoothstep(.95, .35, y) * .55; c = mix(c, mix(uClD, uCl, .35 + .65 * pow(md, 2.)), m2 * (.35 + .4 * uSkyK.w) * uSkyClr); }
  gl_FragColor = vec4(c, 1.);
}` }); const o = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m); o.frustumCulled = false; o.renderOrder = 5; return o;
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
export function pit7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'varying vec3 vW; varying vec2 vU; void main(){ vU = uv * 2. - 1.; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSky, uO; uniform float uT; varying vec3 vW; varying vec2 vU; ${NOISE}
void main() { float d = length(vU), dn = clamp((uO.y - vW.y) / 4., 0., 1.), n = fb(vW.xz * .55 + vec2(uT * .05 + vW.y * 3., -uT * .035)); float a = smoothstep(1., .35, d) * smoothstep(.22, .78, n + .12) * (.16 + .34 * dn); vec3 c = mix(uSky * .75, vec3(.20, .62, .95), .55) * (.55 + 1.15 * dn * smoothstep(1., .0, d)); gl_FragColor = vec4(c, a); }` });
}
export function shaft7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec3 vW, vN; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.); vW = w.xyz; mat3 m = mat3(instanceMatrix); vN = normalize(m * (normal / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])))); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `
uniform vec3 uSun; uniform vec4 uSkyK; uniform float uT; varying vec3 vW, vN; varying vec2 vU; ${NOISE}
void main() { vec3 V = normalize(cameraPosition - vW); float nv = abs(dot(normalize(vN), V)), a = pow(nv, 3.4) * smoothstep(.02, .62, vU.y) * smoothstep(1., .72, vU.y) * smoothstep(1., 5., length(cameraPosition - vW)) * (.6 + .5 * vn(vec2(vU.x * 7., uT * .15))); gl_FragColor = vec4(mix(uSun, vec3(2.3, 1.75, 1.0), .5) * a * smoothstep(.95, .45, vU.y) * .040 * uSkyK.w, 1.); }` });
}

/** 云海：一层小团云平铺到天边。贴图里存好了高低、受光、透气。近处沿着视线一步步走进云里，边上是软的；远处直接铺，越远叠上越大的起伏，一直到天边 */
export const SEA_TOP = -25, SEA_H = 8.2;
const SEAFN = `
uniform sampler2D tS; const float TOP = ${SEA_TOP.toFixed(1)}, HH = ${SEA_H.toFixed(1)}, S1 = 1. / 150., S2 = 1. / 391.;
vec2 seaDrift(float t) { return vec2(t * .35, t * .12); }`;
export function sea7(U: Uni, steps: number) {
  const m = new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `
uniform vec3 uCl, uClD, uHor, uMid, uZen, uSun, uFog, uL, uO; uniform vec4 uSkyK; uniform vec2 uFog2; uniform float uT; varying vec3 vD; ${SEAFN}
vec2 gx, gy;
vec3 tapL(vec2 q, float l) { vec3 a = textureLod(tS, q * S1, l).rgb, b = textureLod(tS, q * S2 + vec2(.37, .61), l - 1.38).rgb; return vec3(clamp(a.r * (.34 + .92 * b.r), 0., 1.), a.g * .74 + b.g * .26, a.b * .72 + b.b * .28); }
vec3 tap(vec2 q) { vec3 a = textureGrad(tS, q * S1, gx * S1, gy * S1).rgb, b = textureGrad(tS, q * S2 + vec2(.37, .61), gx * S2, gy * S2).rgb; return vec3(clamp(a.r * (.34 + .92 * b.r), 0., 1.), a.g * .74 + b.g * .26, a.b * .72 + b.b * .28); }
vec3 far3(vec2 q, float s, vec2 o) { return textureGrad(tS, q * s + o, gx * s, gy * s).rgb; }
void main() {
  vec3 d = normalize(vD); if (d.y > -.0004) discard; vec3 o = cameraPosition - uO; float t0 = max((TOP - o.y) / d.y, 0.), t1 = (TOP - HH - o.y) / d.y; vec2 dr = seaDrift(uT);
  vec2 pm = o.xz + d.xz * ((TOP - HH * .45 - o.y) / d.y) + dr; gx = dFdx(pm); gy = dFdy(pm); float gl = max(length(gx), length(gy)); if (gl > 900.) { gx *= 900. / gl; gy *= 900. / gl; }
  float glow = pow(max(dot(normalize(d.xz + 1e-5), normalize(uL.xz)), 0.), 2.5), wf = smoothstep(${steps > 20 ? '290., 520.' : '140., 300.'}, t0), dist = t0 + 20.;
  vec3 lit = uCl * 1.08 + uSun * .05 + uCl * vec3(.10, .035, -.02) * glow, shd = mix(uClD, uCl, .16), deep = mix(uClD, uMid, .40) * .70, C = vec3(0.);
  if (wf < 1.) {
    float ts = t0 + (t1 - t0) * .16, seg = min(t1 - ts, 150.), dt = seg / float(${steps}), jit = (mod(floor(gl_FragCoord.x), 2.) * 2. + mod(floor(gl_FragCoord.x) + floor(gl_FragCoord.y), 2.)) * .25 + .125 * fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy * .5), vec2(.06711056, .00583715)))), A = 0., pa = max(length(dFdx(d)), length(dFdy(d)));
    for (int i = 0; i < ${steps}; i++) { float t = ts + (float(i) + jit) * dt; vec3 p = o + d * t; float y = (p.y - TOP) / HH + 1.; vec3 q = tapL(p.xz + dr, log2(max(t * pa * 1.2, dt * .22) * 6.827)); float e = q.r - y; if (e > -.05) { float dn = clamp((e + .05) * 6., 0., 1.), al = 1. - exp(-dn * dn * dt * .62); float L = q.g * mix(1., .40, clamp(e * 3., 0., 1.)), k = clamp(L * 1.20 - .10, 0., 1.); vec3 c = mix(shd, lit, k * (.34 + .66 * smoothstep(.10, .62, y))); c *= .76 + .28 * q.b; c = mix(c, deep * 1.25, (1. - smoothstep(.0, .44, y)) * .8); C += c * al * (1. - A); A += al * (1. - A); if (A > .985) break; } }
    C += mix(deep, uMid * .82, .2) * (1. - A); C += (.5 - mod(floor(gl_FragCoord.x), 2.)) * dFdx(C); C += (.5 - mod(floor(gl_FragCoord.y), 2.)) * dFdy(C);
  }
  if (wf > 0.) { vec3 q = tap(pm), q3 = far3(pm, 1. / 1130., vec2(.13, .71)), q4 = far3(pm, 1. / 3900., vec2(.53, .27)); float w3 = smoothstep(200., 700., t0), w4 = smoothstep(700., 2200., t0), h = q.r + (q3.r - .42) * .48 * w3 + (q4.r - .42) * .42 * w4, L = q.g * .80 + mix(.12, q3.g * .20, w3); L = mix(L, L * .72 + q4.g * .26, w4);
    vec3 c = mix(shd, lit, clamp(L * 1.45 - .16, 0., 1.) * (.42 + .58 * smoothstep(.16, .50, h))); c = mix(c, deep * 1.25, (1. - smoothstep(.04, .36, h)) * .85); C = mix(C, c, wf); }
  float fr = 1. - exp(-max(dist - 90., 0.) / 1500.); vec3 band = mix(mix(lit, shd, .30), uHor, .42); C = mix(C, band, fr * .62); C = mix(C, mix(band, uHor, .5), smoothstep(-.012, -.0004, d.y) * .5);
  C = mix(C, uFog, smoothstep(60., 20., uFog2.y)); gl_FragColor = vec4(C, 1.);
}` }); const o = new THREE.Mesh(new THREE.SphereGeometry(10, 64, 48), m); o.frustumCulled = false; o.renderOrder = 6; o.name = 'c7a_sea'; return o;
}
/** 远处的石峰立牌：颜色、受光都算好在图里，这里按天色上光、按远近化进天边，山脚埋进云里，腰上飘几条云带。灯塔平时只有窗户亮，片尾说「灯塔亮了」时灯才亮、光柱慢慢转（uFar.x）；雪山那时照上金光（uFar.y） */
export function peak7(U: Uni) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'attribute vec2 aQ, aH; attribute vec4 aK; varying vec2 vU, vQ, vH; varying vec4 vK; varying vec3 vW; void main(){ vU = uv; vQ = aQ; vK = aK; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vH = aH; vec4 p = projectionMatrix * viewMatrix * w; p.z = min(p.z, p.w * .99998); gl_Position = p; }', fragmentShader: `
uniform sampler2D tP, tQ; uniform vec3 uSky, uSun, uCl, uClD, uHor, uMid, uFog, uL, uO; uniform vec4 uSkyK; uniform vec2 uFog2, uFar; uniform float uT, uCloudY; varying vec2 vU, vQ, vH; varying vec4 vK; varying vec3 vW; uniform float uTop; ${SEAFN}
void main() {
  vec4 a = texture2D(tP, vU), q = texture2D(tQ, vU); vec3 v = normalize(vW - cameraPosition); float y = vW.y - uO.y - uCloudY - 24., hz = vK.x, sd = vK.y, sc = vK.z, lx = (vQ.x - .5) * vK.w, u = vQ.x * vK.w; vec3 al = a.rgb * a.rgb; float ld = step(-10., uCloudY) * uSkyK.x; al = max(mix(vec3(dot(al, vec3(.3, .5, .2))) * mix(vec3(1.), vec3(.80, .94, 1.22), ld), al, mix(1.28, .30, ld)), 0.);
  float glow = pow(max(dot(normalize(v.xz), normalize(uL.xz)), 0.), 2.5); vec3 lit = uCl * 1.08 + uSun * .05 + uCl * vec3(.10, .035, -.02) * glow;
  vec3 amb = mix(mix(uClD, uCl, .55) * .62, uSky * .95, q.z), c = al * (amb * q.y * 1.25 + uSun * q.x * 2.2 / (1. + .55 * max(uSun.r - .5, 0.)));
  vec3 air = mix(uHor, uMid, smoothstep(-.02, .24, v.y)) * vec3(.70, .77, .90); c = mix(c, air, hz);
  float n1 = texture2D(tS, vec2(u / 95. + sd, sd * 3.7 + uT * .0016), 3.2).r, n2 = texture2D(tS, vec2(u / 210. - uT * .0030 + sd * 5.1, y / 62. + sd), 1.5).r, n3 = texture2D(tS, vec2(u / 74. - uT * .0052 + sd * 2.3, y / 25. - sd), 1.).r;
  float foot = y - (TOP - 5. + 7.5 * n1) , fade = smoothstep(0., mix(3.5, 46., uTop), foot), veil = exp(-max(foot, 0.) / (13. + 11. * n2));
  float edge = smoothstep(0., .16, vQ.x) * smoothstep(1., .84, vQ.x), band = 0.; for (int i = 0; i < 2; i++) { float yb = TOP + (15. + 25. * float(i) + 9. * sin(sd * 40. + float(i) * 2.)) * sc + (n2 - .45) * 22. * sc, th = (5. - 1.5 * float(i)) * sc; band = max(band, exp(-pow((y - yb) / th, 2.)) * smoothstep(.34, .66, n2 * .50 + n3 * .50 + .08 * sin(uT * .05 + sd * 9.)) * (.66 - .16 * float(i))); } band *= edge;
  vec3 cl = mix(mix(uClD, lit, .80), air * 1.25, hz * .35); c = mix(c, cl, clamp(veil * .92, 0., 1.)); float top = smoothstep(.62, .9, a.a); c += vec3(2.6, 1.75, .80) * (min(a.a, .45) * (1. - top) * 1.2 + top * uFar.x) * (1. - .4 * hz); if (vH.y < -1500.) c += (al * vec3(1.0, .74, .46) * (.25 + .75 * q.x) - c * .10) * .75 * uFar.y * (1. - .5 * hz);
  float A = q.a * fade, B = band * fade * .8, al2 = A + B * (1. - A); vec3 rgb = (mix(c, cl, B) * A + cl * B * (1. - A)) / max(al2, 1e-3);
  if (vH.y > -900.) { vec2 h = vec2(lx, y - vH.y + uCloudY + 24.); h.x -= vH.x; float ang = uT * .45, cx = cos(ang), l = length(h); float gl = exp(-l * l / 9.) * .40 + exp(-l / 7.) * .16 + pow(max(sin(ang), 0.), 40.) * exp(-l / 6.) * .8; float bm = 0.; for (int i = 0; i < 2; i++) { float sx = i == 0 ? cx : -cx, d = h.x * sign(sx), L = 39. * abs(sx) + 1., k = clamp(1. - d / L, 0., 1.); bm += step(0., d) * exp(-pow(h.y / (.5 + .085 * d), 2.)) * k * k * (i == 0 ? .30 : .12); } float g = (gl + bm) * edge * smoothstep(1., .93, vQ.y); vec3 gc = mix(vec3(1.35, 1.16, .80), vec3(2.2, 1.75, .95), uSkyK.w); float ga = clamp(g * (1. + 1.1 * uSkyK.w), 0., 1.) * uFar.x; rgb = (rgb * al2 * (1. - ga * .5) + gc * ga) / max(al2 * (1. - ga * .5) + ga, 1e-3); al2 = al2 + ga * (1. - al2); }
  al2 *= smoothstep(34., 70., uFog2.y); if (al2 < .004) discard; gl_FragColor = vec4(rgb, al2);
}` });
}
/** 立牌怎么摆：[第几组, 从场景中间往外看的方向（度，0 = z 正方向，90 = x 正方向）, 多远, 放大, 左右翻, 化进天边多少]。平时镜头朝 180 度，天上那一片留空，只放矮的、远的，好看见云海一直到天边；月亮那边（300 度上下）也空着 */
type Peak7 = [number, number, number, number, number, number];
/** peak7.py 里算好的几组，顺序要一样：L 灯塔、S 雪山、K0…K7 远处专用的八组、M 中景一组、H 矮石头。同一个方向看出去，不会有两组一样的 */
const [A, B, C2, D, E, F, G, L, S, K0, K1, K2, K3, K4, K5, K6, K7, M, H] = Array.from({ length: 19 }, (_, i) => i);
export const PEAKS_SKY: Peak7[] = [
  [A, 121, 385, 1, 1, .30], [B, 250, 350, 1, 1, .30], [C2, 72, 330, 1, 1, .28], [D, 350, 360, 1, 1, .32], [F, 270, 440, 1, 1, .40], [G, 99, 420, 1, -1, .36], [H, 90, 240, .9, -1, .22], [L, 18, 285, 1.1, 1, .26], [H, 41, 300, 1, 1, .22],
  [K5, 139, 560, .85, -1, .40], [M, 208, 660, 1, 1, .50], [E, 221, 560, .9, 1, .44], [K0, 152, 860, 1.1, 1, .58], [K1, 164, 1020, 1, 1, .64], [K2, 193, 1300, 1.1, 1, .72], [K3, 176, 1700, 1.25, 1, .80],
  [K4, 55, 900, 1.25, 1, .62], [K5, 3, 950, 1.35, 1, .66], [K6, 328, 1000, 1.3, 1, .70], [K7, 238, 1050, 1.25, 1, .66], [K6, 106, 980, 1.2, -1, .66],
], PEAKS_LAND: Peak7[] = [   // 片尾从高处看过去（朝 175 度上下）：左边石峰，中间第六章的雪山，右边灯塔
  [A, 192, 370, .95, 1, .40], [L, 159, 335, .9, 1, .30], [S, 177, 820, 1.5, 1, .46], [C2, 209, 430, 1, -1, .44], [B, 141, 380, 1.1, -1, .42], [D, 246, 420, 1.05, 1, .46], [M, 20, 380, 1.05, 1, .42], [F, 346, 400, 1.1, 1, .44], [E, 326, 430, 1, -1, .46], [B, 60, 420, 1.2, 1, .46], [G, 96, 400, 1, 1, .44], [H, 118, 330, 1.2, 1, .38], [G, 268, 440, 1, -1, .48], [K0, 224, 900, 1.6, 1, .68], [K2, 336, 900, 1.7, 1, .70], [K4, 40, 900, 1.6, 1, .70],
];
/** foot：山脚的高低（云面、林子后面） */
export function peakGeo(T: Float32Array, list: Peak7[], cx: number, cz: number, foot: number) {
  const L = [...list].sort((a, b) => b[2] - a[2]), P: number[] = [], UV: number[] = [], Q: number[] = [], K: number[] = [], H: number[] = [], I: number[] = [];
  L.forEach(([k, az, dist, sc, mir, hz], j) => {
    const [u0, v0, u1, v1, hw, y0, y1, hx, hy] = T.subarray(k * 9, k * 9 + 9), a = az * Math.PI / 180, dx = Math.sin(a), dz = Math.cos(a), rx = -dz, rz = dx, w = hw * sc, up = (y: number) => foot - 6 + (y + 30) * sc, o = P.length / 3, sd = (j * .381966) % 1;
    for (const [x, y, u, v] of [[-1, up(y0), 0, v1], [1, up(y0), 1, v1], [1, up(y1), 1, v0], [-1, up(y1), 0, v0]]) { P.push(cx + dx * dist + rx * w * x, y, cz + dz * dist + rz * w * x); UV.push(u0 + (u1 - u0) * (mir > 0 ? u : 1 - u), v); Q.push(u, v === v0 ? 1 : 0); K.push(hz, sd, sc, 2 * w); H.push(hx * sc * mir, hy > 1 ? up(hy) : hy < -1 ? -2000 : -999); } I.push(o, o + 1, o + 2, o, o + 2, o + 3);
  });
  const g = new THREE.BufferGeometry(), at = (n: string, d: number[], k: number) => g.setAttribute(n, new THREE.Float32BufferAttribute(d, k)); at('position', P, 3); at('uv', UV, 2); at('aQ', Q, 2); at('aK', K, 4); at('aH', H, 2); g.setIndex(I); return g;
}
