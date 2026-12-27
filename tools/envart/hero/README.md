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
- 顶点颜色：R = 遮蔽（255 不挡光），G = 随风摆的程度（树干、石头写 0），B = 随机数或材质，A 平时写 0。通用石头：B = 0 近看的石头、128 树根、255 岩壁和碎石；A = 255 是左右反过来的那一份。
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

## 石头怎么做、怎么改

| 文件 | 做什么 |
|---|---|
| `rocks_def.py` | 每件石头一刀一刀的定义：大块摆哪、多大、往哪边斜、劈几层、砸几个口子、裂缝从哪到哪。**要改造型只改这里**。主石 B–F 用 `_ch()` 几大块叠出来（原来照旧石头外壳切，个个宽底窄顶像融蜡，不用了）；小石头还是用 `hull()` 和量来的 `HULL` |
| `sculpt.py` | 工具：距离场雕刻、劈岩层、棱角缺口、裂缝、填夹缝、草皮和青苔的厚度 |
| `paint.py` | 上色：大面分明暗 → 棱线提亮 → 凹处压暗 → 笔触。颜色画在图集里，法线是模型空间的 |
| `detail.py` | 做 `hero_rock_d`：512 见方、四边接得上的近处细节（小凿面、细裂纹、苔藓小叶） |
| `build.py [名字…]` | 雕 → 减面 → 展开 → 画图集 → 写 `hero.wasm`，岩壁每件约 40 秒。`Q=2` 粗糙快做。左右反过来的 `x` 份自动生成。打包时会查每件的面是不是朝外（树根曾经整根翻在里面，画出来只剩几条黑边）。需要 `pip install bpy xatlas scikit-image numba --break-system-packages` |
| `look.py` | 不进游戏快速看一眼，几秒一张 |
| `cliffs.py` | **沿崖边自动排岩壁**：给高度图，`rims()` 找崖边线，`lay()` 一块接一块排好、跟着拐弯、按崖高缩放、同一种隔开至少两块，有五种时至少三块（镜像也算同一种）、接缝脚下堆碎石，`holes()` 查有没有漏缝。各章都能用 |
| `try_ch1.patch`、`try_ch1.py`、`try_wall.py` | 放进第一章的全部改动：代码补丁，和换模型、换布点、推后旧崖面的脚本 |

青苔不画在颜色贴图里，只在透明通道记多少，颜色在着色器里算（`hero_rock.ts` 的 `HERO_MOSS` 三个颜色：暗、中、亮）。第六章要雪、第三章要夜里的冷绿，换这三个数就行，贴图不用重做。

材质是新的一类 `hero`（补丁里的 `src/level/hero_rock.ts`），普通石头的材质认不得这种图集。各章引擎里要加三处：读三张贴图、建一份材质、`lod` 里 `kind: 'hero'`；照补丁里 `ch1_envbase.ts` 的写法抄。

第一章里重看：

```
git apply --3way tools/envart/hero/try_ch1.patch && git reset -q && python3 tools/envart/hero/try_ch1.py
tools/envart/ch1/dev/regen.sh ts && tools/envart/ch1/dev/go.sh /tmp/new 05_vine,10_rock,12_bridge,13_canyonE,14_water
```

只换桥右手边一段：`ONLY=near python3 tools/envart/hero/try_ch1.py`。换回旧的：`try_ch1.py old`。

看完还原：`git checkout -- src/level site/models/ch1_env && rm src/level/hero_rock.ts`。`try_ch1.py` 每次都从 `origin/dev` 的旧文件重新换，重复跑结果一样；第一章重新布点（`bake.py`）以后要再跑一次。

换岩壁时草木、石头怎么动（`try_wall.py` 里都是自动的）：嵌在崖上的旧石板和崖沿的旧小石头拿掉；长在崖上的草木挪到新台子上，挪不到的去掉；崖沿、台沿重新挂藤；人走得到的崖边照旁边的密度种真草；旧崖面平着往后推到新岩壁里面，水面附近的旧崖脚压到水下（不然会从新石头中间露出来）；最后把压在石头里的草木抬到面上或者拿掉。踏脚石只换旧版看得见的，有七十来块旧的整块埋在土里，不换。大石头脚下补一圈草。只动看得见的东西，碰撞不动。

