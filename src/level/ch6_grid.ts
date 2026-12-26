// 5×5 数字格子：风口广场和上锁共用一套规则。数字 = 上下左右有几个「坏格」。只按上下左右算相邻。
// 两张图都用脚本核对过：从起点走到终点，每一步都推得出来，不用猜（tests/ch6_puzzles.py）。
export const N = 5;
export class Grid {
  private bad: Set<number>;
  /** rows 从上（北、第 4 行）往下写，x = 坏格 */
  constructor(rows: string[], public start: number, public goal: number) { this.bad = new Set(); rows.forEach((r, k) => [...r].forEach((c, i) => { if (c === 'x') this.bad.add(this.id(i, N - 1 - k)); })); }
  id(i: number, j: number) { return j * N + i; }
  ij(c: number): [number, number] { return [c % N, Math.floor(c / N)]; }
  isBad(c: number) { return this.bad.has(c); }
  near(c: number) { const [i, j] = this.ij(c), L: number[] = []; if (i > 0) L.push(c - 1); if (i < N - 1) L.push(c + 1); if (j > 0) L.push(c - N); if (j < N - 1) L.push(c + N); return L; }
  num(c: number) { return this.near(c).filter((n) => this.bad.has(n)).length; }
  /** 从走过的格子出发，最近的安全路上下一格是哪格（第三级提示用） */
  next(known: number[]): number | null {
    const from = new Map<number, number | null>(known.map((k) => [k, null])), Q = [...known]; if (from.has(this.goal)) return null;
    while (Q.length) { const c = Q.shift()!; for (const n of this.near(c)) { if (from.has(n) || this.bad.has(n)) continue; from.set(n, c); if (n === this.goal) { let x = n; while (from.get(x) !== null && !known.includes(from.get(x)!)) x = from.get(x)!; return x; } Q.push(n); } } return null;
  }
}
export const COURT = new Grid(['x.x..', '.....', '..xx.', '.x.x.', '.....'], 2, 4 * 5 + 3);
export const LOCK = new Grid(['x....', '.xx.x', '..x..', '.....', '.x.xx'], 2 * 5, 2 * 5 + 4);
