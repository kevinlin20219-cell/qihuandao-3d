/* 远处的石峰：俯视是一块块不规则的石柱，高低错开堆成一座山；正面平着看过去，算出每一点的远近、朝向、受光、透气。
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC peaks7.c -o $OUT/peaks7.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, z, h, amp, tint; int n, p; float pl[16][3]; } Col;
typedef struct { float cx, cz, lx, lz, base, waist, flare, h, sy; } Pil;   /* 一座：中心、往哪歪、脚宽、腰细、头宽、多高、石纹错开多少 */
static Pil PL[64];
static Col C[6000]; static int nC, *G, *Gn, gw, gh; static float *Gd, gx0, gz0, gs, ST[4096], W0, W1, W2; enum { MG = 96 };
static inline unsigned hs(int x, int y, int z) { unsigned h = (unsigned)x * 374761393u + (unsigned)y * 668265263u + (unsigned)z * 1440662683u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
static inline float hf(int x, int y, int z) { return (hs(x, y, z) & 0xffffff) * 5.9604645e-8f; }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline float cl(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static float vn(float x, float y, float z) { float fx = floorf(x), fy = floorf(y), fz = floorf(z); int i = fx, j = fy, k = fz; x -= fx; y -= fy; z -= fz; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
  return mixf(mixf(mixf(hf(i, j, k), hf(i + 1, j, k), x), mixf(hf(i, j + 1, k), hf(i + 1, j + 1, k), x), y), mixf(mixf(hf(i, j, k + 1), hf(i + 1, j, k + 1), x), mixf(hf(i, j + 1, k + 1), hf(i + 1, j + 1, k + 1), x), y), z); }
void pk_init(const float *c, const int *nb, const float *pl, int n, const float *strata, int ns, const float *w, const float *pil, int np) {   /* c: x z h 层理多深 色差；pl: 每根的边 */
  nC = n; for (int i = 0; i < n; i++) { Col *o = &C[i]; o->x = c[i * 6]; o->z = c[i * 6 + 1]; o->h = c[i * 6 + 2]; o->amp = c[i * 6 + 3]; o->tint = c[i * 6 + 4]; o->p = (int)c[i * 6 + 5]; o->n = nb[i]; memcpy(o->pl, pl + i * 48, sizeof(float) * 48); }
  memcpy(PL, pil, sizeof(Pil) * np); memcpy(ST, strata, sizeof(float) * ns); W0 = w[0]; W1 = w[1]; W2 = w[2]; float a = 1e9, b = -1e9, e = 1e9, f = -1e9; for (int i = 0; i < n; i++) { a = fminf(a, C[i].x); b = fmaxf(b, C[i].x); e = fminf(e, C[i].z); f = fmaxf(f, C[i].z); }
  gs = 4; gx0 = a - 32; gz0 = e - 32; gw = (int)((b - a + 64) / gs) + 1; gh = (int)((f - e + 64) / gs) + 1; free(G); free(Gn); free(Gd); G = malloc(sizeof(int) * gw * gh * MG); Gn = calloc(gw * gh, sizeof(int)); Gd = malloc(sizeof(float) * gw * gh);
  for (int j = 0; j < gh; j++) for (int i = 0; i < gw; i++) { float x = gx0 + (i + .5f) * gs, z = gz0 + (j + .5f) * gs, m = 1e9; int q = j * gw + i; for (int k = 0; k < n; k++) { float d = hypotf(C[k].x - x, C[k].z - z); if (d < m) m = d; if (d < 24.f && Gn[q] < MG) G[q * MG + Gn[q]++] = k; } Gd[q] = m; }
}
static inline float smax(float a, float b, float k) { float d = fabsf(a - b); return fmaxf(a, b) + (d < k ? (k - d) * (k - d) * .25f / k : 0); }
static float sd(const float *p, int *id, float *top) {
  float y = p[1], x = p[0] + 1.7f * sinf(y * .041f + W0) + .6f * sinf(y * .12f + W1), z = p[2] + 1.6f * sinf(y * .037f + W2); int gi = (int)floorf((x - gx0) / gs), gj = (int)floorf((z - gz0) / gs); *id = -1; *top = 99;
  if (gi < 0 || gj < 0 || gi >= gw || gj >= gh) { float dx = fmaxf(fmaxf(gx0 - x, x - gx0 - gw * gs), 0), dz = fmaxf(fmaxf(gz0 - z, z - gz0 - gh * gs), 0); return hypotf(dx, dz) + 6; }
  int q = gj * gw + gi; if (Gd[q] > 24) return Gd[q] - 20; float best = 1e9, be = 0, bd = 0, X = x, Z = z, ss = 1, st = 0, bx = x, bz = z; int lp = -1; *id = -1;
  for (int m = 0; m < Gn[q]; m++) { int k = G[q * MG + m]; const Col *c = &C[k]; float e = y - c->h; if (e > best) continue;
    if (c->p != lp) { lp = c->p; const Pil *P = &PL[lp]; float u = cl(y / P->h, -.4f, 1.1f), v = u - .62f; ss = 1 + P->base * expf(-(y + 20) * .055f) + P->flare * cl((u - .70f) * 3.3f, 0, 1) - P->waist * expf(-v * v * 14.f); X = P->cx + (x - P->cx - P->lx * y) / ss; Z = P->cz + (z - P->cz - P->lz * y) / ss; float ty = y + P->sy + .06f * x + .04f * z + 3.f * (vn(x * .035f, 3.3f, z * .035f) - .5f), sf = cl((ty + 40) * 8, 0, 4094); int si = (int)sf; st = mixf(ST[si], ST[si + 1], sf - si); }
    float d = -1e9f, off = st * c->amp; for (int a = 0; a < c->n; a++) { float t = X * c->pl[a][0] + Z * c->pl[a][1] - c->pl[a][2]; if (t > d) d = t; } d = d * ss - off; float v = smax(d, e, 1.6f); if (v < best) { best = v; *id = k; be = e; bd = d; bx = X; bz = Z; } }
  if (*id < 0) return 3; *top = -be; if (best > 3.4f) return fminf(best - 1.9f, 6.f); float side = cl((bd - be) * .5f + .6f, 0, 1); float ux = bx * .82f + bz * .57f, uz = -bx * .57f + bz * .82f;
  float n1 = vn(ux * .13f, y * .04f, uz * .13f); int bi = (int)floorf(ux / 6.2f + n1 * .9f), bk = (int)floorf(uz / 6.2f + n1 * .8f), bj = (int)floorf(y / 15.f + hf(bi, 7, bk) * 2.7f + n1 * .6f); int ci = (int)floorf(ux / 2.6f + n1 * 1.6f), ck = (int)floorf(uz / 2.6f - n1 * 1.6f), cj = (int)floorf(y / 6.f + hf(ci, 9, ck) * 2.9f);
  float dsp = (hf(bi, bj, bk) - .5f) * 1.9f + (hf(ci, cj, ck) - .5f) * .60f + (vn(ux * .36f, y * .022f, uz * .36f) - .5f) * 2.0f; float fb = (vn(x * .20f, y * .16f, z * .20f) - .5f) * 1.3f + (vn(x * .6f, y * .5f, z * .6f) - .5f) * .40f + (vn(x * 1.6f, y * 1.6f, z * 1.6f) - .5f) * .16f; return best + dsp * side + fb + (1 - side) * (vn(x * .3f, 1, z * .3f) - .6f) * 1.2f;
}
static inline float s1(float x, float y, float z) { float p[3] = {x, y, z}, t; int i; return sd(p, &i, &t); }
/* out：每像素 10 个数：有没有、z、法线 3、受光、透气、棱(+)缝(-)、离顶多远、色差 */
void pk_render(int W, int H, float x0, float y1, float ppm, float z1, float z0, const float *L, float *out) {
  #pragma omp parallel for schedule(dynamic, 4)
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { float *o = out + (j * W + i) * 10; memset(o, 0, 40); float p[3] = {x0 + (i + .5f) / ppm, y1 - (j + .5f) / ppm, z1}, d, top; int id, hit = 0; for (int k = 0; k < 420 && p[2] > z0; k++) { d = sd(p, &id, &top); if (d < .035f) { hit = 1; break; } p[2] -= fmaxf(d * .62f, .05f); } if (!hit) continue;
    float e = .13f, n[3] = {s1(p[0] + e, p[1], p[2]) - s1(p[0] - e, p[1], p[2]), s1(p[0], p[1] + e, p[2]) - s1(p[0], p[1] - e, p[2]), s1(p[0], p[1], p[2] + e) - s1(p[0], p[1], p[2] - e)}, l = 1.f / (sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) + 1e-9f); for (int k = 0; k < 3; k++) n[k] *= l;
    float ao = 0, w = 0; static const float T[6] = {.7f, 1.6f, 3.4f, 6.5f, 11.f, 18.f}; for (int k = 0; k < 6; k++) { float t = T[k], u = .35f + .1f * k, q = s1(p[0] + n[0] * t, p[1] + (n[1] + u) * t, p[2] + n[2] * t + .15f * t), g = 1.f / (1 + k * .35f); ao += g * cl(q / t, 0, 1); w += g; } ao = cl(ao / w * 1.18f, 0, 1);
    float ndl = n[0] * L[0] + n[1] * L[1] + n[2] * L[2], sh = ndl > 0 ? 1 : 0, t = .5f; if (sh > 0) for (int k = 0; k < 46 && t < 130; k++) { float q = s1(p[0] + n[0] * .3f + L[0] * t, p[1] + n[1] * .3f + L[1] * t, p[2] + n[2] * .3f + L[2] * t); sh = fminf(sh, q * 14.f / t + .12f); if (sh < .01f) break; t += cl(q * .8f, .35f, 9.f); }
    float cv = (s1(p[0] + n[0] * 1.1f, p[1] + n[1] * 1.1f, p[2] + n[2] * 1.1f) / 1.1f - 1) + (s1(p[0] - n[0] * 1.1f, p[1] - n[1] * 1.1f, p[2] - n[2] * 1.1f) / 1.1f + 1); o[0] = 1; o[1] = p[2]; o[2] = n[0]; o[3] = n[1]; o[4] = n[2]; o[5] = cl(ndl, 0, 1) * cl(sh, 0, 1); o[6] = ao; o[7] = cv; o[8] = top; o[9] = id >= 0 ? C[id].tint : 0; }
}
/* 从上往下落：每个 (x,z) 落到哪一层 y；没有就 -999。再给出那里照不照得到太阳 */
void pk_drop(const float *xz, int n, float ytop, float ybot, const float *L, float *y, float *sun) {
  #pragma omp parallel for schedule(dynamic, 16)
  for (int i = 0; i < n; i++) { float p[3] = {xz[i * 2], ytop, xz[i * 2 + 1]}, top; int id, hit = 0; for (int k = 0; k < 500 && p[1] > ybot; k++) { float d = sd(p, &id, &top); if (d < .05f) { hit = 1; break; } p[1] -= fmaxf(d * .62f, .06f); } y[i] = hit ? p[1] : -999; float sh = 1, t = 2; if (hit) for (int k = 0; k < 40 && t < 130; k++) { float q = s1(p[0] + L[0] * t, p[1] + 3 + L[1] * t, p[2] + L[2] * t); sh = fminf(sh, q * 9.f / t + .15f); if (sh < .01f) break; t += cl(q * .8f, .5f, 9.f); } sun[i] = cl(sh, 0, 1); }
}
/* 树叶小团：S 每颗 11 个数：x y z r、这一簇的朝向 3、受光、透气、种类、色差。直接盖到图上，离得近的盖住远的 */
void pk_splat(int W, int H, float x0, float y1, float ppm, const float *S, int n, const float *L, float *out) {
  for (int i = 0; i < n; i++) { const float *s = S + i * 11; float cx = (s[0] - x0) * ppm, cy = (y1 - s[1]) * ppm, r = s[3] * ppm; int a = (int)(cx - r), b = (int)(cx + r) + 1, c = (int)(cy - r), d = (int)(cy + r) + 1; for (int y = c < 0 ? 0 : c; y <= d && y < H; y++) for (int x = a < 0 ? 0 : a; x <= b && x < W; x++) { float u = (x + .5f - cx) / r, v = (cy - y - .5f) / r, q = 1 - u * u - v * v; if (q <= 0) continue; float w = sqrtf(q), z = s[2] + w * s[3]; float *o = out + (y * W + x) * 10; if (o[0] > 0 && o[1] > z) continue; float m[3] = {u * .55f + s[4], v * .55f + s[5], w * .55f + s[6]}, l = 1.f / sqrtf(m[0] * m[0] + m[1] * m[1] + m[2] * m[2] + 1e-9f); for (int k = 0; k < 3; k++) m[k] *= l; float nl = m[0] * L[0] + m[1] * L[1] + m[2] * L[2]; o[0] = 2 + s[9]; o[1] = z; o[2] = m[0]; o[3] = m[1]; o[4] = m[2]; o[5] = cl(nl * .8f + .2f, 0, 1) * s[7]; o[6] = s[8] * (.62f + .38f * cl(v * .6f + .6f, 0, 1)); o[7] = 0; o[8] = 0; o[9] = s[10]; } }
}
