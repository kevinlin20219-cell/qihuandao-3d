/* 第七章雕刻器 + 光影烘焙器。编译：gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC core7.c -o $OUT/core7.so -lm
 * 雕刻：一堆圆柱、椭球、方块、多面体按顺序「黏上去 / 挖掉」，接缝自动揉圆，最后取表面网格。
 * 烘焙：每个顶点算三份光：天光（含遮蔽和反弹）、灯光、太阳（月亮）直射。 */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef float F; typedef struct { F x, y, z; } V;
static inline V v3(F a, F b, F c) { V v = {a, b, c}; return v; } static inline V add(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); } static inline V sub(V a, V b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); } static inline V mul(V a, F k) { return v3(a.x * k, a.y * k, a.z * k); } static inline F dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline V cross(V a, V b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); } static inline F len(V a) { return sqrtf(dot(a, a)); } static inline V nrm(V a) { return mul(a, 1 / (len(a) + 1e-12f)); }
static inline F cl(F x, F a, F b) { return x < a ? a : x > b ? b : x; }
/* ---------- 噪声 ---------- */
static inline F h3(int x, int y, int z) { uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216.f * 2 - 1; }
static F vn(V p) { int x = (int)floorf(p.x), y = (int)floorf(p.y), z = (int)floorf(p.z); F u = p.x - x, v = p.y - y, w = p.z - z; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10);
  F a = h3(x, y, z) * (1 - u) + h3(x + 1, y, z) * u, b = h3(x, y + 1, z) * (1 - u) + h3(x + 1, y + 1, z) * u, c = h3(x, y, z + 1) * (1 - u) + h3(x + 1, y, z + 1) * u, d = h3(x, y + 1, z + 1) * (1 - u) + h3(x + 1, y + 1, z + 1) * u; return (a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + d * v) * w; }
void noise3(const F *p, int n, F f, int oct, F *o) {
#pragma omp parallel for
  for (int i = 0; i < n; i++) { V q = mul(v3(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]), f); F a = 1, s = 0; for (int k = 0; k < oct; k++) { s += a * vn(q); q = add(mul(q, 2.03f), v3(17.1f, 3.7f, 9.2f)); a *= .5f; } o[i] = s; } }
/* ---------- 雕刻 ---------- */
/* 每个零件 24 个数：[0]类型 0 锥柱 1 椭球 2 方块 3 多面体  [1]做法 0 黏 1 挖 2 只留交集  [2]揉圆多少  [3..5]a/中心 [6..8]b/半轴 [9]ra/圆角 [10]rb/切面起点 [11]切面数 [12..15]四元数 [16]编号 */
#define NP 24
typedef struct { const F *P, *pl; int n; F na, nf, ra, rf; int no; } S;
static inline V qr(const F *q, V v) { V u = v3(-q[0], -q[1], -q[2]); F s = q[3]; V t = mul(cross(u, v), 2); return add(add(v, mul(t, s)), cross(u, t)); }
static F prim(const S *s, const F *p, V x) { int t = (int)p[0]; V a = v3(p[3], p[4], p[5]), b = v3(p[6], p[7], p[8]);
  if (t == 0) { V ab = sub(b, a), ax = sub(x, a); F h = cl(dot(ax, ab) / (dot(ab, ab) + 1e-9f), 0, 1); return len(sub(ax, mul(ab, h))) - (p[9] + (p[10] - p[9]) * h); }
  V q = qr(p + 12, sub(x, a)); if (t == 1) { V k = v3(q.x / b.x, q.y / b.y, q.z / b.z), g = v3(k.x / b.x, k.y / b.y, k.z / b.z); F l = len(k), m = len(g); return l * (l - 1) / (m + 1e-9f) * (l < .05f ? 0 : 1) + (l < .05f ? -fminf(b.x, fminf(b.y, b.z)) : 0); }
  if (t == 2) { F r = p[9]; V d = v3(fabsf(q.x) - b.x + r, fabsf(q.y) - b.y + r, fabsf(q.z) - b.z + r), o = v3(fmaxf(d.x, 0), fmaxf(d.y, 0), fmaxf(d.z, 0)); return len(o) + fminf(fmaxf(d.x, fmaxf(d.y, d.z)), 0) - r; }
  F m = -1e9f, r = p[9]; const F *pl = s->pl + 4 * (int)p[10]; for (int i = 0; i < (int)p[11]; i++, pl += 4) { F d = (pl[0] * q.x / b.x + pl[1] * q.y / b.y + pl[2] * q.z / b.z); F g = sqrtf(pl[0] * pl[0] / (b.x * b.x) + pl[1] * pl[1] / (b.y * b.y) + pl[2] * pl[2] / (b.z * b.z)); d = (d - pl[3]) / g; F h = cl(.5f + .5f * (d - m) / r, 0, 1); m = i ? m * (1 - h) + d * h + r * h * (1 - h) : d; } return m; }
