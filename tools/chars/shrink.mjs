// 把某些材质的贴图缩小：node shrink.mjs 输入.glb 输出.glb 材质名片段 颜色边长 法线边长
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import sharp from 'sharp';
const [i, o, key, c, n] = process.argv.slice(2); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(i);
for (const m of d.getRoot().listMaterials()) if (m.getName().includes(key)) for (const [t, s] of [[m.getBaseColorTexture(), +c], [m.getNormalTexture(), +n], [m.getMetallicRoughnessTexture(), +n]]) if (t) t.setImage(new Uint8Array(await sharp(t.getImage()).resize(s, s, { kernel: 'lanczos3' }).png().toBuffer())).setMimeType('image/png');
await io.write(o, d);
