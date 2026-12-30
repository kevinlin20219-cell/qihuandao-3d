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
- 12-27 下午（固定裁判甲、乙打分）：中午那版（叶团之间补叶、细枝不出杆、调亮）单独看树比上一版好，拿它接着修成现在这版。修掉的毛病和原因：叶团的平边和尖角 = 里面的实心芯子露出来了，要把芯子磨平、底面往里收，底面也铺叶簇；主干顶端像锯断 = 收口太短，要一路收尖伸进冠里；白洞 = 离得远的两团之间没补叶。
- 打分（用户 12-27 定）：只请固定裁判甲、乙，规则在项目文档 `claude/评审标准_v2.md`，裁判卡和打乱工具在 `tools/review/`。树的固定机位是 `cams_review_ch1.json`（5 张）和 `cams_review_ch4.json`（只用 `t4a`、`t4b`），都是玩家看得到的平视角度，俯看不放进去。
- 岩壁、石头这轮（12-27 下午）记下的：柱子靠下的那一刀法线不能朝下，不然下端收成倒尖角、像悬着；大石板分 7–9 层、上下两截错开，就不平；缺口（`bites`）别砸在两块石头的中缝边上，一道横口像张嘴，整块像人脸；亮棱只留朝上朝光的，不要四周描一圈。石头和岩壁的固定机位是 `cams_review_rock.json`（6 张）。
- 12-27 傍晚这轮记下的：树根要和石头咬合，靠的是石头贴图上沿着根画一道暗缝、两边长苔（`build.py` 的 rockA 那段），光改根的形状没用；岩壁只调颜色和细节评审看不出来，要换形状；枝在重建时比格子细就会断，半径至少 1.25 格；每棵树的树皮用 `vH` 改纹路长短和深浅。改了 rootA 要先建 rootA 再建 rockA。
- 12-27 晚这轮记下的：岩壁上画竖向水渍，出来是满墙短黑划痕，两位都点名，删掉了，冷暖用 11 米大小的大片变化；近处细节层太强会在岩壁上显出网格，岩壁 0.4、石头 0.8 正好；叶团摆在哪里靠随机数的先后顺序，加小叶子要用单独的随机数，不然整棵树的叶团都会挪位、冒出尖刺和白洞；主干顶露断口，沿着收尖的那段裹一圈叶簇盖住。图集是 2048×2560，改大小以后每件都要重做。

## 针叶树怎么做、怎么接

- `pines_def.py`：云杉 = 一张「枝裙」表（多高、多宽、几根、多垂），每层三圈枝，里头一圈暗芯子，层和层之间留暗缝。松树借 `trees_def.py` 的叶团，叶簇换成松针。
- `pine_bl.py`：针叶枝在 Blender 里一根针一根针摆出来再拍，借 `leaf_bl.py` 的灯和相机。
- 试摆：石头、阔叶树的补丁都打好、脚本都跑完以后，`git apply tools/envart/hero/try_pine.patch`，再跑 `python3 tools/envart/hero/try_pine.py`（加 `old` 只摆位置、不加小杉，用来拍旧版）。**脚本里的「试看台」只为拍图，在开阔地上硬摆了几棵、挪走了别的树，正式接进章节时不要用。** 材质是新的一类 `hpine`，照补丁里抄。固定机位 `cams_review_pine_ch1.json`、`cams_review_pine_ch4.json`（第一张 zz0 是空拍，等场景加载完，不用）。
- 坑：大枝几乎是平着长的，平视会侧对镜头，「侧过来就藏」的界限要放宽（`graze: 9`），不然枝全没了只剩光杆；松针团正好相反，放宽了会拉成又长又弯的叶子，所以单独 3.2。松针簇不能画成正面的圆团，会像一个个圆盘，要画成从根往上散开的刷子。枝太密会糊成裹毛的圆锥，芯子要收小、留暗缝。
- 针叶树最后一轮记下的：枝片做窄、根数加三成，比改贴图管用；松冠的明暗交界要打散，但打散过头就是迷彩（法线抖动 0.1、遮蔽抖动 10% 正好，0.3 就花了）。

## 灌木、蕨、藤怎么接