static F rad(const F *p) { return p[0] == 0 ? .5f * len(sub(v3(p[6], p[7], p[8]), v3(p[3], p[4], p[5]))) + fmaxf(p[9], p[10]) : p[0] == 3 ? 1.6f * fmaxf(p[6], fmaxf(p[7], p[8])) : sqrtf(p[6] * p[6] + p[7] * p[7] + p[8] * p[8]); }
static V mid(const F *p) { return p[0] == 0 ? v3(.5f * (p[3] + p[6]), .5f * (p[4] + p[7]), .5f * (p[5] + p[8])) : v3(p[3], p[4], p[5]); }
static F ev(const S *s, V x, const int *id, int n, F *who) { F d = 1e9f; F w = 0; for (int j = 0; j < n; j++) { const F *p = s->P + NP * (id ? id[j] : j); F k = p[2] + 1e-6f, e = prim(s, p, x); if (p[1] == 0) { if (e < d) w = p[16]; F h = cl(.5f + .5f * (d - e) / k, 0, 1); d = d > 1e8f ? e : d * (1 - h) + e * h - k * h * (1 - h); } else { if (p[1] == 1) e = -e; F h = cl(.5f + .5f * (e - d) / k, 0, 1); d = d * (1 - h) + e * h + k * h * (1 - h); } }
  if (who) *who = w; if (s->na > 0 && d < 3 * s->na + 1) { V q = mul(x, s->nf); F a = s->na; for (int o = 0; o < s->no; o++) { d += a * vn(q); q = add(mul(q, 2.1f), v3(5.3f, 1.7f, 8.8f)); a *= .5f; } } if (s->ra > 0 && d < 1) { F r = 1 - fabsf(vn(mul(x, s->rf))) * 2; d += s->ra * r * r * r * (r > 0); } return d; }
void sdf(const F *P, int n, const F *pl, const F *nz, const F *x, int m, F *o, F *who) { S s = {P, pl, n, nz[0], nz[1], nz[3], nz[4], (int)nz[2]};
#pragma omp parallel for schedule(dynamic, 512)
  for (int i = 0; i < m; i++) o[i] = ev(&s, v3(x[i * 3], x[i * 3 + 1], x[i * 3 + 2]), 0, n, who ? who + i : 0); }
