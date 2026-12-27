// 通用精修的树叶和树皮（tools/envart/hero）。贴图 hero_leaf.webp 只存：R 明暗、G 每片叶子的随机数、B 叶脉，A 透明；颜色全在这里给。
// 叶子按大团分亮、中、暗三档：法线是叶团的大形，交界处用单片叶子打碎。顶点色：R 天光遮蔽，G 摇摆，B 随机 / 青苔，A 255=叶 0=木。
import * as THREE from 'three';
export const HERO_LEAF = 'hero_leaf', HERO_BARK = 'hero_bark', HERO_PINE = 'hero_pine', HERO_LOW = 'hero_low'; // 树皮单独一张，1 米 × 2 米，四边接得上（要设成重复铺）
type V3 = [number, number, number];
/** 一种树的颜色（线性空间）：暗、中、亮三档。秋天、夜里、樱花只换这三个数 */
export type LeafLook = { dark: V3; mid: V3; light: V3; vary: V3; wood?: [V3, V3]; /** 底光：叶团背光面和树荫里的树干提亮多少，1 = 第一章的浓荫；天光亮、调子清淡的章用大一点 */ lift?: number; /** 卡片侧到多斜才隐藏：阔叶 3.6，针叶的大枝要留到更斜 */ graze?: number; /** 枝尖嫩叶亮多少（只亮在受光面）；不写就按叶脉亮 .30 */ tip?: number; /** 离镜头多近开始藏（米）；不写 2，矮植物用 .5 */ near?: number; /** 小花的颜色（hero_low 贴图里的花那一格） */ bloom?: V3 };
export const LEAF_GREEN: LeafLook = { dark: [.052, .116, .050], mid: [.074, .160, .044], light: [.099, .197, .061], vary: [.15, .06, -.07], lift: 1.65 };
export const LEAF_AIRY: LeafLook = { dark: [.050, .128, .066], mid: [.078, .180, .064], light: [.098, .208, .062], vary: [.22, .06, -.06], lift: 1.75 }; // 第四章：清亮、偏青
export const LEAF_GOLD: LeafLook = { dark: [.290, .098, .020], mid: [.510, .190, .031], light: [.680, .325, .050], vary: [.10, .20, .0], lift: 2.0 };
export const LEAF_PINE: LeafLook = { dark: [.022, .064, .042], mid: [.041, .102, .046], light: [.098, .170, .044], vary: [.16, .06, -.10], lift: 1.5, graze: 9, tip: .22 }; // 针叶树：比阔叶深一档、偏青
export const LEAF_SHRUB: LeafLook = { ...LEAF_GREEN, dark: [.028, .072, .014], mid: [.058, .124, .016], light: [.112, .186, .030], vary: [.26, .16, .02], lift: 1.0, graze: 5, near: .5 };
export const LEAF_LOW: LeafLook = { dark: [.030, .074, .013], mid: [.068, .136, .017], light: [.128, .202, .030], vary: [.16, .05, -.08], lift: 1.0, graze: 7, near: .5, bloom: [.86, .70, .78] }; // 蕨、藤、圆叶灌木：比树嫩一点
const v = (a: V3) => `vec3(${a.map((x) => x.toFixed(4)).join(', ')})`;
export function heroLeafFrag(s: { fragmentShader: string; vertexShader: string }, o: { amb: string; foot: string; ambient: (k: string) => string; look: LeafLook }) {
  const L = o.look, K = L.lift ?? 1, W = L.wood ?? [[.074, .053, .039], [.242, .170, .114]];
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying float vH, vCS; varying vec3 vWP; ${o.amb} uniform vec3 uSun, uSunC; ${o.foot} float gBk = 0.; uniform sampler2D tBk; float bh(vec2 p){ p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); } float bn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(bh(i), bh(i + vec2(1., 0.)), f.x), mix(bh(i + vec2(0., 1.)), bh(i + vec2(1., 1.)), f.x), f.y); }`)
    .replace('#include <map_fragment>', `vec4 tx = texture2D(map, vMapUv); vec3 tb = texture2D(tBk, vMapUv * vec2(16., 16. * mix(.72, 1.40, vH))).rgb; float bv = mix(.60, 1.12, fract(vH * 7.3)); /* 每棵树的树皮：纹路长短、深浅、冷暖都不一样 */ bool lf = vC.a > .5; vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix); float gl = 0.;
  if (lf) { vec2 du = dFdx(vMapUv) * 1024., dv = dFdy(vMapUv) * 1024.; float mx = max(dot(du, du), dot(dv, dv)), mip = max(0., .5 * log2(mx)), ar = abs(du.x * dv.y - du.y * dv.x);
    float gz = ${L.graze ? `${L.bloom ? '(vMapUv.x > .5 && vMapUv.y < .5) || (vMapUv.x > .3125 && vMapUv.x < .5)' : 'vMapUv.x < .5 && vMapUv.y < .5'} ? 3.2 : ${L.graze.toFixed(1)}` : '3.6'}; /* 松针团（贴图左上格）侧过来会拉成长条，早点藏 */
    diffuseColor.a = tx.a * (1. + mip * .16) * smoothstep(${(L.near ?? 2).toFixed(1)} + vC.b * ${L.near ? '.3' : '1.2'}, ${(L.near ? L.near * 2.2 : 3.6).toFixed(2)} + vC.b * ${L.near ? '.3' : '1.2'}, length(vViewPosition)) /* 贴到镜头跟前的叶簇一簇簇缩掉，不糊住画面 */ * smoothstep(gz, gz * .583, mx / max(ar, 1e-3)); // 远了边缘不变瘦；侧对镜头只剩一条线的不画
    tx.r = clamp((tx.r - .58) * mix(1., 1.8, smoothstep(.4, 2.2, mip)) + .58, 0., 1.); tx.r = max(tx.r, .36 * smoothstep(.7, 2., mip)); // 远了贴图会糊，把叶片明暗拉开补回来；叶缝里最黑的那一点垫亮，不然亮面上一颗颗黑点
    float fl = 1. - smoothstep(3., 6., mip); // 单片叶子的明暗，远了收掉，不闪
    float t = .33 + .17 * nW.y + .20 * dot(nW, uSun) + (vC.r - .55) * .55 + (vC.b - .5) * .40 + ((tx.g - .5) * .34 + (tx.r - .55) * .58) * mix(.85, 1., fl);
    float k1 = smoothstep(.14, .44, t), k2 = smoothstep(.55, 1.02, t); gl = k2;
    vec3 c = mix(mix(${v(L.dark)}, ${v(L.mid)}, k1), ${v(L.light)}, k2); c *= 1. + ${v(L.vary)} * ((vH - .5) * 1.5 + (vC.b - .5) * .9 + (tx.g - .5) * .7 * fl); // 每棵、每团、每片各偏一点
    c *= mix(1., .34 + 1.10 * tx.r, .80 + .20 * fl); c += c * tx.b * ${L.tip ? `${L.tip.toFixed(2)} * k2` : '.30'} * fl; ${L.bloom ? `if (vMapUv.x < .3125) c *= mix(vec3(.66, .84, 1.45), vec3(.98, 1.0, 1.0), smoothstep(.45, .95, vC.r)); /* 蕨：比草深、偏青，叶尖亮 */ if (vMapUv.x > .875 && vMapUv.y > .5 && vMapUv.y < .625) c = mix(${v(L.bloom)}, vec3(.80, .52, .10), smoothstep(.030, .018, distance(vMapUv, vec2(.9375, .5625)))) * (.62 + .50 * tx.r) * (.90 + .2 * vH); ` : ''}diffuseColor.rgb = c;
  } else { diffuseColor.a = 1.; float lo = bn(vWP.xz * 1.1 + vWP.y * vec2(.45, .7)), h = mix(.56, tb.r, bv); gBk = vC.r; // 树皮：高低明暗在贴图里（Blender 拍的遮蔽），这里只上色；一片深一片浅，别满树一个样
    vec3 c = mix(${v(W[0])}, ${v(W[1])}, smoothstep(.12, .95, h)); c *= .84 + .34 * lo; c *= mix(vec3(1.13, .99, .88), vec3(.90, .97, 1.03), vH); c *= mix(vec3(.90, .92, .96), vec3(1.08, 1.02, .93), smoothstep(-.3, .6, dot(nW, uSun)));
    float mo = smoothstep(.56, .78, vC.b + (.5 - h) * .55 + (bn(vWP.xz * 3.1 + vWP.y * 2.3) - .5) * .8 + (bn(vWP.xz * 13. + vWP.y * 9.) - .5) * .5); /* 青苔先长在树皮沟里，边上碎 */ c = mix(c, mix(vec3(.034, .056, .016), vec3(.112, .150, .040), h), mo * .74); diffuseColor.rgb = c * (.86 + .22 * vC.r) * mix(.30, 1., smoothstep(.02, .42, vC.r)) /* 枝头钻进叶团，慢慢暗下去 */; }`)
    .replace('#include <alphatest_fragment>', 'if (!lf && length(vViewPosition) < 18.) diffuseColor.rgb *= footAO(vWP);\n#include <alphatest_fragment>')
    .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal; if (!lf) { vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vMapUv), s1 = dFdy(vMapUv); vec3 a1 = cross(q1, normal), a0 = cross(normal, q0), tg = a1 * s0.x + a0 * s1.x, bt = a1 * s0.y + a0 * s1.y; float iv = 1. / sqrt(max(max(dot(tg, tg), dot(bt, bt)), 1e-20)); vec2 bn2 = (tb.gb * 2. - 1.) * bv * mix(.35, 1., smoothstep(22., 6., length(vViewPosition))); normal = normalize(normal + (tg * bn2.x + bt * bn2.y) * iv); }')
    .replace('#include <lights_fragment_end>', o.ambient(`(lf ? ${(.84 * K).toFixed(3)} + vC.r * ${(.60 * (1 + (K - 1) * .4)).toFixed(3)} : ${(.66 * K).toFixed(3)} + vC.r * 1.20)`) + `
  if (lf) reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(.95, 1.10, .45) * uSunC * (.09 * smoothstep(.15, -.75, nW.y) * (.45 + vC.r)); // 叶团底面：太阳从上面透下来的一点暖绿，不再死黑
  if (lf) reflectedLight.directDiffuse *= mix(vec3(.80, .92, 1.06), vec3(.82, .91, 1.14), smoothstep(.25, .9, dot(nW, uSun))); // 亮面别冲成荧光黄绿，斜着受光的一圈是中间色
  if (lf) { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1.0, 1.10, .55) * uSunC * (.12 + .62 * bk) * max(vC.r * vC.r, .22); }`);
  // 开着抗锯齿时，三角形边上的像素会把法线、颜色算到三角形外面去 → 亮面上一颗颗黑点；改成在三角形里面取
  const cen = (t: string, k: 'vertex' | 'fragment') => t.replace(`#include <normal_pars_${k}>`, THREE.ShaderChunk[`normal_pars_${k}` as 'normal_pars_vertex'].replace(/varying vec3 vNormal;/, 'centroid varying vec3 vNormal;')).replace(/varying vec4 vC;/, 'centroid varying vec4 vC;');
  s.vertexShader = cen(s.vertexShader, 'vertex'); s.fragmentShader = cen(s.fragmentShader, 'fragment');
}
