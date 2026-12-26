# 环境生成工具（三章通用）

引擎：`src/level/env_world.ts`（`EnvWorld` + `EnvCfg`）。第二章的配置在 `src/level/ch2_world.ts`，照着写即可。

| 文件 | 作用 | 谁能改 |
|---|---|---|
| `tiles.py`、`veg.py` | 共用贴图、共用草木石头道具模型 | 公用，改了三章都变 |
| `rocks_hi.py` | 雕刻再烘焙的石块和岩板（`rockb` 图集 + 模型），要在 `veg.py` 之前跑 | 公用 |
| `wall.py` | 陡崖贴图 `rockn`（`tiles.py` 会自动调用） | 公用 |
| `lib_terrain.py`、`lib_bake.py` | 高度场、布点、流向、遮蔽、三角网的工具函数 | 公用 |
| `ch2/terrain.py`、`ch2/bake.py` | 第二章的地形和布点 | 第二章 |
| `chN/…` | 新章节照 ch2 的样子各建一个目录 | 各章自己 |
| `pack.py` | 装进 `site/models/` | 公用 |

生成一章（OUT 是工作目录，各章用各的）：

```
export OUT=/home/claude/w_ch3
cd tools/envart && python3 tiles.py && python3 rocks_hi.py && python3 veg.py      # 只需一次，给 rocks.npz 和预览用
python3 ch3/terrain.py && python3 ch3/bake.py && python3 pack.py ch3   # → site/models/ch3_env/
```

要点
- `terrain.npz` 需要的字段写在 `lib_bake.py` 开头。没有水的章节：`sd` 填 99，`EnvCfg.water` 不写。
- 地图范围在 ±256 米内；可走区 y=0，和碰撞一致。
- 夜晚、雾天：在 `EnvCfg.look` 里换颜色，不改引擎。
- 本章自己的模型：照 `veg.py` 的格式写 `$OUT/own_models.bin`，`EnvCfg.models=true`，`EnvCfg.lod` 里登记。
- 可走区里和航线上不撒石头（`Bake.ban`），一定要保留。
- 重新生成第二章，输出应该和仓库里逐字节一样；不一样就是改坏了公用部分。

## 12-25 第 16–21 轮新增的开关和规矩

- `EnvCfg.water.rings`：立在水里的细东西（木桩）脚下一圈贴水白沫，`[x, z, 半径]`；会动的东西（浮木、石龟脚）在章节代码里用 `world.ringOf(x, y, z, 转角, 半宽, 半长, 方圆)` 自己摆。
- `EnvCfg.turf`：陡坡上也长草的地方（GLSL 0..1）。`EnvCfg.earth`：露土色的地方。
- 阴影用固定的 5 个采样点（`TAP`）：three 自带的逐像素随机转角会在石头上留下网纹。
- 布点改动要放在 `bake.py` 靠后的位置。前面任何一处改了高度图或多取一次随机数，后面整片崖壁的石头都会换位置。只想改地形外形的，在 `E.maps/E.mesh` 前改、出完再改回来（看 `_H0`）。
- 石头落地：`seat()` 要求底面 9 个点至少 8 个埋进地里，否则往坡里推，推不进去就删。
