# 开场动画《等你，一起出发》（32 秒）

导演稿 V2 由用户 2026-12-27 给。Blender（bpy 5.3，Cycles 光线追踪，只用 CPU）逐帧渲染，场景、贴图、植物、云、配乐全部是代码生成；八个孩子用 `site/models/v2/` 的定稿模型。

- 装：`pip install bpy cairocffi scipy soundfile opencolorio openexr opencv-python-headless`，工作目录 `FW=/home/claude/fw`
- 一次性准备：`node export_chars.mjs $FW/ch`（人物解包）→ `python3 tex.py $FW/tex`（贴图）→ `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud.c -o $FW/cloud.so -lm`（体积云）→ `python3 sc_hill.py pano`（露珠里映的岛）
- 小样：`python3 sc_hill.py still 612,656 960 8` → `$FW/still_帧号.jpg`
- 正片：`render_all.sh`（可中断续渲，删掉哪几帧就只重渲哪几帧）→ `python3 score.py $FW/score.wav`（配乐音效）→ `python3 cut.py`（剪辑、片尾字、编码）
- 24 帧/秒，帧号 = 秒 × 24。场景：`sc_leaf` 0–4 秒、`sc_river` 4–10.6、`sc_night` –13.4、`sc_green` –15.9、`sc_cherry` –18、`sc_snow` –19.9、`sc_sky` –23.4、`sc_hill` –32
- 贴地跑过的脚步那 28 帧（558–585）用 `FEET=1` 渲
- 主题是第七章「大树的歌」开头四个音，最后一个音留到 26.98 秒两只手握住才响
- 接进游戏：`src/film/opening.ts`，在 `src/main.ts` 加一行 `import './film/opening';`（公用文件，由主对话加，补丁在 `tools/film/接入.patch`）

## 第二版（12-27 晚）加的
- `flight.py`：雪山结尾和天空树开头共用的飞行路线、云的浓淡、曝光；`wisps()` 是从两边掠过的云絮，`curtain()` 是出云时从中间撕开的云洞。改转场时间只改这里，**配乐骤停在 `score.py`（20.34 秒）要一起改**。
- `skytree.py`：天空树。约 900 米高，枝条用"空间争抢"法长出来，板根、气根、鸟群都在里面；树形换 `SEED=数字` 就能换一棵。
- 天空那场 1280 宽约 16 秒一帧；孩子那场约 40 秒一帧（整场要两个多小时）。
- 渲天空那场时加 `KEEPEXR=1`，没合成云的底片会留在 `frames/sky_exr/`，以后只改云、光、雾就不用重渲树。
- `cut.py` 的 `tear()`：从云底落到草坡那一下，软云从中间往外散开。
- 有底片以后只改云和光：先移走要改的帧，再 `REEXR=1 python3 sc_sky.py all 1280 8 485-557`，约 9 分钟，不重渲树。

## 第四版（12-27 夜）加的
- 孩子那场分两次渲：`python3 sc_hill.py all 1280 8 586-668`，再 `SHOT=E python3 sc_hill.py all 1280 8 669-769`（片尾换了一套太阳和天空）。558–585 帧的脚步仍用 `FEET=1`。
- 切到片尾的时间是 `TE`（27.875 秒），和 `score.py` 的 `T2`、`cut.py` 的 `CUT` 要一起改。
- `clean_tex.py`：清掉佑佑、甲溯卫衣贴图上的杂色斑，只给片子用；游戏里的模型没动。先导出贴图到 /tmp/tex_*.png 再跑。`sc_hill.py uv 帧 名字 x,y` 可以从画面反查斑在贴图的哪里。
- `sc_hill.py proj`（加 `SHOT=E`）：算八颗光点从谁身上起飞，结果填进 `title.py` 的 `SRC`。

