// 通用精修的白桦、小花、浮空岛（tools/envart/hero/wild_def.py）。光、雾、风都用本章已有的那份材质，这里只换贴图和颜色，不改引擎。
// 用法：lod 里登记 birch（kind 'hleaf'）、flW flY flP flB（'hlow'）、isle（'hero'），世界类 load() 成功以后 `await addWild(this)`。
import * as THREE from 'three';
type V3 = [number, number, number];
export interface WildOpts { /** 白桦叶子颜色乘多少 */ birch?: V3; /** 小花颜色乘多少，夜里压暗 */ flower?: V3; /** 浮空岛石头颜色乘多少 */ isle?: V3 }
type World = { group: THREE.Group; base?: string; mats?: THREE.Material[]; tex?: THREE.Texture[]; dead?: boolean };
type Sh = { vertexShader: string; fragmentShader: string };
const v3 = (c: V3) => `vec3(${c.map((x) => x.toFixed(3)).join(', ')})`;
export async function addWild(world: unknown, o: WildOpts = {}): Promise<boolean> {
  const w = world as World, find = (re: RegExp) => { const L: THREE.InstancedMesh[] = []; w.group.traverse((x) => { const m = x as THREE.InstancedMesh; if (m.isInstancedMesh && re.test(m.name)) L.push(m); }); return L; };
  const skin = (L: THREE.InstancedMesh[], key: string, map: THREE.Texture | null, edit: (s: Sh) => void) => {
    const old = L[0].material as THREE.MeshLambertMaterial, m = new THREE.MeshLambertMaterial({ map: map ?? old.map, alphaTest: old.alphaTest, side: old.side }); m.shadowSide = old.shadowSide; w.mats?.push(m);
    if (map) { map.flipY = old.map?.flipY ?? false; map.colorSpace = old.map?.colorSpace ?? THREE.NoColorSpace; map.anisotropy = old.map?.anisotropy ?? 4; map.needsUpdate = true; w.tex?.push(map); }
    m.customProgramCacheKey = () => old.customProgramCacheKey() + key; m.onBeforeCompile = (s, r) => { old.onBeforeCompile.call(old, s, r); edit(s); }; for (const x of L) x.material = m;
  };
  const B = find(/w_birch[AB]/), F = find(/w_fl[WYPB]F?$/), I = find(/w_isleA/);
  if (B.length) {
    let map: THREE.Texture; try { map = await new THREE.TextureLoader().loadAsync((w.base ?? 'models/').replace(/models\/.*$/, 'models/hero_v1/') + 'hero_birch.webp'); } catch (e) { console.warn('白桦贴图没读到', e); return false; }
    if (w.dead) { map.dispose(); return false; } const t = o.birch ?? [1.30, 1.17, .90];
    skin(B, 'hbir' + t, map, (s) => { s.fragmentShader = s.fragmentShader.replace('if (!lf) { vec3 q0', 'if (false) { vec3 q0').replace('#include <alphatest_fragment>', `if (lf) { diffuseColor.rgb *= ${v3(t)} * mix(vec3(.46, .60, .74), vec3(1.10, 1.04, .94), smoothstep(.34, .80, vC.r)); diffuseColor.a *= 1. + .35 * smoothstep(20., 45., length(vViewPosition)); }
  else { float an = atan(nW.z, nW.x) + (bn(vec2(vWP.y * 5.3, vH * 40.)) - .5) * .9, y = vWP.y + (bn(vec2(an * 4.1, vWP.y * 6.)) - .5) * .16; /* 斑的边歪歪扭扭，不成方块 */ float ln = bn(vec2(an * 1.5 + vH * 9., y * 15.)), l2 = bn(vec2(an * 2.6 + 7., y * 31.)), sm = max(smoothstep(.64, .70, ln) * smoothstep(.28, .42, bn(vec2(an * 1.1 + 3., y * 2.7))), smoothstep(.70, .78, l2) * .6); /* 横着的短黑纹 */ float pt = smoothstep(.76, .81, bn(vec2(an * .72 + vH * 5. + floor(vWP.x * .9) * 2.7, y * 9.5)) + (bn(vec2(an * 4., y * 24.)) - .5) * .26); /* 几块大黑疤 */
    float rt = smoothstep(.0, .14, vC.b * 1.05 - bn(vec2(an * 1.0 + vH * 3., y * 8.5)) * .74 - bn(vec2(an * 3., y * 22.)) * .26); /* 黑斑从根上往上一块块变稀 */ vec3 wh = mix(vec3(.30, .285, .262), vec3(.50, .49, .465), bn(vec2(an * 1.7, y * 2.3))); wh *= mix(vec3(.80, .84, .94), vec3(1.04, 1.01, .95), smoothstep(-.4, .6, dot(nW, uSun))); vec3 dk = vec3(.040, .034, .030); float tw = smoothstep(.44, .72, vC.g);
    diffuseColor.rgb = mix(mix(wh, dk, clamp(sm * .90 + pt * .92 + rt * .90, 0., .94)), vec3(.105, .070, .048), tw) * mix(.42, 1., smoothstep(.40, .85, vC.r)); } // 白桦皮：白底、横纹、黑疤，树根发黑\n#include <alphatest_fragment>`); });
  }
  if (F.length) { const t = o.flower ?? [1, 1, 1];
    skin(F, 'hflo' + t, null, (s) => { s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', `{ float ci = floor(vMapUv.x * 8.), t = vMapUv.y; vec3 c = mix(vec3(.050, .120, .018), vec3(.120, .230, .040), t);
  if (ci > .5 && ci < 1.5) c = mix(vec3(.40, .43, .32), vec3(.56, .555, .54), smoothstep(.0, .45, t)); else if (ci > 1.5 && ci < 2.5) c = mix(vec3(.56, .28, .01), vec3(.66, .45, .03), t); else if (ci > 2.5 && ci < 3.5) c = mix(vec3(.30, .10, .42), vec3(.56, .33, .74), smoothstep(.1, .9, t)); else if (ci > 3.5 && ci < 4.5) c = mix(vec3(.62, .70, .86), vec3(.17, .34, .80), smoothstep(.05, .40, t)); else if (ci > 4.5) c = mix(vec3(.52, .24, .02), vec3(.66, .38, .03), t);
  if (ci > .5) c *= mix(vec3(.93, .95, 1.03), vec3(1.04, 1.0, .96), vH) * (.92 + .16 * vC.b); diffuseColor = vec4(c * ${v3(t)}, 1.); } // 花瓣根深梢浅，每丛一点冷暖\n#include <alphatest_fragment>`); }); }
  if (I.length) { const t = o.isle ?? [.98, .97, .96];
    skin(I, 'hisl' + t, null, (s) => { s.fragmentShader = s.fragmentShader.replace(/vec3 nW = normalize\(vec3\(hn\.x \* vYw\.x[^;]*;/, 'vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix);').replace('vec4 hc = texture2D(tHC, vRu);', 'vec4 hc = texture2D(tHC, vRu); hc.a = max(vC.a, smoothstep(.62, .84, nW.y + (hc.g - .5) * .5) * .9);')
      .replace('if (vC.a > .5) hn.x = -hn.x;', '').replace('diffuseColor.rgb = c;', `diffuseColor.rgb = c * mix(${v3(t)}, vec3(1.), gk); diffuseColor.rgb = mix(diffuseColor.rgb, dot(diffuseColor.rgb, vec3(.3, .55, .15)) * vec3(1.0, 1.02, 1.05), .62 * (1. - gk));`); }); }
  return true;
}
