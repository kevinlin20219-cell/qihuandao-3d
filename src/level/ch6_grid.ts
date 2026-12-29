// 5×5 数字格子：风口广场和上锁共用一套规则。数字 = 上下左右有几个「坏格」。只按上下左右算相邻。
// 三张图都用脚本核对过：从起点走到终点，每一步都推得出来，不用猜（tests/ch6_puzzles.py）。
export const N = 5;
export class Grid {
  private bad: Set<number>; readonly n: number;
  /** rows 从上（北、第 4 行）往下写，x = 坏格 */
  constructor(rows: string[], public start: number, public goal: number) { this.bad = new Set(); this.n = rows.length; rows.forEach((r, k) => [...r].forEach((c, i) => { if (c === 'x') this.bad.add(this.id(i, this.n - 1 - k)); })); }
  id(i: number, j: number) { return j * this.n + i; }
  ij(c: number): [number, number] { return [c % this.n, Math.floor(c / this.n)]; }
  isBad(c: number) { return this.bad.has(c); }
  near(c: number) { const N = this.n, [i, j] = this.ij(c), L: number[] = []; if (i > 0) L.push(c - 1); if (i < N - 1) L.push(c + 1); if (j > 0) L.push(c - N); if (j < N - 1) L.push(c + N); return L; }
  num(c: number) { return this.near(c).filter((n) => this.bad.has(n)).length; }
  /** 只看走过的格子上的数字，推得出一定安全的格子（和孩子能想到的一样多） */
  sure(known: number[]): number[] {
    const K = new Set(known), F = [...new Set(known.flatMap((c) => this.near(c)))].filter((c) => !K.has(c)), C = known.map((c) => ({ left: this.num(c), u: this.near(c).filter((n) => !K.has(n)) })).filter((c) => c.u.length), can = new Set<number>(), on = new Map<number, number>();
    const ok = () => C.every((c) => { let a = 0, q = 0; for (const n of c.u) { const v = on.get(n); if (v === undefined) q++; else a += v; } return a <= c.left && a + q >= c.left; });
    const go = (k: number) => { if (!ok()) return; if (k === F.length) { for (const [n, v] of on) if (v) can.add(n); return; } for (const v of [0, 1]) { on.set(F[k], v); go(k + 1); on.delete(F[k]); } }; go(0); return F.filter((c) => !can.has(c));
  }
  /** 第三级提示：现在推得出来的格子里，离终点最近的一格 */
  next(known: number[]): number | null {
    if (known.includes(this.goal)) return null; const d = new Map<number, number>([[this.goal, 0]]), Q = [this.goal]; while (Q.length) { const c = Q.shift()!; for (const n of this.near(c)) if (!d.has(n) && !this.bad.has(n)) { d.set(n, d.get(c)! + 1); Q.push(n); } }
    const S = this.sure(known).sort((a, b) => (d.get(a) ?? 99) - (d.get(b) ?? 99)); return S.length ? S[0] : null;
  }
}
// 风口广场两轮能走通的路都只有两条，别的岔路全是死胡同（用户 12-29：以前路太多，蒙着走也能过）。改图以后要重跑 tests/ch6_puzzles.py
export const COURT = new Grid(['x.x..', '....x', '..xx.', '.x.x.', '.....'], 2, 4 * 5 + 3);
/** 风口广场第二轮：6×6，从红把手（右上角）走回黄把手（左下角）。大半的格子要先靠一个数字认出风口，再用旁边的数字数还剩几个 */
export const COURT2 = new Grid(['x.....', 'xx.x..', '...xx.', 'x.x...', '..xx..', '.x...x'], 35, 0);
export const LOCK = new Grid(['x....', '.xx.x', '..x..', '.....', '.x.xx'], 2 * 5, 2 * 5 + 4);
