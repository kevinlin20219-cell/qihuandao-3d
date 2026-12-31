# 第七章的声音怎么来的

全部自制，没有外来采样或歌曲，没有用任何真人录音。合成工具在 `/home/claude/tts/`（sherpa-onnx 2.0.4 + ZipVoice distill int8，和第三、五、六章一样）。

## 音乐（8 首，约 6 MB）
- `music.py` 作曲和合成（乐器用 `../ch3/synth.py`）→ `check.py` 查拍数、和弦打架、响度 → `pack.py` → `site/audio/ch7/`。
- 主题「大树的歌」从孩子弹的四下石琴（月、叶、星、月 = C G E C）长出来。片尾把第一到六章的主题各唱两小节，再合到一起。
- 换曲子的规则在 `src/level/ch7_sound.ts` 的 `want()`：带路、大圆坑、走进雾里 trail；分组、陪雾坐下 lull；小温室、樱花 garden；水车、齿轮 craft；雾醒了 fog；种小苗 seed；八个石座、一起拉 pull；天亮 finale。
- 说话时压低；喊口令、弹石琴、听树根、跟鼓点时让开（`hush()`）。

## 配音（541 句，17 分钟）
1. `node extract.cjs` → `python3 lines.py ch7.tsv lines.json`（谁说、按键怎么念都在 `lines.py`）→ `python3 list.py` 排成 `台词清单.md`。
2. `lexicon.py` 给合成工具的词典补读音。
3. `tts_batch.py` 合成、识别核对、比音色（欧弟放慢到约一秒四个字，用户在第六章定的）；`REROLL=1` 重念。
4. `tts_special.py`：口头禅「哼，你们太坏了！」和甲寻的「三、二、一」直接用第六章那几条；佑佑数数、涵涵喊口令一口气念完再切开；太短的话跟在一句话后面念。
5. `finish_voice.py` 统一音量（口头禅最响）→ `tools/pack_voice.py` → `site/voice/voice_ch7_v001/`。
- 改了台词要重录：重跑 1–5（已录的不会重录），再跑 `tests/ch7_full_playthrough.py`，它会查有没有漏配、有没有一句话被下一句切断。
- 演出会等一句话说完（`chapter7_play.ts` 的 `tickScript`）。

## 声调念错了怎么修（12-30，用户听出「紧」念成第四声）
- 原因：词典里是第三声，合成时念歪；`tts_common.py` 的核对只比拼音、不比声调，所以漏过。
- `tone_pick.py measure` 量每句「紧」的音高和识别结果（听成「近、进」就是错的）；`make 次数 编号…` 重念多遍，按声调挑；`tone_fix.py 编号…` 只把那一个音节压成第三声；`patch_voice.py 编号=wav …` 放进一个新小包，索引指过去，旧包不动。
- 换别的字：改 `tone_pick.py` 里的「紧」和它的同音字。**以后录新句子，三声字后面跟「了」的都要这样查一遍。**
- 这次换了 17 句，在 `voice_6.wasm`。整套重打包（`pack_voice.py`）会丢掉它们，重打以前先把这 17 句的 mp3 取出来。
- 12-30 深夜又换 1 句：佑佑「大树的根松开了，抓不住土。」（ch7_089）句尾的「土」念成第四声，用户听出来的。新的在 `voice_7.wasm`，重打包以前也要先取出来。句尾的第三声：低下去以后只能轻轻抬一点（约 1.5 个半音），抬多了会像第二声「图」。