## 第五版（12-28 凌晨）加的
- `trans.py`：五个换场，每个都用画面里本来就有的边：露珠变河面 `drop`、瀑布入水 `dive`、出水见星空 `rise`、灯塔光柱扫成温室 `beam`、花心翻开见樱花 `petals`、镜头下摇花瓣变雪 `tilt`。起止帧在 `cut.py` 的 `TR`。只改换场不用重渲，重跑 `cut.py` 就行。
- 换场时前后两场都要有帧，所以各场多渲了几帧：河 80–253、水下 247–274、星夜 262–325、温室 311–384、樱花 374–440、雪 425 起。
- 水下单独渲：`UNDER=1 python3 sc_night.py all 1280 8 247-274`，存到 `frames/uw/`（只留金叶和气泡）。
- 河和樱花用 1024 宽 5 采样，其余 1280 宽。
- 背影镜头（586 起）开头带冲劲，在 `sc_hill.py` 的 `e_`。
- 声音：下一场的声音先到（温室鸟叫 12.98、山风 17.40、云里脚步 22.86 秒起）；入水声在 9.85–10.4 秒压低过，别再抬。
- 评审后又改（只动合成和配乐，没有重渲）：`below()` 把画面往下接长，下摇不再用镜像补边；`dusk()` 水里的日光沉成月光；`beam` 先映出玻璃顶和花丛（温室 354 帧）；花瓣从花蕊缝里推开；20.4 秒的声音断口抹平。

## 第八版（12-28 晚，还是 807 帧）
- 重渲：`green` 327–347（嫩芽重写，`sprout()` 带土里的根，叶柄插进茎里）、`hillD` 全部（`GAZE` 是佑佑低头的角度，坡远处补草，远山调淡）。
- 合成都在 `trans.py`，`cut.py` 的 `rd()` 里自动套上：`seam()` 星空贴图接缝、`ember()` 水下金叶、`clouds()` 七个孩子那镜的云边和金叶。

## 第七版（12-28 下午，33.6 秒、807 帧）
- **两套帧号**：`cut.py`、`grade.py`、`trans.py`、各场景仍用第六版帧号 f（0–822）；成片第 n 帧经 `edl.old(n)` 换成 f，秒用 `edl.newt()` 换。`score.py` 里 `Z()`、`MAP()` 也按第六版的秒写。
- 新渲：`sky3`（473–576，低机位、fov 77、云带退到树冠后面）、`hillC`（追赶）、`hillD`（握手）。换帧后先 `python3 grade.py`（不能打印「缺」）再 `cut.py`。
- 合成：`trans.falls()` 瀑布和金叶、`trans.wet()` 水珠、`edl.WOOD` 穿水珠选帧。
- 脚步对画面：`FEET=1 python3 sc_hill.py feet a.json`（B/C/D 加 `SHOT=`）量每只脚落地的帧，整理成 `steps.json`（秒按第六版写）给 `score.py` 用。人物动作或镜头改了要重量。
- 声音：`sfx/` 是 CC0 实录，来源见 `sfx/来源.md`。`STEMS=文件.npz python3 score.py 输出.wav` 可分轨导出；实录轨有柔和限幅 `lim()`，去掉尖峰。

## 第六版（12-28 上午，34.3 秒、823 帧）
- **时间表在 `edl.py`**：成片帧号 N 和各场景自己的帧号差多少；`cut.py` 的 `SEG` 和 `pick()` 照它取帧，`score.py` 的 `MAP()` 把老时间换算到新时间。
- 新场景 `sc_wood.py`：晨光森林（帧号就是成片帧号 68–153，1024 宽 5 采样）。河面只留 155–231。
- 重渲的都存新文件夹，老帧还在：`sky2`（463–576，天空树更密、仰望，1280×8）、`snow2`（406–472）、`cherry2`（376–440）、`hillB/C/D`（`SHOT=B|C|D`，回头、追赶、握手，1280×4）、`uw2`（231–262，`UNDER=1`）。
- 水面 `trans.rise()` + `wet()`：厚薄不匀的水带、倒置星空、断续高光、镜头挂水。森林两头的换场是 `drop()` 和 `gate()`。
- 调色 `grade.py`：换了帧要先 `python3 grade.py` 重新量一遍，再跑 `cut.py`。目标曲线在 `KEY`。
- 河面雾片会在镜头穿过时闪一下，已改成离近了自己淡掉。

