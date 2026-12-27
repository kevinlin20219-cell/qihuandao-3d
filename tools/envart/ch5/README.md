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

| 想改什么 | 改哪里 |
|---|---|
| 樱花树形 | `sak_trees.py`（A–H 八种）；长法和粗细在 `tree6.py` |
| 回声大树 | `sak_big.py` |
| 绿树 | `sak_green.py`；竹、灌木、花草在 `plants5.py` |
| 树的贴图、近中远三档 | `sakura.py` |
| 摆在哪 | `trees5.json`、`bake.py`；路边树的树形和朝向由 `fit_trees.py` 挑 |
| 花和树皮怎么发光 | `src/level/ch5_sakura.ts` |
| 地面、天空、云、湖 | `src/level/ch5_envbase.ts`、`ch5_mirror.ts`；草坪 `ch5_lawn.ts` |

## 看效果
- 评审图：`python3 review.py "http://localhost:8812/?intro=0&quality=high&warm=0&env_manifest=" 输出目录 [04,08,…]`，全套约 8 分钟。
- `dev/skel.py` 只画树的骨架，几秒一张，查断枝最快；`dev/crop.py` 拼放大图；`dev/vars.py 机位 '["js"]'` 临时藏掉某样东西再拍；`dev/c6.py` 看花叶格子；`dev/solo_check.py` 本地打开打包好的试玩页。

## 踩过的坑
- 着色器一行中间不能写 `//`，会把后面的代码吃掉。
- 减面会把细枝减没，`tree6.py` 的 `cut_` 会检查并多留面，不要绕过。
- 「抹平树杈」只能用在粗树干上；细干树会被抹断。
- 修枝（`ch5_sakura.ts` 的 TRIM）只修半径 4.6 厘米以下的，调高会把主枝剪断。
- 素材里不能有长度为零的朝向，泛光会让整个画面变黑。
