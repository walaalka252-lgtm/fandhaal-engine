// trace.hpp - follows light through the scene (path tracing): bounced light, soft shadows, glass, skin, fog, depth of field, movement blur.
#pragma once
#include "sky.hpp"
namespace ht {

// ---------- well-spread random numbers (Sobol, Owen scrambled), arranged so that the leftover noise is fine and even like film grain
struct Sampler {
  uint32_t index = 0, seed = 0; int dim = 0;
  static uint32_t flip(uint32_t x) { x = __builtin_bswap32(x); x = (x & 0x0f0f0f0fu) << 4 | (x >> 4 & 0x0f0f0f0fu); x = (x & 0x33333333u) << 2 | (x >> 2 & 0x33333333u); return (x & 0x55555555u) << 1 | (x >> 1 & 0x55555555u); }
  static uint32_t lk(uint32_t x, uint32_t s) { x += s; x ^= x * 0x6c50b47cu; x ^= x * 0xb82f1e52u; x ^= x * 0xc7afe638u; x ^= x * 0x8d22f6e6u; return x; }
  struct Table { uint32_t t[4][256]; Table() { uint32_t v[32]; v[0] = 1u << 31; for (int i = 1; i < 32; i++) v[i] = v[i - 1] ^ (v[i - 1] >> 1); for (int b = 0; b < 4; b++) for (int i = 0; i < 256; i++) { uint32_t r = 0; for (int k = 0; k < 8; k++) if (i >> k & 1) r ^= v[b * 8 + k]; t[b][i] = r; } } };
  V2 two() {
    const uint32_t h = hashu(seed + 0x9e3779b9u * (uint32_t)++dim); if (dim > 14) { uint32_t a = hashu(h ^ index * 0x2C1B3C6Du), b = hashu(a + 0x85EBCA77u); return {(a >> 8) * (1 / 16777216.f), (b >> 8) * (1 / 16777216.f)}; }
    static const Table T; const uint32_t ir = lk(flip(index), h), i = flip(ir); uint32_t y = T.t[0][i & 255] ^ T.t[1][i >> 8 & 255] ^ T.t[2][i >> 16 & 255] ^ T.t[3][i >> 24];
    const uint32_t a = flip(lk(i, h * 0x297A2D39u + 1)), b = flip(lk(flip(y), h * 0x85EBCA77u + 2)); return {(a >> 8) * (1 / 16777216.f), (b >> 8) * (1 / 16777216.f)};
  }
  float keep = 0; bool has = false; float one() { if (has) { has = false; return keep; } V2 u = two(); keep = u.y; has = true; return u.x; }
};
inline uint32_t morton(uint32_t x, uint32_t y) { auto s = [](uint32_t v) { v &= 0xffff; v = (v | v << 8) & 0x00ff00ffu; v = (v | v << 4) & 0x0f0f0f0fu; v = (v | v << 2) & 0x33333333u; return (v | v << 1) & 0x55555555u; }; return s(x) | s(y) << 1; }
inline bool good(float x) { uint32_t u; memcpy(&u, &x, 4); return (u & 0x7f800000u) != 0x7f800000u; }
inline bool good(V c) { return good(c.x) && good(c.y) && good(c.z); }
inline void frameOf(V n, V& a, V& b) { float s = n.z >= 0 ? 1.f : -1.f, k = -1 / (s + n.z), m = n.x * n.y * k; a = {1 + s * n.x * n.x * k, s * m, -s * n.x}; b = {m, s + n.y * n.y * k, -n.y}; }
inline V cosUp(V n, V2 u) { V a, b; frameOf(n, a, b); float r = sqrtf(u.x), f = TAU * u.y; return norm(a * (r * cosf(f)) + b * (r * sinf(f)) + n * sqrtf(std::max(0.f, 1 - u.x))); }
inline V expv(V a) { return {expf(-a.x), expf(-a.y), expf(-a.z)}; }
inline float sq(float x) { return x * x; }
inline float mis(float a, float b) { a *= a; b *= b; return a / std::max(1e-30f, a + b); }

// ---------- how a surface sends light on
inline float ggxD(float nh, float a) { float a2 = a * a, k = nh * nh * (a2 - 1) + 1; return a2 / std::max(1e-20f, PI * k * k); }
inline float smithL(float c, float a) { return .5f * (sqrtf(1 + a * a * (1 / std::max(1e-6f, c * c) - 1)) - 1); }
inline float p5(float c) { c = 1 - clamp(c); float q = c * c; return q * q * c; }
inline float fresnel(float c, float eta) { float s = eta * eta * (1 - c * c); if (s >= 1) return 1; float t = sqrtf(1 - s), a = (eta * c - t) / (eta * c + t), b = (c - eta * t) / (c + eta * t); return .5f * (a * a + b * b); }  // eta = outside / inside
struct Bsdf {
  Surface s; V v, n, ng; float a = .1f, ac = .01f, nv = 1; V F0, dif, thru; float wd = 0, ws = 0, wc = 0, wt = 0, Fc0 = 0, ms = 1; bool skin = false;
  void set(const Surface& q, V V_, V N, V G) {
    s = q; v = V_; n = N; ng = G; nv = std::max(.02f, dot(n, v)); a = std::max(.0012f, s.rough * s.rough); ac = std::max(.0006f, s.coatRough * s.coatRough); float f = sq((s.ior - 1) / (s.ior + 1)) * s.shine; s.color = vmin(vmax(s.color, {}), V{.97f, .97f, .97f}); F0 = mix(V{f, f, f}, s.color, s.metal);
    if (s.film > 0) { float c = sqrtf(1 - (1 - nv * nv) / 1.96f), p = 4 * PI * 1.4f * s.film * c; V k{.5f - .5f * cosf(p / 640), .5f - .5f * cosf(p / 540), .5f - .5f * cosf(p / 455)}; F0 = mix(F0, V{.03f, .03f, .03f} + k * .34f, s.metal > .5f ? .6f : 1); }
    V Fv = F0 + (V{1, 1, 1} - F0) * (p5(nv) * (1 - .75f * s.rough)); float base = (1 - s.metal) * (1 - s.glass); dif = s.color * (base * (1 - .5f * (f + p5(nv) * .5f))); thru = dif * s.through; dif = dif * (1 - s.through);
    Fc0 = s.coat * (.04f + .96f * p5(nv)); ms = 1 + lum(F0) * s.rough * s.rough * .9f * s.metal; wd = lum(dif); wt = lum(thru); ws = lum(Fv); wc = Fc0; if (s.sheen > 0) wd += .05f * s.sheen; float t = wd + wt + ws + wc; if (t <= 0) { wd = 1; t = 1; } t = 1 / t; wd *= t; wt *= t; ws *= t; wc *= t;
  }
  V spec(V l, float al, V F, float& pdf) const { V h = norm(v + l); float nl = dot(n, l), nh = clamp(dot(n, h)), D = ggxD(nh, al), Lv = smithL(nv, al), Ll = smithL(nl, al); pdf = D / ((1 + Lv) * 4 * nv); return F * (D / ((1 + Lv + Ll) * 4 * nv)); }  // already times the cosine
  // light that goes from direction l to the eye, times the cosine. pdf = how likely pick() chooses l
  V eval(V l, float& pdf, bool noSkin = false) const {
    pdf = 0; const float nl = dot(n, l), gl = dot(ng, l); V o; if (gl * dot(ng, v) < 0 || nl <= 0) { if (gl * dot(ng, v) < 0) { float c = fabsf(nl); pdf = wt * c / PI; return thru * (c / PI); } return o; }
    const V h = norm(v + l); const float vh = clamp(dot(v, h)); float under = 1; if (s.coat > 0) { float p; float F = s.coat * (.04f + .96f * p5(vh)); o = spec(l, ac, {F, F, F}, p); pdf += wc * p; under = (1 - Fc0) * (1 - s.coat * (.04f + .96f * p5(nl))); }
    if (ws > 0) { float p; V F = F0 + (V{1, 1, 1} - F0) * (p5(vh) * std::min(1.f, 25 * maxOf(F0))); o = o + spec(l, a, F, p) * (under * ms); pdf += ws * p; }
    if (!noSkin) o = o + dif * (under * nl / PI); pdf += wd * nl / PI;
    if (s.sheen > 0) { float nh = clamp(dot(n, h)), sn = sqrtf(std::max(0.f, 1 - nh * nh)), D = (2 + 2.6f) * powf(std::max(1e-4f, sn), 2.6f) / TAU; o = o + s.sheenColor * (s.sheen * D * nl / (4 * (nl + nv - nl * nv)) * .55f); }
    return o;
  }
  static V facet(V v, V n, float al, V2 u) {  // a tiny mirror that is seen from v (Heitz 2018)
    V x, y; frameOf(n, x, y); V w = norm(V{al * dot(v, x), al * dot(v, y), std::max(1e-4f, dot(v, n))}); float ll = w.x * w.x + w.y * w.y; V t1 = ll > 1e-12f ? V{-w.y, w.x, 0} * (1 / sqrtf(ll)) : V{1, 0, 0}, t2 = cross(w, t1); float r = sqrtf(u.x), f = TAU * u.y, a1 = r * cosf(f), a2 = r * sinf(f), s = .5f * (1 + w.z); a2 = (1 - s) * sqrtf(std::max(0.f, 1 - a1 * a1)) + s * a2; V h = t1 * a1 + t2 * a2 + w * sqrtf(std::max(0.f, 1 - a1 * a1 - a2 * a2)); h = norm(V{al * h.x, al * h.y, std::max(1e-6f, h.z)}); return norm(x * h.x + y * h.y + n * h.z);
  }
  // picks the next direction. kind: 0 matt, 1 shiny, 2 through
  V pick(float w, V2 u, int& kind) const { if (w < wd) { kind = 0; return cosUp(n, u); } w -= wd; if (w < wt) { kind = 2; return cosUp(-n, u); } w -= wt; kind = 1; V h = facet(v, n, w < wc ? ac : a, u); V l = h * (2 * dot(v, h)) - v; if (dot(l, ng) <= 0) l = norm(l - ng * (2 * dot(l, ng)) + ng * 1e-3f); return norm(l); }
};

struct Where { float t = 0; int item = -1; TriHit h; Xf x, ix; };
struct Window { V c, x, y; };  // an opening that lets the sky in: helps the engine to find the light

struct World {
  vector<Item> items; vector<Lamp> lamps; vector<Window> windows; Sky sky; Fog air; float metre = 1, time = 0, frameLen = 1 / 24.f; const SkyMap* sm = nullptr;
  int bounces = 3; float white = 1, faint = 1; bool clay = false; float far = 2000;  // white: the light that becomes white in the picture. faint: very weak light under a share of this is sampled less
  Tree top; struct Tri { V a, b, c; float cdf; }; struct Glow { vector<Tri> t; float total = 0; vector<float> pick; }; vector<Glow> glows;  // glowing meshes as lamps
  struct Node { V lo, hi; float power = 0; int kid = -1, parent = -1, lamp = -1; }; vector<Node> nodes; vector<int> leafOf; bool wantSky = false;

