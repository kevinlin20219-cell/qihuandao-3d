# 第一、二章的背景音乐怎么来的

全部自制，没有外来采样或歌曲。两章共用一套乐器和打包脚本。

- `inst.py`：钢琴、吉他、木琴、低音拨奏、大提琴、圆号、鼓；弦乐、长笛、单簧管、竖琴、八音盒、混响借用 `../ch3/synth.py`（不改它）。
- `music.py`（第一章 5 首）、`../ch2/music.py`（第二章 6 首）：曲子。`demo.py` 是 12-26 给用户挑感觉的六条小样。
- 重做：`python3 music.py 曲子目录 [gate,deer]`，再 `python3 pack.py 曲子目录 ../../../site/audio/ch1`。两章不要同时写同一个目录。
- 主题：2D 版的老旋律《林间出发》《河岸水纹》（从 2D 版的曲子里听写出来，重新编配，没有用原录音），加两段新写的「出发」「跟着水走」。

| 第一章 | 段落 | 第二章 | 段落 |
|---|---|---|---|
| gate | 石门和林间空地 | trail | 跟着水痕找人 |
| boulder | 推巨石 | rescue | 分两队救人 |
| bridge | 吊桥和起风 | craft | 找材料、做木筏 |
| deer | 苔鹿林间 | rapids | 漂急流 |
| finale | 过关 | turtle、finale | 帮石龟、过关 |

- 游戏里的接法：`src/level/ch1_audio.ts`（播放、风声、鸟叫都在里面）、`ch2_audio.ts`。曲子没下到以前，公用的 `src/music.ts` 照常放。网址加 `?music=old` 用回原来那首。
- 测试：`tests/ch12_music_test.py`。私有试玩页：`pubm.py`。
