# 第二章美术资源怎么重新生成

环境变量：`OUT` = 中间产物目录（默认 `/home/claude/w`），`KTX` = 装了 `ktx2-encoder` 的目录（仓库根目录 `npm i` 过就行）。
先按上一级 README 跑好公用的 `tiles.py`、`rocks_hi.py`、`veg.py`，再依次：

1. `terrain.py` 地形
2. `cliff.py`（约 2 分钟，形状在 `cliff.c`）整面雕刻的峭壁：低模 + 一张 2048 法线明暗图
3. `veg2.py` 本章自己的树、樱花、蕨、藤、码头、路牌、浮岛、动物，叶片图集和地面细节图
4. `far.py` 远山全景和积云
5. `bake.py` 压低峭壁下的地形、摆草木石头、烘明暗
6. `holes.py` 从 16 个评审机位、走动和漂流镜头查峭壁破洞。剩下的都应该在水面（-0.35）以下
7. `pack2.py` 打包到 `site/models/ch2_art_c12/w2/`（先调用公用的 `pack.py ch2`）

`cliffk.wasm`、`leafk.wasm` 是显卡压缩格式的贴图，解码器没准备好时退回同内容的 `cliffn.webp`、`leaf2.webp`。
云端没有显卡，软件解这种格式很慢：截图时设 `NOKTX=1` 改走 webp，画面一样。
