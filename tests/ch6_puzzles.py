"""第六章几道题的核对：直接从 src/level/ch6_grid.ts、ch6_windows.ts、ch6_towers.ts、ch6_layout.ts 读题，改了题就重跑。
① 三座塔：只有一个顺序，少任何一页日记都定不下来；② 风口广场、上锁：每一步都推得出来，不用猜，一直走得到终点；③ 三扇冰窗：两轮都只有一种接法，少看任何一扇窗就至少有两种；④ 云桥：最慢的人跑得到下一堵墙。
用法：python3 tests/ch6_puzzles.py"""
import itertools, json, pathlib, re, sys
L = pathlib.Path(__file__).resolve().parents[1] / "src/level"; rd = lambda n: (L / n).read_text(); bad = []
def ck(n, ok, i=None): print("OK  " if ok else "FAIL", n, "" if i is None else i); ok or bad.append(n)
# ---- 三座塔（0 鹿 1 熊 2 狐狸） ----
pg = re.search(r"PAGES = \[(.*?)\]", rd("ch6_towers.ts"), re.S).group(1); ck("三页日记的话没改过意思", all(k in pg for k in ("熊塔要等别的塔送水来，不能第一个开", "水先到鹿塔，再到狐狸塔", "熊塔开好以后，还有一座塔在等水")))
R = [lambda o: o.index(1) != 0, lambda o: o.index(2) > o.index(0), lambda o: o.index(1) != 2]; P = list(itertools.permutations(range(3))); full = [o for o in P if all(f(o) for f in R)]; less = [sum(all(f(o) for j, f in enumerate(R) if j != i) for o in P) for i in range(3)]
right = json.loads(re.search(r"right: (\[[\d, ]+\]), why: bad", rd("ch6_towers.ts")).group(1)); ck("三座塔：唯一顺序，缺一页就不止一种", full == [tuple(right)] and min(less) >= 2, [full, less])
# ---- 数字格子 ----
def walk(N, V, s, g):
    """返回（推几次，其中几次非把两个以上的数字合起来想不可）；要猜就返回 None"""
    nb = lambda c: [(a, b) for a, b in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)) if 0 <= a < N and 0 <= b < N]
    num = lambda c: sum(n in V for n in nb(c)); known, steps, both = {s}, 0, 0
    while g not in known:
        vent, easy, more = set(), set(), True
        while more:
            more = False
            for c in known:
                u = [n for n in nb(c) if n not in known]; a = [n for n in u if n in vent]; q = [n for n in u if n not in vent and n not in easy]
                if q and len(a) == num(c): easy |= set(q); more = True
                elif q and len(a) + len(q) == num(c): vent |= set(q); more = True
        if not easy:
            fr = sorted({n for c in known for n in nb(c)} - known); ok = [d for d in (dict(zip(fr, bits)) for bits in itertools.product((0, 1), repeat=len(fr))) if all(sum(d.get(n, 0) for n in nb(c)) == num(c) for c in known)]; easy = {f for f in fr if all(d[f] == 0 for d in ok)}; both += 1
        if not easy: return None
        assert not easy & V; known |= easy; steps += 1
    return steps, both
def routes(N, V, s, g):
    """从起点到终点、不回头，一共有几条走得通的路，各几步"""
    out, on = [], [s]
    def go(c):
        if c == g: out.append(len(on) - 1); return
        for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
            if 0 <= n[0] < N and 0 <= n[1] < N and n not in V and n not in on: on.append(n); go(n); on.pop()
    go(s); return out
# 边长、最多几条路（用户 12-29 定：广场两轮只留一两条）。不为零的数字要推得出安全格，一定得先靠别的数字认出风口，所以路少了也不会变成看一个数字就行
WANT = {"COURT": (5, 2), "COURT2": (6, 2), "LOCK": (5, 99)}; seen = set()
for name, rows, s, g in re.findall(r"export const (\w+) = new Grid\(\[(.*?)\], ([\d *+]+), ([\d *+]+)\)", rd("ch6_grid.ts")):
    rows = re.findall(r"'([x.]+)'", rows); N = len(rows); V = {(i, N - 1 - k) for k, r in enumerate(rows) for i, c in enumerate(r) if c == "x"}; s, g = eval(s), eval(g); cell = lambda c: (c % N, c // N); n = walk(N, V, cell(s), cell(g)); seen.add(name)
    ck(f"{name}：{N}×{N}，不用猜就走得到", n is not None and N == WANT[name][0] and len(routes(N, V, cell(s), cell(g))) <= WANT[name][1] and cell(s) not in V and cell(g) not in V and all(len(r) == N for r in rows), n and f"推 {n[0]} 次；走得通的路 {len(routes(N, V, cell(s), cell(g)))} 条，步数 {routes(N, V, cell(s), cell(g))}")
ck("三张图都核对到了", seen == set(WANT), sorted(seen))
# ---- 三扇冰窗 ----
rounds = json.loads(re.search(r"PIPES: Cell3\[\]\[\] = (\[.*?\]);", rd("ch6_windows.ts")).group(1)); F = [lambda c: (c[0], c[1]), lambda c: (c[2], c[1]), lambda c: (c[0], c[2])]; near = lambda c: [tuple(c[i] + (d if i == k else 0) for i in range(3)) for k in range(3) for d in (1, -1) if 0 <= c[k] + d < 3]
def ways(p, use):
    T = [{f(c) for c in p} for f in F]; ok = {c for c in itertools.product(range(3), repeat=3) if all(F[v](c) in T[v] for v in use)}; out = set()
    def go(q):
        if q[-1] == p[-1]:
            if all({F[v](c) for c in q} == T[v] for v in use): out.add(tuple(q))
            return
        if len(q) > 11 or len(out) > 3: return
        for n in near(q[-1]):
            if n in ok and n not in q: go(q + [n])
    go([p[0]]); return len(out)
for k, r in enumerate(rounds):
    r = [tuple(c) for c in r]; a, b = ways(r, (0, 1, 2)), [ways(r, u) for u in ((1, 2), (0, 2), (0, 1))]; ck(f"冰窗第 {k + 1} 轮：{len(r)} 格，只有一种接法，少看一扇至少两种", a == 1 and min(b) >= 2, [a, b])
# ---- 云桥 ----
w = json.loads(re.search(r"WALLS = (\[[-\d, ]+\])", rd("ch6_layout.ts")).group(1)); calm, warn = map(float, re.search(r"CALM = ([\d.]+), WARN = ([\d.]+)", rd("ch6_bridge.ts")).groups()); slow = min(float(v) for v in re.findall(r"run: ([\d.]+)", (L.parent / "data/characters.ts").read_text())); need = (max(abs(a - b) for a, b in zip([-24] + w, w)) + 2.4) / slow; ck("云桥：最慢的人也来得及", need < calm + warn - 1.5, f"最多跑 {need:.1f} 秒，风停加提醒 {calm + warn:.1f} 秒")
sys.exit(1 if bad else 0)