## 主界面（岛屿地图）
片子放完停在片名 →「点一下 · 开始旅程」→ 地图。代码在 `src/film/isles_map.ts`（章名、一句话、按钮字、位置都在开头的 `ISLES`），点一座岛等于替玩家按原开始页上那一章的按钮，存档、加载、进度都还是原来那一套；原开始页一个字没改，`?film=0` 就是旧样子。
- 小岛图：`python3 sc_isles.py N 1000 28`（每座岛自己的场景在 `isles/N.py`，一座约 1 分钟）；底图（12-29 起是山谷，和片名那一屏同一个场景、另一个机位）：`PLATE=1 PCAM=14,-4,9,-3.2,-5,62 SHOT=E python3 sc_hill.py still 767 2560 16`，再把 `$FW/still_0767.jpg` 拷成 `$FW/isles/map.jpg`；PCAM = 位置 x,y,z、俯仰、左右、视角。第七座岛出 1400。云海版（`MAP=1 sc_sky.py`）用户看过说太亮太空，不用了
- 打包：`python3 map_pack.py`（**改了 isles_map.ts 里的字要重跑**，标题字体只带用到的字）
- 字体：标题思源宋体、正文霞鹜文楷，都是 OFL。文楷原文件不在仓库，从 github.com/lxgw/LxgwWenKai 的 v1.510 下 `LXGWWenKai-Medium.ttf` 放到 `$FW/font/kaim.ttf`

## 主界面的动态和音乐
- `src/film/isles_gl.ts` 一块 WebGL2 画布画完底图、七座岛、花瓣、光点、鸟；`isles_worker.ts` 让它在 Worker 里跑（游戏在后台加载时不卡），开不了 Worker 就在页面里跑；`isles_live.ts` 是开关：先显示静态图，画出第一帧再淡入，慢就降清晰度，还慢或出错就留在静态图。`?live=0` 关、`?live=1` 强制开。
- 每样东西怎么动看遮罩：`for n in 1..6: MASK=1 python3 sc_isles.py n 1000 1`、`MASK=1 python3 sc_isles.py 7 1400 1`、`PLATE=1 MASK=1 PCAM=14,-4,9,-3.2,-5,62 SHOT=E python3 sc_hill.py`、`WHEEL=0`/`WHEEL=1 python3 sc_isles.py 6 1000 28`，再 `python3 map_live_pack.py`。**重渲了哪座岛，遮罩要跟着重出**。
- 音乐：`python3 menu_music.py` → `site/film/menu.mp3`（60 秒循环，用户 12-29 01:11 说「这个曲子可以的」），`src/film/menu_music.ts` 播放。

## 高清重渲（12-29）
- 在苹果电脑上用显卡渲：`render_hd.sh` 换成 1920 宽、40 采样；每帧 1–17 秒，云端没有显卡要几分钟。云的程序苹果版源码是 `cloud_mac.c`（zig 交叉编译成 `cloud.dylib`，放在 `$FW`）。
- 帧放 `$FW/frames_hq/<场景>/`，`cut.py` 优先用它，没有才退回 `frames/` 旧帧，并在最后报出来。成片帧存在 `$FW/cut_f`，只删要改的帧就只重做那几帧。
- `used_all.json` 漏了 hill 718–766（片名两秒的慢动作 `between()` 要用）、night 324，补渲过。
- 例外：river 240–251、green 373–384 用原来的拖影（`SHUT=1`），减了拖影水滴像胶囊、花蕊像塑料球；hill 569 用 `CLIP=.5` 单独渲，去掉贴着镜头的白花。
- 游戏用的 `opening.mp4`：1920×1080，`-preset slower -crf 26 -maxrate 11M -bufsize 22M`（33 MB）。码率卡在 4900k 时，细节多的樱花、雪林会压掉一半以上。
- 樱花、雪山 12-29 晚重渲（镜头放慢，`SHUT=.25`、48 采样），旧的快镜头帧在 `frames_hq_bak/fast`。
