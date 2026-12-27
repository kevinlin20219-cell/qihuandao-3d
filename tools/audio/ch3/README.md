# 第三章的声音怎么来的

全部自制，没有外来采样或歌曲。

## 音乐和音效
- `synth.py` 乐器和混响（算式合成）；`music.py` 八首曲子；`sfx.py` 音效和环境声；`pack.py` 打包。
- 重做：`python3 music.py 曲子目录 [night,boat]`、`python3 sfx.py 音效目录`、`python3 pack.py 音效目录 曲子目录 喊声目录 ../../../site/audio/ch3`。
- 八首曲子共用一个主题「星光湖」：night 夜湖、rescue 救援、sorry 道歉、boat 小船、maze 迷宫、tower 点灯、finale 星光路、race 挑战。
- 游戏里的接法在 `src/level/ch3_audio.ts`。

## 配音
- 台词表：`node extract.cjs`（从源码抽中文）→ `python3 lines.py strings.tsv 空索引.json lines.json`。`SAY` 里是口播稿：字幕写着按键的，念的时候不念按键；多音字用同音字代替。
- 合成：`tts_batch.py`，sherpa-onnx 2.0.4 + ZipVoice distill int8（零样本音色），在云端机器上跑，脚本里的路径是当时的临时目录 `/home/claude/tts/`。
- 音色参考只用游戏里已经在用的合成配音：汤团 ch1_141、涵涵 ch1_002、派派 ch1_201、佑佑 ch2_cl_102、北北 ch2_cl_096；欧弟、甲寻、甲溯用 2D 版的 chapter_19、01、12。**没有用任何真人原始录音。**
- 每句合成后用语音识别核对读音、用声纹模型比音色，不合格重来；`tts_qc.py` 再查音高和语速。这些都是机器检查，最后要人听。
- 整理打包：`finish_voice.py` → `tools/pack_voice.py` → `site/voice/voice_ch3_v001/`。口令喊声（三、二、停、开球、跑）由 `tts_shout.py` 生成，跟音效一起打包。

## 改了台词以后
重跑 `extract.cjs`、`lines.py`、`tts_batch.py`（只会合成新的句子）、`finish_voice.py`、`pack_voice.py`，再跑 `tests/ch3_full_playthrough.py`（网址不带 `music=0`），会检查有没有漏配的台词和音效。

## 沉船三句（12-27）
- 台词表 `lines_wreck.json`，成品 `site/voice/voice_ch3s_v001/`，用第五章的 `tts_common.py` 合成。
