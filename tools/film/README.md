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
