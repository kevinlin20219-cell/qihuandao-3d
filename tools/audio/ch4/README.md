# 第四章的声音怎么来的

全部自制，没有外来采样或歌曲。

## 音乐和音效
- `music.py` 八首曲子，`sfx.py` 音效和环境声，`pack.py` 打包。乐器和混响借用 `../ch3/synth.py`。
- 重做：`python3 music.py 曲子目录 [只做哪几首]`、`python3 sfx.py 音效目录`、`python3 pack.py 音效目录 曲子目录 喊声目录 ../../../site/audio/ch4`。
- 八首曲子共用一个主题「温室的歌」（机器人只听得懂的那首、大家一起唱的歌）：yard 前院、garden 花圃、seed 种子库、flower 喷嚏花、robot 机器人、belly 机器人肚子、dome 穹顶支线、finale 结尾。
- 游戏里的接法在 `src/level/ch4_audio.ts`。

## 配音
- 台词表：`node extract.cjs`（从源码抽中文）→ `python3 lines.py strings4.tsv lines.json`。`say` 是念出来的话：字幕里写着按键的，念的时候不念按键；多音字用同音字代替。
- 合成：`tts_batch.py`，sherpa-onnx + ZipVoice distill int8（零样本音色），在云端机器上跑，脚本里的路径是当时的临时目录 `/home/claude/tts/`。
- 音色和第三章一样，参考只用游戏里已经在用的合成配音：汤团 ch1_141、涵涵 ch1_002、派派 ch1_201、佑佑 ch2_cl_102、北北 ch2_cl_096、欧弟 ch3_113、甲寻 ch3_018、甲溯 ch3_162。**没有用任何真人原始录音。**
- 每句用语音识别核对读音、用声纹模型比音色，`tts_qc.py` 再查音高和语速。这些都是机器检查，最后要人听。
- 整理打包：`finish_voice.py` → `tools/pack_voice.py` → `site/voice/voice_ch4_v001/`（528 句）。口令喊声由 `tts_shout.py` 生成，跟音效一起打包。

## 台词已定稿
文字以项目文档 `claude/第四章台词清单_20261226.md` 为准，配音按「角色 + 原文」对应，录完以后一个字都不能改；真要改，就得重跑上面几步补录，再跑 `tests/ch4_side_test.py`，会检查有没有漏配的台词。

## 「这个阀门好紧」重录（12-31）
涵涵、甲寻各一句（ch4_403、ch4_404）的「紧」原来念成第四声，用 `tools/audio/ch7/tone_pick.py` 的办法重念并挑过，在 `voice_6.wasm`，旧包没动。整套重打包以前先把这两句取出来，不然会变回旧的。
