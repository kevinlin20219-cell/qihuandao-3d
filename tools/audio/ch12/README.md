# 第一、二章新加内容的配音

全部自制合成，参考音色只用游戏里已经在用的合成配音（汤团 ch1_141、涵涵 ch1_002、派派 ch1_201、佑佑 ch2_cl_102、北北 ch2_cl_096），**没有用任何真人原始录音**。

重录或补录（在仓库根目录跑；工具和模型装在 `/home/claude/tts/`，和第三、四章一样）：

1. `node tools/audio/ch12/extract.cjs > need.json`：从源码抽第一、二章的台词，对照现用索引。
2. `python3 tools/audio/ch12/lines.py need.json /home/claude/tts/lines.json`：定说话人和念法。字幕里写按键的，念的时候不念。已经有配音的老句子自动跳过。
3. `python3 tools/audio/ch12/lexicon.py 原词典 lines.json 输出词典`：补多音字和「一」「不」的变调。
4. `tools/audio/ch3/tts_batch.py` 合成（已录的不重录；`REROLL=1` 加编号可以重念），`tools/audio/ch4/tts_qc.py` 查读音、音高、语速。这两个脚本和 `tools/audio/ch4/tts_common.py` 要先拷到 `/home/claude/tts/`。
5. `python3 tools/audio/ch4/finish_voice.py lines.json meta.json out site/voice/voice_v005 fin`：统一响度、转 mp3。
6. `python3 tools/audio/ch12/pack.py lines.json fin`：打包到 `site/voice/voice_ch12_v001/`，接到 `voice_v005/voice_index.json` 后面。老句子一个字节不动。
7. 查漏：`VOICE=1 python3 tools/envart/ch1/test1.py playthrough.py 网址 目录`（第二章换 `ch2_full_playthrough.py`，加 `SIDE=1`），结尾会列出没有配音的、被切断的。

编号 `ch12_xxxxxx` 由「角色 + 台词」算出来，加句子不会让别的编号变。小音效在 `src/level/ch12_sfx.ts`，现场合成，没有文件。
