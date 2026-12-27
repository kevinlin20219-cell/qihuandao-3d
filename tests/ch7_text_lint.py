"""第七章文字检查（照《界面与文字标准 v1》）：一句最多 18 个字；不写东南西北；名字统一（甲溯、足球）。python3 tests/ch7_text_lint.py"""
import re, glob, sys, pathlib
R = pathlib.Path(__file__).parent.parent; bad = []; n = 0
for f in sorted(glob.glob(str(R / "src/level/ch7_*.ts")) + [str(R / "src/level/chapter7_play.ts")]):
    for i, l in enumerate(open(f), 1):
        if l.strip().startswith(("//", "*", "/*")): continue
        l = re.sub(r"//[^'\"`]*$", "", l); l = re.sub(r"/\*.*?\*/", "", l)
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|`([^`]*)`", l):
            t = m.group(1) or m.group(2) or ""
            if not re.search(r"[\u4e00-\u9fff]", t): continue
            n += 1
            for w in ("甲朔", "皮球", "东边", "西边", "南边", "北边", "往东", "往西", "往南", "往北"):
                if w in t: bad.append((f, i, "用词 " + w, t[:40]))
            if "<" in t: t = re.sub(r"<[^>]*>", "\n", t)
            t = re.sub(r"\$\{[^}]*\}", "某某", t)
            for s in re.split(r"[\n]|(?<=[。！？])(?=[^」』])", t):
                k = len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", s.replace("（喇叭里）", "")))
                if k > 18: bad.append((pathlib.Path(f).name, i, f"{k} 字", s.strip()))
print(f"检查了 {n} 句，问题 {len(bad)} 个"); [print("  ", *b) for b in bad]; sys.exit(1 if bad else 0)