  // ---------- get ready for one picture
  void commit() {
    vector<const Mesh*> need; for (auto& i : items) if (!i.mesh->built) need.push_back(i.mesh); std::sort(need.begin(), need.end()); need.erase(std::unique(need.begin(), need.end()), need.end()); if (need.size() > 6) rows((int)need.size(), [&](int k) { need[k]->ready(); }, 1); else for (auto* m : need) m->ready();
    vector<Tree::Ref> r; Box3 all; for (size_t k = 0; k < items.size(); k++) { Item& i = items[k]; if (i.mesh->T.empty()) continue; i.inv = i.now.inverse(); i.invLater = i.later.inverse(); i.scale = i.now.scale(); Box3 b; for (int c = 0; c < 8; c++) { V p{c & 1 ? i.mesh->hi.x : i.mesh->lo.x, c & 2 ? i.mesh->hi.y : i.mesh->lo.y, c & 4 ? i.mesh->hi.z : i.mesh->lo.z}; b.add(i.now.point(p)); if (i.moving) b.add(i.later.point(p)); } V e = (vabs(b.lo) + vabs(b.hi)) * 1e-6f + V{1e-7f, 1e-7f, 1e-7f}; b.lo = b.lo - e; b.hi = b.hi + e; i.lo = b.lo; i.hi = b.hi; if (i.lamp < 0) all.add(b); r.push_back({b.lo, (uint32_t)k, b.hi, 0});
      i.opaque = true; i.holes = false; i.glows = false; const int np = i.mats.empty() && i.own ? (int)i.own->parts.size() : (int)i.mats.size(); for (int p = 0; p < np; p++) { const Mat& m = i.mat(p); if (m.clear()) i.opaque = false; if (m.cut >= 0) i.holes = true; if (m.lampLike()) i.glows = true; } }
    top.make(r, 1, [](const Tree::Ref* q, int, uint32_t) { return q->id; }); (void)all;
    // glowing meshes become lamps, if they are not too fine
    glows.clear(); const size_t nl = lamps.size(); for (size_t k = 0; k < items.size(); k++) { Item& i = items[k]; if (!i.glows || i.lamp >= 0 || i.mesh->T.size() / 3 > 60000) continue; Glow g; for (size_t t = 0; t < i.mesh->triPart.size(); t++) { const Mat& m = i.mat(i.mesh->triPart[t]); if (!m.lampLike()) continue; Tri q; q.a = i.now.point(i.mesh->P[i.mesh->T[t * 3]]); q.b = i.now.point(i.mesh->P[i.mesh->T[t * 3 + 1]]); q.c = i.now.point(i.mesh->P[i.mesh->T[t * 3 + 2]]); float L = lum(m.glow * i.tint), A = .5f * len(cross(q.b - q.a, q.c - q.a)); if (A <= 0 || L <= 0) continue; g.total += A * L; q.cdf = g.total; g.t.push_back(q); } if (g.t.empty()) continue;
      if (g.t.size() > 20000) continue; Lamp l; l.kind = Lamp::Shape; l.item = (int)k; Box3 b; for (auto& t : g.t) { b.add(t.a); b.add(t.b); b.add(t.c); } l.pos = b.mid(); l.r = .5f * len(b.hi - b.lo); float p = g.total / PI; l.power = {p, p, p}; l.x = b.lo; l.y = b.hi; i.lamp = (int)lamps.size(); l.w = (float)glows.size(); glows.push_back(std::move(g)); lamps.push_back(l); } (void)nl;
    // an average of every surface, for bounced light: nobody sees the grain of the wood in it
    rows((int)items.size(), [&](int k) { Item& i = items[k]; i.rough.clear(); if (i.mesh->T.empty() || i.lamp >= 0) return; const int np = i.mats.empty() && i.own ? (int)i.own->parts.size() : (int)i.mats.size(); bool any = false; for (int p = 0; p < np; p++) { const Mat& m = i.mat(p); any = any || m.vary || m.pic || m.roughPic; } if (!any || np > 64) return;
      vector<Surface> sum(np); vector<int> n(np, 0); const int tris = (int)i.mesh->T.size() / 3, tries = 10 + 6 * std::min(np, 12); for (auto& s : sum) { s.color = {}; s.metal = s.rough = s.coat = s.coatRough = s.glass = s.through = s.skin = s.sheen = 0; s.glow = {}; }
      for (int q = 0; q < tries; q++) { Where w; w.item = k; w.h.tri = (uint32_t)std::min(tris - 1, (int)(rnd(q, 3, 1) * tris)); w.h.u = rnd(q, 3, 2) * .5f; w.h.v = rnd(q, 3, 3) * .5f; w.t = 1; w.x = i.now; w.ix = i.inv; const int part = std::min(np - 1, i.mesh->triPart[w.h.tri]); const uint32_t* t = &i.mesh->T[(size_t)w.h.tri * 3]; V dn = -i.now.normal(norm(cross(i.mesh->P[t[1]] - i.mesh->P[t[0]], i.mesh->P[t[2]] - i.mesh->P[t[0]]) + V{0, 1e-20f, 0})); Spot s; surface(w, dn, .02f * metre, false, q * 7919u + 1, 0, s); Surface& a = sum[part]; const Surface& b = s.s; V hc = s.h.color; a.color = a.color + V{b.color.x / std::max(.02f, hc.x), b.color.y / std::max(.02f, hc.y), b.color.z / std::max(.02f, hc.z)}; a.metal += b.metal; a.rough += b.rough; a.coat += b.coat; a.coatRough += b.coatRough; a.glass += b.glass; a.through += b.through; a.sheen += b.sheen; a.glow = a.glow + b.glow; n[part]++; }
      i.rough.resize(np); for (int p = 0; p < np; p++) { Surface s = (const Surface&)i.mat(p); if (n[p]) { const float f = 1.f / n[p]; const Surface& a = sum[p]; s.color = a.color * f; s.metal = a.metal * f; s.rough = a.rough * f; s.coat = a.coat * f; s.coatRough = a.coatRough * f; s.glass = a.glass * f; s.through = a.through * f; s.sheen = a.sheen * f; s.glow = a.glow * f; } s.skin = 0; i.rough[p] = s; } }, 8);
    // a tree of lamps, so that a street with a thousand bulbs stays quick
    nodes.clear(); leafOf.assign(lamps.size(), -1); vector<int> id; for (size_t i = 0; i < lamps.size(); i++) if (lum(lamps[i].power) > 0) id.push_back((int)i); if (!id.empty()) { nodes.push_back({}); grow(id, 0, (int)id.size(), 0); }
    wantSky = sm && !sm->dark && (sm->peaky || !windows.empty());
  }
  void grow(vector<int>& id, int a, int b, int at) {
    Box3 x; float p = 0; for (int i = a; i < b; i++) { const Lamp& l = lamps[id[i]]; if (l.kind == Lamp::Shape) { x.add(l.x); x.add(l.y); } else { x.add(l.pos - V{l.r, l.r, l.r}); x.add(l.pos + V{l.r, l.r, l.r}); } p += lum(l.power); } nodes[at].lo = x.lo; nodes[at].hi = x.hi; nodes[at].power = p;
    if (b - a == 1) { nodes[at].lamp = id[a]; leafOf[id[a]] = at; return; } Box3 c; for (int i = a; i < b; i++) c.add(lamps[id[i]].pos); V d = c.hi - c.lo; int k = d.x > d.y ? (d.x > d.z ? 0 : 2) : (d.y > d.z ? 1 : 2); auto ax = [&](int i) { V q = lamps[i].pos; return k == 0 ? q.x : k == 1 ? q.y : q.z; }; int m = (a + b) / 2; std::nth_element(id.begin() + a, id.begin() + m, id.begin() + b, [&](int i, int j) { float x1 = ax(i), x2 = ax(j); return x1 < x2 || (x1 == x2 && i < j); });
    int k1 = (int)nodes.size(); nodes.push_back({}); nodes.push_back({}); nodes[at].kid = k1; nodes[k1].parent = nodes[k1 + 1].parent = at; grow(id, a, m, k1); grow(id, m, b, k1 + 1);
  }

