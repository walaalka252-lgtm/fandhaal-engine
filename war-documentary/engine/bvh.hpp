// bvh.hpp - finds what a ray hits. A search tree with eight boxes per step, tested side by side (AVX2, or plain loops elsewhere).
#pragma once
#include "core.hpp"
#if defined(__AVX2__)
#include <immintrin.h>
#endif
namespace ht {

// ---------- placing things: at(x, y, z).turn(30).tip(-10).roll(5).size(2)
// Read it as written: put it there, turn it to the side, tip it forward, roll it, make it bigger. Turning is around the origin of the object itself.
struct Xf {
  V x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}, t{0, 0, 0};
  V dir(V p) const { return x * p.x + y * p.y + z * p.z; }
  V point(V p) const { return dir(p) + t; }
  V normal(V n) const { V a = cross(y, z), b = cross(z, x), c = cross(x, y); return norm((a * n.x + b * n.y + c * n.z) * (dot(a, x) < 0 ? -1.f : 1.f)); }
  Xf operator*(const Xf& b) const { return {dir(b.x), dir(b.y), dir(b.z), point(b.t)}; }
  Xf inverse() const { V a = cross(y, z), b = cross(z, x), c = cross(x, y); float d = dot(x, a); d = fabsf(d) > 1e-30f ? 1 / d : 0; a = a * d; b = b * d; c = c * d; Xf o; o.x = {a.x, b.x, c.x}; o.y = {a.y, b.y, c.y}; o.z = {a.z, b.z, c.z}; o.t = -o.dir(t); return o; }
  float scale() const { return cbrtf(fabsf(dot(x, cross(y, z)))); }
  Xf turn(float deg) const { return *this * Xf{rotY({1, 0, 0}, deg), {0, 1, 0}, rotY({0, 0, 1}, deg), {}}; }    // around the up axis
  Xf tip(float deg) const { return *this * Xf{{1, 0, 0}, rotX({0, 1, 0}, deg), rotX({0, 0, 1}, deg), {}}; }     // around the x axis: forward and back
  Xf roll(float deg) const { return *this * Xf{rotZ({1, 0, 0}, deg), rotZ({0, 1, 0}, deg), {0, 0, 1}, {}}; }    // around the z axis: sideways
  Xf spin(V axis, float deg) const { return *this * Xf{rotAxis({1, 0, 0}, axis, deg), rotAxis({0, 1, 0}, axis, deg), rotAxis({0, 0, 1}, axis, deg), {}}; }
  Xf size(float s) const { return *this * Xf{{s, 0, 0}, {0, s, 0}, {0, 0, s}, {}}; }
  Xf size(float a, float b, float c) const { return *this * Xf{{a, 0, 0}, {0, b, 0}, {0, 0, c}, {}}; }
  Xf move(float a, float b, float c) const { return *this * Xf{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {a, b, c}}; }  // a step in the object's own directions
  Xf move(V a) const { return move(a.x, a.y, a.z); }
  // y axis of the object points along d (for rods, bottles, trees), z stays as close to front as it can
  Xf along(V d, V front = {0, 0, 1}) const { V Y = norm(d), Z = front - Y * dot(front, Y); if (dot(Z, Z) < 1e-6f) Z = V{1, 0, 0} - Y * Y.x; Z = norm(Z); return *this * Xf{cross(Y, Z), Y, Z, {}}; }
  // z axis of the object looks at d (for people, cars, signs), y stays up
  Xf face(V d, V up = {0, 1, 0}) const { V Z = norm(d), X = cross(up, Z); X = dot(X, X) < 1e-8f ? V{1, 0, 0} : norm(X); return *this * Xf{X, cross(Z, X), Z, {}}; }
};
inline Xf at(float x, float y, float z) { return Xf{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {x, y, z}}; }
inline Xf at(V p) { return at(p.x, p.y, p.z); }
inline Xf mix(const Xf& a, const Xf& b, float t) { return {mix(a.x, b.x, t), mix(a.y, b.y, t), mix(a.z, b.z, t), mix(a.t, b.t, t)}; }

