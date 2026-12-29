"""第七章支线的东西（做法同 sky7.py）：python3 side7.py → $OUT/z_side.pkl，再跑 pack7.py。
量水的桌子、没开和开了的花、转水车的两个把手、花瓣下的石板、投影灯和木槽、树洞门、树顶观景台。每一件的原点见函数里的说明。"""
import sys
from sky7 import *
IT = {}
def one(n, ms, occ=(), k=1., rays=72, lamps=()):
    m = join(ms); bake([m], lamps, [disc(3., -.01, 3, 24), *occ], rays=rays); m.lit[:, 0] = np.maximum(m.lit[:, 0], .30 * k); m.lit[m.flag == 2, 3] = 14; IT[n] = m; return m
def petal(L, W, open_, a, col, y0=.0, curl=.5):
    """一片花瓣：open_ 0 合拢朝天 … 1 摊平"""
    nu, nv = 9, 6; V = []; N = []
    for i in range(nu):
        u = i / (nu - 1); w = W * np.sin(np.pi * min(1, u * .86 + .10)) ** .7; t = open_ * (.35 + curl * u) * 1.5; r = .02 + L * (np.sin(t) * u if open_ > .3 else .34 * np.sin(np.pi * u ** .8) * .42); y = y0 + L * (np.cos(t) * u if open_ > .3 else u)
        for j in range(nv): s = (j / (nv - 1) - .5) * 2; b = s * w / max(r + .05, .06) if open_ <= .3 else 0; d = np.array([np.sin(a + b), 0, np.cos(a + b)]); side = np.array([np.cos(a), 0, -np.sin(a)]); V.append(d * r + ([0, y, 0]) + (side * s * w if open_ > .3 else 0) + np.array([0, .10 * L * s * s * open_, 0]))
    g = grid(nu, nv); V = f32(V); m = Mesh(np.r_[V, V], np.r_[g, g[:, ::-1] + len(V)], None, None, 'paint', col=col, flag=16); u = np.repeat(np.linspace(0, 1, nu), nv); m.c = f32(m.c * np.r_[.62 + .5 * u, .55 + .4 * u][:, None]); m.flag[:] = 0; return m