/* 取表面（surface nets）。返回顶点数、面数；数组由调用的人用 give() 取走 */
static F *gV; static int *gT; static int nV, nT;
int sculpt(const F *P, int n, const F *pl, const F *nz, const F *lo, const int *dim, F c, int *out) {
  S s = {P, pl, n, nz[0], nz[1], nz[3], nz[4], (int)nz[2]}; int X = dim[0], Y = dim[1], Z = dim[2]; size_t N = (size_t)X * Y * Z; F *D = malloc(N * 4); for (size_t i = 0; i < N; i++) D[i] = 1;
  const int B = 8; int bx = (X + B - 1) / B, by = (Y + B - 1) / B, bz = (Z + B - 1) / B;
#pragma omp parallel
  { int *id = malloc(4 * n);
#pragma omp for schedule(dynamic, 4)
    for (int b = 0; b < bx * by * bz; b++) { int i0 = b % bx * B, j0 = b / bx % by * B, k0 = b / bx / by * B; V m = v3(lo[0] + (i0 + B / 2.f) * c, lo[1] + (j0 + B / 2.f) * c, lo[2] + (k0 + B / 2.f) * c); F R = B * c * .9f + s.na * 2 + s.ra; int q = 0, any = 0;
      for (int j = 0; j < n; j++) { const F *p = P + NP * j; F d = len(sub(mid(p), m)) - rad(p) - R; if (d < p[2] + c) { id[q++] = j; if (p[1] == 0) any = 1; } } if (!any) continue;
      for (int k = k0; k < k0 + B && k < Z; k++) for (int j = j0; j < j0 + B && j < Y; j++) for (int i = i0; i < i0 + B && i < X; i++) D[(size_t)k * X * Y + j * X + i] = ev(&s, v3(lo[0] + i * c, lo[1] + j * c, lo[2] + k * c), id, q, 0); }
    free(id); }
  int *I = malloc(N * 4); size_t cap = 1 << 20; free(gV); free(gT); gV = malloc(cap * 12); nV = nT = 0; int o[8][3]; for (int i = 0; i < 8; i++) o[i][0] = i & 1, o[i][1] = i >> 1 & 1, o[i][2] = i >> 2;
  for (int k = 0; k < Z - 1; k++) for (int j = 0; j < Y - 1; j++) for (int i = 0; i < X - 1; i++) { size_t q = (size_t)k * X * Y + j * X + i; I[q] = -1; F v[8]; int mk = 0; for (int t = 0; t < 8; t++) { v[t] = D[q + o[t][0] + o[t][1] * X + (size_t)o[t][2] * X * Y]; if (v[t] < 0) mk |= 1 << t; } if (!mk || mk == 255) continue; F px = 0, py = 0, pz = 0; int cnt = 0;
    for (int a = 0; a < 8; a++) for (int e = 0; e < 3; e++) { int b2 = a | 1 << e; if (b2 == a || (v[a] < 0) == (v[b2] < 0)) continue; F u = v[a] / (v[a] - v[b2]); px += o[a][0] + u * (e == 0); py += o[a][1] + u * (e == 1); pz += o[a][2] + u * (e == 2); cnt++; }
    if ((size_t)nV + 1 >= cap) gV = realloc(gV, (cap *= 2) * 12); gV[nV * 3] = lo[0] + (i + px / cnt) * c; gV[nV * 3 + 1] = lo[1] + (j + py / cnt) * c; gV[nV * 3 + 2] = lo[2] + (k + pz / cnt) * c; I[q] = nV++; }
  size_t tc = 1 << 21; gT = malloc(tc * 12); size_t st[3] = {1, (size_t)X, (size_t)X * Y};
  for (int k = 1; k < Z - 1; k++) for (int j = 1; j < Y - 1; j++) for (int i = 1; i < X - 1; i++) { size_t q = (size_t)k * X * Y + j * X + i; for (int e = 0; e < 3; e++) { F a = D[q], b = D[q + st[e]]; if ((a < 0) == (b < 0)) continue; size_t u = st[(e + 1) % 3], w = st[(e + 2) % 3]; int A = I[q - u - w], B2 = I[q - w], C = I[q], E = I[q - u]; if (A < 0 || B2 < 0 || C < 0 || E < 0) continue; if ((size_t)nT + 2 >= tc) gT = realloc(gT, (tc *= 2) * 12); int *t = gT + nT * 3; if (a < 0) { t[0] = A; t[1] = B2; t[2] = C; t[3] = A; t[4] = C; t[5] = E; } else { t[0] = A; t[1] = C; t[2] = B2; t[3] = A; t[4] = E; t[5] = C; } nT += 2; } }
  free(D); free(I); out[0] = nV; out[1] = nT; return 0; }
