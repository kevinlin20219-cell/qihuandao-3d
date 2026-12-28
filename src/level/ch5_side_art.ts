// 第五章支线的正式模型：灰盒零件藏起来，换成 tools/envart/ch5/side5.py 做的那一套（不动的那几块由 ch5_art.ts 和别的场景件一起放）。只管外观。
import * as THREE from 'three';
import type { Kit, KitMat } from './ch5_kit';
import type { Side5 } from './ch5_side';

interface Tools { K: Kit; hide(o: THREE.Object3D): void; off(o: THREE.Object3D): void; put(n: string, to?: THREE.Object3D, k?: KitMat, shadow?: boolean): THREE.Mesh | null; lit(c: [number, number, number], m: THREE.MeshStandardMaterial, g?: number): KitMat }
export function dressSide(S: Side5, T: Tools) {
  S.stones.forEach((q, i) => { T.off(q.g); T.put('note' + i, q.g, T.lit([1, .46, .62], q.m, 1.5), true); });
  T.off(S.pits); T.put('pits', S.pits, undefined, false); for (const g of [S.root, S.pile, S.nest, S.stump]) T.off(g);
  T.hide(S.blade); T.put('blade', S.blade, undefined, false); T.hide(S.ball); T.put('pball', S.ball, undefined, false);
}