  // ---------- rays
  static Xf inverseAt(const Item& i, float tm) { return i.moving ? mix(i.now, i.later, tm).inverse() : i.inv; }
  bool holeAt(const Item& it, uint32_t tri, float u, float v) const { const Mat& m = it.mat(it.mesh->triPart[tri]); if (m.cut < 0 || !m.pic) return false; const uint32_t* q = &it.mesh->T[(size_t)tri * 3]; V2 uv = it.mesh->UV[q[0]] * (1 - u - v) + it.mesh->UV[q[1]] * u + it.mesh->UV[q[2]] * v; float al; m.pic->at(uv, &al); return al < m.cut; }
  bool traceItem(int k, V o, V d, float& tmax, float tm, Where& w) const { const Item& it = items[k]; Xf ix = inverseAt(it, tm); TriHit h; bool f = it.holes ? it.mesh->tree.trace(ix.point(o), ix.dir(d), tmax, h, false, [&](uint32_t t, float u, float v) { return !holeAt(it, t, u, v); }) : it.mesh->tree.trace(ix.point(o), ix.dir(d), tmax, h, false, [](uint32_t, float, float) { return true; }); if (f) { w.t = h.t; w.item = k; w.h = h; w.ix = ix; } return f; }
  bool trace(V o, V d, float tmax, float tm, int mask, Where& w) const { w.item = -1; top.walk(o, d, tmax, [&](uint32_t k, float& best) { if (items[k].mask & mask) traceItem((int)k, o, d, best, tm, w); return false; }); if (w.item < 0) return false; const Item& it = items[w.item]; w.x = it.moving ? mix(it.now, it.later, tm) : it.now; return true; }
  // how much light gets through between two points: 0 behind a wall, coloured behind glass
  V shadow(V o, V d, float tmax, float tm) const {
    V T{1, 1, 1}; bool shut = top.walk(o, d, tmax, [&](uint32_t k, float& best) { const Item& it = items[k]; if (!(it.mask & Item::Shadow)) return false; Xf ix = inverseAt(it, tm); V O = ix.point(o), D = ix.dir(d); TriHit h; float b2 = best;
      if (it.opaque || clay) return it.mesh->tree.trace(O, D, b2, h, true, [](uint32_t, float, float) { return true; });
      return it.mesh->tree.trace(O, D, b2, h, true, [&](uint32_t t, float u, float v) { const Mat& m = it.mat(it.mesh->triPart[t]); if (m.cut >= 0 && holeAt(it, t, u, v)) return false; if (m.glass <= 0) return true; const uint32_t* q = &it.mesh->T[(size_t)t * 3]; V n = it.mesh->N[q[0]] * (1 - u - v) + it.mesh->N[q[1]] * u + it.mesh->N[q[2]] * v; float c = fabsf(dot(norm(n), norm(D))), F = .04f + .96f * p5(c); if (m.thin) F = 2 * F / (1 + F); T = T * mix(V{1, 1, 1}, m.tint, m.thin ? 1 : .4f) * ((1 - F) * m.glass * (m.thin ? 1 : .62f + .38f * c)); return maxOf(T) < .003f; }); });
    return shut ? V{} : T;
  }
  static float probe(const void* w, V o, V d, float far, uint32_t inside) { const World& W = *(const World*)w; if (inside) { Where h; float t = far; return W.traceItem((int)inside - 1, o, d, t, 0, h) ? 1 - h.t / far : 0; } float hit = 0; float t = far; W.top.walk(o, d, t, [&](uint32_t k, float& best) { if (!(W.items[k].mask & Item::Shadow)) return false; Where h; if (W.traceItem((int)k, o, d, best, 0, h)) hit = 1 - h.t / far; return false; }); return hit; }

  // ---------- lamps: choosing one
  float worth(int n, V p, V nrm, bool surf) const {
    const Node& q = nodes[n]; V c = (q.lo + q.hi) * .5f, e = c - p; float r2 = .25f * dot(q.hi - q.lo, q.hi - q.lo), d2 = std::max(dot(e, e), std::max(r2, 1e-8f)); float k = 1;
    if (surf) { float d = sqrtf(std::max(1e-12f, dot(e, e))), ct = dot(nrm, e) / d, su = std::min(1.f, sqrtf(r2) / d), cu = sqrtf(1 - su * su), st = sqrtf(std::max(0.f, 1 - ct * ct)); k = ct >= cu ? 1 : ct * cu + st * su; if (su >= .999f) k = 1; if (k <= 0) return 0; k = k * .97f + .03f; }
    if (q.lamp >= 0) { const Lamp& l = lamps[q.lamp]; if (l.kind == Lamp::Spot) { float ca = -dot(l.dir, e) / sqrtf(std::max(1e-12f, dot(e, e))); if (ca < l.cosOut - .02f - l.r / sqrtf(d2)) return 0; k *= .05f + .95f * smooth(l.cosOut - .02f, l.cosIn, ca); } else if (l.kind == Lamp::Panel) { float ca = -dot(l.dir, e) + l.r * .5f; if (ca <= 0) return 0; k *= .1f + .9f * clamp(ca / sqrtf(d2)); } }
    return q.power * k / d2;
  }
  int pickLamp(V p, V n, bool surf, float u, float& pr) const { if (nodes.empty()) return -1; int at = 0; pr = 1; while (nodes[at].lamp < 0) { float a = worth(nodes[at].kid, p, n, surf), b = worth(nodes[at].kid + 1, p, n, surf); if (a + b <= 0) return -1; float q = a / (a + b); if (u < q) { u = u / q; pr *= q; at = nodes[at].kid; } else { u = (u - q) / std::max(1e-9f, 1 - q); pr *= 1 - q; at = nodes[at].kid + 1; } u = std::min(u, .9999999f); } return nodes[at].lamp; }
  float lampChance(int lamp, V p, V n, bool surf) const { int at = leafOf[lamp]; if (at < 0) return 0; float pr = 1; while (nodes[at].parent >= 0) { int up = nodes[at].parent; float a = worth(nodes[up].kid, p, n, surf), b = worth(nodes[up].kid + 1, p, n, surf); if (a + b <= 0) return 0; pr *= (at == nodes[up].kid ? a : b) / (a + b); at = up; } return pr; }
  // light of a lamp in one direction (radiance), seen from a point: pattern, cone, barn doors
  V glowOf(const Lamp& l, V to) const {  // to = direction from the lamp to the point
    if (l.kind == Lamp::Bulb) return l.power * (1 / (PI * l.r * l.r)); if (l.kind == Lamp::Panel) return dot(to, l.dir) > 0 ? l.power * (1 / (l.w * l.h)) : V{};
    if (l.kind == Lamp::Spot) { float c = dot(to, l.dir); if (c <= l.cosOut) return {}; float k = smooth(l.cosOut, l.cosIn, c), X = dot(to, l.x) / c / l.tanOut, Y = dot(to, l.y) / c / l.tanOut; if (l.doors[0] < 8) k *= smooth(-l.doors[0] - .06f, -l.doors[0] + .06f, X) * smooth(l.doors[1] + .06f, l.doors[1] - .06f, X) * smooth(l.doors[2] + .06f, l.doors[2] - .06f, Y) * smooth(-l.doors[3] - .06f, -l.doors[3] + .06f, Y); if (l.gobo && k > 0) k *= l.gobo(X, Y); return l.power * (k / (PI * l.r * l.r * std::max(.05f, c))); }
    return {};
  }
  struct Ray2 { V l; float dist = 0, pdf = 0; V E; };  // direction to the lamp, distance, chance per solid angle, light / pdf
  bool sampleLamp(int i, V p, V2 u, Ray2& r) const {
    const Lamp& l = lamps[i];
    if (l.kind == Lamp::Bulb) { V e = l.pos - p; float d2 = dot(e, e), s2 = l.r * l.r / d2; if (s2 >= .998f) return false; float d = sqrtf(d2), cm = s2 < 1e-4f ? 1 - .5f * s2 : sqrtf(1 - s2), om = s2 < 1e-4f ? .5f * s2 : 1 - cm, c = 1 - u.x * om, s = sqrtf(std::max(0.f, 1 - c * c)); V z = e * (1 / d), a, b; frameOf(z, a, b); r.l = norm(a * (s * cosf(TAU * u.y)) + b * (s * sinf(TAU * u.y)) + z * c); r.dist = d - l.r; r.pdf = 1 / (TAU * om); r.E = glowOf(l, -r.l) * (1 / r.pdf); return true; }
    if (l.kind == Lamp::Shape) { const Glow& g = glows[(int)l.w]; float w = u.x * g.total; size_t k = std::lower_bound(g.t.begin(), g.t.end(), w, [](const Tri& t, float x) { return t.cdf < x; }) - g.t.begin(); if (k >= g.t.size()) k = g.t.size() - 1; const Tri& t = g.t[k]; float c0 = k ? g.t[k - 1].cdf : 0, f = clamp((w - c0) / std::max(1e-12f, t.cdf - c0)), s = sqrtf(f); V q = t.a * (1 - s) + t.b * (s * (1 - u.y)) + t.c * (s * u.y); V n = cross(t.b - t.a, t.c - t.a); float A2 = len(n), L = (t.cdf - c0) / (.5f * A2); V e = q - p; float d2 = dot(e, e), d = sqrtf(d2); if (d < 1e-7f) return false; r.l = e * (1 / d); float c = fabsf(dot(n, r.l)) / A2; if (c < 1e-5f) return false; r.dist = d; r.pdf = (L / g.total) * d2 / c; const Item& it = items[l.item]; (void)it; r.E = V{1, 1, 1} * (-1 / r.pdf); return true; }  // E < 0: colour comes from the material
    V q, n = l.dir; float A; if (l.kind == Lamp::Panel) { q = l.pos + l.x * ((u.x - .5f) * l.w) + l.y * ((u.y - .5f) * l.h); A = l.w * l.h; } else { float s = l.r * sqrtf(u.x); q = l.pos + l.x * (s * cosf(TAU * u.y)) + l.y * (s * sinf(TAU * u.y)); A = PI * l.r * l.r; }
    V e = q - p; float d2 = dot(e, e), d = sqrtf(d2); if (d < 1e-7f) return false; r.l = e * (1 / d); float c = -dot(n, r.l); if (c < 1e-5f) return false; r.dist = d; r.pdf = d2 / (A * c); r.E = glowOf(l, -r.l) * (1 / r.pdf); return maxOf(r.E) > 0;
  }
  float lampPdf(int i, V p, V d, float dist, V n, float triShare) const { const Lamp& l = lamps[i]; if (l.kind == Lamp::Bulb) { V e = l.pos - p; float s2 = std::min(.999f, l.r * l.r / dot(e, e)), om = s2 < 1e-4f ? .5f * s2 : 1 - sqrtf(1 - s2); return 1 / (TAU * om); } float c = std::max(1e-5f, fabsf(dot(n, d))); if (l.kind == Lamp::Shape) return triShare * dist * dist / c; float A = l.kind == Lamp::Panel ? l.w * l.h : PI * l.r * l.r; return dist * dist / (A * c); }