void give(F *v, int *t) { memcpy(v, gV, (size_t)nV * 12); memcpy(t, gT, (size_t)nT * 12); }
/* ---------- 光线 ---------- */
typedef struct { V lo, hi; int a, n; } Nd; static Nd *T; static int tn; static int *ord; static V *A0, *E1, *E2, *TN, *CT; static F *op, *alb; static int nt;
static void box(int a, int n, V *lo, V *hi) { *lo = v3(1e9f, 1e9f, 1e9f); *hi = v3(-1e9f, -1e9f, -1e9f); for (int i = a; i < a + n; i++) { int t = ord[i]; V q[3] = {A0[t], add(A0[t], E1[t]), add(A0[t], E2[t])}; for (int k = 0; k < 3; k++) { lo->x = fminf(lo->x, q[k].x); lo->y = fminf(lo->y, q[k].y); lo->z = fminf(lo->z, q[k].z); hi->x = fmaxf(hi->x, q[k].x); hi->y = fmaxf(hi->y, q[k].y); hi->z = fmaxf(hi->z, q[k].z); } } }
static int split(int i, int a, int n) { box(a, n, &T[i].lo, &T[i].hi); T[i].a = a; T[i].n = n; if (n <= 4) return 0; V c0 = v3(1e9f, 1e9f, 1e9f), c1 = v3(-1e9f, -1e9f, -1e9f); for (int k = a; k < a + n; k++) { V c = CT[ord[k]]; c0.x = fminf(c0.x, c.x); c0.y = fminf(c0.y, c.y); c0.z = fminf(c0.z, c.z); c1.x = fmaxf(c1.x, c.x); c1.y = fmaxf(c1.y, c.y); c1.z = fmaxf(c1.z, c.z); }
  V e = sub(c1, c0); int ax = e.x > e.y && e.x > e.z ? 0 : e.y > e.z ? 1 : 2; F lo = (&c0.x)[ax], ex = (&e.x)[ax]; if (ex < 1e-7f) return 0; enum { K = 12 }; int cnt[K] = {0}; V bl[K], bh[K]; for (int k = 0; k < K; k++) bl[k] = v3(1e9f, 1e9f, 1e9f), bh[k] = v3(-1e9f, -1e9f, -1e9f);
  for (int k = a; k < a + n; k++) { int t = ord[k], b = (int)cl(((&CT[t].x)[ax] - lo) / ex * K, 0, K - 1); cnt[b]++; V q[3] = {A0[t], add(A0[t], E1[t]), add(A0[t], E2[t])}; for (int z = 0; z < 3; z++) { bl[b].x = fminf(bl[b].x, q[z].x); bl[b].y = fminf(bl[b].y, q[z].y); bl[b].z = fminf(bl[b].z, q[z].z); bh[b].x = fmaxf(bh[b].x, q[z].x); bh[b].y = fmaxf(bh[b].y, q[z].y); bh[b].z = fmaxf(bh[b].z, q[z].z); } }
  F best = 1e30f; int bs = -1; for (int s = 1; s < K; s++) { V l0 = v3(1e9f, 1e9f, 1e9f), h0 = v3(-1e9f, -1e9f, -1e9f), l1 = l0, h1 = h0; int n0 = 0, n1 = 0; for (int k = 0; k < K; k++) if (cnt[k]) { V *l = k < s ? &l0 : &l1, *h = k < s ? &h0 : &h1; if (k < s) n0 += cnt[k]; else n1 += cnt[k]; l->x = fminf(l->x, bl[k].x); l->y = fminf(l->y, bl[k].y); l->z = fminf(l->z, bl[k].z); h->x = fmaxf(h->x, bh[k].x); h->y = fmaxf(h->y, bh[k].y); h->z = fmaxf(h->z, bh[k].z); } if (!n0 || !n1) continue; V d0 = sub(h0, l0), d1 = sub(h1, l1); F c = n0 * (d0.x * d0.y + d0.y * d0.z + d0.z * d0.x) + n1 * (d1.x * d1.y + d1.y * d1.z + d1.z * d1.x); if (c < best) best = c, bs = s; } if (bs < 0) return 0;
  int l = a, r = a + n - 1; while (l <= r) { int b = (int)cl(((&CT[ord[l]].x)[ax] - lo) / ex * K, 0, K - 1); if (b < bs) l++; else { int t = ord[l]; ord[l] = ord[r]; ord[r--] = t; } } int L = tn; tn += 2; T[i].n = 0; T[i].a = L; split(L, a, l - a); split(L + 1, l, a + n - l); return 0; }
