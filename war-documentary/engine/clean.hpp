// clean.hpp - takes the grain out of the raw picture without washing away texture. Uses Intel Open Image Denoise if it lies in
// engine/oidn/ (see tools/get_denoiser), otherwise the cleaner below, which needs nothing.
#pragma once
#include "trace.hpp"
#if defined(_WIN32)
extern "C" { __declspec(dllimport) void* __stdcall LoadLibraryExA(const char*, void*, unsigned long); __declspec(dllimport) int __stdcall FreeLibrary(void*); }
extern "C" __declspec(dllimport) int (__stdcall* __stdcall GetProcAddress(void*, const char*))();
#else
#include <dlfcn.h>
#endif
namespace ht {

struct Oidn {  // found while the program runs, never needed
  void* dev = nullptr; void* (*newFilter)(void*, const char*) = nullptr; void (*image)(void*, const char*, void*, int, size_t, size_t, size_t, size_t, size_t) = nullptr; void (*yes)(void*, const char*, bool) = nullptr; void (*commit)(void*) = nullptr; void (*run)(void*) = nullptr; void (*drop)(void*) = nullptr; int (*error)(void*, const char**) = nullptr; string where;
  static string engineDir() { if (const char* e = getenv("HT_ENGINE")) return e; string f = __FILE__; size_t k = f.find_last_of("/\\"); return k == string::npos ? string(".") : f.substr(0, k); }
  Oidn() {
    if (const char* e = getenv("HT_DENOISER")) if (string(e) == "builtin") return;
    vector<string> dirs{engineDir() + "/oidn/", ""}; if (const char* e = getenv("HT_OIDN")) dirs.insert(dirs.begin(), string(e) + "/"); void* lib = nullptr;
#if defined(_WIN32)
    for (auto& d : dirs) { string p = d + "OpenImageDenoise.dll"; for (char& c : p) if (c == '/') c = '\\'; lib = LoadLibraryExA(p.c_str(), nullptr, d.empty() ? 0 : 8); if (lib) { where = p; break; } } auto get = [&](const char* n) { return (void*)GetProcAddress(lib, n); };
#else
    for (auto& d : dirs) for (const char* n : {"libOpenImageDenoise.so", "libOpenImageDenoise.so.2", "libOpenImageDenoise.dylib", "libOpenImageDenoise.2.dylib"}) if (!lib) { string p = d + n; lib = dlopen(p.c_str(), RTLD_NOW); if (lib) where = p; } auto get = [&](const char* n) { return dlsym(lib, n); };
#endif
    if (!lib) return; auto nd = (void* (*)(int))get("oidnNewDevice"); auto cd = (void (*)(void*))get("oidnCommitDevice"); auto si = (void (*)(void*, const char*, int))get("oidnSetDeviceInt"); if (!si) si = (void (*)(void*, const char*, int))get("oidnSetDevice1i");
    newFilter = (decltype(newFilter))get("oidnNewFilter"); image = (decltype(image))get("oidnSetSharedFilterImage"); yes = (decltype(yes))get("oidnSetFilterBool"); if (!yes) yes = (decltype(yes))get("oidnSetFilter1b"); commit = (decltype(commit))get("oidnCommitFilter"); run = (decltype(run))get("oidnExecuteFilter"); drop = (decltype(drop))get("oidnReleaseFilter"); error = (decltype(error))get("oidnGetDeviceError");
    if (!nd || !cd || !newFilter || !image || !yes || !commit || !run || !drop) return; dev = nd(1); if (!dev) return; if (si) si(dev, "numThreads", threads()); cd(dev); const char* m; if (error && error(dev, &m)) { fprintf(stderr, "Denoiser found but not usable: %s\n", m ? m : ""); dev = nullptr; }
  }
  bool clean(vector<V>& c, const vector<V>* al, const vector<V>* n, int W, int H) {
    if (!dev) return false; void* f = newFilter(dev, "RT"); vector<V> out(c.size()); image(f, "color", c.data(), 3, W, H, 0, 0, 0); if (al) image(f, "albedo", (void*)al->data(), 3, W, H, 0, 0, 0); if (al && n) image(f, "normal", (void*)n->data(), 3, W, H, 0, 0, 0); image(f, "output", out.data(), 3, W, H, 0, 0, 0); yes(f, "hdr", true); commit(f); run(f); drop(f); const char* m; if (error && error(dev, &m)) { fprintf(stderr, "Denoiser: %s. Using the built-in one.\n", m ? m : ""); dev = nullptr; return false; } c.swap(out); return true;
  }
  static Oidn& get() { static Oidn o; return o; }
};

namespace cleaner {
struct Plane { int W = 0, H = 0; vector<float> d; Plane() {} Plane(int w, int h, float v = 0) : W(w), H(h), d((size_t)w * h, v) {} float* row(int y) { return &d[(size_t)y * W]; } const float* row(int y) const { return &d[(size_t)y * W]; } float at(int x, int y) const { x = x < 0 ? 0 : x >= W ? W - 1 : x; y = y < 0 ? 0 : y >= H ? H - 1 : y; return d[(size_t)y * W + x]; } };
inline Plane half(const Plane& p) { Plane o(std::max(1, (p.W + 1) / 2), std::max(1, (p.H + 1) / 2)); rows(o.H, [&](int y) { for (int x = 0; x < o.W; x++) o.row(y)[x] = .25f * (p.at(2 * x, 2 * y) + p.at(2 * x + 1, 2 * y) + p.at(2 * x, 2 * y + 1) + p.at(2 * x + 1, 2 * y + 1)); }); return o; }
inline float smoothAt(const Plane& p, float x, float y) { int X = (int)floorf(x), Y = (int)floorf(y); float u = x - X, v = y - Y; return mix(mix(p.at(X, Y), p.at(X + 1, Y), u), mix(p.at(X, Y + 1), p.at(X + 1, Y + 1), u), v); }

// one level: every place becomes the average of places around it whose small surroundings look the same (non-local means).
// The two halves of the samples check each other: what is in both is picture, what is in only one is noise.
struct Set { Plane a[3], b[3], g[7]; };  // two halves of the light, guides: colour 0-2, direction 3-5, log distance 6
inline void level(const Set& s, Plane out[3], Plane outB[3], int R, float strength) {
  const int W = s.a[0].W, H = s.a[0].H, P = 2, TW = 96, TH = 48; for (int c = 0; c < 3; c++) { out[c] = Plane(W, H); outB[c] = Plane(W, H); } const int nx = (W + TW - 1) / TW, ny = (H + TH - 1) / TH;
  rows(nx * ny, [&](int t) {
    const int X0 = t % nx * TW, Y0 = t / nx * TH, w = std::min(TW, W - X0), h = std::min(TH, H - Y0), M = R + P + 2, bw = w + 2 * M, bh = h + 2 * M; const size_t N = (size_t)bw * bh;
    vector<float> mem(N * 28, 0.f); float* p = mem.data(); auto plane = [&] { float* q = p; p += N; return q; }; float *A[3], *B[3], *G[7], *VA, *VG[3]; for (auto& x : A) x = plane(); for (auto& x : B) x = plane(); for (auto& x : G) x = plane(); VA = plane(); for (auto& x : VG) x = plane();
    for (int y = 0; y < bh; y++) { const int yy = std::min(H - 1, std::max(0, Y0 + y - M)); for (int x = 0; x < bw; x++) { const size_t q = (size_t)yy * W + std::min(W - 1, std::max(0, X0 + x - M)), o = (size_t)y * bw + x; for (int c = 0; c < 3; c++) { A[c][o] = s.a[c].d[q]; B[c][o] = s.b[c].d[q]; } for (int c = 0; c < 7; c++) G[c][o] = s.g[c].d[q]; } }
    // noise of the light, and unrest of the guides (places out of focus have noisy guides, so trust them less)
    float *tmp = plane(), *tmp2 = plane(); auto blur = [&](float* v, int r) { for (int y = 0; y < bh; y++) { const float* a = v + (size_t)y * bw; float* o = tmp + (size_t)y * bw; for (int x = 0; x < bw; x++) { float q = 0; for (int i = -r; i <= r; i++) q += a[std::min(bw - 1, std::max(0, x + i))]; o[x] = q; } } const float k = 1.f / ((2 * r + 1) * (2 * r + 1)); for (int y = 0; y < bh; y++) { float* o = v + (size_t)y * bw; for (int x = 0; x < bw; x++) o[x] = 0; for (int i = -r; i <= r; i++) { const float* a = tmp + (size_t)std::min(bh - 1, std::max(0, y + i)) * bw; for (int x = 0; x < bw; x++) o[x] += a[x] * k; } } };
    for (size_t i = 0; i < N; i++) { float d = 0; for (int c = 0; c < 3; c++) d += sq(A[c][i] - B[c][i]); VA[i] = d * .5f; } blur(VA, 3);  // variance of one half, three colours together
    auto unrest = [&](int from, int n, float* o) { for (size_t i = 0; i < N; i++) o[i] = 0; for (int c = from; c < from + n; c++) { const float* g = G[c]; for (int y = 1; y < bh - 1; y++) for (int x = 1; x < bw - 1; x++) { const size_t i = (size_t)y * bw + x; float lap = g[i] - .25f * (g[i - 1] + g[i + 1] + g[i - bw] + g[i + bw]); o[i] += lap * lap; } } blur(o, 2); }; unrest(0, 3, VG[0]); unrest(3, 3, VG[1]); unrest(6, 1, VG[2]);
    float *da = plane(), *db = plane(), *wa = plane(), *wb = plane(), *sa = plane(), *sb = plane(); (void)tmp2; for (size_t i = 0; i < N; i++) sa[i] = sb[i] = 0; vector<float> acc((size_t)w * h * 8, 0.f); float* O = acc.data(); const size_t n = (size_t)w * h; const float inv = 1 / (strength * strength);
    for (int dy = -R; dy <= R; dy++) for (int dx = -R; dx <= R; dx++) {
      if (dx * dx + dy * dy > R * R + 1) continue; const ptrdiff_t D = (ptrdiff_t)dy * bw + dx; const float space = expf(-(dx * dx + dy * dy) / (R * R * .72f));
      for (int y = M - P; y < bh - M + P; y++) { const size_t r = (size_t)y * bw; for (int x = M - P; x < bw - M + P; x++) { const size_t i = r + x, j = i + D; const float v = VA[i] + std::min(VA[i], VA[j]) , q = 1 / (1e-6f + inv * .55f * (VA[i] + VA[j])); float e = 0, f = 0; for (int c = 0; c < 3; c++) { float u = A[c][i] - A[c][j], z = B[c][i] - B[c][j]; e += u * u; f += z * z; } da[i] = (e - v) * q; db[i] = (f - v) * q; } }
      for (int y = M; y < bh - M; y++) {  // average over the small surroundings
        float* o1 = wa + (size_t)y * bw; float* o2 = wb + (size_t)y * bw; for (int x = M - P; x < bw - M + P; x++) { float a = 0, b = 0; for (int k = -P; k <= P; k++) { a += da[(size_t)(y + k) * bw + x]; b += db[(size_t)(y + k) * bw + x]; } o1[x] = a; o2[x] = b; } }
      for (int y = 0; y < h; y++) { const size_t r = (size_t)(y + M) * bw + M; float* o = O + (size_t)y * w; const float *a0 = wa + r, *b0 = wb + r; for (int x = 0; x < w; x++) {
          const size_t i = r + x, j = i + D; float a = 0, b = 0; for (int k = -P; k <= P; k++) { a += a0[x + k]; b += b0[x + k]; } a = std::max(0.f, a * .04f); b = std::max(0.f, b * .04f);
          float al = sq(G[0][i] - G[0][j]) + sq(G[1][i] - G[1][j]) + sq(G[2][i] - G[2][j]), no = sq(G[3][i] - G[3][j]) + sq(G[4][i] - G[4][j]) + sq(G[5][i] - G[5][j]), de = sq(G[6][i] - G[6][j]);
          float f = al / (.012f + 6 * (VG[0][i] + VG[0][j])) + no / (.035f + 6 * (VG[1][i] + VG[1][j])) + de / (.0016f + 9 * (VG[2][i] + VG[2][j])); 
          a = 1 - (a + f) * .125f; b = 1 - (b + f) * .125f; a = a > 0 ? a : 0; b = b > 0 ? b : 0; a *= a; a *= a; a *= a * space; b *= b; b *= b; b *= b * space;  // about exp(-x)
          o[x] += b * A[0][j]; o[x + n] += b * A[1][j]; o[x + 2 * n] += b * A[2][j]; o[x + 3 * n] += b; o[x + 4 * n] += a * B[0][j]; o[x + 5 * n] += a * B[1][j]; o[x + 6 * n] += a * B[2][j]; o[x + 7 * n] += a; } } }
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { const size_t i = (size_t)y * w + x, q = (size_t)(y + Y0) * W + x + X0; const float ka = 1 / std::max(1e-6f, O[i + 3 * n]), kb = 1 / std::max(1e-6f, O[i + 7 * n]); for (int c = 0; c < 3; c++) { out[c].d[q] = O[i + c * n] * ka; outB[c].d[q] = O[i + (4 + c) * n] * kb; } }
  }, 1);
}
}  // namespace cleaner

// raw picture in, clean light out (without the fog in front)
inline vector<V> cleanLight(Raw& R, float white, bool allowOidn = true, float strength = 1) {
  const int W = R.W, H = R.H; const size_t N = (size_t)W * H; vector<V> c(N);
  // single bright specks: no place may be much brighter than the second brightest neighbour in both halves
  auto despeck = [&](vector<V>& a) { vector<V> o(a); rows(H, [&](int y) { for (int x = 0; x < W; x++) { float m1 = 0, m2 = 0; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (i || j) { int xx = std::min(W - 1, std::max(0, x + i)), yy = std::min(H - 1, std::max(0, y + j)); float l = maxOf(a[(size_t)yy * W + xx]); if (l > m1) { m2 = m1; m1 = l; } else if (l > m2) m2 = l; } const size_t q = (size_t)y * W + x; float l = maxOf(a[q]), top = m2 * 1.25f + .02f * white; if (l > top) o[q] = a[q] * (top / l); } }); a.swap(o); }; 
  if (allowOidn && Oidn::get().dev) { for (size_t i = 0; i < N; i++) c[i] = (R.a[i] + R.b[i]) * .5f; vector<V> al(N); for (size_t i = 0; i < N; i++) al[i] = vmin(R.albedo[i], V{1, 1, 1}); if (Oidn::get().clean(c, &al, &R.normal, W, H)) return c; }
  despeck(R.a); despeck(R.b);
  using namespace cleaner; vector<Set> lv(3); Set& s = lv[0]; for (auto& p : s.a) p = Plane(W, H); for (auto& p : s.b) p = Plane(W, H); for (auto& p : s.g) p = Plane(W, H); const float iw = 1 / white;
  // the colour of things is taken out first and put back at the end, so texture cannot be washed away
  auto un = [](float a) { return a + .025f; }; rows(H, [&](int y) { for (int x = 0; x < W; x++) { const size_t i = (size_t)y * W + x; V al = R.albedo[i]; V d{un(al.x), un(al.y), un(al.z)}; auto sqz = [](float v) { return v < 0 ? 0 : log2f(1 + 4 * v); }; V a = R.a[i] * iw, b = R.b[i] * iw; s.a[0].d[i] = sqz(a.x / d.x); s.a[1].d[i] = sqz(a.y / d.y); s.a[2].d[i] = sqz(a.z / d.z); s.b[0].d[i] = sqz(b.x / d.x); s.b[1].d[i] = sqz(b.y / d.y); s.b[2].d[i] = sqz(b.z / d.z); s.g[0].d[i] = sqrtf(std::max(0.f, al.x)); s.g[1].d[i] = sqrtf(std::max(0.f, al.y)); s.g[2].d[i] = sqrtf(std::max(0.f, al.z)); V n = R.normal[i]; s.g[3].d[i] = n.x; s.g[4].d[i] = n.y; s.g[5].d[i] = n.z; s.g[6].d[i] = log2f(std::max(1e-6f, R.depth[i])); } });
  const int L = W < 500 ? 2 : 3; for (int k = 1; k < L; k++) { for (int q = 0; q < 3; q++) { lv[k].a[q] = half(lv[k - 1].a[q]); lv[k].b[q] = half(lv[k - 1].b[q]); } for (int q = 0; q < 7; q++) lv[k].g[q] = half(lv[k - 1].g[q]); }
  Plane up[3]; for (int k = L - 1; k >= 0; k--) { Plane oa[3], ob[3]; level(lv[k], oa, ob, k ? 5 : 6, .85f * strength); Plane m[3]; for (int q = 0; q < 3; q++) { m[q] = Plane(lv[k].a[0].W, lv[k].a[0].H); for (size_t i = 0; i < m[q].d.size(); i++) m[q].d[i] = .5f * (oa[q].d[i] + ob[q].d[i]); }
    if (k < L - 1) for (int q = 0; q < 3; q++) { Plane dn = half(m[q]), df(dn.W, dn.H); for (size_t i = 0; i < dn.d.size(); i++) df.d[i] = up[q].d[i] - dn.d[i]; rows(m[q].H, [&](int y) { for (int x = 0; x < m[q].W; x++) m[q].row(y)[x] += smoothAt(df, (x + .5f) * .5f - .5f, (y + .5f) * .5f - .5f); }); }  // large soft blotches are better judged in the small picture
    for (int q = 0; q < 3; q++) up[q] = std::move(m[q]); }
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { const size_t i = (size_t)y * W + x; V al = R.albedo[i]; auto back = [](float v) { return (exp2f(std::max(0.f, v)) - 1) * .25f; }; c[i] = V{back(up[0].d[i]) * un(al.x), back(up[1].d[i]) * un(al.y), back(up[2].d[i]) * un(al.z)} * white; } });
  return c;
}
// the fog is soft by nature, so it can be smoothed much more. Edges of near things stay sharp
inline void cleanAir(Raw& R, vector<V>& air, vector<V>& clear, bool allowOidn = true) {
  const int W = R.W, H = R.H; air = R.air; clear = R.clear; bool any = false; for (size_t i = 0; i < air.size() && !any; i += 7) any = maxOf(air[i]) > 0 || clear[i].x < .999f; if (!any) return; (void)allowOidn;
  const int w = (W + 1) / 2, h = (H + 1) / 2; vector<V> a((size_t)w * h), t(a); vector<float> z(a.size()); rows(h, [&](int y) { for (int x = 0; x < w; x++) { V s; float d = 0; int n = 0; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { int X = std::min(W - 1, 2 * x + i), Y = std::min(H - 1, 2 * y + j); s = s + air[(size_t)Y * W + X]; d += log2f(R.depth[(size_t)Y * W + X] + 1e-6f); n++; } a[(size_t)y * w + x] = s * (1.f / n); z[(size_t)y * w + x] = d / n; } });
  if (allowOidn && Oidn::get().dev && Oidn::get().clean(a, nullptr, nullptr, w, h)) t = a;
  else { vector<float> var(a.size()); rows(h, [&](int y) { for (int x = 0; x < w; x++) { float m = 0, m2 = 0; int n = 0; for (int j = -3; j <= 3; j++) for (int i = -3; i <= 3; i++) { int X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; float l = lum(a[(size_t)Y * w + X]); m += l; m2 += l * l; n++; } m /= n; var[(size_t)y * w + x] = std::max(0.f, m2 / n - m * m); } });
    for (int k = 0; k < 4; k++) { const int st = 1 << k; const float tight = k == 0 ? 6.f : k == 1 ? 1.6f : k == 2 ? .5f : .16f; rows(h, [&](int y) { static const float B[5] = {.0625f, .25f, .375f, .25f, .0625f}; for (int x = 0; x < w; x++) { const size_t q = (size_t)y * w + x; V s; float ws = 0; const float l0 = lum(a[q]), iv = 1 / (1e-12f + tight * 3 * var[q]); for (int j = 0; j < 5; j++) for (int i = 0; i < 5; i++) { int X = x + (i - 2) * st, Y = y + (j - 2) * st; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; const size_t o = (size_t)Y * w + X; float g = B[i] * B[j] * expf(-std::min(20.f, sq(z[q] - z[o]) * 14 + sq(l0 - lum(a[o])) * iv)); s = s + a[o] * g; ws += g; } t[q] = s * (1 / ws); } }); a.swap(t); } t = a; }
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { const size_t q = (size_t)y * W + x; const float zz = log2f(R.depth[q] + 1e-6f), fx = (x + .5f) * .5f - .5f, fy = (y + .5f) * .5f - .5f; const int X = (int)floorf(fx), Y = (int)floorf(fy); V s; float ws = 0; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { const int xx = std::min(w - 1, std::max(0, X + i)), yy = std::min(h - 1, std::max(0, Y + j)); const size_t o = (size_t)yy * w + xx; float g = ((i ? fx - X : 1 - fx + X) * (j ? fy - Y : 1 - fy + Y) + .01f) * expf(-std::min(12.f, sq(zz - z[o]) * 6)); s = s + t[o] * g; ws += g; } air[q] = s * (1 / ws); } });
}
}  // namespace ht
