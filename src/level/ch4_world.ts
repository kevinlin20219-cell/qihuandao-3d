// 第四章「种子温室的秘密」的环境配置（白天）。引擎在 env_world.ts（各章共用），地形、布点、房子和道具由 tools/envart/ch4/ 生成。
// 只在这一章成立的两处小改：草木图集换成自己的一份（多了龟背竹、芭蕉、砖墙……）；「被水泡湿」只算花圃和种子库里面，外面的草地不会跟着变暗。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type WorldOpts } from './ch4_envbase';

type K = 'leaf' | 'wood';
const one = (names: string, max: number, r: number, kind: K, shadow = true) => names.split(' ').map((n) => [n, { near: [n], max, r, shadow, kind }] as [string, { near: string[]; max: number; r: number; shadow: boolean; kind: K }]);
const CFG: EnvCfg = {
  id: 'ch4', map: { x0: -112, z0: -107, span: 224 }, level: .28, models: true, water: {}, hills: { x: 0, z: 5, dense: 99 },
  butterflies: [[-7, 41], [7, 42], [-6, 44], [3, 5], [-4, 2], [8, 12], [-3, 16], [10, -4], [-20, 4], [-22, 12], [27, 2], [28, 6]],
  lod: Object.fromEntries([
    ...one('dome4 hall4 walls4 bridge4 deck4', 900, 46, 'wood'), ...one('floor4', 900, 46, 'wood', false), ...one('dvine wvine', 900, 46, 'leaf', false), ...one('straw4', 60, 1.2, 'wood', false), ...one('citrus potA potB potC', 90, 1.6, 'wood'), ...one('barrow4 can4 spout4 bench4 sacks4', 70, 1.6, 'wood'),
    ...one('palm palm_b', 170, 5.5, 'leaf'), ...one('banan banan_b', 120, 3.4, 'leaf'), ...one('tfern', 100, 2.4, 'leaf'), ...one('tfern_b', 100, 2.4, 'leaf', false),  ...one('hibR hibO hibP', 70, 1.2, 'leaf', false),
    ...one('hang hang_b hang_c', 110, 3.8, 'leaf', false), ...one('garl', 70, 2.4, 'leaf', false), ...one('ivyw ivyw_b', 100, 2.8, 'leaf', false), ...one('vcol', 100, 4.8, 'leaf', false), ...one('basket', 90, 2.8, 'leaf', false), ...one('crot crot_b', 80, 1.1, 'leaf', false), ...one('boug boug_b', 110, 2.8, 'leaf', false), ...one('pitch', 60, 1.4, 'leaf', false), ...one('cactA cactB', 80, 1.4, 'wood'), ...one('lant4', 90, 1.6, 'wood', false), ...one('sign4', 90, 1.6, 'wood'), ...one('debris', 70, 1.8, 'wood'), ...one('litter litter_b', 34, 1.1, 'wood', false),
    ['lily', { near: ['lily', 'lily_b'], max: 70, r: 1.4, kind: 'wood' }],
    // 外面的树隔着玻璃看：早一点换成粗模型
    ['oak', { near: ['oak', 'oak_b'], far: ['oakF'], lod: 38, max: 400, shadow: true, r: 6.5, kind: 'leaf' }],
    ...['monst', 'monst_b'].map((n) => [n, { near: [n], far: ['monF'], lod: 20, max: 80, r: 1.6, shadow: false, kind: 'leaf' as const }] as const),
  ]) as EnvCfg['lod'],
  // 上午十点：金色的光从破洞斜着照进来，影子里带一点天空的蓝和叶子反出来的绿
  look: {
    sun: [1.26, .98, .56], ambSky: [.206, .272, .334], ambGround: [.120, .136, .072],
    grass: [[.046, .098, .030], [.128, .215, .058], [.250, .330, .112]], soil: [[.115, .076, .043], [.205, .138, .077], [.33, .232, .135]], gravel: [[.20, .165, .11], [.52, .44, .31], [.86, .77, .59]], rock: [[.094, .092, .080], [.33, .315, .26], [.64, .60, .48]],
    waterShallow: [.075, .188, .160], waterDeep: [.024, .102, .098], reflect: [[.74, .84, .74], [.26, .50, .62]],
    sky: [[.74, .88, .90], [.33, .64, .88], [.09, .33, .68]], cloud: [[.60, .72, .86], [1.06, 1.03, .97]], cloudAmount: .82,
    haze: [.70, .86, .92],
  },
};
/** 各区自己的色调：西边蕨庭偏冷偏暗，种子库偏暖 */
const ZONE = `\nvec3 zone4(vec2 p) { float in4 = 1. - smoothstep(29., 30.2, length(p - vec2(-5.2, 3.))); float w = in4 * smoothstep(-17.2, -20., p.x), s = step(13.9, p.x) * step(p.x, 24.3) * step(-4.3, p.y) * step(p.y, 8.3); float ea = in4 * smoothstep(14.1, 16.5, p.x) * (1. - s); return mix(vec3(1.), vec3(.50, .76, .84), w) * mix(vec3(1.), vec3(1.12, 1.02, .78), s) * mix(vec3(1.), vec3(1.20, 1.02, .58), ea); }`;
/** 上了漆的铁（模型 A 通道 0.2）：漆皮斑驳处露出锈，朝上、靠下的地方长青苔 */
const RUST = `diffuseColor.rgb *= zone4(vWP.xz);
  vec3 n4 = abs(cross(dFdx(vWP), dFdy(vWP))); n4 /= max(n4.x + n4.y + n4.z, 1e-9); /* 朝哪面就从哪面贴花纹，斜着的面不再拉成一道道 */
  if (vC.a > .1 && vC.a < .3) { float r1 = texture2D(tD1, vWP.zy * .17).g * n4.x + texture2D(tD1, vWP.xy * .17 + .3).g * n4.z + texture2D(tD1, vWP.xz * .17).g * n4.y, r2 = texture2D(tD1, vWP.zy * .83).g * n4.x + texture2D(tD1, vWP.xy * .83 + .3).g * n4.z + texture2D(tD1, vWP.xz * .83).g * n4.y; float ru = smoothstep(.54, .66, r1 * .55 + r2 * .45); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.27, .105, .038), vec3(.13, .055, .028), r2), ru * .72); float mo = smoothstep(.45, .61, r1 * .4 + r2 * .6 + .10 * smoothstep(1.6, 0., vWP.y)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.11, .165, .035), mo * (1. - ru) * .60); }
  if (vC.a > .3 && vC.a < .42) { float r3 = texture2D(tD1, vec2(vWP.x + vWP.y * .7, vWP.z - vWP.y * .5) * .46).g, r4 = texture2D(tD1, vec2(vWP.x - vWP.y * .4, vWP.z + vWP.y * .8) * 1.9).r; diffuseColor.rgb *= mix(vec3(.74, .70, .68), vec3(1.16, 1.12, 1.06), smoothstep(.30, .70, r3 * .6 + r4 * .4)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.44, .36, .25), smoothstep(.60, .74, r4 * .55 + r3 * .45) * .55); }
  { vec2 u4 = vMapUv; if (vC.a < .1 && u4.x > .875 && u4.y > .625 && u4.y < .75) { vec2 q4 = n4.y > .5 ? vWP.xz : n4.x > n4.z ? vWP.zy : vWP.xy; float id4 = fract(vC.b * 7.13); float s1 = texture2D(tD1, q4 * .83).r, s2 = texture2D(tD1, q4.yx * 2.7 + .3).r, s3 = texture2D(tD1, q4 * .21).g; diffuseColor.rgb *= mix(vec3(.78, .79, .82), vec3(1.14, 1.11, 1.05), smoothstep(.25, .75, s1 * .55 + s2 * .45)) * mix(.88, 1.10, s3); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20, .27, .09), smoothstep(.60, .78, s3 * .6 + s2 * .4) * (n4.y > .5 ? mix(.10, .75, step(.55, id4)) : .45));
    if (n4.y > .5) { /* 石板三种：细点的、带层纹的、有长苔的；大约一半有裂纹 */ vec2 r4 = mat2(cos(id4 * 6.3), sin(id4 * 6.3), -sin(id4 * 6.3), cos(id4 * 6.3)) * q4; float bl = texture2D(tD1, r4 * .62 + id4 * 3.).g, b2 = texture2D(tD1, r4 * 1.9 + .4).r; diffuseColor.rgb *= id4 < .33 ? vec3(1.05, 1.01, .93) : id4 < .66 ? vec3(.92, .95, 1.0) : vec3(.98, .98, .90); diffuseColor.rgb *= mix(.86, 1.10, smoothstep(.36, .64, bl * .7 + b2 * .3)); float c1 = fract(r4.y * .92 + id4 * 9. + (abs(fract(r4.x * 1.9) - .5) - .25) * .26 + (abs(fract(r4.x * 5.3 + .3) - .5) - .25) * .09 + (textureLod(tD1, r4 * .3, 4.).g - .5) * .5), cw = max(length(fwidth(r4)) * .9, .0055), cd = (c1 - .5) * 1.05, cg = smoothstep(.30, .55, textureLod(tD1, vec2(r4.x * .42, id4 * 5.), 3.).g + .08), cm = cg * step(.66, fract(id4 * 5.7)) ; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .085, .060), (1. - smoothstep(cw * .7, cw * 1.9, abs(cd))) * cm * .75); diffuseColor.rgb *= 1. + .22 * cm * smoothstep(cw * 1.2, cw * 2.2, cd) * smoothstep(cw * 4.4, cw * 2.8, cd); } }
  if (vC.a < .42 && u4.x > .875 && u4.y > .5 && u4.y < .625) { /* 砖墙的青苔按位置长，不跟着砖重复 */ float m1 = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y) * .23).g, m2 = texture2D(tD1, vec2(vWP.x - vWP.z, vWP.y) * 1.3).r; float mk = smoothstep(.50, .66, m1 * .62 + m2 * .38 + .20 * smoothstep(1.1, .0, vWP.y) - .06); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.135, .180, .055) * (.75 + .7 * m2), mk * .70); } } /* 石头面：细的凿点、深浅块、青苔，近看不糊 */`;