- 前三个补丁（石头 → 阔叶树 → 针叶树）打好、脚本跑完以后，`git apply tools/envart/hero/try_low.patch`，再跑 `python3 tools/envart/hero/try_low.py`。针叶树那步用 `try_pine.py nostage`，不搭试看台。固定机位 `cams_review_low_ch1.json`、`cams_review_low_ch4.json`（第一张 zz0 是空拍）。
- 只换模型，位置、大小、朝向用原来的布点：`bushA` → shrA／shrA_b／shrC（第四章树篱 → shrD），`bushB` → shrBf／shrB，`fern` → fernA，`ivy` → vineA／vineB／vineC。石门两边专门贴着拱形长的 `ivyW`、`ivyE`、绣球花、浆果丛没换。
- `hero_leaf.ts` 又加了两个开关：`near`（离镜头多近开始藏，矮植物要短，不然走到跟前就没了）、`bloom`（小花的颜色）。蕨在着色器里单独压深、偏青一点，不然和草混在一起。
- 坑：蕨的羽片要画成一整片带圆齿的叶子，拆成一粒粒小叶近看像针织布；爬藤叶画大一点，太小会糊成西兰花；墙上的藤要沿墙顶铺开、底边长短不齐，堆成一坨就像挂了丛灌木；灌木的卡片朝上平躺时，平视会拉成大叶板，侧过来就要藏。

## 樱花树怎么接

一章两步，不用改引擎，和前面四个补丁谁先谁后都行：

1. 把 `src/level/hero_sakura.ts` 拿进来：`git apply --include='src/level/hero_sakura.ts' tools/envart/hero/try_sakura.patch`。这是共用文件，**各章一字不差，不要改**；别的章已经加过就不用再打。
2. 在自己的 `chN_world.ts` 里，`load()` 成功以后加一行 `await addSakura(this, { … })`。写法照补丁里那一章抄，或者直接打自己那一章：`git apply --include='src/level/ch3_world.ts' tools/envart/hero/try_sakura.patch`。

它读原来的 `cherry` 布点，树还站在老位置、大小相近；旧樱花自动藏起来，花瓣照样从原处飘。读不到文件就留着旧树，只在控制台提醒。**碰撞没动。**

| 章 | 谁来接 | 几棵 | 用哪几种（从西到东） | 要注意 |
|---|---|---|---|---|
| 第一章 | `play-ch12` | 2 | F A | 两棵都在远处，路尽头那棵是这段路的目标，要看得见 |
| 第二章 | `play-ch12` | 5 | E A F D B | 漂流时要看得见最东边那两棵 |
| 第三章（夜里） | `art-ch13` | 3 | F H A | 颜色和环境光照补丁里的数（`tint [.36,.52,.47]`、`amb .75`），再亮就发紫。**最西边那棵挂着「岛之碎片」**：碎片在 (-19.3, 3.9, 28.9) 不能动，树的朝向 3.7、大小 1.05 是按玩家从草地看过去算的，换了会把碎片埋进花里 |
| 第四章 | `art-ch47` | 12 | A F E B G C 轮着来 | 只换树，院子别的不动 |
| 第五章 | `ch5-dev` | – | 不用接 | 用自己那套，会从花苞开到满树，这里只有盛开的 |
| 第六、七章 | 各自窗口 | – | 现在没有樱花布点 | 要种就先在自己的 `bake.py` 里布 `cherry`。雪、夜色、雾用 `tint`、`amb`、`patch` 传进去。雪地没试过 |

参数：`kinds` 从西到东（x 从小到大）每棵用哪种，不够就轮着来；`tweak(t, i)` 单独改第 i 棵的位置、朝向 `yaw`、大小 `s`；`scale` 整体放大，默认 1.3；`patch(s)` 加自己章的着色器补丁。

- 接完要查：整章通关、来回切章内存、有没有树冠挡住镜头或任务物件。
- 看图：`python3 tools/envart/hero/sak_shot.py 网址 输出目录 ch1,ch2,ch3`，前面加 `OLD=1` 拍旧樱花。
- 第五章改了树形或花图，重跑 `python3 tools/envart/hero/sakura_take.py`，第五章的文件只读不改。
- 坑：第三章原先挑了八重樱，花团正好把碎片盖住，要按玩家眼睛的位置算遮挡，不能只看碎片离枝多远。

## 手绘地面、水、小苗怎么接（第四到六批）

都是独立小模块，不改引擎，碰撞和玩法不动。读不到贴图就保留旧样子，只在控制台提醒。

**先拿共用文件**（和别的补丁谁先谁后都行；几章要一字不差，不要改）：

```
git apply --include='src/level/hero_*.ts' tools/envart/hero/try_ground.patch
git apply --include='src/level/hero_sprout.ts' tools/envart/hero/try_sprout.patch
```

别的章已经加过的文件就不用再打。两个补丁里还带着我在各章试摆的写法。**`chN_world.ts` 那几段和樱花补丁改的是同一行，两个都要的话，手工把几行并进同一个 `load()`**：