void scene(const F *v, const int *t, int n, const F *opa, const F *al) { nt = n; T = realloc(T, sizeof(Nd) * (2 * n + 4)); ord = realloc(ord, 4 * n); A0 = realloc(A0, 12 * n); E1 = realloc(E1, 12 * n); E2 = realloc(E2, 12 * n); TN = realloc(TN, 12 * n); CT = realloc(CT, 12 * n); op = realloc(op, 4 * n); alb = realloc(alb, 4 * n); for (int i = 0; i < n; i++) { V p[3]; for (int k = 0; k < 3; k++) p[k] = v3(v[t[i * 3 + k] * 3], v[t[i * 3 + k] * 3 + 1], v[t[i * 3 + k] * 3 + 2]); A0[i] = p[0]; E1[i] = sub(p[1], p[0]); E2[i] = sub(p[2], p[0]); TN[i] = nrm(cross(E1[i], E2[i])); CT[i] = mul(add(p[0], add(p[1], p[2])), 1 / 3.f); ord[i] = i; op[i] = opa[i]; alb[i] = al[i]; } tn = 1; split(0, 0, n); }
static inline uint32_t rn(uint32_t *s) { uint32_t x = *s; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; } static inline F rf(uint32_t *s) { return (rn(s) >> 8) / 16777216.f; }
static int hit(V o, V d, F mx, uint32_t *sd, F *ht) { V iv = v3(1 / d.x, 1 / d.y, 1 / d.z); int st[64], sp = 0, bt = -1; F bd = mx; st[sp++] = 0; while (sp) { Nd *q = T + st[--sp]; F a = (q->lo.x - o.x) * iv.x, b = (q->hi.x - o.x) * iv.x, t0 = fminf(a, b), t1 = fmaxf(a, b); a = (q->lo.y - o.y) * iv.y; b = (q->hi.y - o.y) * iv.y; t0 = fmaxf(t0, fminf(a, b)); t1 = fminf(t1, fmaxf(a, b)); a = (q->lo.z - o.z) * iv.z; b = (q->hi.z - o.z) * iv.z; t0 = fmaxf(t0, fminf(a, b)); t1 = fminf(t1, fmaxf(a, b)); if (t1 < fmaxf(t0, 0) || t0 > bd) continue;
    if (!q->n) { V m0 = add(T[q->a].lo, T[q->a].hi), m1 = add(T[q->a + 1].lo, T[q->a + 1].hi); int sw = dot(sub(m0, m1), d) > 0; st[sp++] = q->a + !sw; st[sp++] = q->a + sw; continue; }
    for (int i = q->a; i < q->a + q->n; i++) { int t = ord[i]; V h = cross(d, E2[t]); F de = dot(E1[t], h); if (fabsf(de) < 1e-12f) continue; F f = 1 / de; V s = sub(o, A0[t]); F u = f * dot(s, h); if (u < 0 || u > 1) continue; V z = cross(s, E1[t]); F w = f * dot(d, z); if (w < 0 || u + w > 1) continue; F l = f * dot(E2[t], z); if (l > 1e-4f && l < bd && (op[t] >= 1 || rf(sd) < op[t])) { bd = l; bt = t; } } } *ht = bd; return bt; }