// ---------- eight numbers at once
#if defined(__AVX2__)
struct F8 { __m256 v; F8() {} F8(__m256 a) : v(a) {} explicit F8(float a) : v(_mm256_set1_ps(a)) {} static F8 load(const float* p) { return _mm256_loadu_ps(p); } void store(float* p) const { _mm256_storeu_ps(p, v); } };
inline F8 operator+(F8 a, F8 b) { return _mm256_add_ps(a.v, b.v); }
inline F8 operator-(F8 a, F8 b) { return _mm256_sub_ps(a.v, b.v); }
inline F8 operator*(F8 a, F8 b) { return _mm256_mul_ps(a.v, b.v); }
inline F8 min8(F8 a, F8 b) { return _mm256_min_ps(a.v, b.v); }
inline F8 max8(F8 a, F8 b) { return _mm256_max_ps(a.v, b.v); }
inline F8 abs8(F8 a) { return _mm256_andnot_ps(_mm256_set1_ps(-0.f), a.v); }
inline F8 div8(F8 a, F8 b) { return _mm256_div_ps(a.v, b.v); }
inline int le8(F8 a, F8 b) { return _mm256_movemask_ps(_mm256_cmp_ps(a.v, b.v, _CMP_LE_OQ)); }
#else
struct F8 { float v[8]; F8() {} explicit F8(float a) { for (float& x : v) x = a; } static F8 load(const float* p) { F8 r; memcpy(r.v, p, 32); return r; } void store(float* p) const { memcpy(p, v, 32); } };
#define HT_F8(name, expr) inline F8 name(F8 a, F8 b) { F8 r; for (int i = 0; i < 8; i++) r.v[i] = expr; return r; }
HT_F8(operator+, a.v[i] + b.v[i]) HT_F8(operator-, a.v[i] - b.v[i]) HT_F8(operator*, a.v[i] * b.v[i]) HT_F8(min8, a.v[i] < b.v[i] ? a.v[i] : b.v[i]) HT_F8(max8, a.v[i] > b.v[i] ? a.v[i] : b.v[i]) HT_F8(div8, a.v[i] / b.v[i])
inline F8 abs8(F8 a) { for (float& x : a.v) x = fabsf(x); return a; }
inline int le8(F8 a, F8 b) { int m = 0; for (int i = 0; i < 8; i++) m |= (a.v[i] <= b.v[i]) << i; return m; }
#endif
inline int lowBit(int m) { return __builtin_ctz((unsigned)m); }

struct Box3 { V lo{1e30f, 1e30f, 1e30f}, hi{-1e30f, -1e30f, -1e30f}; void add(V p) { lo = vmin(lo, p); hi = vmax(hi, p); } void add(const Box3& b) { lo = vmin(lo, b.lo); hi = vmax(hi, b.hi); } bool any() const { return hi.x >= lo.x; } V mid() const { return (lo + hi) * .5f; } float area() const { V d = hi - lo; return any() ? d.x * d.y + d.y * d.z + d.z * d.x : 0; } };

struct Tree {  // the boxes. Leaves carry the number that make() was given
  struct Node { float b[6][8]; uint32_t kid[8]; };  // kid: bit 31 = leaf, 0x7fffffff = nothing there
  static constexpr uint32_t LEAF = 0x80000000u, NONE = 0x7fffffffu;
  struct Ref { V lo; uint32_t id; V hi; uint32_t pad; };
  vector<Node> nodes; Box3 all;

  // leaf(ref range) gives the number to store; most = things per leaf
  template <class L> void make(vector<Ref>& r, int most, L leaf) {
    nodes.clear(); all = {}; for (auto& q : r) { all.lo = vmin(all.lo, q.lo); all.hi = vmax(all.hi, q.hi); } if (r.empty()) return;
    struct Job { uint32_t node, a, b; }; vector<Job> todo; nodes.push_back({}); todo.push_back({0, 0, (uint32_t)r.size()});
    const size_t big = std::max<size_t>(20000, r.size() / 48);
    vector<Job> later; while (!todo.empty()) { Job j = todo.back(); todo.pop_back(); if (j.b - j.a <= big && r.size() > 40000) { later.push_back(j); continue; } step(nodes, r, j.node, j.a, j.b, most, leaf, [&](uint32_t n, uint32_t a, uint32_t b) { todo.push_back({n, a, b}); }); }
    if (later.empty()) return;
    vector<vector<Node>> part(later.size()); rows((int)later.size(), [&](int i) { auto& P = part[i]; P.push_back({}); vector<Job> t{{0, later[i].a, later[i].b}}; while (!t.empty()) { Job j = t.back(); t.pop_back(); step(P, r, j.node, j.a, j.b, most, leaf, [&](uint32_t n, uint32_t a, uint32_t b) { t.push_back({n, a, b}); }); } }, 1);
    for (size_t i = 0; i < later.size(); i++) { const uint32_t base = (uint32_t)nodes.size() - 1; for (auto& n : part[i]) for (auto& k : n.kid) if (!(k & LEAF) && k != NONE) k += base; nodes[later[i].node] = part[i][0]; nodes.insert(nodes.end(), part[i].begin() + 1, part[i].end()); }
  }