```ts
async load() { const ok = await super.load(); if (ok) { await addSakura(this, { … }); await addGround(this); await addFoam(this); } return ok; }
```

### 地面 `addGround(this, { … })`

换掉本章地面的土路、草皮、卵石三层细节，草和土的交界按高低咬合，路边带一溜碎石子。哪里是路、什么颜色还是本章定。

| 章 | 谁接 | 参数 |
|---|---|---|
| 一、二 | 本章画面归谁谁接 | 不用写 |
| 三（夜里） | `art-ch13` | `{ relief: 1.4 }`，灯一照石子有明暗 |
| 四 | 不用接 | 它自己的泥地、草皮是在 Blender 里铺的，着色器写法也不同 |
| 五 | `ch5-dev` | 不用写 |
| 六、七 | 各自窗口 | 地面着色器要是照前几章的写法，能直接接；控制台报「手绘地面接不上」就是写法不同，要自己取贴图。雪地没试过，先把 `turf` 调小 |

`path`、`turf`、`gravel` 是三层各用多少（0 = 用原来的），`relief` 是高低明显多少。

### 水面白沫 `addFoam(this, { … })`

白沫换成手绘的花边沫，顺着原来的水流走；静水里加一层很淡的亮网；岸边加一道细水线。第三章夜里用 `{ tint: [.62, .72, .86], shore: .85 }`，第五章 `{ shore: .6 }`，第一、二章不用写。`shore` 太大，岸边会冒出一块块白片。

### 瀑布 `addFall(世界, { … })`

`streams` 一股一股写，每股几个点 `[x, y, z, 宽]`，从上往下：相邻两点差不到 0.3 米当平流，差得多就按落水的弧线走。最好一宽两窄，中间撞一次石台。`foot` 是落点白沫圈，`hide` 藏旧瀑布，`rocks` 借本章的石头摆分水石，`tint` 调颜色。第一章的数在 `try_ground.patch` 的 `ch1_world.ts` 里，照抄就行；`rocks` 写的是本章石头模型的名字，没换通用石头的章要写自己的旧名字（`rock0`、`rock2` 这些）。第二章的瀑布本来就分股，没换。

### 石砖、木板 `paintWall(材质, 贴图, { … })`

给任意道具、墙、地板的材质贴一层，不用展 UV。`const t = await wallMap('plank')`（或 `'brick'`），离开本章时 `t.dispose()`。`turn` 转 90 度，`world` 按世界坐标贴（几件拼一起要对得上时用），`shift` 错开。只在方块上试过，没放进哪一章。

### 小苗 `HeroSprout`

`const s = await HeroSprout.load('young', { origin: 'mid' })`，把 `s.g` 放进原来的花盆组，每帧 `s.update(dt, 秒)`，离开时 `s.dispose()`。`origin: 'mid'` 是原点在盆身中间，给 `ch5_hold.ts` 双手抱用；`r` 是盆口半径。

- **第四章**（`art-ch47`）：`bud`，照 `try_sprout.patch` 的 `ch4_art.ts`。旧零件藏起来、由玩法接着动，新芽跟着旧茎的高度长出来。
- **第五章**（`ch5-dev`）：`young`，照补丁的 `ch5_art.ts`；大树唱完歌从三片叶长到四片。
- **第六章**：`young`。原来喝到水新长的那片叶子 `bud` 不要了，改成 `s.set(4)`，没喝之前 `s.set(3, true)`。**没试过。**
- **第七章**：`big`。方法名和 `ch7_mist.ts` 的 `Sprout` 一样（`set`、`lean`、`stretch`、`tip`、`bare`、`update`），`load` 是异步的，先建一个空的 `g`，读到以后放进去。原来 `ch7_dress.ts` 里换叶子、换茎、换盆的几行去掉。抱在胸前时最高的叶子会挡到脸，和旧的一样高，嫌挡就把整盆缩小或把苗歪一点。**没在第七章里试过**，只在第五章临时摆出来看过。

拍图：`hshot.py 网址 输出目录 机位.json`，机位有 `cams_ground.json`、`cams_water.json`、`cams_sprout.json`；第四章的小苗用 `tools/envart/ch4/review.py` 配 `cams_sprout_ch4.json`。

重画：`ground.py`（约 20 秒）、`water.py`、`wall.py`、`sprout.py`。

坑：地面一开始在草慢慢变稀的地方碎成一块块黑绿斑，交界的咬合要看过渡有多宽，宽的地方浅一点；石子四周不要描深圈，像贴纸；瀑布落点的沫不要画成球，要边上散、半透明；水丝要跟着大块起伏左右摆，不然像挂面；宏的参数名不要叫 `a`，会把 `.a` 一起换掉，整片地面编译不出来。