/* 灯：每盏 6 个数：x y z 亮度 光源半径 组号 */
typedef struct { V sun; F sr; const F *L; int nl; F up, dn; } Env;
static V cosd(V n, F a, F b) { F r = sqrtf(a), p = 6.2831853f * b; V t = fabsf(n.x) > .7f ? v3(0, 1, 0) : v3(1, 0, 0), u = nrm(cross(n, t)), w = cross(n, u); return nrm(add(add(mul(u, r * cosf(p)), mul(w, r * sinf(p))), mul(n, sqrtf(1 - a)))); }
static void direct(const Env *e, V p, V n, int ns, uint32_t *s, F *sun, F *lamp, F *grp) { V o = add(p, mul(n, 4e-3f)); F h; int c = 0; for (int i = 0; i < ns; i++) { V d = nrm(add(e->sun, mul(v3(rf(s) - .5f, rf(s) - .5f, rf(s) - .5f), 2 * e->sr))); if (dot(d, n) > 0 && hit(o, d, 1e9f, s, &h) < 0) c++; } *sun = fmaxf(dot(n, e->sun), 0) * c / ns; F sm = 0, bg = 0; F g[32] = {0};
  for (int i = 0; i < e->nl; i++) { const F *l = e->L + i * 6; V d = sub(v3(l[0], l[1], l[2]), p); F r2 = dot(d, d); if (r2 > 196) continue; F base = l[3] * fmaxf(dot(n, d) / sqrtf(r2 + 1e-9f) * .85f + .15f, 0) / (r2 + .25f) * powf(1 - r2 / 196, 2); if (base < 2e-3f) continue; int k = 0, m = ns / 4 + 1; for (int j = 0; j < m; j++) { V q = add(d, mul(v3(rf(s) - .5f, rf(s) - .5f, rf(s) - .5f), 2 * l[4])); F L = len(q); if (hit(o, mul(q, 1 / L), L - l[4] * 1.8f - .02f, s, &h) < 0) k++; } F v = base * k / m; sm += v; int gi = (int)l[5] & 31; g[gi] += v; } for (int i = 0; i < 32; i++) if (g[i] > bg) bg = g[i], *grp = i; *lamp = sm; }
/* out：天光、灯光、太阳、灯的组号 */
void bake(const F *pt, const F *nr, int n, const F *sun, F sr, const F *L, int nl, F up, F dn, int rays, int bounces, F *out) { Env e = {nrm(v3(sun[0], sun[1], sun[2])), sr, L, nl, up, dn}; F *R = calloc(nt * 3, 4), *R2 = calloc(nt * 3, 4);
  for (int b = 0; b <= bounces; b++) {
#pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < nt; i++) { uint32_t s = i * 9781u + 77u + b * 131071u; rn(&s); V n2 = TN[i], p = CT[i]; F a = 0, l = 0, su = 0, g = 0; if (b == 0) { direct(&e, p, n2, 4, &s, &su, &l, &g); R2[i * 3 + 1] = l; R2[i * 3 + 2] = su; V no = mul(n2, -1); if (op[i] < 1) { F s2, l2; direct(&e, p, no, 4, &s, &s2, &l2, &g); R2[i * 3 + 1] = fmaxf(l, l2); R2[i * 3 + 2] = fmaxf(su, s2); } }
      else { F al = 0, as = 0; int q = 16; for (int k = 0; k < q; k++) { V d = cosd(n2, (k + rf(&s)) / q, rf(&s)); F h; int t = hit(add(p, mul(n2, 4e-3f)), d, 60, &s, &h); if (t < 0) a += d.y > 0 ? up * (.6f + .4f * d.y) : dn; else { a += alb[t] * R[t * 3]; al += alb[t] * R[t * 3 + 1]; as += alb[t] * R[t * 3 + 2]; } } R2[i * 3] = a / q; R2[i * 3 + 1] += 0 * al; (void)as; } }
    memcpy(R, R2, (size_t)nt * 12); }