/** 最远那圈雪山：叠一层天色，不再是一块突兀的紫蓝 */
const FAR = (s: string) => s.replace('vec3 c = k < .5 ? far', 'far = mix(far, mix(vec3(.315, .465, .53), vec3(.190, .325, .40), smoothstep(.44, .56, texture2D(tD1, vec2(az * 92. + vP.y / 58., vP.y / 210. + .2)).g * .34 + c2 * .34 + l * .32 + (gu - .5) * .2)) * mix(vec3(.74, .92, .82), vec3(1.05, 1.0, 1.03), smoothstep(.42, .62, vHh.x + (c2 - .5) * .7 + (gu - .5) * .4)), .97); mid = mix(mid, mix(vec3(.335, .50, .535), vec3(.200, .355, .375), smoothstep(.42, .58, texture2D(tD1, vec2(az * 84. - vP.y / 44., vP.y / 170. + .6)).g * .36 + c2 * .34 + l * .30)), .82); near = mix(near, vec3(.32, .52, .55), .55); vec3 c = k < .5 ? far');
/** 会积水的范围：花圃、种子库 */
const WET = (p: string) => `(max(step(-11.15, ${p}.x) * step(${p}.x, 14.1) * step(-9.15, ${p}.y) * step(${p}.y, 24.1), step(14., ${p}.x) * step(${p}.x, 24.1) * step(-4.1, ${p}.y) * step(${p}.y, 8.1)))`;
/** 草木的主次：绿整体收两成艳，一片偏冷一片偏暖；离地近的一截暗下去（只算竖着的面，石板不受影响） */
const GREEN = `
  { float gk = smoothstep(.02, .14, diffuseColor.g - max(diffuseColor.r * .92, diffuseColor.b)), hz = texture2D(tD1, vWP.xz / 31. + .17).g; vec3 g4 = diffuseColor.rgb; float l4 = dot(g4, vec3(.30, .59, .11)); g4 = mix(vec3(l4), g4, .80) * mix(vec3(.80, .93, 1.12), vec3(.98, .97, .88), smoothstep(.36, .64, hz)) * .88; g4.r *= mix(1., .70, smoothstep(.62, .92, diffuseColor.r / max(diffuseColor.g, 1e-4))); /* 发黄的藤叶收回到绿 */ diffuseColor.rgb = mix(diffuseColor.rgb, g4, gk); if (vMapUv.x < .25 && vMapUv.y > .25 && vMapUv.y < .75) diffuseColor.rgb *= vec3(.46, .62, .54); }
  { vec3 dx4 = dFdx(vWP), dy4 = dFdy(vWP), ng = cross(dx4, dy4); float up4 = abs(ng.y) / max(length(ng), 1e-9); float h4 = vWP.y; diffuseColor.rgb *= mix(1., mix(.58, 1., smoothstep(.0, .42, h4)), (1. - smoothstep(.45, .75, up4)) * step(-.2, h4)); }`;
