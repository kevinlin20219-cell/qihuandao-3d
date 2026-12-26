# 通用精修资源（分支 art-hero）

开工说明在项目文档 `claude/主资产精做开工说明_v0.1.md`。这里只写格式和怎么用。

## 东西放哪

| 位置 | 内容 |
|---|---|
| `tools/envart/hero/` | 做资源的脚本、Blender 源、本文件、清单 `LIST.md` |
| `site/models/hero_v1/hero.wasm` | 全部通用模型，一个包 |
| `site/models/hero_v1/*.webp` | 通用贴图，各章共用同一个文件，玩家只下载一次 |

## 模型格式

和第一到五章的 `models.wasm`、`common.wasm` 完全一样，用 `heropack.py` 读写：

```
python3 tools/envart/hero/heropack.py ls    site/models/hero_v1/hero.wasm
python3 tools/envart/hero/heropack.py check site/models/hero_v1/hero.wasm
python3 tools/envart/hero/heropack.py take  site/models/hero_v1/hero.wasm site/models/ch1_env/common.wasm rockA
```

- 单位米，y 朝上，原点在贴地的中心，底部往地下多留 10%–15%。
- 名字：近模 `rockA`，中模 `rockA_m`（可不做），远模 `rockA_f`。面数超过 400 的都要有远模。
- 顶点颜色：R = 遮蔽（255 不挡光），G = 随风摆的程度（树干、石头写 0），B = 随机数或材质，A 平时写 0。
- **颜色的 A 通道，第一、四、五章的草和叶子另有用处**（例如第四章记的是叶团大小）。石头和树干写 0；草和叶子搬进这几章之前，先看那一章引擎里怎么用 `vcol.a`。
- 贴图坐标 0–1。叶子要指到哪张图集，写进 `LIST.md`。

## 各章怎么拿

1. 精修窗口先把最新的 `dev` 合进自己的分支。
2. `take` 把模型拷进本章的包，在本章的 `chN_world.ts` 的 `lod` 里登记，再在布点脚本里摆。
3. **本章重新打包会冲掉拷进来的模型**，所以把 `take` 那一行写进本章的打包脚本最后。
4. 同一个模型在各章的光照下不一样，搬完先在本章拍一张看。
5. 第六章不是这个格式（`ch6.wasm`，零件在 `tools/envart/ch6/kit.py` 里拼）：用 `heropack.read()` 读出顶点，再交给它自己的 `bake6.py`、`pack6.py`。
6. 要改通用模型，写给 `art-hero` 窗口，不在章节里另改一份。

## LIST.md 每件写一行

名字、面数（近／中／远）、大小、用哪张贴图、适合哪几章、第几版、评审分。