#pragma omp parallel for schedule(dynamic, 64)
  for (int i = 0; i < n; i++) { uint32_t s = i * 26699u + 13u; rn(&s); V p = v3(pt[i * 3], pt[i * 3 + 1], pt[i * 3 + 2]), m = v3(nr[i * 3], nr[i * 3 + 1], nr[i * 3 + 2]); F su, l, g = 0; direct(&e, p, m, 16, &s, &su, &l, &g); F a = 0, al = 0, as = 0; F r0 = rf(&s); V o = add(p, mul(m, 4e-3f)); for (int k = 0; k < rays; k++) { V d = cosd(m, (k + rf(&s)) / rays, fmodf(k * .6180339f + r0, 1)); F h; int t = hit(o, d, 60, &s, &h); if (t < 0) a += d.y > 0 ? up * (.6f + .4f * d.y) : dn; else { a += alb[t] * R[t * 3]; al += alb[t] * R[t * 3 + 1]; as += alb[t] * R[t * 3 + 2]; } } out[i * 4] = a / rays; out[i * 4 + 1] = l + al / rays; out[i * 4 + 2] = su + .8f * as / rays; out[i * 4 + 3] = g; }
  free(R); free(R2); }
/* 一束光打下去碰到的高度（布草、落石头用） */
void drop(const F *xz, int n, F y0, F *o, F *no) {
#pragma omp parallel for
  for (int i = 0; i < n; i++) { uint32_t s = i + 1; F h; int t = hit(v3(xz[i * 2] + 1e-4f, y0, xz[i * 2 + 1] + 1e-4f), v3(1e-5f, -1, 1e-5f), 1e6f, &s, &h); o[i] = t < 0 ? -1e6f : y0 - h; V m = t < 0 ? v3(0, 1, 0) : TN[t]; if (m.y < 0) m = mul(m, -1); no[i * 3] = m.x; no[i * 3 + 1] = m.y; no[i * 3 + 2] = m.z; } }