## 第一章点名的六条怎么接（12-27 晚）

树干接缝、树顶像断桩、青苔像贴片、主石上半截发黑、石面小圆坑、远处树干亮橙。模型和贴图（`trees.wasm`、`hero_rock_d.webp`）已经换成新版，还要两步：

1. **改共用文件，只做一次**：`git apply tools/envart/hero/fix_ch1six.patch`，改 `hero_leaf.ts`、`hero_rock.ts`。照 `dev` `e6cf0d4` 里的版本做的，合并 `art-hero` 时一起打，各章合 `dev` 就有。不要各章自己打。
2. **把新的树拷进本章的包**：第一章重跑 `tools/envart/ch1/hero1.py`，第三章 `ch3/hero3.py`，第四章 `ch4/hero4.py`。不重跑也不会坏，只是树还是旧的。

- 石头不用重拷：贴图是共用的，几章会一起变。
- 老树（`treeC`、`treeC_b`）的外形没动，第一章的树洞不受影响。`treeA*`、`treeD*` 的主枝往外收细了，位置没变，碰撞不用改。
- 叶簇不许摆在树干正中：`tree()` 里的 `off()` 会把离树干太近的叶簇去掉。不然一片叶子横着切过树干，看着像锯平的桩。
- 木头顶点色的 A 现在有 0 到 0.4 的值：0.4 是树皮换方向的接缝，着色器在那里换成从侧面直着贴的树皮。自己写材质的章（第七章）判断叶子要用 A > 0.5，不能用 A > 0。
- 重做：`trunk_bl.py`（约 1 分半）→ `trees_def.py`；石面 `detail.py`（约半分钟）。

## 草、柳树、睡莲、石头入水怎么接（12-27 晚，第二章点名的）

模型在 `green.wasm`，柳树另有一张 `hero_willow.webp`，睡莲叶画在 `hero_low.webp` 里（老格子一个没动）。

1. **石头入水的白边、水下像方块**：改的是共用文件 `hero_rock.ts`，主对话合并时打一次 `fix_water.patch`，**要排在 `fix_ch1six.patch` 后面**。各章不用动，合 `dev` 就有。
2. **拿模型**：本章换模型的脚本（`hero2.py` 这类）最后加一行 `heropack.take(V1 + 'green.wasm', D + 'models.wasm', ['grass*', 'willow*', 'lily*'])`。同名的 `grass`、`grassT`、`lily` 会被换掉，位置和大小照旧。
3. **改代码**：`git apply --include='src/level/hero_*.ts' tools/envart/hero/try_green.patch` 拿两个共用文件，再照补丁里 `ch2_world.ts` 的写法，在本章 `lod` 里登记四行、`load()` 里加一句 `addGrass(this); await addWillow(this);`。

| 东西 | kind | 注意 |
|---|---|---|
| `grass`、`grass_b` 密草，`grassT` 高草 | `grass` | 颜色还是本章草地的颜色。夜里 `addGrass(this, { top: .12 })` 之类压暗，没试过 |
| `grassS`、`grassS_b` 路边短草，10 厘米高 | `grass` | 第二章没有这种布点，**没试摆过**，要自己撒点 |
| `willowA`、`willowB` | `hshr` | 必须配 `addWillow`，不配会贴成灌木叶。夜里、雪地用 `tint` 调 |
| `lilyA`（带花）、`lilyB` | `hlow` | 高度要正好是水位加 0.02，才跟着水面走；顶点色 G 必须是 0 |

- **第一章挂鸟窝的那棵柳树**（`ch1_props.ts` 的 `WILLOW`）：新柳树的枝不在老地方，换了鸟窝会悬空。那棵留旧的，或者换完重新对位置。
- 柳树的碰撞没动，新树干和旧的差不多粗（半径约 0.45 米）。
- 只在第二章试过，第一、三章没试。
- 重做：`green_paint.py` 画贴图（先把 `hero_low.webp` 还原成提交里的，免得反复压缩），再 `green_def.py`；`green_def.py trunk` 连树干一起重雕，要 Blender。
- 机位 `cams_green.json`，底图 `base/`，分数 `score.json`。

坑：柳树先后试过「一根一根贴柳条」，近看像粗绳，远看像拖把，比旧的还差；改成「一团团叶子卡片 + 一张帘子画十来根细柳条」才对。叶团的图不能从中心往四周长，会像棕榈叶，要都往外往下倒。帘子上端要弯四段以上，不然是直角折。

