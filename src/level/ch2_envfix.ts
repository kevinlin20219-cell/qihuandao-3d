// 12-19 美术评审「以后再说」那几项的修正（只改外观）：
// 外缘土坡贴图在陡面上拉成条纹 → 三向投影；撑杆木板下沿水渍；木筏大桨偏白发黄 → 调暖压暗；石龟池水面抬高盖住池壁那圈土色。
import * as THREE from 'three';

/** 三向投影：按世界坐标从 x/y/z 三个方向各采一次贴图，按法线混合。scale = 每米重复几次（按原 UV 密度算） */
export function triplanar(mat: THREE.MeshStandardMaterial, scale: number) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uTpScale = { value: scale };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vTpW; varying vec3 vTpN;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvTpW = (modelMatrix * vec4(transformed, 1.0)).xyz; vTpN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTpW; varying vec3 vTpN; uniform float uTpScale;')
      .replace('#include <map_fragment>', `#ifdef USE_MAP
  vec3 tpB = pow(abs(normalize(vTpN)), vec3(4.0)); tpB /= (tpB.x + tpB.y + tpB.z + 1e-5);
  vec4 sampledDiffuseColor = texture2D(map, vTpW.zy * uTpScale) * tpB.x + texture2D(map, vTpW.xz * uTpScale) * tpB.y + texture2D(map, vTpW.xy * uTpScale) * tpB.z;
  diffuseColor *= sampledDiffuseColor;
#endif`);
  };
  mat.customProgramCacheKey = () => 'ch2_triplanar';
  mat.needsUpdate = true;
}

/** 按原来的 UV 密度估一个「每米重复几次」：UV 范围 ÷ 水平尺寸 */
export function uvDensity(geo: THREE.BufferGeometry, worldScale = 1) {
  const uv = geo.getAttribute('uv') as THREE.BufferAttribute | undefined; if (!uv) return 0.25;
  let u0 = Infinity, u1 = -Infinity; for (let i = 0; i < uv.count; i++) { const u = uv.getX(i); if (u < u0) u0 = u; if (u > u1) u1 = u; }
  geo.computeBoundingBox(); const s = geo.boundingBox!.getSize(new THREE.Vector3());
  const w = Math.max(s.x, s.z) * worldScale; return w > 0 ? Math.max(0.02, (u1 - u0) / w) : 0.25;
}

/** 世界高度 y0 以下到 y0+h 之间压暗、偏一点绿：木头泡水留下的水渍带 */
export function waterStain(mat: THREE.MeshStandardMaterial, y0: number, h: number) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uStainY = { value: new THREE.Vector2(y0, h) };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vStainY;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvStainY = (modelMatrix * vec4(transformed, 1.0)).y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vStainY; uniform vec2 uStainY;')
      .replace('#include <map_fragment>', '#include <map_fragment>\n  { float st = 1.0 - smoothstep(uStainY.x, uStainY.x + uStainY.y, vStainY); diffuseColor.rgb *= mix(vec3(1.0), vec3(0.6, 0.64, 0.56), st); }');
  };
  mat.customProgramCacheKey = () => 'ch2_stain';
  mat.needsUpdate = true;
}

/** 水闸棚子的新木头做旧：灰褐一层、竖着的雨水印、朝上的面和脚下长青苔，和旧闸门是一套 */
const OLDWOOD = `
  { vec3 q = mod(vOw, 512.), n = normalize(vOn); float a = owN(q * 1.7), b = owN(q * vec3(9., 1.1, 9.)), c = owN(q * 6.5), up = smoothstep(.35, .85, n.y); float l = dot(diffuseColor.rgb, vec3(.30, .55, .15));
    vec3 w = mix(diffuseColor.rgb, l * vec3(1.80, 1.38, .98), .46 + .26 * a); w *= mix(.74, 1.20, smoothstep(.25, .70, b)) * mix(.80, 1.06, a); w = mix(w, w * vec3(.55, .58, .50), smoothstep(1.3, .1, vOw.y) * .75);
    float m = smoothstep(.50, .66, c * .5 + a * .5 + up * .16 + smoothstep(1.4, .2, vOw.y) * .10 - .04) * (.25 + .60 * up + .35 * smoothstep(1.6, .3, vOw.y)); diffuseColor.rgb = mix(w, vec3(.085, .125, .030) * (.7 + .8 * c), clamp(m, 0., .85)); }`;
/** 贴图太像照片的旧模型（闸门的石墩、木框）：把细碎的高频压掉一部分，和手绘的木屋、石龟放在一起不打架 */
export function paintOver(mat: THREE.Material, k: number, tint: [number, number, number] = [1, 1, 1]) {
  const old = mat.name === 'aged_oak_neutral', f0 = mat.onBeforeCompile, k0 = mat.customProgramCacheKey.bind(mat); mat.onBeforeCompile = (sh, r) => { f0.call(mat, sh, r); if (old) { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOw, vOn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOw = (modelMatrix * vec4(position, 1.)).xyz; vOn = mat3(modelMatrix) * objectNormal;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOw, vOn; float owH(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.72))) * 43758.5); } float owN(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(owH(i), owH(i + vec3(1., 0., 0.)), f.x), mix(owH(i + vec3(0., 1., 0.)), owH(i + vec3(1., 1., 0.)), f.x), f.y), mix(mix(owH(i + vec3(0., 0., 1.)), owH(i + vec3(1., 0., 1.)), f.x), mix(owH(i + vec3(0., 1., 1.)), owH(i + 1.), f.x), f.y), f.z); }'); } sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
#ifdef USE_MAP
  { vec3 lo = texture2D(map, vMapUv, 4.5).rgb, md = texture2D(map, vMapUv, 2.5).rgb; diffuseColor.rgb = mix(diffuseColor.rgb, diffuse * mix(md, lo, .45), ${k.toFixed(2)}) * vec3(${tint.map((v) => v.toFixed(3)).join(', ')}); }
#endif${old ? OLDWOOD : ''}`); }; mat.customProgramCacheKey = () => k0() + 'paint' + k + tint.join(); mat.needsUpdate = true;
}
