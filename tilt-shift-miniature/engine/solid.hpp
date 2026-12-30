// solid.hpp - forms as distance functions: how far is a point from the surface? Negative = inside. meshed() in mesh.hpp turns them into a Mesh.
#pragma once
#include "core.hpp"
namespace ht {

// distance and material number. Optional: c = colour (multiplies the material), q = place on the resting form, so that a pattern moves with a bent limb
struct Surf { float d = 1e9f; int m = -1; V c{1, 1, 1}; V q; bool moved = false; };

// ---------- forms. All sizes in your own units; keep the whole subject about 2 to 4 units tall
namespace solid {
inline float sphere(V p, float r) { return len(p) - r; }
inline float ellipsoid(V p, V r) { float k0 = len(V{p.x / r.x, p.y / r.y, p.z / r.z}), k1 = len(V{p.x / (r.x * r.x), p.y / (r.y * r.y), p.z / (r.z * r.z)}); return k1 > 1e-6f ? k0 * (k0 - 1) / k1 : -std::min(r.x, std::min(r.y, r.z)); }
inline float box(V p, V half, float round = 0) { V q = vabs(p) - half + V{round, round, round}; V m{std::max(q.x, 0.f), std::max(q.y, 0.f), std::max(q.z, 0.f)}; return len(m) + std::min(std::max(q.x, std::max(q.y, q.z)), 0.f) - round; }
inline float cylinder(V p, float r, float halfH, float round = 0) { float a = hypotf(p.x, p.z) - r + round, b = fabsf(p.y) - halfH + round; return std::min(std::max(a, b), 0.f) + hypotf(std::max(a, 0.f), std::max(b, 0.f)) - round; }  // stands on y
inline float torus(V p, float R, float r) { return hypotf(hypotf(p.x, p.z) - R, p.y) - r; }  // lies flat
inline float cone(V p, float r1, float r2, float halfH) { float q = hypotf(p.x, p.z), y = p.y, dr = r2 - r1; float cax = q - std::min(q, y < 0 ? r1 : r2), cay = fabsf(y) - halfH, t = clamp(((r2 - q) * -dr * -1 + (halfH - y) * 2 * halfH) / (dr * dr + 4 * halfH * halfH)); float cbx = q - r2 + dr * t, cby = y - halfH + 2 * halfH * t; float s = (cbx < 0 && cay < 0) ? -1.f : 1.f; return s * sqrtf(std::min(cax * cax + cay * cay, cbx * cbx + cby * cby)); }  // r1 below, r2 on top
inline float rod(V p, V a, V b, float ra, float rb) { V pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / std::max(1e-9f, dot(ba, ba))); return len(pa - ba * h) - mix(ra, rb, h); }  // a limb, thicker at one end
inline float plane(V p, float y = 0) { return p.y - y; }
// distance to a closed outline (2D), for turned and cut-out forms
inline float outline(V2 p, const vector<V2>& v) { float d = 1e18f, s = 1; size_t n = v.size(); for (size_t i = 0, j = n - 1; i < n; j = i++) { V2 e = v[j] - v[i], w = p - v[i], b = w - e * clamp(dot(w, e) / std::max(1e-12f, dot(e, e))); d = std::min(d, dot(b, b)); bool c1 = p.y >= v[i].y, c2 = p.y < v[j].y, c3 = e.x * w.y > e.y * w.x; if ((c1 && c2 && c3) || (!c1 && !c2 && !c3)) s = -s; } return s * sqrtf(d); }
// turned on a lathe: bottles, vases, bells, lamps, wheels. Outline as (radius, height), start and end on the axis (radius 0)
inline float lathe(V p, const vector<V2>& prof, float round = 0) { return outline({hypotf(p.x, p.z), p.y}, prof) - round; }
// cut from a board: gears, letters, signs, leaves. Outline in x, y; thickness along z
inline float board(V p, const vector<V2>& shape, float halfThick, float round = 0) { float a = outline({p.x, p.y}, shape) + round, b = fabsf(p.z) - halfThick + round; return std::min(std::max(a, b), 0.f) + hypotf(std::max(a, 0.f), std::max(b, 0.f)) - round; }

// joining and cutting
inline float melt(float a, float b, float k) { float h = std::max(k - fabsf(a - b), 0.f) / k; return std::min(a, b) - h * h * k * .25f; }     // soft join, like clay
inline float cut(float a, float b) { return std::max(a, -b); }                                                                             // a without b
inline float cutSoft(float a, float b, float k) { return -melt(-a, b, k); }
inline float shell(float d, float t) { return fabsf(d) - t; }                                                                             // hollow
inline V mirrorX(V p) { p.x = fabsf(p.x); return p; }
inline V twist(V p, float degPerUnit) { return rotY(p, degPerUnit * p.y); }
inline V around(V p, int n) { float a = atan2f(p.z, p.x), s = TAU / n; a -= s * floorf(a / s + .5f); float r = hypotf(p.x, p.z); return {r * cosf(a), p.y, r * sinf(a)}; }  // n copies around y, build one on +x
}  // namespace solid
inline void add(Surf& s, float d, int paint) { if (d < s.d) { s.d = d; s.m = paint; s.c = {1, 1, 1}; s.moved = false; } }
inline void add(Surf& s, float d, int paint, V rest) { if (d < s.d) { s.d = d; s.m = paint; s.c = {1, 1, 1}; s.q = rest; s.moved = true; } }
inline void addMelt(Surf& s, float d, int paint, float k) { int m = d < s.d ? paint : s.m; if (d < s.d) { s.c = {1, 1, 1}; s.moved = false; } s.d = solid::melt(s.d, d, k); s.m = m; }

