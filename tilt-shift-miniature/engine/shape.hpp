// shape.hpp - flat shapes and letters, kept as outlines so they stay sharp at any zoom.
#pragma once
#include "core.hpp"
#include <array>
#include <map>
#include <memory>
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#endif
#include "third_party/stb_truetype.h"
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif
namespace ht {

struct Shape {
  vector<vector<V2>> loops;  // closed outlines, page units, y goes down
  Shape& add(const Shape& s) { loops.insert(loops.end(), s.loops.begin(), s.loops.end()); return *this; }
  Shape& move(float x, float y) { for (auto& l : loops) for (auto& p : l) { p.x += x; p.y += y; } return *this; }
  Shape& scale(float s, float cx = 0, float cy = 0) { return scale(s, s, cx, cy); }
  Shape& scale(float sx, float sy, float cx, float cy) { for (auto& l : loops) for (auto& p : l) { p.x = cx + (p.x - cx) * sx; p.y = cy + (p.y - cy) * sy; } return *this; }
  Shape& turn(float deg, float cx = 0, float cy = 0) { float c = cosf(deg * DEG), s = sinf(deg * DEG); for (auto& l : loops) for (auto& p : l) { float x = p.x - cx, y = p.y - cy; p = {cx + c * x - s * y, cy + s * x + c * y}; } return *this; }
  void box(float& x0, float& y0, float& x1, float& y1) const { x0 = y0 = 1e9f; x1 = y1 = -1e9f; for (auto& l : loops) for (auto& p : l) { x0 = std::min(x0, p.x); y0 = std::min(y0, p.y); x1 = std::max(x1, p.x); y1 = std::max(y1, p.y); } }
};

namespace shape {
inline Shape poly(vector<V2> p) { return Shape{{p}}; }
inline Shape rect(float x, float y, float w, float h) { return poly({{x, y}, {x + w, y}, {x + w, y + h}, {x, y + h}}); }
inline Shape ellipse(float cx, float cy, float rx, float ry, float deg = 0) { vector<V2> p; const int n = 96; float c = cosf(deg * DEG), s = sinf(deg * DEG); for (int i = 0; i < n; i++) { float a = TAU * i / n, x = rx * cosf(a), y = ry * sinf(a); p.push_back({cx + c * x - s * y, cy + s * x + c * y}); } return poly(p); }
inline Shape circle(float cx, float cy, float r) { return ellipse(cx, cy, r, r); }
inline Shape round(float x, float y, float w, float h, float r) { vector<V2> p; r = std::min(r, .5f * std::min(w, h)); const float C[4][3] = {{x + w - r, y + r, -90}, {x + w - r, y + h - r, 0}, {x + r, y + h - r, 90}, {x + r, y + r, 180}}; for (auto& c : C) for (int i = 0; i <= 10; i++) { float a = (c[2] + 9 * i) * DEG; p.push_back({c[0] + r * cosf(a), c[1] + r * sinf(a)}); } return poly(p); }
inline Shape ring(float cx, float cy, float r, float width) { Shape s = circle(cx, cy, r + width / 2), h = circle(cx, cy, r - width / 2); std::reverse(h.loops[0].begin(), h.loops[0].end()); return s.add(h); }
inline Shape burst(float cx, float cy, float r1, float r2, int n, float deg = 0, int seed = 0) { vector<V2> p; for (int i = 0; i < 2 * n; i++) { float a = (deg + 180.f * i / n) * DEG, r = (i & 1 ? r1 : r2) * (seed ? .85f + .3f * rnd(i, seed) : 1); p.push_back({cx + r * cosf(a), cy + r * sinf(a)}); } return poly(p); }
inline Shape arcBand(float cx, float cy, float r1, float r2, float a0, float a1) { vector<V2> p; int n = std::max(2, (int)(fabsf(a1 - a0) / 3)); for (int i = 0; i <= n; i++) { float a = mix(a0, a1, (float)i / n) * DEG; p.push_back({cx + r2 * cosf(a), cy + r2 * sinf(a)}); } for (int i = n; i >= 0; i--) { float a = mix(a0, a1, (float)i / n) * DEG; p.push_back({cx + r1 * cosf(a), cy + r1 * sinf(a)}); } return poly(p); }
// A line through points. upTo 0..1 draws only the first part, so a line can draw itself
inline Shape line(const vector<V2>& q, float width, float upTo = 1, bool roundEnds = true) {
  Shape s; float L = 0; for (size_t i = 1; i < q.size(); i++) L += len(q[i] - q[i - 1]); float left = L * clamp(upTo), r = width / 2; if (left <= 0) return s;
  auto cap = [&](V2 c) { if (roundEnds) { vector<V2> p; for (int i = 0; i < 24; i++) p.push_back({c.x + r * cosf(TAU * i / 24), c.y + r * sinf(TAU * i / 24)}); s.loops.push_back(p); } }; cap(q[0]);
  for (size_t i = 1; i < q.size() && left > 0; i++) { V2 a = q[i - 1], b = q[i]; float l = len(b - a); if (l < 1e-5f) continue; if (l > left) b = a + (b - a) * (left / l); left -= l; V2 d = (b - a) * (1 / len(b - a)), n = {-d.y * r, d.x * r}; s.loops.push_back({a - n, b - n, b + n, a + n}); if (i + 1 < q.size() || roundEnds) cap(b); }
  return s;
}
// Smooth curve through points, for paths, routes and ropes
inline vector<V2> curve(const vector<V2>& q, int per = 24) { vector<V2> o; int n = (int)q.size(); if (n < 3) return q; for (int i = 0; i + 1 < n; i++) { V2 a = q[std::max(0, i - 1)], b = q[i], c = q[i + 1], d = q[std::min(n - 1, i + 2)]; for (int k = 0; k < per; k++) { float t = (float)k / per, t2 = t * t, t3 = t2 * t; auto f = [&](float A, float B, float C, float D) { return .5f * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * t2 + (3 * B - A - 3 * C + D) * t3); }; o.push_back({f(a.x, b.x, c.x, d.x), f(a.y, b.y, c.y, d.y)}); } } o.push_back(q.back()); return o; }
inline Shape arrow(V2 a, V2 b, float width, float upTo = 1) { V2 e = a + (b - a) * clamp(upTo); float l = len(e - a); if (l < width) return Shape{}; V2 d = (e - a) * (1 / l), n = {-d.y, d.x}; float h = std::min(l, width * 3.2f); Shape s = line({a, e - d * h * .8f}, width, 1, false); s.loops.push_back({e, e - d * h - n * (h * .55f), e - d * h + n * (h * .55f)}); auto& t = s.loops.back(); if ((t[1].x - t[0].x) * (t[2].y - t[0].y) - (t[1].y - t[0].y) * (t[2].x - t[0].x) < 0) std::swap(t[1], t[2]); return s; }
// Cut by hand: long straight cuts, a little crooked. rough is in page units
inline Shape cut(Shape s, float rough = 6, int seed = 1) { int k = 0; for (auto& l : s.loops) for (auto& p : l) { p.x += (rnd(k, seed) - .5f) * 2 * rough; p.y += (rnd(k, seed + 9) - .5f) * 2 * rough; k++; } return s; }
// Torn paper edge: many small irregular steps
inline Shape torn(const Shape& s, float rough = 5, int seed = 1) { Shape o; for (auto& l : s.loops) { vector<V2> p; for (size_t i = 0; i < l.size(); i++) { V2 a = l[i], b = l[(i + 1) % l.size()]; int n = std::max(1, (int)(len(b - a) / 7)); for (int k = 0; k < n; k++) { V2 q = a + (b - a) * ((float)k / n); q.x += rough * (2 * noise(q.x * .03f, q.y * .03f, seed) - 1) * 1.6f + rough * (rnd((int)q.x, (int)q.y, seed) - .5f); q.y += rough * (2 * noise(q.x * .03f, q.y * .03f, seed + 5) - 1) * 1.6f + rough * (rnd((int)q.x, (int)q.y, seed + 3) - .5f); p.push_back(q); } } o.loops.push_back(p); } return o; }
}  // namespace shape