  // ---------- what the surface is like where a ray lands
  struct Spot { Hit h; Surface s; const Mat* m = nullptr; const Item* it = nullptr; V p, n, ng, up; float eps = 0; bool enter = true; V lit; };
  void surface(const Where& w, V d, float foot, bool first, uint32_t dice, float tm, Spot& r, bool coarse = false) const {
    const Item& it = items[w.item]; const Mesh& m = *it.mesh; const uint32_t* q = &m.T[(size_t)w.h.tri * 3]; const float k[3] = {1 - w.h.u - w.h.v, w.h.u, w.h.v}; const int part = m.triPart[w.h.tri]; static const Mat grey_ = mat::clay(); const Mat& M = clay && !it.glows ? grey_ : it.mat(part); r.it = &it; r.m = &M;
    V P = m.P[q[0]] * k[0] + m.P[q[1]] * k[1] + m.P[q[2]] * k[2], N = m.N[q[0]] * k[0] + m.N[q[1]] * k[1] + m.N[q[2]] * k[2], G = cross(m.P[q[1]] - m.P[q[0]], m.P[q[2]] - m.P[q[0]]); if (dot(G, N) < 0) G = -G; if (!(dot(N, N) > 1e-12f)) N = G;
    const V D = w.ix.dir(d); r.enter = dot(G, D) < 0; const float side = r.enter ? 1.f : -1.f; Hit& h = r.h; h.own = norm(N) * side; h.own0 = norm(G) * side; V n = w.x.normal(h.own), ng = w.x.normal(h.own0); r.p = w.x.point(P); 
    V up; for (int c = 0; c < 3; c++) { V a = m.N[q[c]] * side; float t = -dot(P - m.P[q[c]], a); if (t > 0) up = up + a * (k[c] * t); }  // keeps round things free of dark triangles
    r.up = w.x.dir(up); float lu = len(r.up), most = .25f * sqrtf(len(cross(w.x.dir(m.P[q[1]] - m.P[q[0]]), w.x.dir(m.P[q[2]] - m.P[q[0]])))); if (lu > most && lu > 0) r.up = r.up * (most / lu);
    r.eps = 4e-6f * (maxOf(vabs(r.p)) + w.t) + 1e-7f; const float sc = it.scale / metre, ms = 1 / M.scale; V rest = m.Q.empty() ? P : m.Q[q[0]] * k[0] + m.Q[q[1]] * k[1] + m.Q[q[2]] * k[2];
    h.p = rest * (sc * ms); const uint32_t id = (uint32_t)it.id; h.rand = rnd(id, 5); h.q = h.p + V{rnd(id, 11) * 7, 0, rnd(id, 12) * 7}; h.world = r.p; h.n = n; h.ng = ng; h.uv = m.UV.empty() ? V2{} : m.UV[q[0]] * k[0] + m.UV[q[1]] * k[1] + m.UV[q[2]] * k[2]; h.color = (m.C.empty() ? V{1, 1, 1} : m.C[q[0]] * k[0] + m.C[q[1]] * k[1] + m.C[q[2]] * k[2]) * it.tint;
    h.foot = foot / metre * ms / std::max(.25f, fabsf(dot(ng, d))); h.dist = w.t; h.time = time + tm * frameLen; h.id = it.id; h.first = first; h.metre = metre; h.dice = dice; h.inst = (uint32_t)w.item; h.probe = {this, &World::probe}; const float is = 1 / std::max(1e-12f, it.scale); h.rx = w.x.x * is; h.ry = w.x.y * is; h.rz = w.x.z * is;
    Surface& s = r.s; if (coarse && !it.rough.empty() && !(clay && !it.glows)) { s = it.rough[std::min(part, (int)it.rough.size() - 1)]; s.color = s.color * h.color; const V v = -d; float nv = dot(n, v); if (nv < .04f) n = norm(n + v * (.05f - nv)); r.n = n; r.ng = ng; return; }
    s = (const Surface&)M; s.color = s.color * h.color; if (M.pic) s.color = s.color * M.pic->at(h.uv); if (M.roughPic) { V c = M.roughPic->at(h.uv); s.rough *= c.y; s.metal *= c.z; } if (M.glowPic) s.glow = s.glow * M.glowPic->at(h.uv); if (maxOf(s.glow) > 0) s.glow = s.glow * it.tint;
    if (M.normalPic && first) { V e1 = m.P[q[1]] - m.P[q[0]], e2 = m.P[q[2]] - m.P[q[0]]; V2 a = m.UV[q[1]] - m.UV[q[0]], b = m.UV[q[2]] - m.UV[q[0]]; float det = a.x * b.y - a.y * b.x; if (fabsf(det) > 1e-14f) { V t = (e1 * b.y - e2 * a.y) * (1 / det), bt = (e2 * a.x - e1 * b.x) * (1 / det); t = norm(t - h.own * dot(t, h.own)); bt = bt - h.own * dot(bt, h.own); bt = norm(bt - t * dot(bt, t)); V c = M.normalPic->at(h.uv) * 2.f - V{1, 1, 1}; h.tilt(c.x * M.normalDepth / std::max(.2f, c.z), -c.y * M.normalDepth / std::max(.2f, c.z), t, bt); } }
    if (M.vary) M.vary(h, s); n = h.n; const V v = -d; float nv = dot(n, v); if (nv < .04f) n = norm(n + v * (.05f - nv)); if (dot(n, ng) < .02f) n = norm(n + ng * (.04f - dot(n, ng))); r.n = n; r.ng = ng; s.rough = clamp(s.rough); s.glass = clamp(s.glass); s.metal = clamp(s.metal); s.coat = clamp(s.coat);
  }

