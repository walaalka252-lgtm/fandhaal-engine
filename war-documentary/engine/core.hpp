// core.hpp - small maths, easing, noise and threads. No libraries needed.
#pragma once
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <string>
#include <thread>
#include <vector>

namespace ht {
using std::string;
using std::vector;
constexpr float PI = 3.14159265f, TAU = 6.2831853f, DEG = PI / 180.f;

// ---------- numbers
inline float clamp(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
inline float mix(float a, float b, float t) { return a + (b - a) * t; }
inline float smooth(float a, float b, float x) { float t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }
inline float remap(float x, float a, float b, float c, float d) { return c + (d - c) * clamp((x - a) / (b - a)); }

// ---------- easing: u goes 0..1. Real things speed up and slow down, so use these instead of a straight line.
inline float easeIn(float u) { u = clamp(u); return u * u * u; }
inline float easeOut(float u) { u = 1 - clamp(u); return 1 - u * u * u; }
inline float easeInOut(float u) { u = clamp(u); return u < .5f ? 4 * u * u * u : 1 - powf(-2 * u + 2, 3) / 2; }
inline float overshoot(float u, float s = 1.70158f) { u = clamp(u) - 1; return 1 + u * u * ((s + 1) * u + s); }
inline float spring(float u, float freq = 3, float damp = 5) { u = u < 0 ? 0 : u; return 1 - expf(-damp * u) * cosf(freq * TAU * u); }
// part(t, start, length): 0 before start, 1 after start+length. Wrap it: easeOut(part(t, .4f, .6f))
inline float part(float t, float start, float len) { return clamp((t - start) / (len > 1e-5f ? len : 1e-5f)); }

// ---------- vectors
struct V2 { float x = 0, y = 0; };
inline V2& pageSize() { static V2 s{1920, 1080}; return s; }  // set by Film, used as the default everywhere
inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; }
inline V2 operator*(V2 a, float s) { return {a.x * s, a.y * s}; }
inline float dot(V2 a, V2 b) { return a.x * b.x + a.y * b.y; }
inline float len(V2 a) { return sqrtf(dot(a, a)); }

struct V { float x = 0, y = 0, z = 0; };
inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V operator-(V a) { return {-a.x, -a.y, -a.z}; }
inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(V a) { return sqrtf(dot(a, a)); }
inline V vmin(V a, V b) { return {a.x < b.x ? a.x : b.x, a.y < b.y ? a.y : b.y, a.z < b.z ? a.z : b.z}; }
inline V vmax(V a, V b) { return {a.x > b.x ? a.x : b.x, a.y > b.y ? a.y : b.y, a.z > b.z ? a.z : b.z}; }
inline V& operator+=(V& a, V b) { a = a + b; return a; }
inline V& operator*=(V& a, float s) { a = a * s; return a; }
inline V& operator*=(V& a, V b) { a = a * b; return a; }
inline float maxOf(V a) { return a.x > a.y ? (a.x > a.z ? a.x : a.z) : (a.y > a.z ? a.y : a.z); }
inline float lum(V c) { return .2126f * c.x + .7152f * c.y + .0722f * c.z; }
inline V norm(V a) { float l = len(a); return l > 1e-12f ? a * (1 / l) : V{0, 0, 1}; }
inline V mix(V a, V b, float t) { return a + (b - a) * t; }
inline V vabs(V a) { return {fabsf(a.x), fabsf(a.y), fabsf(a.z)}; }
// turn a point around one axis, in degrees
inline V rotX(V p, float d) { float c = cosf(d * DEG), s = sinf(d * DEG); return {p.x, c * p.y - s * p.z, s * p.y + c * p.z}; }
inline V rotY(V p, float d) { float c = cosf(d * DEG), s = sinf(d * DEG); return {c * p.x + s * p.z, p.y, -s * p.x + c * p.z}; }
inline V rotZ(V p, float d) { float c = cosf(d * DEG), s = sinf(d * DEG); return {c * p.x - s * p.y, s * p.x + c * p.y, p.z}; }
inline V rotAxis(V p, V a, float d) { float c = cosf(d * DEG), s = sinf(d * DEG); a = norm(a); return p * c + cross(a, p) * s + a * (dot(a, p) * (1 - c)); }

// ---------- repeatable noise. Every picture depends only on the time t, so a render can stop, restart and split.
inline uint32_t hashu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
inline float rnd(uint32_t i) { return (hashu(i + 0x9e3779b9u) >> 8) * (1 / 16777216.f); }
inline float rnd(int a, int b, int c = 0) { return (hashu((uint32_t)a * 73856093u ^ hashu((uint32_t)b * 19349663u ^ hashu((uint32_t)c * 83492791u))) >> 8) * (1 / 16777216.f); }
inline float noise(float x, float y, int seed = 0) {
  int X = (int)floorf(x), Y = (int)floorf(y); float u = x - X, v = y - Y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  return mix(mix(rnd(X, Y, seed), rnd(X + 1, Y, seed), u), mix(rnd(X, Y + 1, seed), rnd(X + 1, Y + 1, seed), u), v);
}
inline float noise(V p, int seed = 0) {
  int Z = (int)floorf(p.z); float w = p.z - Z; w = w * w * (3 - 2 * w);
  return mix(noise(p.x, p.y, seed + Z * 131), noise(p.x, p.y, seed + (Z + 1) * 131), w);
}
inline float fbm(V p, int oct = 4, int seed = 0) { float a = .5f, s = 0, n = 0; for (int i = 0; i < oct; i++) { s += a * noise(p, seed + i * 17); n += a; p = p * 2.03f; a *= .5f; } return s / n; }

// ---------- fast noise for surfaces. -1..1, smooth in all directions; the eight corners are done side by side
inline float vnoise(V p, uint32_t seed = 0) {
  const float fx = floorf(p.x), fy = floorf(p.y), fz = floorf(p.z); float u = p.x - fx, v = p.y - fy, w = p.z - fz;
  u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10);
  const uint32_t X = (uint32_t)(int)fx * 0x9E3779B1u + seed * 0x27D4EB2Fu, Y = (uint32_t)(int)fy * 0x85EBCA77u, Z = (uint32_t)(int)fz * 0xC2B2AE3Du;
  uint32_t h[8]; float r[8];
  for (int i = 0; i < 8; i++) h[i] = (X + (i & 1 ? 0x9E3779B1u : 0)) ^ (Y + (i & 2 ? 0x85EBCA77u : 0)) ^ (Z + (i & 4 ? 0xC2B2AE3Du : 0));
  for (int i = 0; i < 8; i++) { uint32_t x = h[i]; x ^= x >> 15; x *= 0x2C1B3C6Du; x ^= x >> 12; x *= 0x297A2D39u; x ^= x >> 15; r[i] = (float)(int32_t)x * (1 / 2147483648.f); }
  const float a = r[0] + (r[1] - r[0]) * u, b = r[2] + (r[3] - r[2]) * u, c = r[4] + (r[5] - r[4]) * u, d = r[6] + (r[7] - r[6]) * u;
  const float e = a + (b - a) * v, f = c + (d - c) * v; return e + (f - e) * w;
}
inline float vfbm(V p, int oct = 4, uint32_t seed = 0) { float a = .5f, s = 0, n = 0; for (int i = 0; i < oct; i++) { s += a * vnoise(p, seed + i); n += a; p = V{p.x * 2.03f + 17.1f, p.y * 2.03f + 3.7f, p.z * 2.03f + 9.2f}; a *= .5f; } return s / n; }  // clouds, stains: about -.6 .. .6
inline float ridges(V p, int oct = 3, uint32_t seed = 0) { float a = .5f, s = 0, n = 0; for (int i = 0; i < oct; i++) { s += a * (1 - 2 * fabsf(vnoise(p, seed + i))); n += a; p = V{p.x * 2.1f + 5.3f, p.y * 2.1f + 1.7f, p.z * 2.1f + 8.8f}; a *= .5f; } return s / n; }  // veins, cracks, wrinkles
// Cells: distance to the nearest point (x), distance to the border between two cells (y), number of the cell (id). Scales, pebbles, leather, cracks
struct Cell { float near, border; uint32_t id; V centre; };
inline Cell cells(V p, float jitter = 1, uint32_t seed = 0) {
  V f{floorf(p.x), floorf(p.y), floorf(p.z)}; V a{}, b{}; float d1 = 1e9f, d2 = 1e9f; uint32_t id = 0;
  for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    const int X = (int)f.x + i, Y = (int)f.y + j, Z = (int)f.z + k; uint32_t h = hashu((uint32_t)X * 0x9E3779B1u ^ (uint32_t)Y * 0x85EBCA77u ^ (uint32_t)Z * 0xC2B2AE3Du ^ seed * 0x27D4EB2Fu);
    V q{X + .5f + jitter * ((h & 1023) / 1023.f - .5f), Y + .5f + jitter * ((h >> 10 & 1023) / 1023.f - .5f), Z + .5f + jitter * ((h >> 20 & 1023) / 1023.f - .5f)}; V e = q - p; float d = dot(e, e);
    if (d < d1) { d2 = d1; b = a; d1 = d; a = q; id = h; } else if (d < d2) { d2 = d; b = q; } }
  V m = (a + b) * .5f; return {sqrtf(d1), dot(m - p, norm(b - a)), id, a};
}

// ---------- threads: run fn(row) for all rows
inline int threads() { static int n = [] { const char* e = std::getenv("HT_THREADS"); int k = e ? std::atoi(e) : 0; return k > 0 ? k : (int)std::max(1u, std::thread::hardware_concurrency()); }(); return n; }  // HT_THREADS=6 leaves room for other work
template <class F> void rows(int n, F fn, int step = 4) {
  std::atomic<int> next{0}; int nt = std::min(threads(), std::max(1, n / step));
  auto work = [&] { for (;;) { int a = next.fetch_add(step); if (a >= n) break; for (int i = a; i < std::min(n, a + step); i++) fn(i); } };
  if (nt <= 1) { work(); return; }
  vector<std::thread> t; for (int i = 1; i < nt; i++) t.emplace_back(work); work(); for (auto& x : t) x.join();
}
}  // namespace ht