  // Calls hit(leafNumber, tmax) for every leaf the ray may touch, the near ones first. hit may make tmax smaller; returning true stops
  template <class F> bool walk(V o, V d, float& tmax, F hit) const {
    if (nodes.empty()) return false;
    const float ix = fabsf(d.x) > 1e-18f ? 1 / d.x : (d.x < 0 ? -1e18f : 1e18f), iy = fabsf(d.y) > 1e-18f ? 1 / d.y : (d.y < 0 ? -1e18f : 1e18f), iz = fabsf(d.z) > 1e-18f ? 1 / d.z : (d.z < 0 ? -1e18f : 1e18f);
    const F8 ox(o.x), oy(o.y), oz(o.z), rx(ix), ry(iy), rz(iz), zero(0.f), grow(1.0000004f); const int nx = ix < 0 ? 3 : 0, ny = iy < 0 ? 4 : 1, nz = iz < 0 ? 5 : 2, fx = 3 - nx, fy = 5 - ny, fz = 7 - nz;
    struct Wait { uint32_t kid; float t; } stack[260]; int sp = 0; uint32_t at = 0;
    for (;;) {
      const Node& n = nodes[at];
      const F8 a = max8(max8((F8::load(n.b[nx]) - ox) * rx, (F8::load(n.b[ny]) - oy) * ry), max8((F8::load(n.b[nz]) - oz) * rz, zero));
      const F8 b = min8(min8((F8::load(n.b[fx]) - ox) * rx, (F8::load(n.b[fy]) - oy) * ry), min8((F8::load(n.b[fz]) - oz) * rz, F8(tmax))) * grow;
      int m = le8(a, b); float t[8]; 
      if (m) {
        if (!(m & (m - 1))) { stack[sp++] = {n.kid[lowBit(m)], 0}; }  // most of the time there is only one
        else { a.store(t); const int base = sp; while (m) { const int i = lowBit(m); m &= m - 1; const float ti = t[i]; int k = sp++; while (k > base && stack[k - 1].t < ti) { stack[k] = stack[k - 1]; k--; } stack[k] = {n.kid[i], ti}; } }
      }
      for (;;) { if (!sp) return false; const Wait w = stack[--sp]; if (w.t > tmax) continue; if (w.kid & LEAF) { if (hit(w.kid & ~LEAF, tmax)) return true; continue; } at = w.kid; break; }
    }
  }

