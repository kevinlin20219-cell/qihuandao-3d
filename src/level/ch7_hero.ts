// 通用精修的石头、树、灌木、蕨（site/models/hero_v1）在第七章里的材质。第七章的光是提前烘在顶点里的（aL），和别的章不一样，
// 所以不用 hero_rock.ts、hero_leaf.ts，只用它们的贴图和颜色，算法照着那两个文件写。模型怎么放见 tools/envart/ch7/hero7.py。
// aC = (模型自带的遮蔽, 随机数／青苔／石头种类, 每棵的随机数；石头是有没有积雪, 1 = 叶子或左右反过来的石头)；aM.y = 哪张叶子贴图，aM.z = 石头转了多少。着色器一行中间不能写 //。
import * as THREE from 'three';
import { FOG, NOISE, type Uni } from './ch7_mat';
export const HERO_FILES = { tHC: 'hero_rock_c', tHN: 'hero_rock_n', tHD: 'hero_rock_d', tHL: 'hero_leaf', tHP: 'hero_pine', tHW: 'hero_low', tBk: 'hero_bark' } as const;
const VERT = (leaf: boolean) => `
attribute vec2 aU; attribute vec4 aM, aC, aL; varying vec2 vU; flat varying float vK, vG; varying float vGk; uniform float uG[32]; varying vec4 vC, vL; varying vec3 vW, vN; varying float vYaw; uniform float uT; uniform vec3 uO;
void main() {
  vU = aU; vK = aM.y; vYaw = aM.z / 255. * 6.2831853; vC = vec4(aC.rgb * 2., aC.a); vL = aL * aL * vec4(1.25, 4., 1.25, 0.); vG = aL.w * 255.; vGk = uG[int(vG + .5) & 31]; vec3 p = position;
  ${leaf ? 'if (aC.a > .5) { float s = sin(uT * 1.3 + p.x * .7 + p.z * .9) + .5 * sin(uT * 2.7 + p.x * 1.9 + p.y); p += vec3(s, .35 * s, .6 * s) * .018; }' : ''}
  vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const HEAD = `