export class Ch4World extends EnvWorld {
  splatU: { value: THREE.Texture | null } = { value: null };
  private leaf4: THREE.Texture | null = null; private b4: string;
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); this.b4 = base; }
  async load() {
    const [ok, t] = await Promise.all([super.load(), new THREE.TextureLoader().loadAsync(this.b4 + 'leaf4.webp')]); if (!ok) { t.dispose(); return ok; }
    const old = (this.leafMat as THREE.MeshLambertMaterial).map!; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; this.leaf4 = t;
    this.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const k = m as THREE.MeshLambertMaterial & THREE.ShaderMaterial; if (k.map === old) k.map = t; for (const u of Object.values(k.uniforms ?? {})) if (u.value === old) u.value = t; } });
    for (const m of [this.leafMat, this.woodMat]) (m as THREE.MeshLambertMaterial).map = t; old.dispose();
    const patch = (m: THREE.Material | null | undefined, from: string, to: string) => { if (!m) return; const f0 = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.customProgramCacheKey = () => key + '_wet4'; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); if (s.uniforms.tSplat) this.splatU.value = s.uniforms.tSplat.value as THREE.Texture; if (!s.fragmentShader.includes(from)) console.warn('第四章：湿地改动没对上', from); s.fragmentShader = s.fragmentShader.replace(from, to); }; };
    { const m = this.leafMat as THREE.Material, f0 = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.customProgramCacheKey = () => key + '_cen4'; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); const cen = (t: string, k: 'vertex' | 'fragment') => t.replace(`#include <normal_pars_${k}>`, THREE.ShaderChunk[`normal_pars_${k}` as 'normal_pars_vertex'].replace(/varying vec3 vNormal;/, 'centroid varying vec3 vNormal;')).replace(/varying vec4 vC;/, 'centroid varying vec4 vC;'); s.vertexShader = cen(s.vertexShader, 'vertex'); s.fragmentShader = cen(s.fragmentShader, 'fragment'); }; }
    // 镜头贴到叶子、栏杆跟前时，近的那一点化成网点让开，不会一片大叶子糊满画面
    for (const m of [this.leafMat, this.woodMat]) { patch(m, '#include <common>', '#include <common>\nuniform sampler2D tD1;' + ZONE); patch(m, '#include <color_fragment>', '#include <color_fragment>' + GREEN); patch(m, '#include <map_fragment>', '{ float nd = length(vViewPosition); if (nd < 1.85 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= smoothstep(.85, 1.85, nd)) discard; }\n  #include <map_fragment>\n' + RUST); }
    patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'vec3 cs = ramp(', 'so = .47 + (texture2D(tD1, lp * .19).g - .5) * .75 + (texture2D(tD1, rp * .83 + .2).g - .5) * .50 + (texture2D(tD1, lp * 3.7).r - .5) * .16 + smoothstep(.70, .80, texture2D(tD1, rp * 1.35 + .6).r) * .20; vec3 cs = ramp('); patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'float wy = vP.y', `float wy = (1. - ${WET('vP.xz')}) * 9. + vP.y`); /* 公用着色器的一个小错：那里的噪声低到 .03 以下时 smoothstep 两头颠倒，整块地变湿，留下一块硬边黑斑 */ patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'smoothstep(.24 + (mac2 - .5) * .30, .10, wy)', 'smoothstep(max(.15, .24 + (mac2 - .5) * .30), .10, wy)'); patch(this.rockMat, 'float wy = vWP.y', `float wy = (1. - ${WET('vWP.xz')}) * 9. + vWP.y`);
    patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, '#include <lights_fragment_begin>', 'float uw4 = .62 * smoothstep(.0, -.08, wy);\n' + THREE.ShaderChunk.lights_fragment_begin.replace('? getShadow( directionalShadowMap[ i ]', '? uw4 + ( 1. - uw4 ) * getShadow( directionalShadowMap[ i ]'));
    { let gm: THREE.Material | null = null; this.group.traverse((o) => { if (!gm && /^ch4w_grass/.test(o.name)) gm = (o as THREE.Mesh).material as THREE.Material; }); if (!gm) console.warn('第四章：没找到草的材质'); patch(gm, 'diffuseColor.rgb = vGC;', '{ vec3 n5 = cross(dFdx(vViewPosition), dFdy(vViewPosition)); if (abs(dot(n5 / max(length(n5), 1e-12), normalize(vViewPosition))) < .22) discard; } /* 草叶侧着身子、细到不足一个像素时不画，省得断成一串点 */ diffuseColor.rgb = vGC * vec3(.90, .96, 1.0);'); }
    { const h = this.group.getObjectByName('ch4w_hills') as THREE.Mesh | undefined, m = h?.material as THREE.ShaderMaterial | undefined; if (m) { m.fragmentShader = FAR(m.fragmentShader); m.vertexShader = m.vertexShader.replace('gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);', 'float a4 = atan(position.z, position.x); vec3 q4 = position; if (hh.y < 1.5) q4.y += hh.x * hh.x * (hh.y < .5 ? 1. : .45) * (sin(a4 * 29. + 1.) * 4.2 + sin(a4 * 53. + 2.3) * 3.0 + sin(a4 * 87.) * 1.9); vP = q4; gl_Position = projectionMatrix * modelViewMatrix * vec4(q4, 1.);'); m.needsUpdate = true; } const t = this.group.getObjectByName('ch4w_hillwood') as THREE.Mesh | undefined, tm = t?.material as THREE.MeshBasicMaterial | undefined; if (tm) { tm.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, vec3(.225, .365, .335), .78);\n#include <opaque_fragment>'); }; tm.customProgramCacheKey = () => 'hw4'; tm.needsUpdate = true; } /* 远坡上的树：比身后的山深一点点，不会变成白剪影 */
    const cr = this.group.getObjectByName('ch4w_critters') as THREE.Mesh | undefined, cm = cr?.material as THREE.ShaderMaterial | undefined; if (cm) { const e = cm.vertexShader.lastIndexOf('}'); cm.vertexShader = cm.vertexShader.slice(0, e) + ' if (aK.x > .5 && aK.x < 1.5 && gl_Position.w < 7.) gl_Position = vec4(2., 2., 2., 1.); /* 飘到镜头跟前的花瓣不画，免得一大片糊住画面 */ }'; cm.needsUpdate = true; } }
    return ok;
  }
  /** 能整体淡出的一份材质（花台）：uF = 1 全显示，0 全没有，中间是平滑的半透明 */
  fader(kind: 'leaf' | 'wood', uF: { value: number }) {
    const m = (kind === 'leaf' ? this.leafMat : this.woodMat) as THREE.MeshLambertMaterial, n = m.clone(); n.shadowSide = m.shadowSide; n.customProgramCacheKey = () => m.customProgramCacheKey.call(m) + '_fade4';
    n.transparent = true; n.onBeforeCompile = (s, r) => { m.onBeforeCompile.call(m, s, r); s.uniforms.uF4 = uF; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uF4;\nvoid main() {').replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n  diffuseColor.a = uF4;'); }; return n;
  }
  /** 只画某个高度以下的一份材质（肚子里会往上抽走的水管、舱门、气锤的杆子）：穿过顶板就看不见 */
  cut(kind: 'leaf' | 'wood', y: number) {
    const m = (kind === 'leaf' ? this.leafMat : this.woodMat) as THREE.MeshLambertMaterial, n = m.clone(); n.shadowSide = m.shadowSide; n.customProgramCacheKey = () => m.customProgramCacheKey.call(m) + '_cut4' + y;
    n.onBeforeCompile = (s, r) => { m.onBeforeCompile.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_fragment>', `if (vWP.y > ${y.toFixed(2)}) discard;\n  #include <clipping_planes_fragment>`); }; return n;
  }
  /** 只要形状：玻璃用自己的材质画 */
  shape(name: string) { const o = this.prop(name, 'wood'); return o ? o.geometry : null; }
  dispose() { super.dispose(); this.leaf4?.dispose(); }
}
