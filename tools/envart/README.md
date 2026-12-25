# 环境生成工具（三章通用）

引擎：`src/level/env_world.ts`（`EnvWorld` + `EnvCfg`）。第二章的配置在 `src/level/ch2_world.ts`，照着写即可。

| 文件 | 作用 | 谁能改 |
|---|---|---|
| `tiles.py`、`veg.py` | 共用贴图、共用草木石头道具模型 | 公用，改了三章都变 |
| `lib_terrain.py`、`lib_bake.py` | 高度场、布点、流向、遮蔽、三角网的工具函数 | 公用 |
| `ch2/terrain.py`、`ch2/bake.py` | 第二章的地形和布点 | 第二章 |
| `chN/…` | 新章节照 ch2 的样子各建一个目录 | 各章自己 |
| `pack.py` | 装进 `site/models/` | 公用 |

生成一章（OUT 是工作目录，各章用各的）：

```
export OUT=/home/claude/w_ch3
cd tools/envart && python3 tiles.py && python3 veg.py      # 只需一次，给 rocks.npz 和预览用
python3 ch3/terrain.py && python3 ch3/bake.py && python3 pack.py ch3   # → site/models/ch3_env/
```

要点
- `terrain.npz` 需要的字段写在 `lib_bake.py` 开头。没有水的章节：`sd` 填 99，`EnvCfg.water` 不写。
- 地图范围在 ±256 米内；可走区 y=0，和碰撞一致。
- 夜晚、雾天：在 `EnvCfg.look` 里换颜色，不改引擎。
- 本章自己的模型：照 `veg.py` 的格式写 `$OUT/own_models.bin`，`EnvCfg.models=true`，`EnvCfg.lod` 里登记。
- 可走区里和航线上不撒石头（`Bake.ban`），一定要保留。
- 重新生成第二章，输出应该和仓库里逐字节一样；不一样就是改坏了公用部分。