 private:
  static float ax(V p, int k) { return k == 0 ? p.x : k == 1 ? p.y : p.z; }
  struct Part { uint32_t a, b; Box3 box; };
  static Box3 bound(const vector<Ref>& r, uint32_t a, uint32_t b) { Box3 x; for (uint32_t i = a; i < b; i++) { x.lo = vmin(x.lo, r[i].lo); x.hi = vmax(x.hi, r[i].hi); } return x; }
  static uint32_t split(vector<Ref>& r, uint32_t a, uint32_t b) {  // where a ray has the least work afterwards (surface area rule with bins)
    const uint32_t n = b - a; const int K = n < 32 ? 8 : 16; V lo{1e30f, 1e30f, 1e30f}, hi{-1e30f, -1e30f, -1e30f}; for (uint32_t i = a; i < b; i++) { V c = r[i].lo + r[i].hi; lo = vmin(lo, c); hi = vmax(hi, c); }
    float best = 1e30f; int bk = -1, bb = 0; float sc[3]; for (int k = 0; k < 3; k++) { float w = ax(hi, k) - ax(lo, k); sc[k] = w > 0 ? std::min(K * .9999f / w, 1e30f) : 0; }
    struct Bin { Box3 b; uint32_t n = 0; } bin[3][16]; auto which = [&](const Ref& q, int k) { int i = (int)((ax(q.lo, k) + ax(q.hi, k) - ax(lo, k)) * sc[k]); return i < 0 ? 0 : i >= K ? K - 1 : i; };
    for (uint32_t i = a; i < b; i++) for (int k = 0; k < 3; k++) if (sc[k] > 0) { Bin& q = bin[k][which(r[i], k)]; q.b.lo = vmin(q.b.lo, r[i].lo); q.b.hi = vmax(q.b.hi, r[i].hi); q.n++; }
    for (int k = 0; k < 3; k++) if (sc[k] > 0) { float R[16]; Bin s; for (int i = K - 1; i > 0; i--) { s.b.add(bin[k][i].b); s.n += bin[k][i].n; R[i] = s.n ? s.b.area() * ((s.n + 7) / 8) : 1e30f; } s = {}; for (int i = 0; i + 1 < K; i++) { s.b.add(bin[k][i].b); s.n += bin[k][i].n; float c = s.n ? s.b.area() * ((s.n + 7) / 8) + R[i + 1] : 1e30f; if (c < best) { best = c; bk = k; bb = i; } } }
    if (bk < 0) return a + n / 2;
    uint32_t m = (uint32_t)(std::partition(r.begin() + a, r.begin() + b, [&](const Ref& q) { return which(q, bk) <= bb; }) - r.begin()); return m > a && m < b ? m : a + n / 2;
  }
  template <class L, class Q> static void step(vector<Node>& N, vector<Ref>& r, uint32_t node, uint32_t a, uint32_t b, int most, L& leaf, Q push) {
    Part p[8]; int n = 1; p[0] = {a, b, bound(r, a, b)};
    while (n < 8) { int w = -1; float big = -1; for (int i = 0; i < n; i++) if ((int)(p[i].b - p[i].a) > most) { float s = p[i].box.area() + 1e-30f; if (s > big) { big = s; w = i; } } if (w < 0) break; uint32_t m = split(r, p[w].a, p[w].b); p[n] = {m, p[w].b, bound(r, m, p[w].b)}; p[w] = {p[w].a, m, bound(r, p[w].a, m)}; n++; }
    uint32_t kids[8]; for (int i = 0; i < 8; i++) { kids[i] = NONE; if (i < n) { if ((int)(p[i].b - p[i].a) <= most) kids[i] = leaf(&r[p[i].a], (int)(p[i].b - p[i].a), p[i].a) | LEAF; else { kids[i] = (uint32_t)N.size(); N.push_back({}); push(kids[i], p[i].a, p[i].b); } } }
    Node& q = N[node]; for (int i = 0; i < 8; i++) { V l = i < n ? p[i].box.lo : V{1e30f, 1e30f, 1e30f}, h = i < n ? p[i].box.hi : V{-1e30f, -1e30f, -1e30f}; if (i >= n) { l = {1e30f, 1e30f, 1e30f}; h = l; } q.b[0][i] = l.x; q.b[1][i] = l.y; q.b[2][i] = l.z; q.b[3][i] = h.x; q.b[4][i] = h.y; q.b[5][i] = h.z; q.kid[i] = kids[i]; }
  }
};

