# 第五章素材：怎么重新生成

中间文件都放在 `OUT`（默认 `/home/claude/e5`），成品打包到 `site/models/ch5_env/`。`export OUT=/home/claude/e5` 以后，在 `tools/envart/ch5/` 里跑。需要 `pip install bpy opencv-python scipy scikit-image fast-simplification --break-system-packages`。

## 新机器第一次要先跑（公用脚本，只跑一次）
1. `python3 ../tiles.py`、`python3 ../veg.py`、`python3 ../rocks_hi.py`、`python3 ../ch2/veg2.py`：草地石头底图、石头、叶子底图（`det0/det0b/det1`、`rocks`、`rocks_hi`、`leaf2`）。
2. `python3 bl_plants.py azal azalP`：杜鹃（Blender）。
3. `python3 bl_sakura.py`、`python3 bl_leaf6.py`：樱花、绿叶、灌木、竹枝的格子（Blender，出到 `$OUT/bl6`）。
4. `python3 sak_tex.py`：树皮、木纹、落花。

这一套没有在全新的机器上从头跑过，第一次跑完请和仓库里的成品比一眼。

## 平时改东西
`terrain → plants5 → sakura → fit_trees → bake → props5 → far5 → pack5`，改哪个就从哪个往后跑：`bash dev/regen.sh sakura fit_trees bake props5 pack5`（跑完自动构建，在 8812 开服务）。

**只改樱花树形时不用 Blender**：树的形状只看格子的名字，不看图。`$OUT/bl6/` 里放同名的占位图就能跑 `terrain → sakura → dev/hang.py → props5`，再把 `sak5.bin`、`props5.bin` 拷成 `site/models/ch5_env/` 里的 `.wasm`；`sak5.webp` 不要拷（占位图是假的）。12-27 用原版脚本这样跑过，两个文件和仓库逐字节一样。`dev/hang.py` 代替 `bake.py` 算横枝高度，树的位置和朝向都不会变。

| 想改什么 | 改哪里 |
|---|---|
| 樱花树形 | `sak_trees.py`（A–H 八种）；长法和粗细在 `tree6.py` |
| 回声大树 | `sak_big.py` |
| 绿树 | `sak_green.py`；竹、灌木、花草在 `plants5.py` |
| 树的贴图、近中远三档 | `sakura.py` |
| 摆在哪 | `trees5.json`、`bake.py`；路边树的树形和朝向由 `fit_trees.py` 挑 |
| 花和树皮怎么发光 | `src/level/ch5_sakura.ts` |
| 支线道具（音符石、树根洞、叶子堆、宝宝的窝、圆木片、坑边石子） | `side5.py`，几秒钟，直接写 `site/models/ch5_env/side5.wasm` |
| 大树旁的赏花席（红伞、席子、漆桌、团子食盒……） | `hanami5.py`，几秒钟，直接改 `props5.wasm`（`st_hana` 大件、`hana1` 桌上小件，22 米外不画）。**重跑 `props5.py`、`pack5.py`、`hero5.py` 以后都要再跑一次**，和 `fix_mirror.py` 一样 |
| 沙圈上的七个空坑 | 画在砂面着色器里：`ch5_sakura.ts` 的 `sand()`，`pit` 管看不看得见 |
| 地面、天空、云、湖 | `src/level/ch5_envbase.ts`、`ch5_mirror.ts`；草坪 `ch5_lawn.ts` |

## 通用石头、树、灌木、蕨和竹子（12-28 接上）
- **`pack5.py` 会冲掉它们，之后一定要再跑 `python3 hero5.py`**。它从固定的旧布点（文件里的 `BASE`）开始，只改名字和大小，位置朝向不动；重新布点以后先提交一次新的 `place.wasm`、`models.wasm`、`leaf5.webp`，再把 `BASE` 换成那个提交号。
- 通用模型更新了，也是重跑这一个。颜色在 `src/level/ch5_envbase.ts` 的 `HERO5`；远近切换在 `ch5_world.ts` 的 `LOD`。
- 竹子：造型在 `bamboo5.py`（近处五种、远处两种），竹枝贴图 `bl_bamboo5.py`（要 bpy，成品在 `bl_out/`），贴在 `leaf5.webp` 右上两格（原来阔叶和松针的格子，换了通用树以后空出来的）。
- 手绘地面和水面接在 `ch5_world.ts` 的 `load()`：花湖 `ripple: .3`，倒影才不碎；沙圈 `skip: [[0, -1, 4]]`，不铺碎石子，砂纹才看得清。石头压暗用 `tint`，在 `ch5_envbase.ts` 的 `heroMats`。针叶树直接用 `LEAF_PINE`，不另写颜色。
- 坑：`tools/cloud/mk.sh` 用硬链接拼站点，直接改 `site/` 里的素材会连已经构建好的目录一起改。要留旧版对比，先把那几个文件换成独立拷贝。
- 评审底图 `base/`、成绩册 `score.json`：底图是接通用资源以前的画面；没查到单张分的 11 个机位按整章平均 7.90 倒推。

## 看效果
- 评审图：`python3 review.py "http://localhost:8812/?intro=0&quality=high&warm=0&env_manifest=" 输出目录 [04,08,…]`，全套约 8 分钟。
- `dev/crown.py A`（换字母，`big` 是回声大树）看花冠，一两秒一张，不用进游戏。
- `dev/skel.py` 只画树的骨架，几秒一张，查断枝最快；`dev/crop.py` 拼放大图；`dev/vars.py 机位 '["js"]'` 临时藏掉某样东西再拍；`dev/c6.py` 看花叶格子；`dev/solo_check.py` 本地打开打包好的试玩页。

## 花团（12-27 起，八种樱花和回声大树都用）
- 每棵树先定十来个花团（`S.lobes`：中心、横半径、竖半径），大枝伸到团底下，细枝只在团里长；`skin` 在团表面铺一层花，`shade` 按团上浅下深、团缝里更深。想改树冠胖瘦，改花团就行。
- 没开花的树（12-27 晚改）：六成卡先不画，剩下的每张卡是一根细枝，着色器在枝上画三四个圆花苞（`ch5_sakura.ts` 的 `vBd`）。花苞单独画会像飘着，一定要长在枝上；再密就像开了花（用户 12-27 说过太像开了）。没开花时树干多用一段近处的细模型（`openAt`）。
- 踢花瓣：`coverAt` 和地面着色器 `ground()` 是同一条算式，改一边要改另一边。
- 音符石的光在 `src/level/ch5_glow.ts`；着色器里 `pow` 的底数要防负数，否则整屏变黑。
- 回声大树的枝头：`sak_big.py` 里大枝 8.2 米以上贴着枝条长花簇；低了会像断树桩，不要往下挪。只改大树：跑 `sakura.py`，把 `sak5.bin` 拷成 `site/models/ch5_env/sak5.wasm`，别的都不用动。

## 踩过的坑
- 揉树干的范围是按枝条算的，枝条少了会把树根裁断；回声大树已经改成一定包住树根（`tree6.py`）。
- 着色器一行中间不能写 `//`，会把后面的代码吃掉。
- 减面会把细枝减没，`tree6.py` 的 `cut_` 会检查并多留面，不要绕过。
- 「抹平树杈」只能用在粗树干上；细干树会被抹断。
- 修枝（`ch5_sakura.ts` 的 TRIM）只修半径 4.6 厘米以下的，调高会把主枝剪断。
- 素材里不能有长度为零的朝向，泛光会让整个画面变黑。

## 评审机位
`cams_review.json` 从 12-27 起多了支线十个（`s1`–`s10`），只加不改。
