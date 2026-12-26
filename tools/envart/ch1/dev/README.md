# 第一章美术改动时用的小工具（12-26 收进仓库）

都按云端机器写的：仓库在 `/home/claude/qihuandao-3d`，工作目录 `OUT=/home/claude/w_ch1`（先跑过一次 `tools/envart/ch1/mk1.sh` 才有）。需要 `pip install bpy --break-system-packages`（Blender 5.3.1）。

| 工具 | 做什么 |
|---|---|
| `full.sh 输出目录 [机位]` | 全套：石头 → 植物模型 → 布点 → 动物 → 构建 → 查着色报错 → 拍图。约 10 分钟，放后台跑。哪步错就停，最后一行「完成」 |
| `regen.sh veg\|bake\|ts` | 只重做一段：`veg` 植物和布点，`bake` 只布点，`ts` 只构建到 /tmp/b1 |
| `go.sh 输出目录 [机位,机位]` | 新开浏览器按 `cams_review.json` 拍图，日志在「输出目录.log」，里面有每张的绘制次数、三角面、贴图数 |
| `err.py` | 开一局，打印着色编译报错。改着色一定先跑它，报错时地面会整个消失 |
| `two.py 目录` | 拼两张总览：/tmp/ra.jpg、/tmp/rb.jpg |
| `zz.py 目录 "10:x0,y0,x1,y1;…"` | 放大看局部，出 /tmp/q.jpg |
| `hit.py` | 读 /tmp/hitq.json，把截图像素换算成游戏坐标，列出附近是哪一株、哪一块 |
| `tog.py` | 逐类隐藏，看某块东西是谁画的（函数 `m`） |
| `prev.py 名字,… 列数 间距 距离` | Blender 里预览石头，出 /tmp/pv.png |
| `../placefix.py` | 布点以后的点名小修，直接改 `place.wasm`，别的花草不动；`regen.sh bake`、`mk1.sh` 会自动接着跑 |
| `mem.py new 3` | 绕全章三圈量显存和内存，跑前先 `shot1.py stop` |

`bake.py`、`veg1.py` 还要 `pip install fast_simplification pydelatin --break-system-packages`；没跑过 `rocks.py` 就布点会报缺 `slabB_p`。换一台机器重新布点，会有几十株草和原来不一样，只想改几株时用 `placefix.py`。

石头的底本是 `../blender/common_base.wasm`（雕刻烘焙那一版），`rocks.py` 每次都要从它开始。