  // ---------- direct light at a point. b = nullptr: a point in the fog
  template <class Phase> V direct(V p, V n, V ng, float eps, const Bsdf* b, bool noSkin, Phase phase, bool white1, float tm, Sampler& R, int count, float chance) const {
    V L; const bool surf = b || white1; auto put = [&](V l, float dist, float pdf, V E, float share) { float bp = 0; V f; if (b) f = b->eval(l, bp, noSkin); else if (white1) { float c = dot(n, l); if (c <= 0) return; f = V{1, 1, 1} * (c / PI); bp = c / PI; } else f = phase(l); if (maxOf(f) <= 0) return; V c = f * E * (share * (surf && pdf > 0 ? mis(pdf, bp) : 1)); float m = maxOf(c); if (!(m > 0)) return; const float keep = std::min(1.f, m / (chance * faint)); if (keep < 1) { if (R.one() >= keep) return; c = c * (1 / keep); } V o = p; if (surf) o = p + ng * (dot(ng, l) >= 0 ? eps : -eps); V T = shadow(o, l, dist, tm); L = L + c * T; };
    if (lum(sm->sunLight) > 0) { V2 u = R.two(); V z = sm->sunDir, x, y; frameOf(z, x, y); float c = 1 - u.x * (1 - sm->sunCos), s = sqrtf(std::max(0.f, 1 - c * c)); V l = norm(x * (s * cosf(TAU * u.y)) + y * (s * sinf(TAU * u.y)) + z * c); put(l, far * metre, 1 / (TAU * (1 - sm->sunCos)), sm->sunLight, 1); }
    if (wantSky || (!surf && sm && !sm->dark)) skyLight(p, surf, R, put);
    if (!nodes.empty()) for (int k = 0; k < count; k++) { V2 u = R.two(); float pr; int i = pickLamp(p, n, surf && !(b && b->wt > 0), (k + R.one()) / count, pr); if (i < 0) continue; if (!surf && !lamps[i].inAir) continue; Ray2 r; if (!sampleLamp(i, p, u, r)) continue; V E = r.E; if (E.x < 0) { const Item& it = items[lamps[i].item]; Where w; float t = r.dist * 1.001f; if (!traceItem(lamps[i].item, p + r.l * (r.dist * .999f - 2e-4f * metre), r.l, t = r.dist * .002f + 4e-4f * metre, tm, w)) continue; Spot s; w.x = it.moving ? mix(it.now, it.later, tm) : it.now; surface(w, r.l, .01f, false, 1, tm, s); E = s.s.glow * (-E.x); } put(r.l, r.dist * .9995f - 2 * eps - (lamps[i].kind == Lamp::Shape ? 3e-4f * metre : 0), r.pdf * pr * count, E * (1 / pr), 1.f / count); }
    return L;
  }
  template <class Put> void skyLight(V p, bool surf, Sampler& R, Put put) const {
    V2 u = R.two(); if (windows.empty()) { float pd; V l = sm->sample(u, pd); put(l, far * metre, pd, sm->look(l, false) * (1 / pd), 1); return; }
    // through one of the windows: the bigger it looks from here, the more often
    float w[24], sum = 0; const int n = std::min(24, (int)windows.size()); for (int i = 0; i < n; i++) sum += w[i] = windowSize(windows[i], p); if (sum <= 0) return; float f = R.one() * sum; int k = 0; while (k + 1 < n && f >= w[k]) f -= w[k++]; const Window& q = windows[k]; V at = q.c + q.x * (2 * u.x - 1) + q.y * (2 * u.y - 1), e = at - p; float d = len(e); if (d < 1e-6f) return; V l = e * (1 / d); float pd = windowPdf(p, l); if (pd <= 0) return; (void)surf; put(l, far * metre, pd, sm->look(l, false) * (1 / pd), 1);
  }
  static float windowSize(const Window& q, V p) { V n = cross(q.x, q.y); float A = 4 * len(n); if (A <= 0) return 0; n = n * (4 / A); V e = q.c - p; float d2 = std::max(dot(e, e), A * .1f); return A * (fabsf(dot(n, e)) / sqrtf(d2) * .95f + .05f) / d2; }
  float windowPdf(V p, V l) const { float sum = 0, pd = 0; const int n = std::min(24, (int)windows.size()); for (int i = 0; i < n; i++) { const Window& q = windows[i]; float s = windowSize(q, p); sum += s; V N = cross(q.x, q.y); float A = 4 * len(N); if (A <= 0) continue; N = N * (4 / A); float dn = dot(N, l); if (fabsf(dn) < 1e-6f) continue; float t = dot(q.c - p, N) / dn; if (t <= 0) continue; V e = p + l * t - q.c; if (fabsf(dot(e, q.x)) > dot(q.x, q.x) || fabsf(dot(e, q.y)) > dot(q.y, q.y)) continue; pd += s * t * t / (A * fabsf(dn)); } return sum > 0 ? pd / sum : 0; }
  float skyPdf(V p, V l) const { return !wantSky ? 0 : windows.empty() ? sm->pdfOf(l) : windowPdf(p, l); }