## 灌木深浅、石头近看怎么接（12-27 深夜）

- **改共用文件，只做一次**：`git apply tools/envart/hero/fix_shrub.patch`，排在 `fix_ch1six`、`fix_water` 后面。改 `hero_leaf.ts`、`hero_rock.ts`，主对话合并时打，各章合 `dev` 就有。
- **灌木**：一丛一个深浅，深、中、浅三种（`LeafLook` 的 `tones`，默认 `TONES`），团灌木、树篱、圆叶矮灌木都有，蕨和藤不变。各章照 `{ ...LEAF_SHRUB, … }` 写颜色的自动就有；不想要写 `tones: undefined`，想拉大或收小就自己给三组数。
- **石头**：`hero_rock_c.webp` 重画了主石和小石头，去掉等高线似的弯边和浅起伏上的亮线。模型和贴图坐标一个没变，不用重拷。岩壁没动。
- **第六章石头的弯纹还在一半**：另一半是第六章自己叠的石纹（`ch6_mat.ts` 里 `#ifdef HERO` 那行的 `tri6(1.,…)`）。试过把它关掉，交叉的弯线就没了，但石面变素；建议换成 `hero_rock_d.webp`（通用细节，蓝 = 深浅，红绿 = 法线）。归 `art-ch47`。
- **柳树**：`hero_willow.ts` 和 `green.wasm` 更新，远处不再冒黑点，柳条分了束。已经接过旧版的，重拷一次模型、换掉这个文件。

坑：远处细柳条去黑点，不能整棵垫亮，会变成一块没有明暗的绿板；要按遮蔽分上下。拍第二章的图，不要在同一次里先拍第一章，调色会被第一章冲掉，整张偏灰。

## 第二轮石头，和白桦、小花、浮空岛怎么接（12-28 凌晨）

- **改共用文件，主对话合并时打，按顺序**：先 `git apply tools/envart/hero/fix_shrub.patch`，再 `git apply tools/envart/hero/fix_stone2.patch`。第二个改 `hero_rock.ts`（近处石缝是一道干净的裂口、不再拉丝，苔边不发白）、`hero_water.ts`（白沫更碎更透）、`hero_willow.ts`（远处柳条不成一格格锯齿），新加 `hero_wild.ts`。各章合 `dev` 就有，不要自己打。
- **已经接过草、柳树、睡莲的章（第一、二、三章）**：`green.wasm` 更新了，重跑一次换模型的脚本。草丛底下多了贴地短草，柳树的叶顺着往下挂，睡莲一张一个深浅。
- **白桦、小花、浮空岛的模型**：`heropack.take(V1 + 'wild.wasm', D + 'models.wasm', ['*'])`。贴图 `hero_birch.webp` 不用拷，试玩包要带上。
- **代码**：照 `try_wild.patch` 里 `ch2_world.ts` 的写法登记 `lod`，`load()` 里加一句 `await addWild(this);`。这个补丁是第二章的试摆，主对话不要打，由管画面的窗口接。
- `try_green.patch`、`try_ground.patch` 里的共用文件已经在 `dev` 里了，不要再从补丁里拿，会退回旧的。

| 东西 | kind | 注意 |
|---|---|---|
| `birchA`（一根干）、`birchB`（两根干），远模带 `F` | `hleaf` | 树皮在 `hero_wild.ts` 里画；高约 8.4 米，树干和旧的差不多粗，碰撞不动 |
| `flW` `flY` `flP` `flB`，远模带 `F` | `hlow` | 同名换新，布点不动。比旧的高（花要露出草），草矮的章用小一点的缩放 |
| `isleA` | `hero` | 换掉旧的 `isle`；`isleV`（岛上旧的垂草）不用了，照补丁里那样登记成不画 |

- 必须配 `addWild`，不配会贴成别的图。三样的颜色都能乘：`addWild(this, { birch, flower, isle })`，夜里压暗，没试过。
- 只在第二章试过。机位 `cams_wild.json`。重做：`python3 wild_def.py paint`（重画白桦叶团）或不带 `paint`（只重搭模型）。

## 第三轮：石头 A 重雕，树、藤、水、地面各修一批（12-28 上午）

