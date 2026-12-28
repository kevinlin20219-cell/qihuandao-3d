// 通用精修的手绘地面：踩实的土路、草皮、卵石滩三张（site/models/hero_v1/hero_path、hero_turf、hero_grav，tools/envart/hero/ground.py 画的）。
// 用法：世界类 load() 成功以后 `await addGround(this, { … })`。不改引擎：在本章地面材质编译前把三处颜色换掉。哪里是路、哪里是草、什么颜色，仍由本章自己定；碰撞、地形不动。
import * as THREE from 'three';
export interface GroundOpts {
  /** 土路、草皮、卵石各用多少，0 = 用本章原来的，默认都是 1 */ path?: number; turf?: number; gravel?: number;
  /** 高低明显到什么程度，默认 1。夜里有灯照着可以大一点 */ relief?: number;
  /** 这几块不铺碎石子，留本章原来画的（沙圈、砂纹）：[中心 x, 中心 z, 半径]，边上 40 厘米过渡 */ skip?: [number, number, number][];
}
type World = { group: THREE.Group; base?: string; tex: THREE.Texture[]; dead?: boolean };
type Shader = { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> };
const f = (x: number) => x.toFixed(3);
function patch(src: string, o: GroundOpts) {
  const P = f(o.path ?? 1), T = f(o.turf ?? 1), G = f(o.gravel ?? 1), R = f(o.relief ?? 1), k0 = 'vec3 c = mix(cg, cs, wP)', k1 = 'vec3 cg = grassCol(', k2 = 'clamp(so * 1.1', k3 = 'clamp(pe * 1.05';
  if (![k0, k1, k2, k3].every((k) => src.split(k).length === 2)) { console.warn('手绘地面接不上：这一章的地面着色器写法不一样'); return src; }
  const Z = (o.skip ?? []).map(([x, z, q]) => `smoothstep(${f(q + .1)}, ${f(q - .3)}, length(lp - vec2(${f(x)}, ${f(z)})))`), K = Z.length ? Z.reduce((a, b) => `max(${a}, ${b})`) : '';   // 不铺的地方
  // 本章原来的细节收平（只留大块深浅），换成手绘的
  let s = src.replace(k2, `clamp(mix(so, .5 + (so - .5) * .12, ${P}) * 1.1`).replace(k3, `clamp(mix(pe, .5 + (pe - .5) * .08, ${G}) * 1.05`);
  s = s.replace(k1, `${''}
  // —— 手绘地面：每张用两种大小、两个方向叠着，看不出重复；远处细节收掉，留大块 ——
  float hD = length(vViewPosition), hF = 1. - smoothstep(26., 70., hD), hM = smoothstep(.40, .60, mac2), hN = 1. - smoothstep(9., 24., hD); vec4 hP = vec4(.25), hT = vec4(.25), hG = vec4(.25);
  vec2 pa = lp / 4.1, pb = rp / 5.3 + .37, ta = lp / 2.3, tb = rp / 3.1 + .21, ga = lp / 1.9, gb = rp / 2.4 + .43;
  float w0 = wP; if (wP > .003) hP = mix(texture2D(tHP, pa), texture2D(tHP, pb), hM); if (wP < .997) hT = mix(texture2D(tHT, ta), texture2D(tHT, tb), hM); if (wS > .003) hG = mix(texture2D(tHG, ga), texture2D(tHG, gb), hM);
  float hE = clamp(fwidth(w0) / max(fwidth(lp.x) + fwidth(lp.y), 1e-5) * 2.2, .30, 1.); /* 交界窄的地方咬合深一点；草慢慢变稀的地方浅一点，不会碎成一块块 */ float hW = w0 * (1. - w0) * 4.; wP = mix(wP, smoothstep(.26, .74, wP + (hP.a - hT.a * .9 + .10) * 1.15 * hF * hE + (texture2D(tHT, lp / .83).a - .55) * .34 * hN), step(.003, w0) * step(w0, .997) * min(${P}, ${T})); if (hW > .02 && wS <= .003) hG = texture2D(tHG, ga); ${K ? `float hK = ${K}; hG = mix(hG, vec4(.25, .25, .25, .42), hK * .9); ` : ''}wS = max(wS, hW * wP * .62 * hN); wS = mix(wS, smoothstep(.22, .70, wS + (hG.a - .42) * .9 * hF), step(.003, wS) * step(wS, .997) * ${G}); // 交界处按高低咬合：草叶搭在土上，石子从土里露头；路边一溜碎石子和踩秃的土，不是一刀切
  float hSh = 0.; if (hN > .01 && wP > .05 && gSl < .4) { vec2 sd = normalize(uSun.xz + vec2(1e-4)), sr = vec2(sd.x * .8 + sd.y * .6, -sd.x * .6 + sd.y * .8); /* 石子的影子：往太阳那边看几步，那边高、这边低，就落一片影 */
    for (int i = 1; i < 4; i++) { float q = float(i) * .022, hh = mix(texture2D(tHP, pa + sd * q / 4.1).a, texture2D(tHP, pb + sr * q / 5.3).a, hM); hSh = max(hSh, smoothstep(.05, .22, hh - hP.a - float(i) * .025)); } hSh *= .50 * hN * ${P} * ${R}; }
  { float hS = wS * (1. - wP * .35) * ${G}, e = mix(.0026, .0075, smoothstep(2., 14., hD)); vec2 hn = vec2(0.); mat2 back = mat2(.8, -.6, .6, .8);
    #define HGR(T, Q1, Q2, K) ((hM < .5 ? vec2(texture2D(T, Q1 + vec2(e, 0.)).a, texture2D(T, Q1 + vec2(0., e)).a) - texture2D(T, Q1).a : back * (vec2(texture2D(T, Q2 + vec2(e, 0.)).a, texture2D(T, Q2 + vec2(0., e)).a) - texture2D(T, Q2).a)) * (K / e))
    if (hN > .01 && gSl < .4) { if (wP * (1. - hS) > .02) hn += HGR(tHP, pa, pb, .042) * wP * (1. - hS) * ${P}; if (hS${K ? ' * (1. - hK)' : ''} > .02) hn += HGR(tHG, ga, gb, .042) * hS${K ? ' * (1. - hK)' : ''}; if ((1. - wP) * (1. - hS) > .3) hn += HGR(tHT, ta, tb, .006) * (1. - wP) * (1. - hS) * ${T}; gN = normalize(gN - vec3(hn.x, 0., hn.y) * hN * ${R}); } }
  ${k1}`).replace(/(vec3 cg = grassCol\([^;]*?)\(g - \.5\)/, `$1mix(g - .5, (g - .5) * .30, ${T})`);
  s = s.replace('float n5 = smoothstep(9., 2., length(vViewPosition)) * wP', `float n5 = smoothstep(9., 2., length(vViewPosition)) * wP * (1. - ${P})`); // 第五章自己那层近处小石子，不和新的叠在一起
  return s.replace(k0, `{ vec3 lo = mix(texture2D(tHP, pa, 5.).rgb, texture2D(tHP, pb, 5.).rgb, hM); hP.rgb *= mix(1., .25 / max(dot(lo, vec3(.33, .5, .17)), .05), .60); } /* 贴图自己几尺宽的一片深一片浅抹掉大半，路面不再一滩滩灰褐；深浅由本章的大块颜色管 */ hP.rgb = mix(vec3(dot(hP.rgb, vec3(.33, .5, .17))), hP.rgb, .58); /* 石子和土的颜色靠拢一点：夜里不再一块蓝一块棕 */ cs *= 1. - hSh * wP; cs *= mix(vec3(1.), hP.rgb * 4., ${P} * mix(.55, 1., hF)); if (hD < 9. && wP > .02) { vec4 hq = texture2D(tHP, rp / 1.13 + .19); cs *= mix(vec3(1.), hq.rgb * 4., ${P} * .62 * smoothstep(9., 3.5, hD)); } /* 走到跟前再叠一层细的：土颗粒、小坑，不糊 */ { vec2 u = lp * .72; float b1 = sin(u.x + 1.6 * sin(u.y * .61 + .7)) * sin(u.y * .83 + 1.4 * sin(u.x * .47)), b2 = sin(rp.x * 1.9 + sin(rp.y * 1.3)) * sin(rp.y * 2.1 + sin(rp.x * 1.1 + 2.)), bg = clamp(.5 + b1 * .42 + b2 * .16, 0., 1.); cg *= mix(vec3(1.), mix(vec3(.80, .90, .84), vec3(1.15, 1.08, .88), bg), ${T} * mix(.35, .85, hF)); } /* 草地几米一片深、一片浅，深的偏冷、浅的偏黄，不是一整张短绒毯 */ cg *= mix(vec3(1.), hT.rgb * 4., ${T} * mix(.22, 1., hF) * mix(.64, .34, smoothstep(2.6, 6.5, hD))); /* 草纹收淡：立着的草叶是主角，底下太清楚了像揉过的毯子；贴近看的地方多留一点，不然草叶之间露出平的底 */ cb *= mix(vec3(1.), hG.rgb * 4., ${G} * mix(.4, 1., hF)); cb = mix(cb, cs * mix(vec3(1.), hG.rgb * 4., .55), smoothstep(.05, .5, hW) * ${G} * .75); /* 路边的碎石跟着土色走，不发白 */\n  ${k0}`)
    .replace('#include <common>', '#include <common>\nuniform sampler2D tHP, tHT, tHG;').replace(/(uniform sampler2D tHP, tHT, tHG;)([\s\S]*)\1/, '$1$2');
}
/** 换上手绘地面。读不到贴图就保持原样，只在控制台提醒 */
export async function addGround(world: unknown, o: GroundOpts = {}): Promise<boolean> {
  const w = world as World, hd = (w.base ?? 'models/').replace(/models\/.*$/, 'models/hero_v1/'), L = new THREE.TextureLoader(), mats = new Set<THREE.Material>();
  w.group.traverse((x) => { if (/terrain$/.test(x.name) && (x as THREE.Mesh).isMesh) mats.add((x as THREE.Mesh).material as THREE.Material); }); if (!mats.size || w.dead) return false;
  let T: THREE.Texture[]; try { T = await Promise.all(['hero_path', 'hero_turf', 'hero_grav'].map((n) => L.loadAsync(hd + n + '.webp'))); } catch (e) { console.warn('手绘地面没读到，先用旧的', e); return false; }
  if (w.dead) { T.forEach((t) => t.dispose()); return false; }
  for (const t of T) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 6; } w.tex.push(...T);
  for (const m of mats) { const old = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.onBeforeCompile = (s, r) => { old.call(m, s, r); const q = s as unknown as Shader; q.uniforms.tHP = { value: T[0] }; q.uniforms.tHT = { value: T[1] }; q.uniforms.tHG = { value: T[2] }; q.fragmentShader = patch(q.fragmentShader, o); }; m.customProgramCacheKey = () => `${key}heroGnd${JSON.stringify(o)}`; m.needsUpdate = true; }
  return true;
}