// A bent tube with changing thickness: arms, tentacles, ropes, cables, branches, snakes. Build once per frame, ask often
class Tube {
 public:
  Tube() {}
  Tube(const vector<V>& pts, float r0, float r1, int per = 6) { vector<V> q; int n = (int)pts.size(); for (int i = 0; i + 1 < n; i++) { V a = pts[std::max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[std::min(n - 1, i + 2)]; for (int k = 0; k < per; k++) { float t = (float)k / per, t2 = t * t, t3 = t2 * t; q.push_back((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t2 + (b * 3 - a - c * 3 + d) * t3) * .5f); } } q.push_back(pts.back());
    vector<float> r; for (size_t i = 0; i < q.size(); i++) r.push_back(mix(r0, r1, (float)i / (q.size() - 1))); set(q, r); }
  void set(const vector<V>& p, const vector<float>& r) { P = p; R = r; g.clear(); for (int a = 0; a + 1 < (int)P.size(); a += 4) { int b = std::min((int)P.size() - 1, a + 4); V c{}; for (int i = a; i <= b; i++) c = c + P[i]; c = c * (1.f / (b - a + 1)); float rad = 0; for (int i = a; i <= b; i++) rad = std::max(rad, len(P[i] - c) + R[i]); g.push_back({c, rad, a, b}); } }
  float operator()(V p, float far = 1e9f, float* along = nullptr) const { float best = far; float w = 0; for (auto& q : g) { float dB = len(p - q.c) - q.r; if (dB >= best) continue; for (int i = q.a; i < q.b; i++) { V pa = p - P[i], ba = P[i + 1] - P[i]; float h = clamp(dot(pa, ba) / std::max(1e-9f, dot(ba, ba))), d = len(pa - ba * h) - mix(R[i], R[i + 1], h); if (d < best) { best = d; w = (i + h) / (P.size() - 1); } } } if (along) *along = w; return best; }
  V at(float u) const { float x = clamp(u) * (P.size() - 1); int i = std::min((int)P.size() - 2, (int)x); return mix(P[i], P[i + 1], x - i); }
  V dir(float u) const { float x = clamp(u) * (P.size() - 1); int i = std::min((int)P.size() - 2, (int)x); return norm(P[i + 1] - P[i]); }
  // How much a point near the tube lies on one side: 1 exactly there, 0 beside, -1 opposite. For suckers, belly scales, treads: facing(p, along, {0,-1,0}) > .5f
  float facing(V p, float u, V side) const { V d = dir(u), q = p - at(u); q = q - d * dot(q, d); side = side - d * dot(side, d); return dot(norm(q), norm(side)); }
  float radius(float u) const { float x = clamp(u) * (P.size() - 1); int i = std::min((int)P.size() - 2, (int)x); return mix(R[i], R[i + 1], x - i); }
  vector<V> P; vector<float> R;
 private:
  struct G { V c; float r; int a, b; }; vector<G> g;
};

// Rolls the end of an arm, a tail or a fern into a spiral: gives the points for a Tube. axis is the line it rolls around
inline vector<V> rolled(vector<V> pts, V axis, float radius, float turns) {
  V p = pts.back(), d = norm(p - pts[pts.size() - 2]); axis = norm(axis - d * dot(axis, d)); int n = std::max(3, (int)(turns * 14)); for (int i = 1; i <= n; i++) { float r = radius * mix(1, .22f, (float)i / n), st = turns * TAU / n; d = rotAxis(d, axis, st / DEG); p = p + d * (r * st); pts.push_back(p); } return pts;
}

}  // namespace ht
