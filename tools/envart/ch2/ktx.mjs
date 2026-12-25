// 把大贴图压成显卡直接能用的 KTX2：显存只占原来的四分之一。用法：KTX=装了 ktx2-encoder 的目录 node ktx.mjs 输入.rgba 宽 高 输出 uastc|etc1s [srgb]
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [, , src, w, h, out, mode, srgb] = process.argv; const d = path.resolve(process.env.KTX || '.', 'node_modules/ktx2-encoder/dist/node/index.js');
const { encodeToKTX2 } = await import(pathToFileURL(d).href); const data = new Uint8Array(fs.readFileSync(src));
const u = mode === 'uastc'; const r = await encodeToKTX2(data, { isUASTC: u, needSupercompression: u, enableRDO: u, rdoQualityLevel: 1.0, uastcLDRQualityLevel: 2, qualityLevel: 255, compressionLevel: 2, generateMipmap: true, isPerceptual: !!srgb, isSetKTX2SRGBTransferFunc: !!srgb, isKTX2File: true, enableDebug: false, imageDecoder: async (b) => ({ width: +w, height: +h, data: b }) });
fs.writeFileSync(out, r); console.log(path.basename(out), (r.byteLength / 1024) | 0, 'KB');
