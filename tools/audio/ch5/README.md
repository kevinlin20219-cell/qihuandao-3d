# 第五章的声音怎么来的

全部自制，没有外来采样或歌曲，**没有用任何真人原始录音**。

- 音乐 `music.py`、音效 `sfx.py`、打包 `pack.py` → `site/audio/ch5/`，接法在 `src/level/ch5_sound.ts`。
- 配音 460 句，17 分钟，8.3 MB → `site/voice/voice_ch5_v001/`。工具和第三章一样：sherpa-onnx 2.0.4 + ZipVoice distill int8。
  1. `node extract.cjs` 从源码抽中文 → `python3 lines.py ch5.tsv lines.json` 生成台词表。`SAY` 是口播稿（念的时候不念按键）；「当时操作的人」说的话，按可能的说话人每人录一遍，`NOT`、`ONLY` 里写了谁不会说。
  2. `tts_batch.py`（用 `../ch3/` 那份，配这里的 `tts_common.py`）合成、识别核对、比音色。
  3. `tts_english.py`：带英文的句子。**合成工具自带的词典只有中文，英文会被整个跳过、也不报错**，要先往模型目录的 `lexicon.txt` 末尾补英文读音（lost open sleeping silence listen silver late，写法见下）。
  4. `tts_count.py`：北北数「三、二、一」。
  5. `finish_voice.py` 统一音量 → `tools/pack_voice.py` 打包。
- 音色参考：汤团、涵涵、派派、佑佑、北北用第一、二章的合成配音；欧弟、甲寻、甲溯用第三章的合成配音（ch3_113、ch3_018、ch3_151）。
- 改了台词要重录：重跑 1–5（已录的不会重录），再跑 `tests/ch5_full_playthrough.py`，它会查有没有漏配。

```
lost l ˈ ɔ s t
open ˈ o ʊ p ə n
sleeping s l ˈ i ː p ɪ ŋ
silence s ˈ a ɪ l ə n s
listen l ˈ ɪ s ə n
silver s ˈ ɪ l v ɚ
late l ˈ e ɪ t
```

## 支线配音（12-27）
- 台词写在 `lines_side.py`，成品在 `site/voice/voice_ch5s_v001/`（76 句，和主线的 `voice_ch5_*` 分开放，主线一句没动）。
- 收尾用同一个 `finish_voice.py`，设环境变量 `BATCH` 指定支线那一包；再跑 `tools/pack_voice.py`。
- 叶笛 `flute`、宝宝叫 `squeak` 两个音效在 `sfx.py`。

## 支线指路配音（12-27）
- 按 H 指路的 13 句，台词表 `lines_guide.json`，成品在 `site/voice/voice_ch5g_v001/`。单独一包，不要为它重跑 `lines_side.py`（会让原来 76 句的编号错位）。