- **改共用文件，主对话合并时打**：`git apply tools/envart/hero/fix_six.patch`（`fix_shrub`、`fix_stone2` 已经在 `dev` 里了，不要再打）。改 `hero_grass.ts`、`hero_ground.ts`、`hero_leaf.ts`、`hero_rock.ts`、`hero_sakura.ts`、`hero_sprout.ts`、`hero_water.ts`、`hero_wild.ts`，没有新文件。各章合 `dev` 就有，不要自己打。
- **模型更新了**：`hero.wasm`（只有 `rockA`、`rootA`）、`trees.wasm`、`shrub.wasm`、`low.wasm`、`green.wasm`、`wild.wasm`。各章拷进了自己的包，**要重跑换模型的脚本才看得到**：第一章 `hero1.py`，第二章 `hero2.py`，第三章 `hero3.py`，第四章 `hero4.py`。名字、大小、原点都没变，布点不动。贴图不用拷。
- `rockA` 的石缝填浅了，外形差不多；第一章会照新形状重算碰撞，重跑以后通关一遍。`rootA` 是照着 `rockA` 长的，两个要一起拷。
- 第六章用的主石 B–F 没动。图集重存过一次，肉眼看不出差别。
- 只重做 `rockA`、`rootA` 时不要直接用 `build.py` 写出来的图集（别的石头会跟着再压一次）：从原图集换掉这两格再存，`hero_rock_c` 质量 90、`hero_rock_n` 质量 86，透明通道 100。
- `try_wild.patch` 还接得上（在 `fix_six` 后面打）。
- 单独看一样东西的机位和底图：`cams_six.json`、`base6/`、`score_six.json`。

## 第四轮：主石 A 用 Blender 重做，树、灌木、土路、石头入水各修一批（12-28 中午）

- **改共用文件，主对话合并时打**：`git apply tools/envart/hero/fix_seven.patch`（前面几个 `fix_*` 都已经在 `dev` 里了，不要再打）。改 `hero_ground.ts`、`hero_leaf.ts`、`hero_rock.ts`、`hero_sakura.ts`、`hero_sprout.ts`、`hero_water.ts`，没有新文件。各章合 `dev` 就有，不要自己打。
- **要重跑换模型的脚本才看得到**：第一章 `ch1/hero1.py`（主石 A、树根、树、灌木；石头碰撞会照新形状重算，**要通关一遍**）、第二章 `ch2/hero2.py`、第三章 `ch3/hero3.py`、第四章 `ch4/hero4.py`、第五章 `ch5/hero5.py`。名字、原点没变，布点不动。第六、七章的石头（主石 B–F）没动，不用跑。贴图不用拷。
- **各章接上以后的变化**
  - 阔叶树远模 `tree*F`：明暗跟着整个树冠走，不再一团一团上亮下暗。面数差不多。
  - 针叶树 `firA` `firA_b`：半径 3 → 4 米左右，**离路近的几棵看一眼有没有挡镜头**；默认颜色从发青改成偏暖的墨绿。第五章自己写了一份 `pine` 颜色，删掉直接用 `LEAF_PINE` 就好。松树 `pinA` 的几个小圆盘连成一个大冠，近模多约 500 面。
  - 灌木 `shr*`：外形高低不齐，不再是圆球；默认最亮一档收暗。多了一个新样子 `shrB_b`，想用就在 `lod` 里和 `shrB`、`shrBf` 写在一起，再拷一个模型。圆叶的贴图叶子画大了。
  - 蕨的颜色少一点蓝；小苗 `young` 的叶子大两成多。
  - 土路 `hero_path.webp`：石子是鼓的、小的，去掉描边的大扁圈。
  - 石头入水：宽白边改成两指宽、断断续续的细亮线，水下不发黑。
- **新参数**（都不写就和原来一样）
  - `addFoam(this, { ripple: .3 })`：波纹多大。静水、要看清倒影的湖用 .3 左右。第五章 `calm()` 里改水的那两句可以换成它。
  - `addGround(this, { skip: [[0, -1, 4]] })`：这几块（中心 x、z、半径）不铺碎石子。第五章沙圈那两句可以换成它。
  - `heroRockFrag(s, { …, tint: [.86, .84, .80] })`：石头颜色乘多少，青苔不乘。`even: 0`：走近了不抹匀贴图深浅，斜阳下用。
- **樱花默认暗了一点**（`.92 .87 .89`）：只有没写 `tint` 的章会变，现在是第一章。
- **第一章的 `ROCK_KEEP`** 还对得上，控制台没有报警。里面树根树皮那一条已经进了共用文件，留着也不会重复。
- **主石 A 怎么改**：形状在 `rocks_def.py` 的 `rockA()`，切石头在 `rock_bl.py`（要 `pip install bpy`；内存约 2.5 GB，结果会存起来重复用）。先跑 `build.py rockA`，再 `rootA`，再 `rockA`（树根照石头长，石头的贴图又要画树根压出来的缝）。贴图只换图集里 `rockA`、`rootA` 两格，做法看上一节。
- 主石 A 缝里的黑是照模型算的：顶点色 B 在 30 左右 = Blender 做的石头，着色器不再靠贴图找缝。