// ---------- letters
enum class Align { Left, Center, Right };
struct Font {
  vector<unsigned char> data; stbtt_fontinfo f{}; float unit = 1, cap = .7f, asc = .8f, desc = -.2f; string name;
  explicit Font(const string& path) {
    name = path; FILE* F = fopen(path.c_str(), "rb"); if (!F) { fprintf(stderr, "Font not found: %s\n", path.c_str()); exit(2); }
    fseek(F, 0, SEEK_END); long n = ftell(F); fseek(F, 0, SEEK_SET); data.resize(n); if (fread(data.data(), 1, n, F) != (size_t)n) exit(2); fclose(F);
    if (!stbtt_InitFont(&f, data.data(), stbtt_GetFontOffsetForIndex(data.data(), 0))) { fprintf(stderr, "Cannot read font: %s\n", path.c_str()); exit(2); }
    unit = stbtt_ScaleForMappingEmToPixels(&f, 1); int a, d, g; stbtt_GetFontVMetrics(&f, &a, &d, &g); asc = a * unit; desc = d * unit; int x0, y0, x1, y1; if (stbtt_GetCodepointBox(&f, 'H', &x0, &y0, &x1, &y1)) cap = y1 * unit;
  }
};
inline vector<int> utf8(const string& s) { vector<int> o; for (size_t i = 0; i < s.size();) { unsigned char c = s[i]; int n = c < 0x80 ? 1 : c < 0xE0 ? 2 : c < 0xF0 ? 3 : 4, v = n == 1 ? c : c & (0xFF >> (n + 1)); for (int k = 1; k < n && i + k < s.size(); k++) v = v << 6 | (s[i + k] & 0x3F); o.push_back(v); i += n; } return o; }