def side():
    r = np.random.default_rng(700); wd = (1.0, .86, .70)
    # 桌子：桌面高 .78，长 1.5，原点在地上正中；左边一只接水的小木桶
    legs = [beam((x * .62, -.05, z * .24), (x * .60, .74, z * .22), .085, layer='wood', col=(.82, .66, .5), seed=3) for x in (-1, 1) for z in (-1, 1)]; top_ = [rbox(1.52, .055, .145, .012, 'wood', f32(wd) * (.9 + .2 * r.random()), 10 + i, .004, .55).move((0, .77, -.30 + i * .15)) for i in range(5)]; tub = [lathe([(.001, .02), (.15, .02), (.17, .0), (.20, .26), (.185, .27), (.165, .06), (.001, .06)], 'wood', 16, (4, .8), col=(.95, .74, .52)), *[lathe([(rr, y - .014), (rr + .012, y), (rr, y + .014)], 'metal', 16, col=(.5, .5, .48)) for rr, y in ((.182, .08), (.197, .21))]]
    one('v_table', [*legs, *top_, beam((-.60, .30, 0), (.60, .30, 0), .07, layer='wood', col=(.82, .66, .5), seed=9), *[t.move((-1.05, 0, .12)) for t in tub], heap(r, -.62, .24, .11, .05), heap(r, .62, -.24, .11, .05)])
    # 花盆和茎叶，原点在盆底；花苞、开了的花原点在花托
    pot = lathe([(.001, 0), (.105, 0), (.112, .012), (.142, .165), (.166, .17), (.168, .215), (.146, .218), (.134, .185), (.001, .182)], 'paint', 22, col=(1.18, .50, .28), flag=1); soil = disc(.135, .188, 3, 18, 'dirt', col=(.7, .6, .5)); st = tube(spline([(0, .18, 0), (.02, .32, .01), (-.01, .46, 0), (0, .56, 0)], 10)[0], np.linspace(.018, .013, 10), 'paint', 7, col=(.42, .85, .30)); lv = []
    for i, a in enumerate((.4, 2.6, 4.6)): q = petal(.26, .062, .72, a, (.40, .95, .30), .20 + .05 * i, .9); lv.append(q)
    one('v_pot', [pot, soil, st, *lv]); one('v_bud', [petal(.30, .075, 0, k * 1.2566, (1.15, .62, 1.25)) for k in range(5)] + [petal(.12, .04, .1, k * 1.2566 + .6, (.40, .90, .30)) for k in range(5)], k=1.6)
    one('v_bloom', [petal(.30, .085, 1., k * .7854, (1.30, .72, 1.35), .02, .30) for k in range(8)] + [petal(.21, .07, .72, k * .7854 + .39, (1.45, 1.05, 1.45), .03, .4) for k in range(8)], k=1.6)
    # 把手：木架 + 会转的轮（轮的原点在轴心，朝 +z）。大的半径 .46，小的 .28
    for n, R_, h in (('A', .46, 1.02), ('B', .28, .86)):
        one('v_post' + n, [beam((-.20, -.1, -.10), (0, h, -.10), .10, layer='wood', col=(.80, .64, .48), seed=5), beam((.20, -.1, -.10), (0, h, -.10), .10, layer='wood', col=(.80, .64, .48), seed=6), beam((-.16, .22, -.10), (.16, .22, -.10), .08, layer='wood', col=(.80, .64, .48), seed=7), tube([(0, h, -.16), (0, h, .05)], .035, 'metal', 10, col=(.55, .54, .5)), mound(r, .30, .12, (0, -.10))])
        a = np.linspace(0, 6.283, 30); rim = tube(np.stack([np.cos(a) * R_, np.sin(a) * R_, 0 * a], 1), .032, 'wood', 8, (1, 2), col=(1.0, .55, .32) if n == 'A' else (.55, .85, 1.0), cap=False); one('v_wheel' + n, [rim, *[beam((0, 0, 0), (np.cos(b) * R_, np.sin(b) * R_, 0), .042, layer='wood', col=(.95, .78, .58), seed=8 + i) for i, b in enumerate(np.arange(6) * 1.0472)], lathe([(.001, -.05), (.07, -.04), (.075, 0), (.07, .04), (.001, .05)], 'metal', 12, col=(.62, .58, .48)).move(q=quat([1, 0, 0], np.pi / 2)), tube([(R_, 0, 0), (R_, 0, .17)], np.array([.030, .036]), 'wood', 8, col=(.85, .5, .3))], k=1.2)
    # 接东西的小木台：装在水车顶上旁边，原点在地上（水车正前方偏右）
    one('v_shelf', [beam((0, -.1, 0), (0, 3.62, 0), .13, layer='wood', col=(.80, .64, .48), seed=21), beam((0, 3.58, 0), (-.62, 3.58, 0), .10, layer='wood', col=(.80, .64, .48), seed=22), beam((0, 3.05, 0), (-.42, 3.54, 0), .07, layer='wood', col=(.80, .64, .48), seed=23), rbox(.62, .05, .50, .015, 'wood', wd, 24, .004, .55).move((-.62, 3.66, 0)), mound(r, .30, .16, (0, 0))])
    # 石板：五块拼成一个圆，面朝上，半径 1.12，露出地面 5 厘米
    S_ = []
    for i in range(5):
        a0, a1 = i * 1.2566 + .05 + .1, (i + 1) * 1.2566 - .05 + .1; t = np.linspace(a0, a1, 9); P = np.r_[[[np.cos((a0 + a1) / 2) * .05, np.sin((a0 + a1) / 2) * .05]], np.c_[np.cos(t), np.sin(t)] * (1.10 + .05 * r.random())]; m = poly(P, -.10, .05, f32([.94, .96, 1.02]) * (.9 + .16 * r.random()), 'rock', 1); m.move(q=quat([1, 0, 0], -np.pi / 2)); S_.append(m)
    one('v_slab', S_)
    # 投影灯：黄铜小箱、镜筒朝 +x、顶上烟囱和提把；原点在底座正中
    one('v_lamp', [rbox(.30, .26, .24, .03, 'metal', (1.25, .92, .48), 31, .003, .5).move((0, .19, 0)), rbox(.36, .05, .30, .015, 'wood', (.8, .6, .42), 32).move((0, .035, 0)), lathe([(.001, 0), (.085, 0), (.09, .03), (.075, .05), (.075, .15), (.10, .17), (.10, .20), (.085, .20), (.07, .16), (.001, .15)], 'metal', 18, col=(1.15, .82, .42)).move(q=quat([0, 0, 1], -np.pi / 2)).move((.15, .19, 0)), lathe([(.075, 0), (.05, .06), (.05, .10), (.075, .11), (.07, .14), (.001, .17)], 'metal', 14, col=(1.0, .72, .38)).move((0, .32, 0)), tube(spline([(-.13, .32, 0), (-.10, .47, 0), (.10, .47, 0), (.13, .32, 0)], 12)[0], .011, 'metal', 6, col=(.8, .62, .36)), *[poly(sym(0, .05), .121, .126, (1.6, 1.3, .5)).move((-.02, .19, 0))]], k=1.3)
    # 木槽：沿 x 从 0（灯）到 6 米（墙），四个卡口在 2、3、4、6 格（一格 .5 米）；原点在灯的正下方地面，台面高 .72
    rail = [rbox(3.7, .07, .30, .02, 'wood', (.86, .68, .50), 41, .003, .5).move((1.55, .72, 0)), *[rbox(3.6, .05, .045, .01, 'wood', (.95, .78, .58), 42 + i).move((1.55, .775, z)) for i, z in enumerate((-.10, .10))], *[beam((x, -.02, z), (x, .70, z * .8), .08, layer='wood', col=(.7, .55, .42), seed=45) for x in (0, 1.55, 3.1) for z in (-.12, .12)], *[rbox(.07, .055, .30, .012, 'metal', (1.1, .84, .44), 50 + i).move((d * .5, .785, 0)) for i, d in enumerate((2, 3, 4, 6))]]; one('v_rail', rail, k=1.4)
    # 树洞门：两条树根拱起来，里面一团暖光；原点在地上，朝 +z
    ar = [tube(spline([(s * 1.05, -.3, .1), (s * .98, .55, .02), (s * .72, 1.45, -.03), (s * .1, 2.0, .02 * s), (-s * .5, 1.86, .05)], 22)[0], np.linspace(.27, .08, 22) * (1 + .12 * np.sin(np.arange(22) * 1.1 + s)), 'bark', 11, (1, .5), (1.1, .95, .82)) for s in (-1, 1)] + [tube(spline([(s * 1.3, -.2, .35), (s * 1.12, .3, .16), (s * 1.0, .9, .13), (s * .8, 1.35, .12)], 14)[0], np.linspace(.13, .035, 14), 'bark', 7, (1, .5), (1.0, .88, .74)) for s in (-1, 1)]
    for m in ar: m.B[:] = TI['moss']; m.w = f32(np.clip(m.n[:, 1] * 1.3 + noise(m.p, 1.6, 2) * .8 - .5, 0, 1) * .9)
    one('v_arch', [*ar, *[rbox(.95 - .1 * i, .12, .34, .03, 'wood', f32(wd) * .9, 60 + i, .01, .5).move((0, .05 + .13 * i, -.15 - .34 * i)) for i in range(4)]])
    # 观景台：圆木台半径 3.7，台面高 0；树枝编的栏杆高 .95，六个望远孔；正中一圈铜座放投影灯
    D = [lathe([(3.58, -.13), (.001, -.13)], 'dirt', 40, flag=1, col=(.20, .16, .12), up=True)]; n = 36      # 板子窄一点，人才不像玩具；底下垫一层暗色，板缝里不漏出绿叶
    for i in range(n):
        x = -3.62 + (i + .5) * 7.24 / n; L_ = 2 * np.sqrt(max(3.66 ** 2 - x * x, .05)); D.append(rbox(7.24 / n - .018, .09, L_, .014, 'wood', f32([1.50, 1.36, 1.20]) * (.84 + .28 * r.random()), 80 + i, .004, 1.9).move((x, -.045, 0)))
    for a in np.arange(12) * .5236: D.append(beam((0, -.17, 0), (np.sin(a) * 3.6, -.17, np.cos(a) * 3.6), .14, layer='wood', col=(.7, .55, .42), seed=110))
    t = np.linspace(0, 6.283, 64); ci = lambda R0, y, wob=0, ph=0: np.stack([np.sin(t) * (R0 + wob * np.sin(t * 11 + ph)), y + wob * np.cos(t * 9 + ph), np.cos(t) * (R0 + wob * np.sin(t * 11 + ph))], 1); D += [tube(ci(3.66, -.06), .095, 'bark', 8, (1, .6), (1.05, .9, .76), cap=False)]
    D += [tube(ci(3.62, y, .045, ph), rr, 'bark', 6, (1, .7), (1.1, .92, .74), cap=False) for y, ph, rr in ((.95, 0, .058), (.90, 1.5, .040), (.56, .7, .034), (.52, 2.6, .030), (.22, 1.9, .032))]
    for i in range(24): a = i / 24 * 6.283 + .13; e = a + (.10 if i % 2 else -.10); D.append(tube(spline([(np.sin(a) * 3.63, -.1, np.cos(a) * 3.63), (np.sin((a + e) / 2) * 3.66, .45, np.cos((a + e) / 2) * 3.66), (np.sin(e) * 3.62, .99, np.cos(e) * 3.62)], 7)[0], np.linspace(.045, .028, 7), 'bark', 6, (1, .7), (1.0, .85, .7)))
    for a in EYES:      # 望远孔：立柱上一只木圆筒
        o = np.array([np.sin(a) * 3.42, 0, np.cos(a) * 3.42]); D += [beam(o + [0, -.05, 0], o + [0, .98, 0], .12, layer='wood', col=(.85, .68, .5), seed=130), lathe([(.085, -.20), (.11, -.20), (.115, -.17), (.10, -.14), (.10, .14), (.13, .17), (.135, .21), (.11, .21), (.085, .18)], 'metal', 16, col=(1.15, .84, .42)).move(q=quat([1, 0, 0], np.pi / 2 + .10)).move(q=quat([0, 1, 0], a)).move(o + [0, 1.10, 0])]
    D += [lathe([(.001, .02), (.24, .02), (.27, .04), (.30, .10), (.27, .12), (.24, .07), (.001, .06)], 'metal', 24, col=(1.05, .78, .42)), *[poly(sym(0, .10), 0, .012, (1.2, .95, .45)).move(q=quat([1, 0, 0], -np.pi / 2)).move((np.sin(b) * .55, .004, np.cos(b) * .55), quat([0, 1, 0], b)) for b in np.arange(8) * .7854]]
    D += [lathe([(.41, -.02), (.41, .05), (.45, .075), (.52, .075), (.56, .045), (.56, -.02)], 'bark', 26, (5, .5), col=(1.25, 1.0, .76)).move((-1.75, 0, 2.3)), *[rbox(.20, .05, .10, .01, 'metal', (1.0, .76, .42), 140 + i).move(q=quat([0, 1, 0], b)).move((-1.75 + np.sin(b) * .50, .07, 2.3 + np.cos(b) * .50)) for i, b in enumerate(np.arange(4) * 1.571 + .6)]]    # 滑下去的圆洞：一圈木边、四块铜扣
    LE = []
    for i in range(46): a = r.random() * 6.283; o = np.array([np.sin(a), 0, np.cos(a)]); LE.append(cards(o[None] * (3.75 + .35 * r.random()) + [[0, -.35 + .5 * r.random() ** 2, 0]], unit(o[None] + [[0, .7, 0]]), .8 + .5 * r.random(), r.choice([22, 23]), r.random() * 6.28, unit(o[None] * .4 + [[0, 1, 0]]), f32([[1.1, 1.15, .95]])))
    lf = join(LE); dk = join(D); bake([dk, lf], (), (), rays=72); dk.lit[:, 0] = np.maximum(dk.lit[:, 0], .34); k_ = (np.abs(dk.p[:, 1] + .045) < .05) & (np.hypot(dk.p[:, 0], dk.p[:, 2]) < 3.68) & (dk.A == TI['wood']); dk.lit[k_, 0] = np.maximum(dk.lit[k_, 0], .92); dk.lit[k_, 2] = np.maximum(dk.lit[k_, 2], .66);    # 长木板只有两头有点，栏杆的影子会从头拖到尾：台面直接按敞亮的算
    IT['v_deck'] = dk; IT['v_deck_leaf'] = lf
    # 水斗：口朝 +y 的小木斗，长边沿 z，原点在斗底正中；前面留一块牌子的位置
    bk = [rbox(.36, .04, .74, .01, 'wood', wd, 150).move((0, .02, 0)), *[rbox(.04, .24, .74, .01, 'wood', f32(wd) * 1.05, 151 + i).move((x, .13, 0), quat([0, 0, 1], -x * 1.1)) for i, x in enumerate((-.18, .18))], *[rbox(.36, .24, .04, .01, 'wood', f32(wd) * .95, 153 + i).move((0, .13, z)) for i, z in enumerate((-.36, .36))]]
    one('v_bucket', bk, k=1.4)
    # 小鱼：头朝 +x，原点在肚子正中
    fb = lathe([(.001, -.20), (.028, -.17), (.055, -.08), (.066, .02), (.056, .12), (.030, .18), (.001, .20)], 'paint', 14, col=(.55, 1.05, 1.35)).move(q=quat([0, 0, 1], -np.pi / 2)); fb.p[:, 2] *= .62; one('v_fish', [fb, *[petal(.13, .045, 1., a, (1.35, .75, .45), 0, .1).move(q=quat([0, 0, 1], .9 * s1)).move((-.17, 0, 0)) for s1, a in ((1, -np.pi / 2), (-1, -np.pi / 2))]], k=1.6)
    # 挖到的东西：贝壳、弹珠、木勺，原点都在地上
    one('v_shell', [petal(.15, .036, .9, -1.1 + i * .37, f32([1.35, 1.12, .98]) * (.85 + .3 * (i % 2)), .02, .5) for i in range(7)] + [lathe([(.001, 0), (.04, .01), (.03, .05), (.001, .06)], 'paint', 10, col=(1.3, 1.0, .85))], k=1.6)
    one('v_marble', [lathe([(.07 * np.sin(a) + .0005, .07 - .07 * np.cos(a)) for a in np.linspace(0, np.pi, 11)], 'paint', 18, col=(.45, .95, 1.4))], k=1.8)
    sp = lathe([(.001, 0), (.03, .004), (.05, .02), (.056, .04), (.048, .04), (.03, .018), (.001, .014)], 'wood', 14, col=(1.0, .78, .55)); one('v_spoon', [sp, tube([(.05, .035, 0), (.14, .06, 0), (.26, .07, 0)], [.012, .011, .015], 'wood', 7, col=(1.0, .78, .55))], k=1.6)
    # 可以挖的小土堆，原点在地上
    one('v_mound', [heap(r, 0, 0, .34, .17, col=(1.0, .80, .62)), *[petal(.07, .025, 1., r.random() * 6, (1.35, .85, 1.1), .0, .1).move((np.sin(a) * .28, .12, np.cos(a) * .28)) for a in np.arange(5) * 1.25]])
    # 看墙的小窗：一块长着青苔的石头，中间一只铜管，里面透出光；原点在地上，朝 +z
    st = rock(760, (.62, .92, .34), .6, tris=900, cracks=0, base=(1.0, .98, .92)); st.p[:, 1] *= -1; st.t = st.t[:, ::-1].copy(); st.n[:, 1] *= -1; st.move((0, .62, -.10)); st.B[:] = TI['moss']; st.w = f32(np.clip(st.n[:, 1] * 1.2 + noise(st.p, 1.8, 2) * .7 - .45, 0, 1) * .9)
    one('v_peek', [st, lathe([(.12, -.30), (.15, -.30), (.155, .22), (.185, .24), (.19, .30), (.15, .31), (.12, .28)], 'metal', 20, col=(1.15, .84, .42)).move(q=quat([1, 0, 0], np.pi / 2)).move((0, .98, .20)), (lambda m: (m.flag.__setitem__(slice(None), 2), m)[1])(disc(.13, 0, 2, 18, 'paint', col=(2.2, 1.5, .7)).move(q=quat([1, 0, 0], np.pi / 2)).move((0, .98, .34)))])
    save('side', dict(items=IT)); print({k: len(m.t) for k, m in IT.items()})
EYES = [np.pi + d for d in (-1.35, -.81, -.27, .27, .81, 1.35)]     # 六个望远孔朝哪边（和 ch7_crown.ts 的 EYE 一样）
if __name__ == '__main__': side()