## 第五轮：青苔边、岸边的石头、阔叶树中模、草皮（12-28 晚上）

- **改共用文件，主对话合并时打**：`git apply tools/envart/hero/fix_eight.patch`（`fix_seven` 已经在 `dev` 里，不要再打）。只改 `hero_ground.ts`、`hero_rock.ts`。各章合 `dev` 就有，不要自己打。
- **合 `dev` 就有、不用跑脚本的**
  - 青苔：12 米以内，苔边一片进一片退，露出一点石头，不再是一整块厚垫子。远处不变。用自己上色代码的第六、七章不变。
  - 草皮：底下的草纹收淡，加了几米宽的深浅冷暖。用了 `addGround` 的第一、二、三、五章都会变；嫌淡就把 `turf` 调小，用回一部分本章原来的。
- **`rockG`「劈平」**：代替小块的 `rockD`。`rockD` 顶上是一条尖棱，缩到 .5–.9 倍摆在岸边像碎瓷片。`rockG` 是同一块石头劈掉尖棱，平顶长苔、两边崩角，占地一样。
  - 换法：换模型的脚本里 `rockD` 后面加上 `rockG`（`hero.wasm`），布点里小于 1 倍的 `rockD` 改叫 `rockG`，`lod` 里照 `rockD` 登记一份。大块的 `rockD` 不用换。碰撞照模型算的章要通关一遍。
  - 做法：`python3 rock_g.py`，在 `rockD` 的模型上切几刀，贴图借 `rockD`、`rockE` 的，图集没变。`build.py` 重做石头以后要再跑一次，不然 `hero.wasm` 里会少这一块。
- **阔叶树中模 `mid.wasm`**：`treeAM` 2045 面、`treeA_bM` 1966 面、`treeA_cM` 1886 面，近模的一半左右。叶簇位置和近模一样，每簇两个面，树干减半。三角面贴着上限的章用（第七章）。
  - 在 `tools/envart/hero/`，不在 `site/`：只给打包脚本读，不占下载。第七章 `hero7.py`：`S.update(heropack.read(H_ + '/../hero/mid.wasm'))`，`htree` 里近处的阔叶树名字后面加 `M`。远模还用 `treeAF` 那几个，跟着上一轮的新版走。
  - 叶簇是平的，贴脸看会比近模薄；离镜头 3 米以内的树还是用近模。
  - 重做：`python3 trees_def.py mid`。
- **要重跑换模型脚本才看得到的**（`hero1.py` 到 `hero5.py`）
  - 阔叶树远模（`far_()`）：叶团一层层分开、有高有低，团和团之间看得见空；最上面那团不拔高、不收小（试过，会变成「细杆顶小球」）；靠下的几团不削薄（削薄了树杈断茬会露出来）。上一轮是整团撑大，隔远看是一团团圆球。
  - 松树 `pinA`：树干顶收细，主干边上多两团叶子盖住。
  - 灌木：叶团离别的叶子超过 15 厘米的，自动塞回去（`low_def.py` 的 `tuck()`）。前三章脚本里的 `tuck.py` 可以留着，它自己不起作用了。
- **`hero_low.webp` 里借住着睡莲叶**（896,768 那一格）。第四轮重拍圆叶时漏画了它，第二、三章的睡莲只剩水影。现在 `low_bl.py` 存图时会自己画上去，没画上就报错停下。

## 第六轮：苔藓厚度、远处叶纹、针叶树、灌木、蕨、土路（12-28 夜里）

- **改共用文件，主对话合并时打**：`git apply tools/envart/hero/fix_nine.patch`（`fix_eight` 已经在 `dev` 里）。改 `hero_ground.ts`、`hero_leaf.ts`、`hero_rock.ts`。各章不要自己打。
- **合 `dev` 就有、不用跑脚本的**
  - 苔藓（主石 A 到 G，14 米以内）：一垫一垫鼓起来，紧挨苔边的石面落一圈影子。第六、七章用自己的上色，不变。取纹理要按石面朝哪边挑一个平面正着贴，拿法线去转坐标会出人字纹。
  - 远处的叶子：16 米外不再把叶片明暗拉开，松树和远树不像铺满小圆点；6 米以内照旧。
  - 灌木顶上受光压一档，默认最亮那档 `TONES` 收一点；蕨去掉蓝，偏黄绿。
  - 土路：石子朝太阳的反面落一点影子；贴图自己几尺宽的一片深一片浅抹掉大半，不再一滩滩灰褐。
  - 默认的针叶颜色 `LEAF_PINE` 亮一点。自己写了一份颜色的章（第三、四章）不变。
