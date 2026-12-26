# 第六章的声音怎么来的

全部自制，没有外来采样或歌曲，**没有用任何真人原始录音**。工具在 `/home/claude/tts/`（sherpa-onnx 2.0.4 + ZipVoice distill int8，和第三、五章一样）。

## 音乐
- `music.py` 作曲和合成（乐器用 `../ch3/synth.py`）→ `check.py` 查拍数、和弦打架、频谱、响度 → `pack.py` → `site/audio/ch6/`。
- 主题「水的歌」：前面是多利亚调式（冷、有点神秘），水流回来以后同一段旋律变成大调。
- 换曲子的规则在 `src/level/ch6_sound.ts` 的 `want()`：营地 camp、推理 think、冰窗和补水管 ice、风口广场 wind、三座塔 towers、云桥 storm、雪橇 sled、石巨人 giant、结案 finale。
- 说话时音乐压低，喊口令和抓弟弟时让开。石巨人那首没有低沉的「咚」，云桥那首没有风声，免得盖住游戏里要听的线索。

## 配音（527 句，说话人和念法都在 `lines.py`）
1. `node extract.cjs` 从源码抽中文 → `python3 lines.py ch6.tsv lines.json`。`SAY` 是口播稿（念的时候不念按键）；「当时操作的人」说的话，按可能的说话人每人录一遍。
2. `python3 lexicon.py lexicon.orig.txt lines.json <模型目录>/lexicon.txt` 给合成工具的词典补读音：「数到」shǔ、「得退回去」děi、「够得着」zháo、「留一点空」kòng，还有「一」「不」的变调。**合成工具按最长的词查词典，整个短语加进去就行，不用再拿同音字代替**，别章也能用。
3. `tts_batch.py`（`../ch3/` 那份，配这里的 `tts_common.py`）合成、识别核对、比音色；`tts_qc.py` 出问题清单；`REROLL=1` 重念。
4. `tts_special.py`：口头禅「哼，你们太坏了！」、数「三二一」、喊「鹿——！」「开——！」。
5. `finish_voice.py` 统一音量 → `tools/pack_voice.py` → `site/voice/voice_ch6_v001/`。
- 音色参考：汤团、涵涵、派派、佑佑、北北用第一、二章的合成配音；欧弟、甲寻、甲溯用第三章的合成配音。
- 改了台词要重录：重跑 1–5（已录的不会重录），再跑 `tests/ch6_full_playthrough.py`，它会查有没有漏配、有没有一句话被下一句切断。

## 演出和配音怎么对上
一句话可能比排好的时间长。`chapter6_play.ts` 的 `tickScript` 会等：下一步要是也说话，就停在那里等这一句说完，镜头也跟着多留一会儿。