uniform vec3 uSky, uGnd, uSun, uLamp, uO; uniform float uG[32], uGold, uT, uDown, uA2C; uniform vec4 uMe; varying vec2 vU; flat varying float vK, vG; varying float vGk; varying vec4 vC, vL; varying vec3 vW, vN; varying float vYaw;
${FOG}
${NOISE}
vec3 lit7(vec3 al, vec3 N, float ao, float soft) {
  vec4 LT = vL;
#ifdef TREE
  LT.z *= mix(1., .25, uDown); LT.x *= mix(1., .62, uDown);
#endif
  LT.x = max(LT.x, .34 * uGold); LT.x = mix(LT.x, .5 + .5 * LT.x, soft) * ao; float ng = max(dot(normalize(vN), uL), .22), S = LT.z * mix(1., clamp(dot(N, uL) / ng, .25, 1.7), .8), lk = vGk;
  vec3 c = mix(uGnd, uSky, N.y * .5 + .5) * LT.x + uSun * S + uLamp * pow(max(LT.y, 0.), .82) * lk; vec3 q = uMe.xyz - vW; float d2 = dot(q, q); c += mix(uLamp, vec3(1.35), .35) * uMe.w * exp(-d2 * .17) * (.45 + .55 * max(dot(N, q) / sqrt(d2 + .01), 0.)); return c * al; }`;
const ROCK = `
uniform sampler2D tHC, tHN, tHD; ${HEAD}
void main() {
  vec3 hn = texture2D(tHN, vU).xyz * 2. - 1.; if (vC.a > .5) hn.x = -hn.x; float cy = cos(vYaw), sy = sin(vYaw); vec3 nW = normalize(vec3(hn.x * cy + hn.z * sy, hn.y, hn.z * cy - hn.x * sy)); vec4 hc = texture2D(tHC, vU); vec3 c = hc.rgb; c = c * c * (c * .305306011 + .682171111) + c * .012522878; float vd = length(cameraPosition - vW), near = smoothstep(16., 6., vd); vec3 p = vW - uO;
  vec3 w3 = pow(abs(nW), vec3(5.)); w3 /= w3.x + w3.y + w3.z; float ds = 1. / 1.7; vec4 dx = texture2D(tHD, vec2(p.z, -p.y) * ds + .37), dy = texture2D(tHD, p.xz * ds + .71), dz = texture2D(tHD, vec2(p.x, -p.y) * ds);
  if (near > .01) { float k = 3.4, q = near * .8; vec4 fx = texture2D(tHD, vec2(p.z, -p.y) * k + .29), fy = texture2D(tHD, p.xz * k + .11), fz = texture2D(tHD, vec2(p.x, -p.y) * k + .83); dx += (fx - .5) * .6 * q; dy += (fy - .5) * .6 * q; dz += (fz - .5) * .6 * q; }
  vec4 hd = dx * w3.x + dy * w3.y + dz * w3.z; vec2 e1 = (dx.rg * 2. - 1.) * w3.x, e2 = (dy.rg * 2. - 1.) * w3.y, e3 = (dz.rg * 2. - 1.) * w3.z; vec3 dn = vec3(e3.x + e2.x, e1.y + e3.y, e1.x - e2.y);
  float snow = step(.5, vC.b), mr = hc.a + (hd.a - .5) * .80 + snow * (smoothstep(.05, .62, nW.y) * .9 - .1), mw = clamp(fwidth(mr) * .9, .035, .30), fk = smoothstep(86., 94., p.z) * step(-60., p.x) * step(p.x, 60.) * (1. - snow); mr += fk * (.10 + .20 * smoothstep(-.1, .8, nW.y) + (vn(p.xz * 2.3 + p.y * 1.7) - .5) * .30); float gk = smoothstep(.50 - mw, .50 + mw, mr); c *= mix(1., .56, fk); /* 雾林里的石头：压暗、多长青苔，不比小灯还抢眼 */ c *= 1. + (hd.b - .5); c *= mix(1., .80, smoothstep(.26, .52, mr));
  float mv = vn(p.xz * .27 + p.y * .1), t = .34 + .30 * nW.y + (hd.a - .5) * .8 + (mv - .5) * .5 + (vC.r - .8) * .35; vec3 mc = mix(vec3(.026, .056, .020), vec3(.130, .210, .040), smoothstep(-.05, .48, t)); mc = mix(mc, vec3(.300, .430, .105), smoothstep(.45, 1.05, t)); mc *= mix(vec3(1.), vec3(1.16, 1.02, .72), smoothstep(.50, .78, mv)) * mix(.55, 1., smoothstep(.50, .86, mr)); mc = mix(mc, vec3(.80, .845, .92) * (.94 + .12 * hd.a), snow);
  c *= mix(vec3(.86, .92, 1.00), vec3(1.10, 1.01, .88), smoothstep(.36, .64, vn(p.xz * .5 + p.y * .4 + 5.))); c = mix(c, vec3(.105, .094, .082), smoothstep(.52, .26, vC.r) * .75); c = mix(c * mix(.92, .70, uGold), mc, gk); vec3 N = normalize(nW + dn * mix(.66, .20, gk));
  gl_FragColor = vec4(fogged(lit7(c, N, mix(vC.r, 1., .34), .15) * mix(1., .82, fk), vW), 1.); if (!(gl_FragColor.r < 1e4)) gl_FragColor = vec4(uFog, 1.); }`;
const v = (a: number[]) => `vec3(${a.map((x) => x.toFixed(4)).join(', ')})`, pick = (L: number[][]) => `(vK < .5 ? ${v(L[0])} : vK < 1.5 ? ${v(L[1])} : vK < 2.5 ? ${v(L[2])} : ${v(L[3])})`;
/** 阔叶、针叶、蕨和圆叶灌木、灌木：暗、中、亮，和每棵、每片偏多少。前三行的数照 hero_leaf.ts */
const D = [[.052, .116, .050], [.022, .064, .042], [.030, .074, .013], [.028, .072, .014]], M = [[.074, .160, .044], [.041, .102, .046], [.068, .136, .017], [.058, .124, .016]], B = [[.120, .225, .066], [.098, .170, .044], [.128, .202, .030], [.112, .186, .030]], VARY = [[.15, .06, -.07], [.16, .06, -.10], [.16, .05, -.08], [.26, .16, .02]];
const LEAF = `
uniform sampler2D tHL, tHP, tHW, tBk; ${HEAD}
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW), p = vW - uO; float vd = length(cameraPosition - vW), vH = vC.b, cover = 1.; vec3 al; bool lf = vC.a > .5; float ao = 1.;
  vec2 d1 = dFdx(vU), d2 = dFdy(vU);
  if (lf) { vec4 tx = vK < .5 || vK > 2.5 ? textureGrad(tHL, vU, d1, d2) : vK < 1.5 ? textureGrad(tHP, vU, d1, d2) : textureGrad(tHW, vU, d1, d2); vec2 du = d1 * 1024., dv = d2 * 1024.; float mx = max(dot(du, du), dot(dv, dv)), mip = max(0., .5 * log2(mx)), ar = abs(du.x * dv.y - du.y * dv.x);
    float gz = vK < .5 ? 3.6 : vK < 1.5 ? (vU.x < .5 && vU.y < .5 ? 3.2 : 9.) : vK < 2.5 ? 7. : 5., nr = vK < 1.5 ? 2. : .5, q = tx.a * (1. + mip * .16) * smoothstep(nr + vC.g, nr * 1.8 + vC.g, vd) * smoothstep(gz, gz * .583, mx / max(ar, 1e-3));
    if (uA2C > .5) { cover = clamp((q - .42) / max(fwidth(q), .02) + .5, 0., 1.); if (cover < .06) discard; } else if (q < .42) discard;
    tx.r = clamp((tx.r - .58) * mix(1., 1.8, smoothstep(.4, 2.2, mip)) + .58, 0., 1.); tx.r = max(tx.r, .36 * smoothstep(.7, 2., mip)); float fl = 1. - smoothstep(3., 6., mip);
    float t = .33 + .17 * N.y + .20 * dot(N, uL) + (vC.r - .55) * .55 + (vC.g - .5) * .40 + ((tx.g - .5) * .34 + (tx.r - .55) * .58) * mix(.85, 1., fl), k1 = smoothstep(.14, .44, t), k2 = smoothstep(.55, 1.02, t);
    al = mix(mix(${pick(D)}, ${pick(M)}, k1), ${pick(B)}, k2); al *= 1. + ${pick(VARY)} * ((vH - .5) * 1.5 + (vC.g - .5) * .9 + (tx.g - .5) * .7 * fl); al *= mix(1., .34 + 1.10 * tx.r, .80 + .20 * fl); al += al * tx.b * .30 * fl;
    if (vK > 1.5 && vK < 2.5 && vU.x < .3125) al *= mix(vec3(.66, .84, 1.45), vec3(.98, 1., 1.), smoothstep(.45, .95, vC.r)); al *= mix(1.75, 1.35, uGold); ao = .62 + .38 * vC.r;
  } else { vec3 tb = texture2D(tBk, vU * vec2(16., 16. * mix(.72, 1.40, vH))).rgb; float bv = mix(.60, 1.12, fract(vH * 7.3)), h = mix(.56, tb.r, bv), lo = vn(p.xz * 1.1 + p.y * vec2(.45, .7));
    al = mix(vec3(.074, .053, .039), vec3(.242, .170, .114), smoothstep(.12, .95, h)); al *= .84 + .34 * lo; al *= mix(vec3(1.13, .99, .88), vec3(.90, .97, 1.03), vH); float mo = smoothstep(.56, .78, vC.g + (.5 - h) * .55 + (vn(p.xz * 3.1 + p.y * 2.3) - .5) * .8 + (vn(p.xz * 13. + p.y * 9.) - .5) * .5); al = mix(al, mix(vec3(.034, .056, .016), vec3(.112, .150, .040), h), mo * (vK < .5 ? .5 : .74)); al *= mix(.30, 1., smoothstep(.02, .42, vC.r)) * 1.5; ao = .5 + .5 * vC.r;
    vec3 q0 = dFdx(vW), q1 = dFdy(vW), a1 = cross(q1, N), a0 = cross(N, q0), tg = a1 * d1.x + a0 * d2.x, bt = a1 * d1.y + a0 * d2.y; float iv = 1. / sqrt(max(max(dot(tg, tg), dot(bt, bt)), 1e-20)); vec2 b2 = (tb.gb * 2. - 1.) * bv * mix(.35, 1., smoothstep(22., 6., vd)); N = normalize(N + (tg * b2.x + bt * b2.y) * iv); }
  vec3 c = lit7(al, N, ao, lf ? .55 : .3); if (lf) c += al * uSun * (vL.z * .45 + .05) * pow(max(dot(-V, uL), 0.), 2.); if (!(c.r + c.g + c.b < 1e4)) c = uFog; gl_FragColor = vec4(fogged(c, vW), cover); }`;
export function hero7(U: Uni, kind: 'rock' | 'leaf', tree = false) {
  const leaf = kind === 'leaf', defines: Record<string, number> = tree ? { TREE: 1 } : {}; return new THREE.ShaderMaterial({ uniforms: U, defines, vertexShader: VERT(leaf), fragmentShader: (leaf ? LEAF : ROCK), side: leaf ? THREE.DoubleSide : THREE.FrontSide, alphaToCoverage: leaf });
}