  // ---------- air
  bool hasAir() const { return air.fog > 0 || !air.puffs.empty() || maxOf(air.soak) > 0; }
  float fogDepth(V o, V d, float t) const { if (air.fog <= 0) return 0; const float f = air.fog / metre; if (air.height <= 0) return f * t; const float H = air.height * metre, y = o.y - air.floor * metre; auto F = [&](float a) { return a > 0 ? H * (1 - expf(-a / H)) : a; }; const float y1 = y + d.y * t; if (fabsf(d.y) * t < 1e-3f * H) return f * t * (y > 0 ? expf(-y / H) : 1); return f * (F(y1) - F(y)) / d.y; }
  float fogAt(V p) const { float f = air.fog / metre; if (air.height > 0) f *= expf(-std::max(0.f, p.y / metre - air.floor) / air.height); return f; }
  float patch(V p) const { if (air.patchy <= 0) return 1; V q = p * (1 / metre); float n = vfbm({q.x * .55f - time * air.wind * .55f, q.y * 1.1f, q.z * .55f + time * air.wind * .3f}, 3, 320); return std::max(.05f, 1 + 1.9f * air.patchy * n); }
  float puffAt(V p, V* col, int oct) const { float s = 0; for (auto& q : air.puffs) { V e{(p.x - q.c.x) / q.r.x, (p.y - q.c.y) / q.r.y, (p.z - q.c.z) / q.r.z}; float k = 1 - dot(e, e); if (k <= 0) continue; const float f = 1 / (q.size * metre); V z{(p.x - q.c.x) * f + q.seed * 7.3f, (p.y - q.c.y) * f - time * q.rise / q.size, (p.z - q.c.z) * f + q.seed * 3.1f}; if (oct > 2) { V w{vnoise(z * .8f + V{0, time * .2f, 0}, 321), 0, vnoise(z * .8f + V{5, time * .2f, 3}, 322)}; z = z + w * .7f; } float n = vfbm(z, oct, 323); float dn = q.dens / metre * std::max(0.f, .30f + 1.9f * n) * k * smooth(0, .75f, k); s += dn; if (col) *col = *col + q.color * dn; } return s; }
  float hg(float c) const { const float g = air.forward, i = 1 / (4 * PI); return i * (.35f + .65f * (1 - g * g) / powf(std::max(1e-4f, 1 + g * g - 2 * g * c), 1.5f)); }
  // light that the air adds between o and o + d * t, and how much of the light behind it is left (T)
  V airLight(V o, V d, float t, float tm, Sampler& R, V& T, bool full, bool light = true) const {
    t = std::min(t, 400 * metre); V L; const float od = fogDepth(o, d, t); V soak = air.soak * (t / metre); T = expv(V{od, od, od} + soak);
    float a = 1e30f, b = 0; for (auto& q : air.puffs) { V O{(o.x - q.c.x) / q.r.x, (o.y - q.c.y) / q.r.y, (o.z - q.c.z) / q.r.z}, D{d.x / q.r.x, d.y / q.r.y, d.z / q.r.z}; float A = dot(D, D), B = dot(O, D), C = dot(O, O) - 1, k = B * B - A * C; if (k <= 0) continue; k = sqrtf(k); float t0 = std::max(0.f, (-B - k) / A), t1 = std::min(t, (-B + k) / A); if (t1 > t0) { a = std::min(a, t0); b = std::max(b, t1); } }
    auto glow = [&](V p, V scat, int lampsN, float self) { V l = direct(p, d, {}, 0, nullptr, false, [&](V x) { float ph = hg(dot(d, x)); return V{ph, ph, ph}; }, false, tm, R, lampsN, .02f); V amb = sm && !sm->dark ? V{} : V{}; (void)amb; return l * scat * (air.lift * 1.6f * self); };
    float Tp = 1; if (b > a) { const int N = full ? 14 : 6; const float dt = (b - a) / N, j = R.one(); float tau = 0, wsum = 0, ts[16], ws[16]; V cs[16]; int m = 0; for (int i = 0; i < N; i++) { float x = a + (i + j) * dt; V c; float s = puffAt(o + d * x, &c, full ? 4 : 2); if (s <= 0) continue; float q = expf(-s * dt), w = expf(-tau) * (1 - q); tau += s * dt; ts[m] = x; cs[m] = c * (1 / s); ws[m] = w; wsum += w; m++; if (tau > 7) break; } Tp = expf(-tau);
      if (wsum > 0 && light) { float u = R.one() * wsum; int k = 0; while (k + 1 < m && u >= ws[k]) u -= ws[k++]; V p = o + d * ts[k]; float dn = 0; const V to = lum(sm->sunLight) > 0 ? sm->sunDir : V{0, 1, 0}; for (int i = 0; i < 2; i++) dn += puffAt(p + to * ((i + .7f) * .25f * metre), nullptr, 2) * .25f * metre; const float f0 = fogDepth(o, d, ts[k]); L = L + glow(p, cs[k] * (wsum * expf(-f0)), full ? 2 : 1, .45f + .55f * expf(-dn)); } T = T * Tp; }
    if (od > 1e-5f && light) { // one point for sun and sky, chosen where the fog is; lamps get a point near the lamp
      auto one = [&](float x, float pdf, bool lampsOnly) { V p = o + d * x; float s = fogAt(p) * patch(p); V Tx = expv(air.soak * (x / metre)) * expf(-fogDepth(o, d, x)); if (x > a) Tx = Tx * (x > b ? Tp : 1); V scat = air.color * Tx * (s / pdf); if (maxOf(scat) <= 1e-7f) return; auto ph = [&](V q) { float h = hg(dot(d, q)); return V{h, h, h}; };
        if (!lampsOnly) { World const& w = *this; V l; Sampler& r = R; auto put = [&](V q, float dist, float, V E, float) { V c = ph(q) * E * scat; float m = maxOf(c); if (!(m > 0)) return; float keep = std::min(1.f, m / (.02f * faint)); if (keep < 1 && r.one() >= keep) return; l = l + c * w.shadow(p, q, dist, tm) * (1 / keep); }; if (lum(sm->sunLight) > 0) { put(sm->sunDir, far * metre, 0, sm->sunLight, 1); } if (!sm->dark) skyLight(p, false, R, put); L = L + l * (air.lift * 1.6f); }
        else if (!nodes.empty()) { float pr; V2 u = R.two(); int i = pickLamp(p, d, false, R.one(), pr); if (i >= 0 && lamps[i].inAir) { Ray2 r; if (sampleLamp(i, p, u, r)) { V E = r.E; if (E.x < 0) { const Lamp& q = lamps[i]; E = items[q.item].mat(0).glow * items[q.item].tint * (-E.x); } V c = ph(r.l) * E * scat * (1 / pr); float m = maxOf(c); if (m > 0) { float keep = std::min(1.f, m / (.02f * faint)); if (keep >= 1 || R.one() < keep) L = L + c * shadow(p, r.l, r.dist * .999f, tm) * (air.lift * 1.6f / keep); } } } } };
      const bool day = lum(sm->sunLight) > 0 || !sm->dark; if (day) { float u = R.one(); if (od < .05f) one(u * t, 1 / t, false); else { float k = 1 - expf(-od), x = air.height > 0 ? u * t : -logf(1 - u * k) / od * t; one(x, air.height > 0 ? 1 / t : od / t * expf(-od * x / t) / k, false); } }
      if (!nodes.empty()) { float u = R.one(), pick = R.one(); const Node& root = nodes[0]; int li = -1; float pr; // a lamp near the line of sight
        { V mid = o + d * clamp(dot((root.lo + root.hi) * .5f - o, d), 0, t); li = pickLamp(mid, d, false, pick, pr); } if (li >= 0) { V e = lamps[li].pos - o; float c = dot(e, d), D = std::max(1e-3f * metre, sqrtf(std::max(0.f, dot(e, e) - c * c))), t0 = atanf(-c / D), t1 = atanf((t - c) / D), w = mix(t0, t1, u), x = clamp(c + D * tanf(w), 0, t); one(x, D / (std::max(1e-6f, t1 - t0) * (D * D + (x - c) * (x - c))), true); } } }
    return L;
  }

  // ---------- light inside skin, wax and marble: walks about under the surface until it comes out
  bool under(int item, const Spot& s, V v, float tm, Sampler& R, V& out, V& no, V& thr) const {
    V A = s.s.color; const float d = std::max(1e-6f, s.s.skinDepth * metre); auto inv = [](float a) { return 1 - expf(a * (-5.09406f + a * (2.61188f - 4.31805f * a))); }; V al{inv(A.x), inv(A.y), inv(A.z)}, sg; float* g = &sg.x; const float *c = &A.x, *bl = &s.s.bleed.x; for (int i = 0; i < 3; i++) g[i] = (1.9f - c[i] + 3.5f * sq(c[i] - .8f)) / (d * std::max(.02f, bl[i])); (void)v;
    V p = s.p - s.ng * (s.eps * 2), l = cosUp(-s.n, R.two()); V T{1, 1, 1}; int walls = 1; for (int k = 0; k < 64; k++) { V w = T * (1 / (T.x + T.y + T.z)); float u = R.one(); int ch = u < w.x ? 0 : u < w.x + w.y ? 1 : 2; float t = -logf(1 - std::min(.999999f, R.one())) / g[ch], tx = t; Where h; if (traceItem(item, p, l, tx, tm, h)) { V e = expv(sg * h.t); float pd = dot(w, e); if (pd <= 0) return false; T = T * e * (1 / pd); const Mesh& m = *items[item].mesh; const uint32_t* q = &m.T[(size_t)h.h.tri * 3]; Xf x = items[item].moving ? mix(items[item].now, items[item].later, tm) : items[item].now; V n = x.normal(norm(m.N[q[0]] * (1 - h.h.u - h.h.v) + m.N[q[1]] * h.h.u + m.N[q[2]] * h.h.v)), fn = x.normal(norm(cross(m.P[q[1]] - m.P[q[0]], m.P[q[2]] - m.P[q[0]]) + V{0, 1e-30f, 0})); if (dot(fn, n) < 0) fn = -fn;
        const bool leaves = dot(fn, l) > 0; walls += leaves ? -1 : 1; if (walls > 0) { p = p + l * (h.t + s.eps * 2); continue; }  // forms that overlap (neck and head) count as one body
        out = p + l * h.t; no = n; thr = T; return k > 0 || h.t > 0; } V e = expv(sg * t); V f = sg * e; float pd = dot(w, f); if (pd <= 0) return false; T = T * al * f * (1 / pd); p = p + l * t; V2 q = R.two(); float z = 1 - 2 * q.x, r = sqrtf(std::max(0.f, 1 - z * z)); l = {r * cosf(TAU * q.y), r * sinf(TAU * q.y), z}; float m = maxOf(T); if (m < .5f && k > 4) { if (R.one() > m * 2) return false; T = T * (.5f / m); } }
    return false;
  }

  struct Aux { V albedo, normal; float depth = 0; int item = -1; V own; bool done = false; };
  struct Result { V light, air, clear{1, 1, 1}; };  // clear: how much of the picture behind the fog is left