**做岩壁容易犯的错**（都犯过）：贴一堆差不多大的长方块会像砖墙，要宽窄高低都不一样、一直通到崖脚；横架一根平底的大石头像人搭的，底边要斜；棱线上又短又陡的小缺口会变成一个个圆孔，像螺丝孔；凹处压得太黑像挖穿了。

## 树怎么做、怎么接

- `trees_def.py`：一棵树 = 一行骨架（树干高、粗、倾斜、板根几条）加一张叶团表，每团写方位、离树干多远、多高、多大、多厚，再加三四个大小不同的鼓包。改树形就改这张表。
- `trunk_bl.py`：近看的树干、主枝、板根在 Blender 里各做成实心管子，体素重建接成一整块，再雕板根的棱、树瘤和疤，减面，按管子方向铺树皮，遮蔽用射线真的算。远模还是简单管子。
- `bark_bl.py`：树皮先雕高度（长条厚皮互相咬合），再用 Blender 拍遮蔽。木头的贴图坐标存的是「第几张树皮 ÷ 16」，着色器里乘回来。
- `leaf_bl.py`：叶簇用均匀的光拍，**整簇不许半边亮半边黑**：叶簇在树上朝向是乱的，留着就拼成迷彩。
- 叶团里面有一颗满铺叶面的实心芯子，外面插叶簇；法线用整团的大形，所以远看是一团一团的明暗，不碎。
- 顶点颜色：R 天光遮蔽，G 摇摆，B 随机（叶）或青苔（树干），A 255 = 叶、0 = 木。
- `hero_leaf.ts`（在 `try_tree.patch` 里）是材质。`LeafLook` 一种颜色一份：第一章 `LEAF_GREEN`、金色 `LEAF_GOLD`、第四章 `LEAF_AIRY`。叶团底下发黑就加大 `lift`。
- 试摆：先照上面把石头接好，再 `git apply tools/envart/hero/try_tree.patch`，跑 `python3 tools/envart/hero/try_tree.py`。补丁同时改第一章和第四章；只要一章就 `--include='src/level/ch4_*' --include='src/level/hero_leaf.ts'`。第四章的部分不依赖石头。
- 坑：实例池按模型名分，同一个模型要两种颜色必须另起名字（`treeG` = 金色的 `treeA`）；近模、远模要一样多、按顺序对应，不然走近时会换成另一棵树。
- 试过、盲评反而退步的做法（12-27，别再走一遍）：树顶叶簇全顺着球面铺、树皮加密一倍；在 Blender 版上把远处单片叶子的深浅收掉大半、亮面压暗（平均从 7.65 掉到 7.4）。画面更整齐，但七位评审里看这几版的三位给的分都不如前面，说像「迷彩」「西兰花」「鳞片苔藓球」。那一版整套存在云端 `/home/claude/w_hero/tree_v7`，没进仓库。
- 又试过、对打输给选定版的做法（12-27 中午）：叶团之间补叶堵洞、细枝不出杆、叶团芯子和遮蔽下限改亮、垂叶减少又缩小。冠底变成一刀切的板子，枝头像断茬；四次对打平均 7.3，选定版 7.5，只有橙树调亮留了下来（`LEAF_GOLD`）。那一版整套在云端 `/home/claude/w_hero/tree_v15`，没进仓库。
- 打分（用户 12-27 定）：只请固定裁判甲、乙，规则在项目文档 `claude/评审标准_v2.md`，裁判卡和打乱工具在 `tools/review/`。树的固定机位是 `cams_review_ch1.json`（5 张）和 `cams_review_ch4.json`（只用 `t4a`、`t4b`），都是玩家看得到的平视角度，俯看不放进去。
