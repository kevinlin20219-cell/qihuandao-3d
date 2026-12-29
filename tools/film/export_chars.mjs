// 把游戏里的人物包（meshopt + KTX2）解开成 Blender 能读的普通 GLB：node tools/film/export_chars.mjs 输出目录
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dequantize, prune } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs'; import { createRequire } from 'node:module';
const R = new URL('../../', import.meta.url).pathname, OUT = process.argv[2]; await MeshoptDecoder.ready;
const src = fs.readFileSync(R + 'node_modules/three/examples/jsm/libs/basis/basis_transcoder.js', 'utf8'); const m = { exports: {} }; new Function('module', 'exports', 'require', '__dirname', '__filename', src + ';module.exports=BASIS')(m, m.exports, createRequire(import.meta.url), R, R);
const B = await m.exports({ wasmBinary: fs.readFileSync(R + 'node_modules/three/examples/jsm/libs/basis/basis_transcoder.wasm') }); B.initializeBasis();
const png = async (u8) => { const f = new B.KTX2File(new Uint8Array(u8)); f.startTranscoding(); const w = f.getWidth(), h = f.getHeight(), n = f.getImageTranscodedSizeInBytes(0, 0, 0, 13), d = new Uint8Array(n); f.transcodeImage(d, 0, 0, 0, 13, 0, -1, -1); f.close(); return sharp(d, { raw: { width: w, height: h, channels: 4 } }).removeAlpha().png().toBuffer(); };
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), KEEP = /^(idle|run|run_natural|walk|walk_natural|cheer|call_signal_raise)$/;
for (const n of ['youyou', 'tangtuan', 'hanhan', 'paipai', 'beibei', 'oudi', 'jiaxun', 'jiashuo']) {
  const d = await io.readBinary(new Uint8Array(fs.readFileSync(`${R}site/models/v2/${n}.wasm`))), r = d.getRoot();
  for (const t of r.listTextures()) { t.setImage(new Uint8Array(await png(t.getImage()))).setMimeType('image/png'); }
  for (const a of r.listAnimations()) if (!KEEP.test(a.getName())) a.dispose();
  await d.transform(dequantize(), prune()); for (const e of r.listExtensionsUsed()) e.dispose();
  await io.write(`${OUT}/${n}.glb`, d); console.log(n, r.listAnimations().map((a) => a.getName()).join(), r.listMaterials().map((q) => q.getAlphaMode()).join());
}