  // ---------- one light path from the eye
  Result path(V o, V d, float px, float tm, Sampler& R, Aux& X, bool fogToo = true) const {
    struct Go { V o, d, thr; int depth = 0, diff = 0; bool sharp = true, dead = false, rough = false, soft = false; float pdf = -1; V lp, ln; float foot = 0, spread = 0; V in; bool inside = false; float far = 0, hue = -1; bool guide = true; }; Go stack[6]; int sp = 0; Go g; g.o = o; g.d = d; g.thr = {1, 1, 1}; g.spread = px; Result out; bool firstSeg = true, behind = false; V clearN, firstOwn; float first = 0; int firstItem = -1;
    // sharp: only mirrors and glass so far. dead: lamps are already counted (behind glass seen from a matt surface)
    auto give = [&](V c, const Go& q) { if (!good(c)) return; float m = maxOf(c), top = (q.depth == 0 ? 1e6f : !q.sharp ? 4 : q.soft ? 6 : 40) * white; if (m > top) c = c * (top / m); out.light = out.light + c; };
    const int most = 12 + bounces; uint32_t salt = R.index * 0x9E3779B1u ^ R.seed;
    for (;;) {
      Where w; const bool hit = trace(g.o, g.d, far * metre, tm, g.depth == 0 ? Item::Camera : Item::Bounce, w); const float seg = hit ? w.t : far * metre;
      if (g.inside) { V k = g.in * (seg / metre); g.thr = g.thr * expv(k); }
      else if (hasAir()) { if (g.sharp && g.depth < 3) { V T, L = airLight(g.o, g.d, seg, tm, R, T, firstSeg, !firstSeg || fogToo); if (good(L)) { float m = maxOf(L), lim = 12 * white; if (m > lim) L = L * (lim / m); if (firstSeg) { out.air = L; out.clear = T; } else give(g.thr * L, g); } g.thr = g.thr * T; } else { float od = fogDepth(g.o, g.d, std::min(seg, 400 * metre)); g.thr = g.thr * expv(V{od, od, od} * .7f + air.soak * (std::min(seg, 400 * metre) / metre)); } }
      firstSeg = false; bool next = false;
      if (!hit) {
        if (!X.done && g.sharp && g.guide) { X.done = true; X.albedo = vmin(sm->look(g.d, true) * (1.2f / white) + V{.02f, .02f, .02f}, V{1, 1, 1}); X.normal = -g.d; X.depth = 1e4f * metre; X.own = g.d; X.item = -1; }
        if (!g.dead) { V c; if (sky.back.x >= 0 && g.sharp && g.depth == 0) c = sky.back; else { c = sm->look(g.d, g.sharp) * (g.pdf >= 0 && wantSky ? mis(g.pdf, skyPdf(g.lp, g.d)) : 1); if (dot(g.d, sm->sunDir) > sm->sunCos && lum(sm->sunRad) > 0) { float k = g.pdf >= 0 ? mis(g.pdf, 1 / (TAU * (1 - sm->sunCos))) : 1; c = c + sm->sunRad * k; } } give(g.thr * c, g); }
      } else {
        const Item& it = items[w.item]; g.far += w.t; const float foot = g.foot + w.t * g.spread; const bool fine = g.sharp || g.diff == 0; Spot s;
        if (it.lamp >= 0 && lamps[it.lamp].kind != Lamp::Shape) {  // the lamp itself
          const Lamp& l = lamps[it.lamp]; V n = l.kind == Lamp::Bulb ? norm(g.o + g.d * w.t - l.pos) : l.dir; V c = glowOf(l, -g.d); float k = g.dead ? 0 : g.pdf < 0 ? 1 : mis(g.pdf, lampPdf(it.lamp, g.lp, g.d, w.t, n, 0) * lampChance(it.lamp, g.lp, g.ln, true)); if (!X.done && g.sharp && g.guide) { X.done = true; X.albedo = {1, 1, 1}; X.normal = n; X.depth = g.far; X.item = w.item; X.own = w.ix.point(g.o + g.d * w.t); } give(g.thr * c * k, g);
          if (l.kind != Lamp::Bulb && dot(g.d, l.dir) > 0) { g.o = g.o + g.d * (w.t + 1e-4f * metre); if (++g.depth < most) continue; }
        } else {
          surface(w, g.d, foot, fine, hashu(salt + (uint32_t)g.depth * 77 + sp), tm, s, g.rough); const Surface& f = s.s; const V v = -g.d;
          if (maxOf(f.glow) > 0) { float k = 1; if (it.lamp >= 0) { if (g.dead) k = 0; else if (g.pdf >= 0) { const Glow& gl = glows[(int)lamps[it.lamp].w]; k = mis(g.pdf, lampPdf(it.lamp, g.lp, g.d, w.t, s.ng, lum(s.m->glow * it.tint) / gl.total) * lampChance(it.lamp, g.lp, g.ln, true)); } } give(g.thr * f.glow * k, g); }
          const V eps = s.ng * s.eps; const float u0 = R.one();
          if (f.glass > 0 && u0 < f.glass && !clay) {  // ---- glass and water
            float eta = f.ior; V col{1, 1, 1}; if (f.spread > 0 && !f.thin && g.sharp) {  // every path keeps one colour of the rainbow
              const bool fresh = g.hue < 0; if (fresh) g.hue = R.one(); const float x = g.hue; if (fresh) col = {std::max(0.f, 1 - 2.2f * x) / .22727f, std::max(0.f, 1 - 2.2f * fabsf(x - .5f)) / .45455f, std::max(0.f, 1 - 2.2f * (1 - x)) / .22727f}; eta += f.spread * (x - .5f); }
            V h = f.rough > .03f ? Bsdf::facet(v, s.n, f.rough * f.rough, R.two()) : s.n; const float e = s.enter ? 1 / eta : eta, c = clamp(dot(v, h)); float F = fresnel(c, e); if (f.thin) { F = fresnel(c, 1 / eta); F = 2 * F / (1 + F); }
            if (!X.done && g.sharp && g.guide && g.depth > 6) { X.done = true; X.albedo = {.9f, .9f, .9f}; X.normal = s.n; X.depth = g.far; X.item = w.item; X.own = w.ix.point(s.p); }
            if (g.depth == 0 && !f.thin) { clearN = s.n; behind = true; first = g.far; firstItem = w.item; firstOwn = w.ix.point(s.p); }
            // lamps and sun as glints on the glass
            if (g.sharp && g.depth < 2 && s.enter) { Bsdf b; Surface q; q.color = {0, 0, 0}; q.rough = std::max(.11f, f.rough); q.ior = f.ior; b.set(q, v, s.n, s.ng); b.wd = b.wt = 0; V L = direct(s.p + s.up, s.n, s.ng, s.eps, &b, true, [](V) { return V{}; }, false, tm, R, 1, .15f / std::max(.05f, maxOf(g.thr))); give(g.thr * L, g); }
            V r = norm(h * (2 * dot(v, h)) - v); if (dot(r, s.ng) <= 0) r = norm(r - s.ng * (2 * dot(r, s.ng) - 1e-3f)); V t; bool can = F < 1; if (f.thin) t = g.d; else if (can) { float k = 1 - e * e * (1 - c * c); can = k > 0; if (can) t = norm(g.d * e + h * (e * c - sqrtf(k))); }
            Go a = g; if (maxOf(col) > 1.0001f || col.x != 1) a.hue = -1; a.o = s.p + eps; a.guide = false; a.d = r; a.depth++; a.foot = foot; Go b = g; b.o = s.p - eps; b.d = t; b.depth++; b.foot = foot; if (f.thin) b.thr = b.thr * f.tint; else { b.inside = s.enter; if (s.enter) { auto la = [&](float x) { return -logf(clamp(x, 1e-4f, 1)) / f.tintDepth; }; b.in = {la(f.tint.x), la(f.tint.y), la(f.tint.z)}; } b.thr = b.thr * col; }
            if (!g.sharp) { b.dead = b.dead || g.pdf >= 0; a.dead = a.dead || g.pdf >= 0; } else { a.dead = g.dead; if (g.depth < 2 && s.enter && f.rough <= .11f) a.pdf = -1; }
            if (g.depth < most) { if (g.sharp && can && g.depth < 2 && sp < 5 && F > .02f) { a.thr = a.thr * F; b.thr = b.thr * (1 - F); if (maxOf(a.thr) > .012f) { a.dead = g.dead; stack[sp++] = a; } g = b; next = true; } else if (!can || R.one() < F) { g = a; next = true; } else { g = b; next = true; } }
          } else {  // ---- everything else
            Bsdf b; b.set(f, v, s.n, s.ng); const bool mirror = g.sharp && ((f.metal > .5f && f.rough < .12f) ); if (!X.done && g.sharp && g.guide && (!mirror || g.depth > 1)) { X.done = true; X.albedo = vmin(b.dif + b.thru + b.F0 * (.25f + .75f * f.metal) + V{.02f, .02f, .02f} * f.coat, V{1, 1, 1}); if (maxOf(f.glow) > 0) X.albedo = {1, 1, 1}; X.normal = s.n; X.depth = g.far; X.item = w.item; X.own = w.ix.point(s.p); }
            const bool walk = f.skin > 0 && g.diff == 0 && lum(b.dif) > 0; const V po = s.p + s.up; const bool in = walk && R.one() < f.skin; const float chance = g.depth == 0 ? .025f : .12f; const int nl = g.depth == 0 ? 2 : 1;
            V L = direct(po, s.n, s.ng, s.eps, &b, in, [](V) { return V{}; }, false, tm, R, nl, chance / std::max(.05f, maxOf(g.thr))); give(g.thr * L, g); V so, sn, st; bool came = in && under(w.item, s, v, tm, R, so, sn, st);
            if (came) { V T = g.thr * st * (1 - b.Fc0) ; float e2 = s.eps * 2; V L2 = direct(so + sn * e2, sn, sn, s.eps, nullptr, false, [](V) { return V{}; }, true, tm, R, 1, chance); give(T * L2 * (b.wd > 0 ? 1 : 0), g); }
            if (g.diff < bounces && g.depth < most) { int kind; float pick = R.one(); V l = b.pick(pick, R.two(), kind); if (in && kind == 0) { if (came) { Go n = g; n.thr = g.thr * st * (1 / b.wd) ; n.o = so + sn * (s.eps * 2); n.d = cosUp(sn, R.two()); n.pdf = std::max(1e-4f, dot(sn, n.d)) / PI; n.lp = n.o; n.ln = sn; n.depth++; n.diff++; n.sharp = false; n.rough = true; n.foot = foot; n.spread = .15f; g = n; next = true; } }
              else { float pdf; V c = b.eval(l, pdf, in); if (pdf > 1e-9f && maxOf(c) > 0) { Go n = g; n.thr = g.thr * c * (1 / pdf); n.o = (dot(l, s.ng) >= 0 ? po + eps : s.p - eps); n.d = l; n.pdf = pdf; n.lp = po; n.ln = s.n; n.depth++; const float ro = pick - b.wd - b.wt < b.wc ? f.coatRough : f.rough; const bool keepSharp = kind == 1 && ro < .22f; if (!keepSharp) { n.diff++; n.sharp = false; } else if (ro > .04f) n.soft = true; n.rough = kind != 1; n.foot = foot; n.spread = kind == 1 ? std::max(g.spread, ro * ro * 1.2f) : .15f; n.inside = kind == 2 ? false : g.inside; n.dead = false; g = n; next = true; } }
              if (next && g.diff > 0) { float m = maxOf(g.thr), k = g.depth > 2 ? .95f : 1; float q = std::min(k, m * 1.35f + .04f); if (q < 1) { if (R.one() >= q) next = false; else g.thr = g.thr * (1 / q); } } }
          }
        }
      }
      if (!next) { if (!sp) break; g = stack[--sp]; }
    }
    if (!X.done) { X.albedo = {.5f, .5f, .5f}; X.normal = clearN; X.depth = first; X.item = firstItem; X.own = firstOwn; } else if (behind) X.normal = norm(clearN * 2.f + X.normal);  // edges of glass stay sharp, and what is behind it too
    return out;
  }
};

// ---------- the raw picture with everything the cleaner needs
struct Raw {
  int W = 0, H = 0; vector<V> a, b, albedo, normal, air, clear, own; vector<float> depth; vector<int> item;  // a, b: two halves of the samples, to see how noisy a place is
  void size(int w, int h) { W = w; H = h; size_t n = (size_t)w * h; for (auto* x : {&a, &b, &albedo, &normal, &air, &clear, &own}) x->assign(n, {}); depth.assign(n, 0); item.assign(n, -1); }
};
// the shape of the lens opening: gives a point in it
inline V2 lensPoint(const Cam& c, V2 u) {
  V2 p; if (c.blades >= 3) { float n = (float)c.blades, k = u.x * n; int i = (int)k; float f = k - i, r = sqrtf(u.y), a0 = (i + c.bladeTurn / 360 * n) * TAU / n, a1 = a0 + TAU / n; p = V2{cosf(a0), sinf(a0)} * (r * (1 - f)) + V2{cosf(a1), sinf(a1)} * (r * f); }
  else { float a = 2 * u.x - 1, b = 2 * u.y - 1, r, f; if (a == 0 && b == 0) return {}; if (fabsf(a) > fabsf(b)) { r = a; f = PI / 4 * b / a; } else { r = b; f = PI / 2 - PI / 4 * a / b; } p = {r * cosf(f), r * sinf(f)}; } p.x /= c.squeeze; return p;
}
struct RenderSet { int samples = 16; float extra = .5f; uint32_t seed = 1; float shutter = .5f; };  // extra: this share more samples where the picture is noisy
inline void render(const World& w, const Cam& cam, const Cam& cam2, Raw& R, const RenderSet& q) {
  const int W = R.W, H = R.H; const Cam::Rig A = cam.rig((float)W, (float)H, w.metre), B = cam2.rig((float)W, (float)H, w.metre); const bool moves = len(A.o - B.o) + len(A.z - B.z) + len(A.x - B.x) > 1e-9f; const int half = std::max(1, q.samples / 2), S = half * 2; int bits = 1; while ((1 << bits) < S * 5) bits++;
  auto shoot = [&](int x, int y, int s, V& light, V& airL, V& clear, World::Aux& X) {
    Sampler D; D.index = (morton(x, y) << bits) | (uint32_t)s; D.seed = q.seed; V2 j = D.two(), l = D.two(); float tm = D.one(); Cam::Rig r = A; if (moves) { r.o = mix(A.o, B.o, tm); r.x = norm(mix(A.x, B.x, tm)); r.y = norm(mix(A.y, B.y, tm)); r.z = norm(mix(A.z, B.z, tm)); r.foc = mix(A.foc, B.foc, tm); r.px = mix(A.px, B.px, tm); r.ap = mix(A.ap, B.ap, tm); r.lean = mix(A.lean, B.lean, tm); }
    // soft pixel filter: a small tent
    auto tent = [](float u) { return u < .5f ? sqrtf(2 * u) - 1 : 1 - sqrtf(2 - 2 * u); }; float X0 = (x + .5f + .75f * tent(j.x) - W * .5f) * r.px + cam.shiftX * H * r.px, Y0 = (H * .5f - (y + .5f + .75f * tent(j.y))) * r.px + cam.shiftY * H * r.px; V dir = r.z + r.x * X0 + r.y * Y0, o = r.o; if (r.ap > 0) { V2 p = lensPoint(cam, l); float e = cam.catEye * clamp(sqrtf(X0 * X0 + Y0 * Y0) / (r.px * W * .5f)); if (e > 0) { float rr = std::max(1e-6f, sqrtf(X0 * X0 + Y0 * Y0)); float ax = X0 / rr, ay = Y0 / rr, t = p.x * ax + p.y * ay, k = -t * .45f * e; p.x += ax * k; p.y += ay * k; } V f = o + dir * r.focAt(Y0); o = o + r.x * (p.x * r.ap) + r.y * (p.y * r.ap); dir = f - o; } dir = norm(dir);
    World::Result t = w.path(o, dir, r.px, tm, D, X, (s & 1) == 0); light = t.light; airL = t.air * 2.f;  // the fog is soft, every second path is enough
    clear = t.clear;
  };
  struct Tile { int x, y; }; vector<Tile> tiles; const int T = 16; for (int y = 0; y < H; y += T) for (int x = 0; x < W; x += T) tiles.push_back({x, y}); vector<float> noise((size_t)W * H, 0); vector<uint8_t> count; const float white = std::max(1e-9f, w.white);
  rows((int)tiles.size(), [&](int k) { for (int y = tiles[k].y; y < std::min(H, tiles[k].y + T); y++) for (int x = tiles[k].x; x < std::min(W, tiles[k].x + T); x++) { size_t p = (size_t)y * W + x; V a[2], al, n, air, cl; float z = 0, m1 = 0, m2 = 0; for (int s = 0; s < S; s++) { V c, f, t; World::Aux X; shoot(x, y, s, c, f, t, X); a[s & 1] = a[s & 1] + c; al = al + X.albedo; n = n + X.normal; z += X.depth; air = air + f; cl = cl + t; float g = std::min(4.f, lum(c) / white); m1 += g; m2 += g * g; if (s == 0) { R.item[p] = X.item; R.own[p] = X.own; } } float i = 1.f / S; R.a[p] = a[0] * (2 * i); R.b[p] = a[1] * (2 * i); R.albedo[p] = al * i; R.normal[p] = n * i; R.depth[p] = z * i; R.air[p] = air * i; R.clear[p] = cl * i; m1 *= i; m2 = std::max(0.f, m2 * i - m1 * m1) * i; noise[p] = sqrtf(m2) / (.06f + m1); } }, 2);
  // more samples where it is needed
  if (q.extra > 0 && S >= 8) {
    vector<float> n2(noise.size()); rows(H, [&](int y) { for (int x = 0; x < W; x++) { float s = 0; int c = 0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { int xx = x + i, yy = y + j; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; s += noise[(size_t)yy * W + xx]; c++; } n2[(size_t)y * W + x] = s / c; } });
    double sum = 0; for (float v : n2) sum += std::min(v, .6f) > .035f ? std::min(v, .6f) : 0; const double budget = (double)q.extra * S * W * H; const float k = sum > 0 ? (float)(budget / sum) : 0;
    rows((int)tiles.size(), [&](int t) { for (int y = tiles[t].y; y < std::min(H, tiles[t].y + T); y++) for (int x = tiles[t].x; x < std::min(W, tiles[t].x + T); x++) { size_t p = (size_t)y * W + x; float v = std::min(n2[p], .6f); if (v <= .035f) continue; int more = std::min(S * 3, (int)(v * k + rnd(x, y, (int)q.seed)) / 2 * 2); if (more <= 0) continue; V a[2], al, n, air, cl; float z = 0; for (int s = 0; s < more; s++) { V c, f, g; World::Aux X; shoot(x, y, S + s, c, f, g, X); a[s & 1] = a[s & 1] + c; al = al + X.albedo; n = n + X.normal; z += X.depth; air = air + f; cl = cl + g; } float N = (float)(S + more), i = 1 / N; R.a[p] = (R.a[p] * (S * .5f) + a[0]) * (2 * i); R.b[p] = (R.b[p] * (S * .5f) + a[1]) * (2 * i); R.albedo[p] = (R.albedo[p] * (float)S + al) * i; R.normal[p] = (R.normal[p] * (float)S + n) * i; R.depth[p] = (R.depth[p] * S + z) * i; R.air[p] = (R.air[p] * (float)S + air) * i; R.clear[p] = (R.clear[p] * (float)S + cl) * i; } }, 2);
  }
}
}  // namespace ht