struct TextStyle {
  float size = 60;               // height of one em in page units
  Align align = Align::Left;
  float tracking = 0;            // extra space between letters, in em (headlines .0, small caps labels .06)
  float leading = 1.05f;         // line distance, in em
  float maxWidth = 0;            // wrap the text at this width (0 = no wrap)
  float turn = 0;                // degrees, around the anchor
};
namespace detail {
inline float advance(const Font& F, int a, int b) { int w, l; stbtt_GetCodepointHMetrics(&F.f, a, &w, &l); float x = w * F.unit; if (b) x += stbtt_GetCodepointKernAdvance(&F.f, a, b) * F.unit; return x; }
inline float lineWidth(const Font& F, const vector<int>& c, const TextStyle& s) { float w = 0; for (size_t i = 0; i < c.size(); i++) w += (advance(F, c[i], i + 1 < c.size() ? c[i + 1] : 0) + (i + 1 < c.size() ? s.tracking : 0)) * s.size; return w; }
inline vector<string> wrap(const Font& F, const string& t, const TextStyle& s) {
  vector<string> out; string cur; auto flush = [&] { out.push_back(cur); cur.clear(); };
  size_t i = 0; while (i <= t.size()) { size_t j = t.find_first_of(" \n", i); if (j == string::npos) j = t.size(); string w = t.substr(i, j - i), tr = cur.empty() ? w : cur + " " + w; if (s.maxWidth > 0 && !cur.empty() && lineWidth(F, utf8(tr), s) > s.maxWidth) { flush(); cur = w; } else cur = tr; if (j < t.size() && t[j] == '\n') flush(); i = j + 1; } flush(); return out;
}
}  // namespace detail
struct Letter { Shape shape; float x = 0, y = 0, w = 0; int index = 0; };  // x, y: left end of the letter on its base line
struct Text { vector<Letter> letters; float x0 = 0, y0 = 0, x1 = 0, y1 = 0; int lines = 0; Shape all() const { Shape s; for (auto& l : letters) s.add(l.shape); return s; } float width() const { return x1 - x0; } float height() const { return y1 - y0; } };
// Lay out text. (x, y) is the anchor: y is the base line of the first line, x the left, middle or right end
inline Text layout(const Font& F, const string& txt, float x, float y, const TextStyle& s) {
  Text T; T.x0 = T.y0 = 1e9f; T.x1 = T.y1 = -1e9f; auto L = detail::wrap(F, txt, s); int idx = 0; T.lines = (int)L.size();
  for (size_t k = 0; k < L.size(); k++) {
    auto c = utf8(L[k]); float w = detail::lineWidth(F, c, s), px = x - (s.align == Align::Center ? w / 2 : s.align == Align::Right ? w : 0), by = y + k * s.leading * s.size;
    T.x0 = std::min(T.x0, px); T.x1 = std::max(T.x1, px + w); T.y0 = std::min(T.y0, by - F.cap * s.size); T.y1 = std::max(T.y1, by);
    for (size_t i = 0; i < c.size(); i++) {
      Letter g; g.x = px; g.y = by; g.index = idx++; stbtt_vertex* v; int n = stbtt_GetCodepointShape(&F.f, c[i], &v); const float u = F.unit * s.size; V2 p{}; auto P = [&](float a, float b) { return V2{px + a * u, by - b * u}; };
      for (int q = 0; q < n; q++) { V2 e = P(v[q].x, v[q].y); if (v[q].type == STBTT_vmove) g.shape.loops.push_back({e}); else if (v[q].type == STBTT_vline) g.shape.loops.back().push_back(e); else if (v[q].type == STBTT_vcurve) { V2 m = P(v[q].cx, v[q].cy); for (int z = 1; z <= 8; z++) { float t = z / 8.f; g.shape.loops.back().push_back(p * ((1 - t) * (1 - t)) + m * (2 * t * (1 - t)) + e * (t * t)); } } else if (v[q].type == STBTT_vcubic) { V2 m = P(v[q].cx, v[q].cy), m2 = P(v[q].cx1, v[q].cy1); for (int z = 1; z <= 10; z++) { float t = z / 10.f, r = 1 - t; g.shape.loops.back().push_back(p * (r * r * r) + m * (3 * r * r * t) + m2 * (3 * r * t * t) + e * (t * t * t)); } } p = e; }
      if (n > 0) stbtt_FreeShape(&F.f, v); float a = (detail::advance(F, c[i], i + 1 < c.size() ? c[i + 1] : 0) + s.tracking) * s.size; g.w = a; px += a; if (!g.shape.loops.empty()) T.letters.push_back(g);
    }
  }
  if (s.turn != 0) for (auto& g : T.letters) g.shape.turn(s.turn, x, y);
  return T;
}
// A marker stroke behind some words of a text: same text, place and style as in the text call. u 0..1 draws it from left to right
inline Shape markWords(const Font& F, const string& all, const string& words, float x, float y, const TextStyle& s, float u = 1) {
  TextStyle flat = s; flat.turn = 0; auto L = detail::wrap(F, all, flat); auto w = utf8(words); w.erase(std::remove(w.begin(), w.end(), ' '), w.end()); struct C { int c; float x, y, w; }; vector<C> cs;
  for (size_t k = 0; k < L.size(); k++) { auto c = utf8(L[k]); float W = detail::lineWidth(F, c, flat), px = x - (s.align == Align::Center ? W / 2 : s.align == Align::Right ? W : 0), by = y + k * s.leading * s.size; for (size_t i = 0; i < c.size(); i++) { float a = (detail::advance(F, c[i], i + 1 < c.size() ? c[i + 1] : 0) + s.tracking) * s.size; if (c[i] != ' ') cs.push_back({c[i], px, by, a}); px += a; } }
  Shape out; for (size_t i = 0; !w.empty() && i + w.size() <= cs.size(); i++) { bool ok = true; for (size_t j = 0; j < w.size() && ok; j++) ok = cs[i + j].c == w[j]; if (!ok) continue; vector<std::array<float, 3>> r; for (size_t j = 0; j < w.size(); j++) { auto& q = cs[i + j]; if (r.empty() || r.back()[2] != q.y) r.push_back({q.x, q.x + q.w, q.y}); else r.back()[1] = q.x + q.w; } float total = 0, pad = .12f * s.size; for (auto& q : r) total += q[1] - q[0]; float left = total * clamp(u); for (auto& q : r) { float b = std::min(left, q[1] - q[0]); left -= b; if (b > 0) out.add(shape::rect(q[0] - pad, q[2] - s.size * .82f, b + 2 * pad, s.size * 1.08f)); } break; }
  if (s.turn != 0) out.turn(s.turn, x, y); return out;
}
// The biggest size at which the text fits into a box
inline float fitSize(const Font& F, const string& txt, float w, float h, TextStyle s = {}) { float a = 4, b = 2000; for (int i = 0; i < 24; i++) { s.size = (a + b) / 2; s.maxWidth = 0; Text t = layout(F, txt, 0, 0, s); (t.width() <= w && t.height() <= h ? a : b) = s.size; } return a; }
}  // namespace ht