- **要重跑换模型脚本才看得到的**：云杉 `firA`、`firA_b` 放宽约一成，上半截更宽。用了它的章重跑 `hero1.py` 到 `hero5.py`。
- 整套上限从 12 MB 调到 **15 MB**（用户 12-28 20:37 同意上调）。现在 12.01 MB。只在真需要时用。

## 第七轮：石头 B–G、小石头在 Blender 里重切，苔藓做成模型（12-29 晚上）

旧石头是格子雕出来再抹平的，棱是圆的，近看像揉皱的布；苔是贴图。这次石头用平面直接切：大平面、硬棱、顺着棱斜劈下来的台阶；苔是真的一层模型，贴着石面长，边上在着色器里打碎。

- 脚本 `rock_hew.py`（做法）、`hew_def.py`（每块怎么切）；成品 `hero_hew.wasm`，**游戏不下载它**，只在打包时用。
- **怎么接（第一到五章）**：先打 `fix_ten.patch`（只改 `src/level/hero_rock.ts`），各章照旧跑完自己的 `heroN.py`，再跑一句：

```
python3 tools/envart/hero/hew_def.py put site/models/ch1_env/common.wasm site/models/ch2_art_c12/w2/models.wasm site/models/ch3_env/models.wasm site/models/ch4_env/models.wasm site/models/ch5_env/models.wasm
```

- 每次重跑 `heroN.py` 会把旧石头写回来，**所以这一句要永远跟在后面**。只换同名的石头，别的模型一个字节不变，位置、大小不用改。
- **不要写进 `hero.wasm`**：第六章直接读它、第七章从它打包，打光要用旧贴图里的朝向，新石头没有贴图坐标，换进去光会错。第六、七章画面不变。
- 第一章石头碰撞由远模现算，换了会跟着新形状走，换完要通关一遍。
- 顶点色：B 52–72 石面（一面一个深浅）、74 斜边、84–106 苔（越高越亮）；R 遮蔽；**G 必须是 0**，它是风吹的幅度，写了别的数石头会顺着棱裂开。
- **改苔藓只用 `python3 hew_def.py moss`**：石头一个面都不动，剥掉旧苔、长上新苔。`build` 会把石头也重切，**每次切出来的裂口位置都不一样**，打过分的石头就没了，非重切不可才用。
- 苔藓（12-30 重做，补丁 `fix_moss.patch`）：从石面往外长，厚度中间大、往外到 0，所以不翘边、不悬空；再插一层短绒毛（只有近模有）。长在哪由 `moss_kw` 管：`cover` 铺多满、`bias` 偏哪边、`foot` 石脚多少、`spots` 指定位置。外圈的碎点在着色器里打。
- 苔藓分层（12-30 上午）：着色器按厚度分三层颜色——贴石头的薄苔褐绿、中间绒毯深绿、鼓包顶上亮；顶点色 B 的 84–106 就是厚度。`moss()` 里：窄条自己变薄（`wd_`），不结疙瘩；石缝口填实，不搭小拱桥；竖面上的薄片和整块贴在竖面上的单块都不要，要它往下挂就写 `spots`（第 5 个数是强度）。每次改之前先拿一份没长新苔的底：`git show 1f5ca1c:tools/envart/hero/hero_hew.wasm > tools/envart/hero/hero_hew.wasm`。
- 苔多厚由 `thick` 管（默认 .064，石头 B 是 .050；用户 12-30 嫌 .112 太厚），`tall` 是绒毛长度；铺多大只看 `cover`，两样分开调。
- 苔的画法（12-30 晚上，照第二章水闸石墩）：`hero_rock.ts` 的 `mossStrand()` 开机画一张 512 的短绒丝无缝贴图，全游戏共用一张，不下载、各章不用登记。竖面上丝往下垂，石顶上一片一片朝不同方向倒；边上按丝的高低碎成流苏，外圈褐黄。模型没动。补丁 `fix_strand.patch`。
- 夜里那套苔色（蓝比绿的一半还多）着色器会自动提亮 1.8 倍，不用在章里另调。

## 压贴图 `squeeze.py`

重画石头、地面、砖、木板的贴图以后跑一次，压过的会自动跳过。整套上限 15 MB。
坑：透明通道里存的是高低，**一点都不能压**（`alpha_quality=100`）。压到 75 只剩五十几级，走近了土路上会出一圈圈木纹。