/* 水滴冲刷：一颗颗水滴顺坡往下流，陡处挖、缓处堆，冲出山脊和山沟（雪山用） */
void erode(float *h, int W, int H, int drops, int seed, float inertia, float capk, float ero, float depo, float evap, int life, int rad) {
  int bn = 0; int bx[256], by[256]; float bw[256], sum = 0; for (int y = -rad; y <= rad; y++) for (int x = -rad; x <= rad; x++) { float d = sqrtf(x * x + y * y); if (d < rad && bn < 256) { bx[bn] = x; by[bn] = y; bw[bn] = rad - d; sum += bw[bn++]; } } for (int i = 0; i < bn; i++) bw[i] /= sum;
  unsigned long long s = 88172645463325252ull ^ (unsigned long long)seed * 2654435761ull;
#define RN (s ^= s << 13, s ^= s >> 7, s ^= s << 17, (float)((s >> 11) & 0xffffff) / 16777216.f)
  for (int k = 0; k < drops; k++) { float px = 2 + RN * (W - 5), py = 2 + RN * (H - 5), dx = 0, dy = 0, sp = 1, wa = 1, sd = 0;
    for (int l = 0; l < life; l++) { int x = px, y = py; float u = px - x, v = py - y; float *c = h + y * W + x; float a = c[0], b = c[1], d = c[W], e = c[W + 1]; float gx = (b - a) * (1 - v) + (e - d) * v, gy = (d - a) * (1 - u) + (e - b) * u, h0 = a * (1 - u) * (1 - v) + b * u * (1 - v) + d * (1 - u) * v + e * u * v;
      dx = dx * inertia - gx * (1 - inertia); dy = dy * inertia - gy * (1 - inertia); float L = sqrtf(dx * dx + dy * dy); if (L < 1e-6f) break; dx /= L; dy /= L; px += dx; py += dy; if (px < rad + 1 || py < rad + 1 || px > W - rad - 3 || py > H - rad - 3) break;
      int x2 = px, y2 = py; float u2 = px - x2, v2 = py - y2; float *q = h + y2 * W + x2; float h1 = q[0] * (1 - u2) * (1 - v2) + q[1] * u2 * (1 - v2) + q[W] * (1 - u2) * v2 + q[W + 1] * u2 * v2, dh = h1 - h0; float cap = fmaxf(-dh, .01f) * sp * wa * capk;
      if (sd > cap || dh > 0) { float m = dh > 0 ? fminf(dh, sd) : (sd - cap) * depo; sd -= m; c[0] += m * (1 - u) * (1 - v); c[1] += m * u * (1 - v); c[W] += m * (1 - u) * v; c[W + 1] += m * u * v; }
      else { float m = fminf((cap - sd) * ero, -dh); for (int i = 0; i < bn; i++) { int X = x + bx[i], Y = y + by[i]; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; h[Y * W + X] -= m * bw[i]; } sd += m; }
      sp = sqrtf(fmaxf(0, sp * sp - dh * 4.f)); wa *= 1 - evap; if (wa < .01f) break; } }
#undef RN
}

/* 云海贴图（四边能接上）：一颗颗圆团叠成高度图，再顺着太阳方向算软软的影子和缝里的暗 */
void seaputs(float *h, int N, const float *P, int n, float k) {   /* P: x y（像素） 底高 半径（像素） 压扁 */
  for (int i = 0; i < n; i++) { float cx = P[i * 5], cy = P[i * 5 + 1], z = P[i * 5 + 2], r = P[i * 5 + 3], f = P[i * 5 + 4]; int R = (int)r + 1; for (int y = -R; y <= R; y++) for (int x = -R; x <= R; x++) { float dx = (int)cx + x - cx, dy = (int)cy + y - cy, q = (dx * dx + dy * dy) / (r * r); if (q >= 1) continue; float v = z + r * f * sqrtf(1 - q); int X = (((int)cx + x) % N + N) % N, Y = (((int)cy + y) % N + N) % N; float *o = h + Y * N + X; float a = *o, m = a > v ? a : v, d = fabsf(a - v); if (d < k) m += (k - d) * (k - d) * .25f / k; *o = m; } }
}
void sealight(const float *h, int N, float lx, float ly, float lz, float dens, int steps, float *sun, float *occ) {
  #pragma omp parallel for schedule(dynamic, 8)
  for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float z0 = h[y * N + x], s = 0, st = 1.6f, px = x, py = y, z = z0 + .8f; for (int i = 0; i < steps; i++) { px += lx * st; py += ly * st; z += lz * st; int X = ((int)floorf(px) % N + N) % N, Y = ((int)floorf(py) % N + N) % N; float d = h[Y * N + X] - z; if (d > 0) s += fminf(d, 14.f) * st; st *= 1.09f; } sun[y * N + x] = expf(-s * dens);
    float o = 0; for (int a = 0; a < 12; a++) { float ca = cosf(a * .5236f), sa = sinf(a * .5236f), m = 0, r = 3; for (int i = 0; i < 9; i++) { int X = ((int)(x + ca * r) % N + N) % N, Y = ((int)(y + sa * r) % N + N) % N; float e = (h[Y * N + X] - z0) / r; if (e > m) m = e; r *= 1.55f; } o += m / sqrtf(1 + m * m); } occ[y * N + x] = 1 - o / 12; }
}