struct TriHit { float t = 1e30f, u = 0, v = 0; uint32_t tri = 0; };  // u, v = share of corner 2 and corner 3
struct TriTree {  // triangles of one mesh
  struct Pack { float p[9][8]; uint32_t id[8]; }; Tree tree; vector<Pack> packs;
  void build(const vector<V>& P, const vector<uint32_t>& T) {
    vector<Tree::Ref> r; r.reserve(T.size() / 3); for (size_t i = 0; i + 2 < T.size(); i += 3) { V a = P[T[i]], b = P[T[i + 1]], c = P[T[i + 2]], n = cross(b - a, c - a); if (n.x == 0 && n.y == 0 && n.z == 0) continue; r.push_back({vmin(a, vmin(b, c)), (uint32_t)(i / 3), vmax(a, vmax(b, c)), 0}); }
    // leaves are numbered by where they start, then packed close together
    tree.make(r, 8, [](const Tree::Ref*, int, uint32_t a) { return a; }); vector<uint32_t*> ls; for (auto& n : tree.nodes) for (auto& k : n.kid) if (k & Tree::LEAF) ls.push_back(&k);
    vector<std::pair<uint32_t, uint32_t*>> s; s.reserve(ls.size()); for (auto* k : ls) s.push_back({*k & ~Tree::LEAF, k}); std::sort(s.begin(), s.end()); packs.assign(s.size(), {});
    for (size_t i = 0; i < s.size(); i++) { uint32_t a = s[i].first, b = i + 1 < s.size() ? s[i + 1].first : (uint32_t)r.size(); Pack& q = packs[i]; for (int k = 0; k < 8; k++) { V v[3]; uint32_t id = 0; if (a + k < b) { id = r[a + k].id; for (int c = 0; c < 3; c++) v[c] = P[T[(size_t)id * 3 + c]]; } else v[0] = v[1] = v[2] = {0, 0, 0}; for (int c = 0; c < 3; c++) { q.p[c * 3][k] = v[c].x; q.p[c * 3 + 1][k] = v[c].y; q.p[c * 3 + 2][k] = v[c].z; } q.id[k] = id; } *s[i].second = (uint32_t)i | Tree::LEAF; }
  }
  // seen(tri, u, v): false = this triangle does not count (a hole in a leaf picture). any: stop at the first one
  template <class Q> bool trace(V o, V d, float& tmax, TriHit& h, bool any, Q seen) const {
    const F8 dx(d.x), dy(d.y), dz(d.z), ox(o.x), oy(o.y), oz(o.z), zero(0.f), two(2.f), eps(1.2e-7f); bool found = false;
    tree.walk(o, d, tmax, [&](uint32_t leaf, float& best) {
      const Pack& pk = packs[leaf]; const F8 ax = F8::load(pk.p[0]) - ox, ay = F8::load(pk.p[1]) - oy, az = F8::load(pk.p[2]) - oz, bx = F8::load(pk.p[3]) - ox, by = F8::load(pk.p[4]) - oy, bz = F8::load(pk.p[5]) - oz, cx = F8::load(pk.p[6]) - ox, cy = F8::load(pk.p[7]) - oy, cz = F8::load(pk.p[8]) - oz;
      const F8 e0x = cx - ax, e0y = cy - ay, e0z = cz - az, e1x = ax - bx, e1y = ay - by, e1z = az - bz, e2x = bx - cx, e2y = by - cy, e2z = bz - cz;
      auto side = [&](F8 ex, F8 ey, F8 ez, F8 sx, F8 sy, F8 sz) { return (ey * sz - ez * sy) * dx + (ez * sx - ex * sz) * dy + (ex * sy - ey * sx) * dz; };
      const F8 U = side(e0x, e0y, e0z, cx + ax, cy + ay, cz + az), W = side(e1x, e1y, e1z, ax + bx, ay + by, az + bz), Z = side(e2x, e2y, e2z, bx + cx, by + cy, bz + cz), S = U + W + Z, E = abs8(S) * eps;
      int m = le8(zero - E, min8(U, min8(W, Z))) | le8(max8(U, max8(W, Z)), E); if (!m) return false;
      const F8 nx = e0y * e1z - e0z * e1y, ny = e0z * e1x - e0x * e1z, nz = e0x * e1y - e0y * e1x, den = nx * dx + ny * dy + nz * dz, num = ax * nx + ay * ny + az * nz, ad = abs8(den); m &= le8(F8(1e-37f), ad); if (!m) return false;
      const F8 t = div8(num, den); m &= le8(F8(1e-9f), t) & le8(t, F8(best)); if (!m) return false;
      float tt[8], uu[8], vv[8], ss[8]; t.store(tt); U.store(uu); W.store(vv); S.store(ss);
      while (m) { const int i = lowBit(m); m &= m - 1; if (!(tt[i] < best)) continue; const float k = ss[i] != 0 ? 1 / ss[i] : 0, u = uu[i] * k, v = vv[i] * k; if (!seen(pk.id[i], u, v)) continue; best = tt[i]; h = {tt[i], u, v, pk.id[i]}; found = true; if (any) return true; }
      return false;
    });
    return found;
  }
};
}  // namespace ht
