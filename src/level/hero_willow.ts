// 通用精修的柳树：树冠贴图单独一张 hero_willow.webp（左边一格枝叶团，右边两格细帘子，存法同 hero_leaf）。
// 用法：lod 里 willow 登记成 kind 'hshr'，世界类 load() 成功以后 `await addWillow(this)`。光、雾、风、树皮都用本章灌木那份材质，这里只换贴图和颜色，不改引擎。
import * as THREE from 'three';
export interface WillowOpts { /** 叶子颜色乘多少（线性），夜里压暗、偏蓝 */ tint?: [number, number, number]; /** 往下暗多少，0–1 */ fade?: number }
type World = { group: THREE.Group; base?: string; mats?: THREE.Material[]; tex?: THREE.Texture[]; dead?: boolean };
export async function addWillow(world: unknown, o: WillowOpts = {}): Promise<boolean> {
  const w = world as World, hit: THREE.InstancedMesh[] = []; w.group.traverse((x) => { const m = x as THREE.InstancedMesh; if (m.isInstancedMesh && /w_willow[AB]/.test(m.name)) hit.push(m); }); if (!hit.length) return false;
  let map: THREE.Texture; try { map = await new THREE.TextureLoader().loadAsync((w.base ?? 'models/').replace(/models\/.*$/, 'models/hero_v1/') + 'hero_willow.webp'); } catch (e) { console.warn('柳树贴图没读到', e); return false; }
  if (w.dead) { map.dispose(); return false; }
  const old = hit[0].material as THREE.MeshLambertMaterial, m = new THREE.MeshLambertMaterial({ map, alphaTest: .40, side: THREE.DoubleSide }), t = o.tint ?? [1.32, 1.27, 1.95], f = o.fade ?? 1; map.flipY = old.map?.flipY ?? false; map.colorSpace = old.map?.colorSpace ?? THREE.NoColorSpace; map.anisotropy = old.map?.anisotropy ?? 4; map.needsUpdate = true; w.tex?.push(map); w.mats?.push(m);
  m.shadowSide = THREE.DoubleSide; m.alphaToCoverage = true; /* 细柳条的边软一点，远处不成一格格的锯齿 */ m.customProgramCacheKey = () => old.customProgramCacheKey() + 'hwil' + t + f;
  m.onBeforeCompile = (s, r) => { old.onBeforeCompile.call(old, s, r); s.fragmentShader = s.fragmentShader.replace('fract(vH * 5.17 + .13)', '.55').replace('#include <alphatest_fragment>', `if (lf) diffuseColor.rgb *= vec3(${t.map((x) => x.toFixed(3)).join(', ')}) * mix(vec3(${(1 - .30 * f).toFixed(3)}, ${(1 - .16 * f).toFixed(3)}, 1.), vec3(1.42, 1.21, .95), smoothstep(.30, .92, vC.r)) * (1. + .32 * smoothstep(.62, .30, vC.r)); // 顶上偏黄亮，垂到底下偏青暗\n  float wf = lf ? smoothstep(16., 42., length(vViewPosition)) : 0.; diffuseColor.a *= 1. + .9 * wf; wf *= smoothstep(.80, 1.05, uSunC.r / max(uSunC.b, .01)); /* 夜里（月光偏蓝）不垫，不然柳树自己发光 */ diffuseColor.rgb = mix(diffuseColor.rgb, max(diffuseColor.rgb, vec3(.066, .126, .033) * mix(.46, 1.15, smoothstep(.34, .84, vC.r))), wf); // 远处柳条细得不到一个像素：连成线，不断成点\n#include <alphatest_fragment>`).replace('#include <opaque_fragment>', 'outgoingLight = max(outgoingLight, diffuseColor.rgb * mix(.62, 1.35, smoothstep(.35, .85, vC.r)) * wf); // 落在阴影里的也垫亮，不冒黑点\n#include <opaque_fragment>'); };
  for (const x of hit) x.material = m; return true;
}
