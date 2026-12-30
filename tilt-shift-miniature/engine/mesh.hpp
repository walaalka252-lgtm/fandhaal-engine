// mesh.hpp - everything you can see is a Mesh: free 3D models (.glb .gltf .obj .stl .ply), ready shapes (make::), and forms made
// from a distance function (meshed). A Mesh keeps its triangles, colours, pictures and materials.
//   static Mesh bust = Mesh::load("models/bust.glb"); bust.fit(.4f); printf("%s", bust.info().c_str());
//   static Mesh crate = make::box(.6f, .4f, .4f, .01f);
//   static Mesh blob = meshed([](V p) { return solid::sphere(p, 1) + .1f * vnoise(p * 4.f); }, {-1.2f,-1.2f,-1.2f}, {1.2f,1.2f,1.2f}, 120);
#pragma once
#include "mat.hpp"
#include "shape.hpp"
#include "solid.hpp"
#include <exception>
#include <map>
#include <utility>
namespace ht {

struct Mesh {
  vector<V> P, N; vector<V2> UV;               // points, normals, picture positions (same length; y of UV goes down)
  vector<uint32_t> T; vector<int> triPart;     // three points per triangle; the part (material number) of every triangle
  vector<V> C, Q;                              // colour of every point (multiplies the material), place on the resting form. Both may be empty
  struct Part { string name; Mat mat; int tris = 0; };
  vector<Part> parts; V lo, hi; string name; bool own = false;  // own: it brings its materials with it
  static inline int maxTexture = 2048;         // bigger pictures are made smaller while loading

  static Mesh load(const string& path);        // stops with a clear message when a file cannot be used
  string info() const;                         // size, triangles and parts with their names
  // ---- change it once, before the film starts. All of them can be chained
  Mesh& fit(float size = 1);                   // centre on x and z, stand on y = 0, biggest side = size
  Mesh& upright(char axis) { return change([=](V p) { return axis == 'z' || axis == 'Z' ? V{p.x, p.z, -p.y} : axis == 'x' || axis == 'X' ? V{-p.y, p.x, p.z} : p; }, true); }  // the axis that is "up" in the file: 'z' for most .stl
  Mesh& place(const Xf& x) { for (auto& p : P) p = x.point(p); for (auto& n : N) n = x.normal(n); if (dot(cross(x.x, x.y), x.z) < 0) for (size_t i = 0; i + 2 < T.size(); i += 3) std::swap(T[i + 1], T[i + 2]); return dirty(); }
  Mesh& add(const Mesh& m, const Xf& x = {});  // melt another mesh into this one: many small static things become one fast thing
  Mesh& smoothNormals(float angleDeg = 40);    // edges sharper than this stay sharp: 0 = flat facets, 180 = all round
  Mesh& paint(const string& part, const Mat& m) { for (auto& p : parts) if (p.name.find(part) != string::npos) p.mat = m; own = true; return *this; }  // new material for all parts with this text in the name, "" = all
  Mesh& drop(const string& part);              // throw away parts (floors, backgrounds)
  Mesh& number(int slot) { for (int& t : triPart) t = slot; if ((int)parts.size() <= slot) parts.resize(slot + 1); return *this; }  // use material number slot for the whole mesh, before add()
  template <class F> Mesh& push(F f) { vector<V> q(P.size()); rows((int)P.size(), [&](int i) { q[i] = P[i] + N[i] * f(rest(i), N[i]); }, 512); if (Q.empty()) Q = P; P.swap(q); return smoothNormals(60); }  // real relief: f(point, normal) = how far out. Needs small triangles
  template <class F> Mesh& bend(F f) { vector<V> q(P.size()); rows((int)P.size(), [&](int i) { q[i] = f(P[i]); }, 512); if (Q.empty()) Q = P; P.swap(q); return smoothNormals(50); }        // any new place for every point
  template <class F> Mesh& colour(F f) { C.resize(P.size()); rows((int)P.size(), [&](int i) { C[i] = f(P[i], N[i]); }, 512); return *this; }  // f(point, normal) gives the colour
  Mesh& finer(int times = 1);                  // every triangle becomes four
  V rest(size_t i) const { return Q.empty() ? P[i] : Q[i]; }
  V size() const { return hi - lo; }
  // ---- used by the engine
  void ready() const { if (!built) { tree.build(P, T); built = true; } }
  mutable TriTree tree; mutable bool built = false;
  Mesh& dirty() { built = false; bounds(); return *this; }
  void bounds() { Box3 b; for (V p : P) b.add(p); lo = b.lo; hi = b.hi; if (P.empty()) lo = hi = {}; }
 private:
  template <class F> Mesh& change(F f, bool normals) { for (auto& p : P) p = f(p); if (normals) for (auto& n : N) n = norm(f(n)); dirty(); return fitted > 0 ? fit(fitted) : *this; }
  float fitted = 0;
};
using Model = Mesh;

namespace meshio {
inline V lower(V a, V b) { return vmin(a, b); }
inline V upper(V a, V b) { return vmax(a, b); }
inline float axis(V p, int k) { return k == 0 ? p.x : k == 1 ? p.y : p.z; }
inline V unit(V a) { float m = std::max(fabsf(a.x), std::max(fabsf(a.y), fabsf(a.z))); if (!(m > 0)) return {0, 1, 0}; a = a * (1 / m); return a * (1 / len(a)); }  // also for very small triangles
constexpr uint32_t NONE = 0xffffffffu;
// New normals for the triangles in need[]. A point gets one normal per smooth group, so sharp edges stay sharp
inline void crease(Mesh& m, float deg, const vector<char>& need) {
  const size_t nt = m.T.size() / 3, nv = m.P.size(); const float limit = deg > 179.9f ? -2.f : cosf(deg * DEG) - 1e-4f; const bool col = !m.C.empty(), rest = !m.Q.empty(); vector<V> R;
  size_t cap = 16; while (cap < nv * 2) cap *= 2; vector<uint32_t> slot(cap, NONE), place(nv), start(nv + 1, 0), list;  // same position = same place
  auto bits = [](float f) { f += 0.f; uint32_t u; memcpy(&u, &f, 4); return u; };
  for (size_t v = 0; v < nv; v++) { V p = m.P[v]; size_t h = hashu(bits(p.x) ^ hashu(bits(p.y) ^ hashu(bits(p.z) + 7))) & (cap - 1); while (slot[h] != NONE) { V q = m.P[slot[h]]; if (q.x == p.x && q.y == p.y && q.z == p.z) break; h = (h + 1) & (cap - 1); } if (slot[h] == NONE) slot[h] = (uint32_t)v; place[v] = slot[h]; }
  vector<V> face(nt); vector<float> weight(nt * 3, 0);
  for (size_t t = 0; t < nt; t++) if (need[t]) {
    V a[3]; for (int k = 0; k < 3; k++) { a[k] = m.P[m.T[t * 3 + k]]; start[place[m.T[t * 3 + k]] + 1]++; } V x = cross(a[1] - a[0], a[2] - a[0]); face[t] = unit(x); float size = len(x);
    for (int k = 0; k < 3; k++) weight[t * 3 + k] = size * acosf(clamp(dot(unit(a[(k + 1) % 3] - a[k]), unit(a[(k + 2) % 3] - a[k])), -1, 1));  // big faces count more, so flat areas stay flat
  }
  for (size_t v = 0; v < nv; v++) start[v + 1] += start[v];
  list.resize(start[nv]); { vector<uint32_t> pos(start.begin(), start.end() - 1); for (size_t i = 0; i < nt * 3; i++) if (need[i / 3]) list[pos[place[m.T[i]]]++] = (uint32_t)i; }
  vector<V> P, N; vector<V2> U; vector<V> C; vector<uint32_t> first(nv, NONE), next, same(nv, NONE); P.reserve(nv); N.reserve(nv); U.reserve(nv); next.reserve(nv);
  auto add = [&](uint32_t v, V n) { P.push_back(m.P[v]); N.push_back(n); U.push_back(m.UV[v]); if (col) C.push_back(m.C[v]); if (rest) R.push_back(m.Q[v]); next.push_back(NONE); return (uint32_t)P.size() - 1; };
  for (size_t i = 0; i < nt * 3; i++) {
    const uint32_t v = m.T[i]; if (!need[i / 3]) { if (same[v] == NONE) same[v] = add(v, m.N[v]); m.T[i] = same[v]; continue; }
    const uint32_t q = place[v], a = start[q], b = start[q + 1], step = (b - a) / 256 + 1; V f = face[i / 3], s = f * weight[i];
    for (uint32_t k = a; k < b; k += step) if (list[k] != i && dot(f, face[list[k] / 3]) >= limit) s = s + face[list[k] / 3] * weight[list[k]];
    s = weight[i] > 0 || dot(s, s) > 0 ? unit(s) : f;
    uint32_t c = first[q]; while (c != NONE && !(dot(N[c], s) > .99995f && U[c].x == m.UV[v].x && U[c].y == m.UV[v].y && (!col || (C[c].x == m.C[v].x && C[c].y == m.C[v].y && C[c].z == m.C[v].z)) && (!rest || (R[c].x == m.Q[v].x && R[c].y == m.Q[v].y && R[c].z == m.Q[v].z)))) c = next[c];
    if (c == NONE) { c = add(v, s); next[c] = first[q]; first[q] = c; } m.T[i] = c;
  }
  m.P.swap(P); m.N.swap(N); m.UV.swap(U); m.C.swap(C); m.Q.swap(R);
}

// ---------- files, numbers and messages
using Bytes = vector<uint8_t>;
[[noreturn]] inline void stop(const string& path, const string& why) { fflush(stdout); fprintf(stderr, "\nCannot use the model %s\n%s\n", path.c_str(), why.c_str()); exit(2); }
inline void note(const string& path, const string& what) { fprintf(stderr, "Note, model %s: %s\n", path.c_str(), what.c_str()); }
inline bool readFile(const string& path, Bytes& b) {
  FILE* f = fopen(path.c_str(), "rb"); if (!f) return false; b.clear(); size_t n = 0, got; do { b.resize(n + std::max((size_t)65536, n / 2)); got = fread(&b[n], 1, b.size() - n, f); n += got; } while (got > 0); fclose(f); b.resize(n); return n > 0;
}
inline string folder(const string& p) { size_t i = p.find_last_of("/\\"); return i == string::npos ? "" : p.substr(0, i + 1); }
inline string leaf(const string& p) { size_t i = p.find_last_of("/\\"); return i == string::npos ? p : p.substr(i + 1); }
inline string lowerCase(string s) { for (auto& c : s) if (c >= 'A' && c <= 'Z') c = (char)(c + 32); return s; }
inline bool readNear(const string& dir, string file, Bytes& b) {  // files often name a folder of another computer, so also look right here
  for (auto& c : file) if (c == '\\') c = '/';
  for (const string& p : {dir + file, dir + leaf(file), dir + "textures/" + leaf(file), dir + "../textures/" + leaf(file)}) if (readFile(p, b)) return true;
  return false;
}
inline double number(const char*& p, const char* e) {  // fast, and the same in every language setting of the computer
  static const double ten[] = {1, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22};
  while (p < e && (*p == ' ' || *p == '\t')) p++;
  bool neg = false, dot = false, any = false; if (p < e && (*p == '-' || *p == '+')) neg = *p++ == '-'; uint64_t m = 0; int x = 0;
  for (; p < e; p++) { if (*p >= '0' && *p <= '9') { any = true; if (m < 100000000000000000ull) { m = m * 10 + (uint64_t)(*p - '0'); x -= dot; } else x += !dot; } else if (*p == '.' && !dot) dot = true; else break; }
  if (!any) { while (p < e && (unsigned char)*p > ' ') p++; return 0; }  // nan, inf or a word
  if (p < e && (*p == 'e' || *p == 'E')) { const char* q = p + 1; bool n = false; if (q < e && (*q == '-' || *q == '+')) n = *q++ == '-'; if (q < e && *q >= '0' && *q <= '9') { int k = 0; for (; q < e && *q >= '0' && *q <= '9'; q++) if (k < 9999) k = k * 10 + *q - '0'; x += n ? -k : k; p = q; } }
  double v = (double)m; if (x) v = x < 0 ? (x >= -22 ? v / ten[-x] : v * pow(10., x)) : (x <= 22 ? v * ten[x] : v * pow(10., x)); return neg ? -v : v;
}
inline float finite(double x) { return x > -1e18 && x < 1e18 ? (float)x : 0; }

inline float lin(float s) { return toLinear(s); }
struct Img { int w = 0, h = 0; unsigned char* d = nullptr; Img() {} Img(const Img&) = delete; Img& operator=(const Img&) = delete; ~Img() { clear(); } void clear() { if (d) stbi_image_free(d); d = nullptr; }
  string read(const uint8_t* p, size_t n) {  // empty = worked, otherwise the reason
    clear(); if (n >= 12 && !memcmp(p, "RIFF", 4) && !memcmp(p + 8, "WEBP", 4)) return "webp"; if (n >= 12 && !memcmp(p + 1, "KTX ", 4)) return "ktx2"; if (n >= 12 && !memcmp(p + 4, "ftypavif", 8)) return "avif"; if (n >= 4 && !memcmp(p, "DDS ", 4)) return "dds";
    int c; if (n && n < 0x7fffffff) d = stbi_load_from_memory(p, (int)n, &w, &h, &c, 4); if (d) return ""; const char* why = stbi_failure_reason(); return string("damaged or unknown picture") + (why ? string(" (") + why + ")" : ""); } };
// Cut a polygon with any number of corners into triangles, also when it is not convex (letters, floor plans)
template <class F> void polygon(const vector<V>& P, const vector<uint32_t>& q, F tri) {
  const int n = (int)q.size(); if (n < 3) return; if (n == 3) { tri(q[0], q[1], q[2]); return; }
  V s; for (int i = 0; i < n; i++) s = s + cross(P[q[i]] - P[q[0]], P[q[(i + 1) % n]] - P[q[0]]); V a = vabs(s); int k = a.x > a.y ? (a.x > a.z ? 0 : 2) : (a.y > a.z ? 1 : 2); const float dir = axis(s, k) < 0 ? -1.f : 1.f;
  auto side = [&](uint32_t A, uint32_t B, uint32_t C) { return axis(cross(P[B] - P[A], P[C] - P[A]), k) * dir; }; vector<uint32_t> r = q;
  while (r.size() > 3) {
    const int m = (int)r.size(); int ear = -1; float bestEar = -1e30f; if (n <= 400) for (int i = 0; i < m; i++) {
      uint32_t A = r[(i + m - 1) % m], B = r[i], C = r[(i + 1) % m]; float w = side(A, B, C); if (w <= 0) continue; bool ok = true;
      for (int j = 0; j < m && ok; j++) { uint32_t D = r[j]; if (D != A && D != B && D != C && side(A, B, D) >= 0 && side(B, C, D) >= 0 && side(C, A, D) >= 0) ok = false; }
      float good = w / (1e-30f + dot(P[C] - P[A], P[C] - P[A])); if (ok && good > bestEar) { bestEar = good; ear = i; if (m > 40) break; }
    }
    if (ear < 0) { for (size_t i = 1; i + 1 < r.size(); i++) tri(r[0], r[i], r[i + 1]); return; }
    tri(r[(ear + m - 1) % m], r[ear], r[(ear + 1) % m]); r.erase(r.begin() + ear);
  }
  tri(r[0], r[1], r[2]);
}

// ---------- JSON, the text part of glTF
struct J {
  char t = 0; double n = 0; string s; vector<J> a; vector<string> k;  // t: 0 nothing, b yes/no, n number, s text, a list, o object (names in k, values in a)
  static const J& none() { static const J j{}; return j; }
  const J& operator[](const char* key) const { if (t == 'o') for (size_t i = 0; i < k.size(); i++) if (k[i] == key) return a[i]; return none(); }
  const J& operator[](int i) const { return i >= 0 && (size_t)i < a.size() ? a[(size_t)i] : none(); }
  explicit operator bool() const { return t != 0; }
  float f(float d = 0) const { return t == 'n' ? finite(n) : d; }
  int i(int d = 0) const { return t == 'n' && n > -2e9 && n < 2e9 ? (int)n : d; }
  size_t u() const { return t == 'n' && n > 0 && n < 1e12 ? (size_t)n : 0; }
  int size() const { return (int)a.size(); }
  V v(V d) const { return a.size() >= 3 ? V{a[0].f(), a[1].f(), a[2].f()} : d; }
};
struct JsonReader {
  const char *p, *e; bool ok = true;
  void space() { while (p < e && (unsigned char)*p <= ' ') p++; }
  bool take(char c) { space(); if (p < e && *p == c) { p++; return true; } return false; }
  static void utf8(string& o, unsigned c) { if (c < 0x80) o += (char)c; else if (c < 0x800) { o += (char)(0xC0 | c >> 6); o += (char)(0x80 | (c & 63)); } else { o += (char)(0xE0 | c >> 12); o += (char)(0x80 | (c >> 6 & 63)); o += (char)(0x80 | (c & 63)); } }
  string text() {
    string o; if (!take('"')) { ok = false; return o; }
    while (p < e && *p != '"') {
      const char* q = p; while (q < e && *q != '"' && *q != '\\') q++; o.append(p, (size_t)(q - p)); p = q; if (p >= e || *p != '\\') continue; if (++p >= e) break; char c = *p++;
      if (c == 'u') { unsigned x = 0; for (int i = 0; i < 4 && p < e; i++, p++) { char h = (char)(*p | 32); x = x * 16 + (unsigned)(h >= '0' && h <= '9' ? h - '0' : h >= 'a' && h <= 'f' ? h - 'a' + 10 : 0); } utf8(o, x); }
      else o += c == 'n' ? '\n' : c == 't' ? '\t' : c == 'r' ? '\r' : c == 'b' || c == 'f' ? ' ' : c;
    }
    if (p < e) p++; else ok = false; return o;
  }
  J value(int depth = 0) {
    J v; space(); if (p >= e || depth > 96) { ok = false; return v; }  // glTF is never this deep, a broken file can be
    if (*p == '{' || *p == '[') {
      const bool o = *p++ == '{'; const char end = o ? '}' : ']'; v.t = o ? 'o' : 'a'; if (take(end)) return v;
      while (ok) { if (o) { v.k.push_back(text()); if (!take(':')) ok = false; } if (ok) v.a.push_back(value(depth + 1)); if (!ok || take(end)) break; if (!take(',')) ok = false; }
    } else if (*p == '"') { v.t = 's'; v.s = text(); }
    else if (*p == '-' || (*p >= '0' && *p <= '9')) { v.t = 'n'; v.n = number(p, e); }
    else { string w; while (p < e && *p >= 'a' && *p <= 'z' && w.size() < 6) w += *p++; if (w == "true" || w == "false") { v.t = 'b'; v.n = w == "true"; } else if (w != "null") ok = false; }
    return v;
  }
};

// ---------- glTF and glb
struct M34 { V x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}, t; V dir(V p) const { return x * p.x + y * p.y + z * p.z; } V point(V p) const { return dir(p) + t; } M34 operator*(const M34& b) const { return {dir(b.x), dir(b.y), dir(b.z), point(b.t)}; }
  bool mirror() const { return dot(cross(unit(x), unit(y)), unit(z)) < 0; } V normal(V n) const { V a = unit(x), b = unit(y), c = unit(z); float la = len(x), lb = len(y), lc = len(z), s = mirror() ? -1.f : 1.f; return unit(cross(b, c) * (n.x * s * lb * lc) + cross(c, a) * (n.y * s * lc * la) + cross(a, b) * (n.z * s * la * lb)); } };
inline M34 trs(V t, const float* q, V s) { float x = q[0], y = q[1], z = q[2], w = q[3], l = x * x + y * y + z * z + w * w, k = l > 0 ? 2 / l : 0; return {V{1 - k * (y * y + z * z), k * (x * y + w * z), k * (x * z - w * y)} * s.x, V{k * (x * y - w * z), 1 - k * (x * x + z * z), k * (y * z + w * x)} * s.y, V{k * (x * z + w * y), k * (y * z - w * x), 1 - k * (x * x + y * y)} * s.z, t}; }

struct Gltf {
  const string path, dir; Mesh& m; vector<char>& need; Bytes file; size_t bin = 0, binN = 0; J j; vector<Bytes> store; vector<char> got;
  struct Tex { int id = -1, set = 0; float ox = 0, oy = 0, turn = 0, sx = 1, sy = 1; }; struct Stuff { Tex colour, rough, normal, glow; V tint{1, 1, 1}; float alpha = 1, cut = -1; bool gone = false, used = false; }; vector<Stuff> mats;
  Img last; int lastId = -1; int skipped = 0, bad = 0, resting = 0;
  struct Span { const uint8_t* p = nullptr; size_t n = 0; };
  Gltf(const string& f, Mesh& mesh, vector<char>& nd) : path(f), dir(folder(f)), m(mesh), need(nd) {}
  [[noreturn]] void damaged(const string& what) const { stop(path, "The file is damaged or not finished (" + what + "). Download it again."); }

  bool fetch(const string& uri, Bytes& out) const {
    if (uri.compare(0, 5, "data:")) { string f; for (size_t i = 0; i < uri.size(); i++) { if (uri[i] == '%' && i + 2 < uri.size()) { f += (char)strtol(uri.substr(i + 1, 2).c_str(), nullptr, 16); i += 2; } else f += uri[i]; } return readNear(dir, f, out) || readNear(dir, uri, out); }
    size_t i = uri.find(','); if (i == string::npos) return false; uint32_t v = 0; int b = 0; out.clear(); out.reserve(uri.size() * 3 / 4);
    for (i++; i < uri.size(); i++) { char c = uri[i]; int d = c >= 'A' && c <= 'Z' ? c - 'A' : c >= 'a' && c <= 'z' ? c - 'a' + 26 : c >= '0' && c <= '9' ? c - '0' + 52 : c == '+' || c == '-' ? 62 : c == '/' || c == '_' ? 63 : -1; if (d < 0) continue; v = v << 6 | (uint32_t)d; b += 6; if (b >= 8) { b -= 8; out.push_back((uint8_t)(v >> b)); } }
    return true;
  }
  Span view(int id) {
    const J &v = j["bufferViews"][id], &b = j["buffers"][v["buffer"].i(-1)]; const int i = v["buffer"].i(-1); if (!v || !b) damaged("a data block is missing"); const string& uri = b["uri"].s; Span s;
    if (uri.empty()) {
      if (i != 0 || !binN) { if (v["extensions"]["EXT_meshopt_compression"] || v["extensions"]["KHR_meshopt_compression"]) stop(path, "The shape is packed with meshopt compression, which this small reader cannot open.\nFix: run  npx @gltf-transform/cli copy in.glb out.glb  (needs Node.js) and use out.glb,\nor open it in a 3D program that can read it, for example Blender, and export it as glb without compression."); damaged("the data is not in the file"); }
      s = {&file[bin], binN};
    } else { if (!got[i]) { got[i] = 1; if (!fetch(uri, store[i])) stop(path, "Its data file is missing: " + uri.substr(0, 120) + "\nFix: keep the .bin file and the textures folder next to the .gltf file, or download the .glb version (everything in one file)."); } s = {store[i].data(), store[i].size()}; }
    size_t o = v["byteOffset"].u(), n = v["byteLength"].u(); if (o > s.n || n > s.n - o) damaged("a data block is cut off"); return {s.p + o, n};
  }
  static size_t bytes(int comp) { return comp == 5120 || comp == 5121 ? 1 : comp == 5122 || comp == 5123 ? 2 : comp == 5125 || comp == 5126 ? 4 : 0; }
  static double one(const uint8_t* p, int c, bool norm) {
    switch (c) { case 5126: { float f; memcpy(&f, p, 4); return f; } case 5125: { uint32_t v; memcpy(&v, p, 4); return v; } case 5123: { uint16_t v; memcpy(&v, p, 2); return norm ? v / 65535. : v; } case 5122: { int16_t v; memcpy(&v, p, 2); return norm ? std::max(-1., v / 32767.) : v; } case 5121: return norm ? *p / 255. : *p; default: { int8_t v; memcpy(&v, p, 1); return norm ? std::max(-1., v / 127.) : v; } }
  }
  // All values of an accessor, want numbers per item (missing ones are 0). count tells how many items there are
  template <class X> vector<X> read(const J& id, int want, size_t& count) {
    count = 0; vector<X> o; const J& a = j["accessors"][id.i(-1)]; if (!a) return o;
    const int comp = a["componentType"].i(); const string& ty = a["type"].s; const size_t c = ty == "SCALAR" ? 1 : ty == "VEC2" ? 2 : ty == "VEC3" ? 3 : ty == "VEC4" ? 4 : ty == "MAT4" ? 16 : 0, cs = bytes(comp), item = c * cs, n = a["count"].u(); const bool norm = a["normalized"].n != 0;
    if (!item || !n) return o;
    if (n > 400000000u) damaged("impossible size");
    auto copy = [&](const J& from, size_t off, size_t n2, bool strided, const vector<uint32_t>* to) {
      const J& bv = j["bufferViews"][from.i(-1)]; Span s = view(from.i(-1)); size_t st = strided ? bv["byteStride"].u() : 0; if (!st) st = item; if (st > 4096 || off > s.n || (n2 - 1) * st + item > s.n - off) damaged("a list is cut off");
      const uint8_t* p = s.p + off; for (size_t i = 0; i < n2; i++, p += st) { size_t q = to ? (*to)[i] : i; if (q < n) for (size_t k = 0; k < c && k < (size_t)want; k++) o[q * want + k] = (X)one(p + k * cs, comp, norm); }
    };
    const J& sp = a["sparse"]; if (!a["bufferView"] && !sp) return o;
    if (a["bufferView"] ? n > view(a["bufferView"].i(-1)).n : n > 50000000u) damaged("a list is cut off");  // before any memory is taken
    o.assign(n * want, X(0)); if (a["bufferView"]) copy(a["bufferView"], a["byteOffset"].u(), n, true, nullptr);
    if (size_t k = sp["count"].u()) {
      const J &I = sp["indices"], &W = sp["values"]; const int ic = I["componentType"].i(); const size_t is = bytes(ic), off = I["byteOffset"].u(); Span s = view(I["bufferView"].i(-1)); if (!is || k > n || off > s.n || k * is > s.n - off) damaged("a list is cut off");
      vector<uint32_t> to(k); for (size_t i = 0; i < k; i++) to[i] = (uint32_t)one(s.p + off + i * is, ic, false); copy(W["bufferView"], W["byteOffset"].u(), k, false, &to);
    }
    count = n; return o;
  }
  static Tex tex(const J& t) { Tex r; if (!t) return r; r.id = t["index"].i(-1); const J& x = t["extensions"]["KHR_texture_transform"]; r.set = x["texCoord"].i(t["texCoord"].i(0)); r.ox = x["offset"][0].f(0); r.oy = x["offset"][1].f(0); r.sx = x["scale"][0].f(1); r.sy = x["scale"][1].f(1); r.turn = x["rotation"].f(0); return r; }
  bool picture(int id, bool tell) {  // opens picture number id into last. Says why when it cannot
    if (id < 0) return false;
    if (id == lastId) return last.d != nullptr;
    lastId = id; last.clear(); const J& t = j["textures"][id]; const J* src = &t["source"]; if (!*src) for (const J& x : t["extensions"].a) if (x["source"]) src = &x["source"];
    const J& im = j["images"][src->i(-1)]; string why = "it is missing"; if (im["bufferView"]) { Span s = view(im["bufferView"].i()); why = last.read(s.p, s.n); } else if (im["uri"]) { Bytes b; if (fetch(im["uri"].s, b)) why = last.read(b.data(), b.size()); else why = "file not found: " + im["uri"].s.substr(0, 120); }
    if (why.empty()) return true;
    if (!tell) return false;
    string fix = why == "ktx2" ? "a ktx2 picture cannot be opened here. Fix: npx @gltf-transform/cli ktxdecompress in.glb out.glb" : why == "webp" || why == "avif" ? "a " + why + " picture cannot be opened here. Fix: npx @gltf-transform/cli png --formats \"*\" in.glb out.glb" : "a picture cannot be opened: " + why;
    note(path, fix + ". For now this part gets one flat colour."); return false;
  }
  void materials() {
    for (const J& a : j["materials"].a) {
      Stuff t; Mesh::Part p; const J &pbr = a["pbrMetallicRoughness"], &ex = a["extensions"], &old = ex["KHR_materials_pbrSpecularGlossiness"], &f = old ? old["diffuseFactor"] : pbr["baseColorFactor"];
      t.tint = f.v({1, 1, 1}); t.alpha = f[3].f(1); t.colour = tex(old ? old["diffuseTexture"] : pbr["baseColorTexture"]); t.normal = tex(a["normalTexture"]); t.glow = tex(a["emissiveTexture"]); if (!old) t.rough = tex(pbr["metallicRoughnessTexture"]);
      Mat& m2 = p.mat; m2.color = t.tint; m2.rough = old ? 1 - old["glossinessFactor"].f(1) : pbr["roughnessFactor"].f(1); m2.metal = old ? 0 : pbr["metallicFactor"].f(1); m2.normalDepth = a["normalTexture"]["scale"].f(1);
      m2.glow = a["emissiveFactor"].v({0, 0, 0}) * ex["KHR_materials_emissive_strength"]["emissiveStrength"].f(1); m2.ior = ex["KHR_materials_ior"]["ior"].f(1.5f); m2.coat = ex["KHR_materials_clearcoat"]["clearcoatFactor"].f(0); m2.coatRough = ex["KHR_materials_clearcoat"]["clearcoatRoughnessFactor"].f(.05f);
      const float tr = ex["KHR_materials_transmission"]["transmissionFactor"].f(0); const J& vol = ex["KHR_materials_volume"]; if (tr > 0) { m2.glass = tr; m2.thin = !(vol["thicknessFactor"].f(0) > 0); m2.tint = m2.thin ? t.tint : vol["attenuationColor"].v({1, 1, 1}); m2.tintDepth = std::max(1e-4f, vol["attenuationDistance"].f(1)); }
      const string& mode = a["alphaMode"].s; if (mode == "MASK") t.cut = a["alphaCutoff"].f(.5f); if (mode == "BLEND") { t.gone = t.alpha < .04f; if (t.alpha < .7f && !t.gone) { m2.glass = 1 - t.alpha; m2.thin = true; m2.tint = t.tint; } else t.cut = .4f; t.alpha = 1; }
      p.name = a["name"].s; mats.push_back(t); m.parts.push_back(p);
    }
  }
  void pictures() {
    auto side = [&](const Tex& t, const char* k) { int w = j["samplers"][j["textures"][t.id]["sampler"].i(-1)][k].i(); return w == 33071 ? 1 : w == 33648 ? 2 : 0; };
    auto open = [&](const Tex& t, bool colour) -> Picture { if (t.id < 0 || !picture(t.id, true)) return nullptr; auto p = Pic::from(last.d, last.w, last.h, colour, Mesh::maxTexture); p->wrapU = side(t, "wrapS"); p->wrapV = side(t, "wrapT"); return p; };
    for (size_t i = 0; i < mats.size(); i++) if (mats[i].used) { Stuff& t = mats[i]; Mat& p = m.parts[i].mat; p.pic = open(t.colour, true); if (p.pic && t.cut >= 0) { bool any = false; for (size_t k = 3; k < p.pic->d.size() && !any; k += 4) any = p.pic->d[k] < 128; if (any) p.cut = t.cut; } p.normalPic = open(t.normal, false); p.roughPic = open(t.rough, false); if (maxOf(p.glow) > 0) p.glowPic = open(t.glow, true); }
  }
  void draw(const J& mesh, const M34& M, const vector<M34>& bones) {
    for (const J& pr : mesh["primitives"].a) {
      const int mode = pr["mode"].i(4); if (mode < 4 || mode > 6) { skipped++; continue; } const J& at = pr["attributes"]; size_t n, k;
      if (pr["extensions"]["KHR_draco_mesh_compression"] && !j["accessors"][at["POSITION"].i(-1)]["bufferView"]) stop(path, "The shape is packed with Draco compression, which this small reader cannot open.\nFix: open it in Blender (free) and export it as glb with Compression switched off,\nor run  npx @gltf-transform/cli copy in.glb out.glb  (needs Node.js) and use out.glb.");
      if (pr["targets"].size()) resting++;
      const vector<float> P = read<float>(at["POSITION"], 3, n); if (!n) continue; int part = pr["material"].i(-1); if (part < 0 || part >= (int)mats.size()) part = -1; if (part >= 0 && mats[part].gone) continue;
      if (part < 0) { for (size_t i = mats.size(); i < m.parts.size(); i++) part = (int)i; if (part < 0) { part = (int)m.parts.size(); m.parts.push_back({}); m.parts.back().name = "no material"; } } else mats[part].used = true;
      const Stuff plain, &mt = part < (int)mats.size() ? mats[part] : plain; const Tex& tx = mt.colour.id >= 0 ? mt.colour : mt.normal.id >= 0 ? mt.normal : mt.rough;
      vector<float> N = read<float>(at["NORMAL"], 3, k); if (k != n) N.clear(); vector<float> U = read<float>(at[("TEXCOORD_" + std::to_string(tx.set)).c_str()], 2, k); if (k != n) U.clear(); vector<float> K = read<float>(at["COLOR_0"], 3, k); if (k != n) K.clear();
      vector<float> W, B; if (!bones.empty()) { W = read<float>(at["WEIGHTS_0"], 4, k); if (k != n) W.clear(); B = read<float>(at["JOINTS_0"], 4, k); if (k != n) W.clear(); }
      if (m.P.size() + n > 1000000000u) damaged("impossible size");
      const uint32_t base = (uint32_t)m.P.size(); const float c = cosf(tx.turn), s = sinf(tx.turn); bool mirror = M.mirror(); if (!K.empty() || !m.C.empty()) m.C.resize(m.P.size(), V{1, 1, 1});
      for (size_t i = 0; i < n; i++) {
        M34 G = M; if (!W.empty()) { M34 g{{}, {}, {}, {}}; float sum = 0; for (int q = 0; q < 4; q++) { float w = W[i * 4 + q]; size_t b = (size_t)std::max(0.f, B[i * 4 + q]); if (!(w > 0) || b >= bones.size()) continue; const M34& o = bones[b]; g.x = g.x + o.x * w; g.y = g.y + o.y * w; g.z = g.z + o.z * w; g.t = g.t + o.t * w; sum += w; } if (sum > 0) { G = {g.x * (1 / sum), g.y * (1 / sum), g.z * (1 / sum), g.t * (1 / sum)}; if (!i) mirror = G.mirror(); } }
        m.P.push_back(G.point({P[i * 3], P[i * 3 + 1], P[i * 3 + 2]})); m.N.push_back(N.empty() ? V{} : G.normal({N[i * 3], N[i * 3 + 1], N[i * 3 + 2]}));
        V2 t; if (!U.empty()) { float x = finite(U[i * 2]) * tx.sx, y = finite(U[i * 2 + 1]) * tx.sy; t = {c * x + s * y + tx.ox, -s * x + c * y + tx.oy}; } m.UV.push_back(t);
        if (!K.empty()) m.C.push_back({clamp(finite(K[i * 3])), clamp(finite(K[i * 3 + 1])), clamp(finite(K[i * 3 + 2]))}); else if (!m.C.empty()) m.C.push_back({1, 1, 1});
      }
      size_t ni; vector<uint32_t> I = read<uint32_t>(pr["indices"], 1, ni); if (!ni) { if (pr["indices"]) continue; I.resize(n); for (size_t i = 0; i < n; i++) I[i] = (uint32_t)i; ni = n; }
      auto tri = [&](uint32_t a, uint32_t b, uint32_t d) { if (a >= n || b >= n || d >= n) { bad++; return; } if (mirror) std::swap(b, d); m.T.insert(m.T.end(), {base + a, base + b, base + d}); m.triPart.push_back(part); need.push_back(N.empty()); };
      if (mode == 4) for (size_t i = 0; i + 2 < ni; i += 3) tri(I[i], I[i + 1], I[i + 2]); else if (mode == 5) for (size_t i = 0; i + 2 < ni; i++) tri(I[i], I[i + 1 + i % 2], I[i + 2 - i % 2]); else for (size_t i = 1; i + 1 < ni; i++) tri(I[0], I[i], I[i + 1]);
    }
  }
  void load(Bytes&& data) {
    file.swap(data); const char* p = (const char*)file.data(); size_t n = file.size(); auto u32 = [&](size_t o) { uint32_t v; memcpy(&v, &file[o], 4); return (size_t)v; };
    if (n >= 20 && !memcmp(p, "glTF", 4)) {
      if (u32(4) != 2) stop(path, "This is the old glTF " + std::to_string(u32(4)) + " format.\nFix: look for a newer download of the model, or open it in a 3D program and export it as glb (glTF 2.0).");
      if (u32(8) > n) damaged(std::to_string(n) + " of " + std::to_string(u32(8)) + " bytes arrived");
      size_t c = 12, tn = 0; const char* text = nullptr; while (c + 8 <= n) { size_t l = u32(c), type = u32(c + 4); if (l > n - c - 8) damaged("a block is cut off"); if (type == 0x4E4F534A && !text) { text = p + c + 8; tn = l; } if (type == 0x004E4942 && !binN && l) { bin = c + 8; binN = l; } c += 8 + (l + 3) / 4 * 4; if (c > n) break; }
      if (!text) damaged("no description inside");
      p = text; n = tn;
    } else if (n >= 3 && !memcmp(p, "\xEF\xBB\xBF", 3)) { p += 3; n -= 3; }
    JsonReader r{p, p + n}; j = r.value(); if (!r.ok || j.t != 'o') damaged("the description cannot be read, near letter " + std::to_string(r.p - p));
    const string ver = j["asset"]["version"].s; if (j["meshes"].t == 'o' || ver.compare(0, 2, "1.") == 0) stop(path, "This is the old glTF 1 format.\nFix: look for a newer download of the model, or open it in a 3D program and export it as glb (glTF 2.0).");
    store.resize((size_t)j["buffers"].size()); got.assign(store.size(), 0); materials();
    const J &nodes = j["nodes"], &scenes = j["scenes"]; const int nn = nodes.size(); vector<M34> G((size_t)nn); vector<char> seen((size_t)nn, 0), child((size_t)nn, 0); vector<int> order; struct Item { int node; M34 M; bool show; }; vector<Item> todo;
    auto walk = [&] { while (!todo.empty()) { Item it = todo.back(); todo.pop_back(); if (it.node < 0 || it.node >= nn || seen[it.node]) continue; const J& a = nodes[it.node]; const J &mx = a["matrix"], &q = a["rotation"]; seen[it.node] = 1;
      M34 L; if (mx.size() == 16) { auto col = [&](int k) { return V{mx[k * 4].f(), mx[k * 4 + 1].f(), mx[k * 4 + 2].f()}; }; L = {col(0), col(1), col(2), col(3)}; } else { float r4[4] = {q[0].f(0), q[1].f(0), q[2].f(0), q[3].f(1)}; L = trs(a["translation"].v({0, 0, 0}), r4, a["scale"].v({1, 1, 1})); }
      const J& vis = a["extensions"]["KHR_node_visibility"]["visible"]; const bool show = it.show && !(vis && vis.n == 0); G[it.node] = it.M * L; if (show) order.push_back(it.node); const J& kids = a["children"]; for (int k = kids.size() - 1; k >= 0; k--) todo.push_back({kids[k].i(-1), G[it.node], show}); } };
    const J& roots = scenes[j["scene"].i(0)]["nodes"]; for (int k = roots.size() - 1; k >= 0; k--) todo.push_back({roots[k].i(-1), M34(), true}); walk();
    for (const J& a : nodes.a) for (const J& c : a["children"].a) { int k = c.i(-1); if (k >= 0 && k < nn) child[k] = 1; }
    const bool noScene = order.empty(); for (int k = nn - 1; k >= 0; k--) if (!child[k]) todo.push_back({k, M34(), noScene}); walk();  // bones may stand outside the scene
    for (int k : order) {
      const J& a = nodes[k]; const J& mesh = j["meshes"][a["mesh"].i(-1)]; if (!mesh) continue; vector<M34> bones; size_t c;
      const J& skin = j["skins"][a["skin"].i(-1)]; if (skin) { resting++; vector<float> b = read<float>(skin["inverseBindMatrices"], 16, c); for (int i = 0; i < skin["joints"].size(); i++) { M34 I; if ((size_t)i < c) { const float* f = &b[(size_t)i * 16]; I = {{f[0], f[1], f[2]}, {f[4], f[5], f[6]}, {f[8], f[9], f[10]}, {f[12], f[13], f[14]}}; } int q = skin["joints"][i].i(-1); bones.push_back(q >= 0 && q < nn ? G[q] * I : I); } }
      const J& in = a["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]; if (!in) { draw(mesh, G[k], bones); continue; }
      size_t ct, cr, cs; vector<float> t = read<float>(in["TRANSLATION"], 3, ct), q = read<float>(in["ROTATION"], 4, cr), s = read<float>(in["SCALE"], 3, cs); c = std::max(ct, std::max(cr, cs)); const float unitQ[4] = {0, 0, 0, 1};
      for (size_t i = 0; i < c; i++) draw(mesh, G[k] * trs(i < ct ? V{t[i * 3], t[i * 3 + 1], t[i * 3 + 2]} : V{}, i < cr ? &q[i * 4] : unitQ, i < cs ? V{s[i * 3], s[i * 3 + 1], s[i * 3 + 2]} : V{1, 1, 1}), bones);
    }
    if (!nn) for (const J& mesh : j["meshes"].a) draw(mesh, M34(), {});
    pictures(); if (skipped) note(path, std::to_string(skipped) + " pieces are only lines or points and are left out."); if (bad) note(path, std::to_string(bad) + " broken triangles are left out.");
    if (resting) note(path, "it can move by itself (bones or shape keys). It is used in its rest pose.");
  }
};

// ---------- text formats
struct Line {  // reads one line of an .obj or .mtl file word by word. A \ at the end joins two lines
  const char *&p, *e;
  void space() { for (;;) { while (p < e && (unsigned char)*p <= ' ' && *p != '\n') p++; const char* q = p; if (q < e && *q == '\\') { q++; if (q < e && *q == '\r') q++; if (q < e && *q == '\n') { p = q + 1; continue; } } return; } }
  bool more() { space(); return p < e && *p != '\n' && *p != '#'; }
  string word() { space(); const char* a = p; while (p < e && (unsigned char)*p > ' ') p++; return string(a, (size_t)(p - a)); }
  string rest() { space(); const char* a = p; while (p < e && *p != '\n' && *p != '\r') p++; const char* b = p; while (b > a && (unsigned char)b[-1] <= ' ') b--; return string(a, (size_t)(b - a)); }
  float num() { space(); return finite(number(p, e)); }
  void next() { while (p < e && *p != '\n') p++; if (p < e) p++; }
};
inline void readMtl(const string& path, const string& file, Mesh& m, std::map<string, int>& ids) {
  Bytes f; const string dir = folder(path); if (!readNear(dir, file, f)) { note(path, "the colour file " + file + " is missing, so all parts get the same grey. Keep the .mtl next to the .obj."); return; }
  const char *p = (const char*)f.data(), *e = p + f.size(); int cur = -1;
  while (p < e) {
    Line l{p, e}; string w = lowerCase(l.word()); if (w == "newmtl") { string n = l.rest(); auto it = ids.find(n); if (it == ids.end()) { cur = ids[n] = (int)m.parts.size(); m.parts.push_back({}); m.parts.back().name = n; } else cur = it->second; }
    else if (cur >= 0) {
      Mesh::Part& q = m.parts[cur];
      if (w == "kd" && l.more()) { float r = l.num(), g = l.more() ? l.num() : r, b = l.more() ? l.num() : r; q.mat.color = {lin(clamp(r)), lin(clamp(g)), lin(clamp(b))}; }
      else if (w == "ns") q.mat.rough = clamp(powf(2 / (l.num() + 2), .25f), .03f, 1); else if (w == "pr") q.mat.rough = clamp(l.num()); else if (w == "pm") q.mat.metal = clamp(l.num());
      else if (w == "ke") { V g; g.x = l.num(); g.y = l.more() ? l.num() : g.x; g.z = l.more() ? l.num() : g.x; q.mat.glow = g; } else if (w == "d" || w == "tr") { float d = clamp(l.num()); if (w == "tr") d = 1 - d; if (d < .9f) { q.mat.glass = 1 - d; q.mat.thin = true; } }
      else if (w == "map_kd" || w == "norm" || w == "map_pr") {
        string file2; while (l.more()) { const char* back = p; string o = l.word(); if (o.size() > 1 && o[0] == '-' && file2.empty()) { int n = o == "-s" || o == "-o" || o == "-t" ? 3 : o == "-mm" ? 2 : 1; while (n-- > 0 && l.more()) { back = p; string a = l.word(); if (n < 2 && o != "-clamp" && o != "-blendu" && o != "-blendv" && o != "-imfchan" && a.find_first_not_of("0123456789.-+eE") != string::npos) { p = back; break; } } continue; } p = back; file2 = l.rest(); }
        Bytes b; Img im; string why = readNear(dir, file2, b) ? im.read(b.data(), b.size()) : "file not found"; if (why.empty()) { auto pc = Pic::from(im.d, im.w, im.h, w == "map_kd", Mesh::maxTexture); if (w == "map_kd") { q.mat.pic = pc; q.mat.color = {1, 1, 1}; for (size_t k = 3; k < pc->d.size(); k += 4) if (pc->d[k] < 100) { q.mat.cut = .4f; break; } } else if (w == "norm") q.mat.normalPic = pc; } else note(path, "the picture " + file2 + " cannot be used (" + why + "). This part gets one flat colour.");
      }
    }
    l.next();
  }
}
inline void readObj(const string& path, const Bytes& f, Mesh& m, vector<char>& need) {
  const char *p = (const char*)f.data(), *e = p + f.size(); vector<V> P, N; vector<V2> U; vector<V> C; struct Key { int t, n; uint32_t next; }; vector<uint32_t> first, face; vector<Key> key; vector<int> partOf; std::map<string, int> ids; int part = -1; size_t bad = 0; bool colours = false;
  auto index = [&](int have) { bool neg = p < e && *p == '-'; if (neg) p++; long long v = 0; while (p < e && *p >= '0' && *p <= '9') { if (v < 4000000000ll) v = v * 10 + (*p - '0'); p++; } return neg ? (int)std::max(-1ll, have - v) : v > have ? -2 : (int)v - 1; };  // -1 = not given
  while (p < e) {
    Line l{p, e}; l.space(); const char* a = p; while (p < e && (unsigned char)*p > ' ') p++; const size_t n = (size_t)(p - a);
    if (n == 1 && *a == 'v') { V q; q.x = l.num(); q.y = l.num(); q.z = l.num(); P.push_back(q); first.push_back(NONE); float c[4]; int k = 0; while (k < 4 && l.more()) c[k++] = l.num(); if (k >= 3) { if (!colours) { colours = true; C.assign(P.size() - 1, V{1, 1, 1}); } const float* r = c + (k == 4); C.push_back({lin(clamp(r[0])), lin(clamp(r[1])), lin(clamp(r[2]))}); } else if (colours) C.push_back({1, 1, 1}); }
    else if (n == 2 && a[0] == 'v' && a[1] == 'n') { V q; q.x = l.num(); q.y = l.num(); q.z = l.num(); N.push_back(q); }
    else if (n == 2 && a[0] == 'v' && a[1] == 't') { V2 q; q.x = l.num(); q.y = l.more() ? 1 - l.num() : 0; U.push_back(q); }
    else if (n == 1 && *a == 'f') {
      if (part < 0) { part = (int)m.parts.size(); m.parts.push_back({}); m.parts.back().name = "no material"; }
      face.clear(); bool missing = false, ok = true;
      while (l.more()) {
        const char* before = p; int v = index((int)P.size()), t = -1, nn = -1; if (p < e && *p == '/') { p++; if (p < e && *p != '/') t = index((int)U.size()); if (p < e && *p == '/') { p++; nn = index((int)N.size()); } } if (p == before || (p < e && (unsigned char)*p > ' ')) { l.word(); ok = false; }
        if (v < 0 || v >= (int)P.size()) { ok = false; continue; } if (t < 0 || t >= (int)U.size()) t = -1; if (nn < 0 || nn >= (int)N.size()) nn = -1; missing = missing || nn < 0;
        uint32_t c = first[v]; while (c != NONE && (key[c].t != t || key[c].n != nn)) c = key[c].next;
        if (c == NONE) { c = (uint32_t)m.P.size(); m.P.push_back(P[v]); m.N.push_back(nn < 0 ? V{} : unit(N[nn])); m.UV.push_back(t < 0 ? V2{} : U[t]); if (colours) { m.C.resize(m.P.size() - 1, V{1, 1, 1}); m.C.push_back(C[v]); } key.push_back({t, nn, first[v]}); first[v] = c; }
        if (face.empty() || face.back() != c) face.push_back(c);
      }
      while (face.size() > 3 && face.front() == face.back()) face.pop_back();
      if (!ok || face.size() < 3) bad++; else polygon(m.P, face, [&](uint32_t x, uint32_t y, uint32_t z) { m.T.insert(m.T.end(), {x, y, z}); m.triPart.push_back(part); need.push_back(missing); });
    } else if (n == 6 && !memcmp(a, "usemtl", 6)) { string w = l.rest(); auto it = ids.find(w); if (it == ids.end()) { part = ids[w] = (int)m.parts.size(); m.parts.push_back({}); m.parts.back().name = w; } else part = it->second; }
    else if (n == 6 && !memcmp(a, "mtllib", 6)) readMtl(path, l.rest(), m, ids);
    l.next();
  }
  if (colours) m.C.resize(m.P.size(), V{1, 1, 1}); if (bad) note(path, std::to_string(bad) + " broken faces are left out.");
}
inline void readStl(const string& path, const Bytes& f, Mesh& m, vector<char>& need) {
  uint32_t n = 0; if (f.size() >= 84) memcpy(&n, &f[80], 4); const bool text = f.size() > 5 && !memcmp(f.data(), "solid", 5), binary = f.size() >= 84 && (84 + (size_t)n * 50 == f.size() || !text);
  if (binary) { size_t have = (f.size() - 84) / 50; if (n > have) stop(path, "The file is not finished: " + std::to_string(have) + " of " + std::to_string(n) + " triangles arrived. Download it again."); m.P.resize((size_t)n * 3); for (size_t i = 0; i < n; i++) for (int k = 0; k < 3; k++) { float q[3]; memcpy(q, &f[84 + i * 50 + 12 + k * 12], 12); m.P[i * 3 + k] = {q[0], q[1], q[2]}; } }
  else { const char *p = (const char*)f.data(), *e = p + f.size(); while (p < e) { while (p < e && (unsigned char)*p <= ' ') p++; const char* a = p; while (p < e && (unsigned char)*p > ' ') p++; if (p - a == 6 && lowerCase(string(a, 6)) == "vertex") { V q; q.x = finite(number(p, e)); q.y = finite(number(p, e)); q.z = finite(number(p, e)); m.P.push_back(q); } } m.P.resize(m.P.size() / 3 * 3); }
  const size_t c = m.P.size(); m.N.resize(c); m.UV.resize(c); m.T.resize(c); for (size_t i = 0; i < c; i++) m.T[i] = (uint32_t)i; m.triPart.assign(c / 3, 0); need.assign(c / 3, 1); m.parts.resize(1); m.parts[0].name = "stl";
}
inline void readPly(const string& path, const Bytes& f, Mesh& m, vector<char>& need) {
  const char *p = (const char*)f.data(), *e = p + f.size(); struct Prop { int type, count, use; }; struct Elem { string name; size_t n; vector<Prop> props; }; vector<Elem> el; int mode = 0; string pic; bool done = false;  // mode: 0 text, 1 little, 2 big
  auto type = [](const string& t) { return t == "char" || t == "int8" ? 1 : t == "uchar" || t == "uint8" ? 2 : t == "short" || t == "int16" ? 3 : t == "ushort" || t == "uint16" ? 4 : t == "int" || t == "int32" ? 5 : t == "uint" || t == "uint32" ? 6 : t == "float" || t == "float32" ? 7 : t == "double" || t == "float64" ? 8 : 0; };
  auto bad = [&](const string& w) { stop(path, "The .ply file is damaged or not finished (" + w + "). Download it again."); };
  while (p < e && !done) {
    Line l{p, e}; string w = l.word(); if (w == "format") { string t = l.word(); mode = t == "ascii" ? 0 : t == "binary_little_endian" ? 1 : 2; } else if (w == "comment") { if (l.word() == "TextureFile") pic = l.rest(); } else if (w == "element") { string n = l.word(); double c = number(p, e); if (c < 0 || c > 1e9) bad("impossible size"); el.push_back({n, (size_t)c, {}}); }
    else if (w == "property" && !el.empty()) { string t = l.word(); Prop q{0, 0, -1}; if (t == "list") { q.count = type(l.word()); t = l.word(); if (!q.count) bad("unknown number type"); } q.type = type(t); if (!q.type) bad("unknown number type"); string n = l.word(); const char* names[] = {"x", "y", "z", "nx", "ny", "nz", "red", "green", "blue", "s", "t", "u", "v", "texture_u", "texture_v", "diffuse_red", "diffuse_green", "diffuse_blue", "r", "g", "b"}; const int uses[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 10, 9, 10, 6, 7, 8, 6, 7, 8}; if (!q.count) { for (int i = 0; i < 21; i++) if (n == names[i]) q.use = uses[i]; } else if (n == "vertex_indices" || n == "vertex_index") q.use = 20; el.back().props.push_back(q); }
    else if (w == "end_header") done = true;
    l.next();
  }
  if (!done) bad("no end of the header");
  auto value = [&](int t) -> double {
    if (!mode) { while (p < e && (unsigned char)*p <= ' ') p++; if (p >= e) bad("too few numbers"); return number(p, e); }
    static const int size[] = {0, 1, 1, 2, 2, 4, 4, 4, 8}; const int s = size[t]; if (e - p < s) bad("too few numbers"); unsigned char b[8]; for (int i = 0; i < s; i++) b[mode == 2 ? s - 1 - i : i] = (unsigned char)p[i]; p += s;
    switch (t) { case 1: return (signed char)b[0]; case 2: return b[0]; case 3: { int16_t v; memcpy(&v, b, 2); return v; } case 4: { uint16_t v; memcpy(&v, b, 2); return v; } case 5: { int32_t v; memcpy(&v, b, 4); return v; } case 6: { uint32_t v; memcpy(&v, b, 4); return v; } case 7: { float v; memcpy(&v, b, 4); return v; } default: { double v; memcpy(&v, b, 8); return v; } }
  };
  bool hasN = false, hasC = false, hasU = false; vector<uint32_t> face, clean; size_t broken = 0;
  for (auto& q : el) {
    const bool vert = q.name == "vertex"; if (vert && q.n > f.size()) bad("impossible size"); if (vert) for (auto& r : q.props) { hasN = hasN || r.use == 3; hasC = hasC || r.use == 6; hasU = hasU || r.use == 9; if (r.use >= 6 && r.use <= 8) r.count = 0; }
    for (size_t i = 0; i < q.n; i++) {
      float s[11] = {}; if (q.props.empty()) break;
      for (auto& r : q.props) {
        if (!r.count) { double v = value(r.type); if (vert && r.use >= 0 && r.use < 11) s[r.use] = r.use >= 6 && r.use <= 8 ? (float)(r.type == 2 ? v / 255 : r.type == 4 ? v / 65535 : r.type < 7 ? v / 255 : v) : finite(v); continue; }
        const double c = value(r.count); if (c < 0 || c > 1e6) bad("impossible size"); if (r.use == 20) face.clear(); for (int k = 0; k < (int)c; k++) { double v = value(r.type); if (r.use == 20) face.push_back(v >= 0 && v < 4e9 ? (uint32_t)v : NONE); }
        if (r.use == 20 && q.name == "face") { bool ok = face.size() >= 3; for (auto v : face) ok = ok && v < m.P.size(); if (!ok) { broken++; continue; } polygon(m.P, face, [&](uint32_t x, uint32_t y, uint32_t z) { m.T.insert(m.T.end(), {x, y, z}); m.triPart.push_back(0); need.push_back(!hasN); }); }
      }
      if (vert) { m.P.push_back({s[0], s[1], s[2]}); m.N.push_back(hasN ? unit({s[3], s[4], s[5]}) : V{}); m.UV.push_back({s[9], hasU ? 1 - s[10] : 0}); if (hasC) m.C.push_back({lin(clamp(s[6])), lin(clamp(s[7])), lin(clamp(s[8]))}); }
    }
  }
  m.parts.resize(1); m.parts[0].name = "ply"; if (hasC) m.parts[0].mat.color = {1, 1, 1}; if (broken) note(path, std::to_string(broken) + " broken faces are left out.");
  if (m.T.empty()) stop(path, "This .ply has " + std::to_string(m.P.size()) + " points but no surface (a scan or a Gaussian splat).\nFix: look for a mesh version, or make a surface in MeshLab or Blender and save that as .glb.");
  if (hasU && !pic.empty()) { Bytes b; Img im; string why = readNear(folder(path), pic, b) ? im.read(b.data(), b.size()) : "file not found"; if (why.empty()) { m.parts[0].mat.pic = Pic::from(im.d, im.w, im.h, true, Mesh::maxTexture); m.parts[0].mat.color = {1, 1, 1}; } else note(path, "the picture " + pic + " cannot be used (" + why + ")."); }
}
}  // namespace meshio

inline Mesh Mesh::load(const string& path) {
  using namespace meshio; Mesh m; vector<char> need;
  try {
    Bytes f; m.name = leaf(path); if (!readFile(path, f)) stop(path, "The file was not found or is empty. Check the name and the folder you start the program from.");
    const char* s = (const char*)f.data(); const string ext = lowerCase(path.substr(std::min(path.size(), path.find_last_of('.') == string::npos ? path.size() : path.find_last_of('.')))), head = lowerCase(string(s, std::min(f.size(), (size_t)64))); const size_t at0 = head.find_first_not_of(" \t\r\n");
    if (at0 != string::npos && head[at0] == '<' && ext != ".dae") stop(path, "This is a web page, not a model. Open the page in a browser and use its Download or Raw button.");
    if (head.compare(0, 11, "version htt") == 0) stop(path, "This is only a Git LFS pointer, not the model. Use the Download button on the page, or run  git lfs pull.");
    if (head.compare(0, 4, "gltf") == 0 || ext == ".gltf" || ext == ".glb") { Gltf g(path, m, need); g.load(std::move(f)); }
    else if (ext == ".ply" || head.compare(0, 4, "ply\n") == 0 || head.compare(0, 4, "ply\r") == 0) readPly(path, f, m, need);
    else if (ext == ".stl") readStl(path, f, m, need); else if (ext == ".obj") readObj(path, f, m, need);
    else stop(path, "Only .glb, .gltf, .obj, .stl and .ply can be read, this is \"" + ext + "\".\nFix: unzip it first if it is a .zip; open other formats in Blender (free) and use File > Export > glTF 2.0 (.glb).");
    size_t k = 0; for (size_t t = 0; t < m.T.size() / 3; t++) { bool ok = true; for (int c = 0; c < 3; c++) { V p = m.P[m.T[t * 3 + c]]; ok = ok && fabsf(p.x) < 1e18f && fabsf(p.y) < 1e18f && fabsf(p.z) < 1e18f; } if (!ok) continue; for (int c = 0; c < 3; c++) m.T[k * 3 + c] = m.T[t * 3 + c]; m.triPart[k] = m.triPart[t]; need[k++] = need[t]; }
    if (k * 3 < m.T.size()) note(path, std::to_string(m.T.size() / 3 - k) + " triangles without a real position are left out.");
    m.T.resize(k * 3); m.triPart.resize(k); need.resize(k);
    if (!k) stop(path, "There is no surface in this file (no triangles).");
    if (k > 200000000u) stop(path, "It has too many triangles. Make it smaller in Blender with the Decimate modifier.");
    bool any = false; for (char c : need) any = any || c; if (any) crease(m, 40, need);
    for (int p : m.triPart) m.parts[p].tris++; m.own = true; m.bounds();
  } catch (const std::exception&) { stop(path, "There is not enough memory for it, or the file is damaged. Try a smaller version of the model (Blender: Decimate modifier)."); }
  return m;
}

inline Mesh& Mesh::smoothNormals(float deg) { if (N.size() != P.size()) N.assign(P.size(), {}); if (UV.size() != P.size()) UV.assign(P.size(), {}); meshio::crease(*this, deg, vector<char>(T.size() / 3, 1)); return dirty(); }
inline Mesh& Mesh::fit(float size) { bounds(); V d = hi - lo; float big = maxOf(d); if (!(big > 0)) return *this; const float s = size / big; const V o = {-(lo.x + hi.x) / 2 * s, -lo.y * s, -(lo.z + hi.z) / 2 * s}; for (auto& p : P) p = p * s + o; fitted = size; return dirty(); }
inline Mesh& Mesh::add(const Mesh& m, const Xf& x) {
  const uint32_t b = (uint32_t)P.size(); const bool flip = dot(cross(x.x, x.y), x.z) < 0; const bool c = !C.empty() || !m.C.empty(); if (c) C.resize(b, V{1, 1, 1}); if (Q.empty()) Q = P;
  for (size_t i = 0; i < m.P.size(); i++) { P.push_back(x.point(m.P[i])); N.push_back(x.normal(m.N[i])); UV.push_back(i < m.UV.size() ? m.UV[i] : V2{}); if (c) C.push_back(m.C.empty() ? V{1, 1, 1} : m.C[i]); Q.push_back(x.t + m.rest(i) * x.scale()); }
  for (size_t i = 0; i + 2 < m.T.size(); i += 3) { T.push_back(b + m.T[i]); T.push_back(b + m.T[i + (flip ? 2 : 1)]); T.push_back(b + m.T[i + (flip ? 1 : 2)]); }
  // a mesh with its own materials keeps them under new numbers; plain ones keep the number they have
  const int base = m.own ? (int)parts.size() : 0; for (int p : m.triPart) triPart.push_back(p + base); if (m.own) { parts.insert(parts.end(), m.parts.begin(), m.parts.end()); own = true; } else if (parts.size() < m.parts.size()) parts.resize(m.parts.size()); return dirty();
}
inline Mesh& Mesh::drop(const string& part) {
  size_t k = 0, n = triPart.size(); vector<char> out(parts.size()); for (size_t i = 0; i < parts.size(); i++) out[i] = parts[i].name.find(part) != string::npos; for (int p : triPart) k += !out[p];
  if (!k || k == n) { fprintf(stderr, "Note, model %s: drop(\"%s\") %s\n", name.c_str(), part.c_str(), k ? "found no part with this name, see info()" : "would leave nothing, so it is ignored"); return *this; }
  k = 0; for (size_t t = 0; t < n; t++) { if (out[triPart[t]]) continue; for (int c = 0; c < 3; c++) T[k * 3 + c] = T[t * 3 + c]; triPart[k++] = triPart[t]; } T.resize(k * 3); triPart.resize(k); for (size_t i = 0; i < parts.size(); i++) if (out[i]) parts[i].tris = 0;
  Box3 b; for (auto i : T) b.add(P[i]); vector<uint32_t> to(P.size(), meshio::NONE); size_t m = 0; for (auto& i : T) { if (to[i] == meshio::NONE) to[i] = (uint32_t)m++; } auto pack = [&](auto& a) { if (a.empty()) return; auto c = a; c.resize(m); for (size_t i = 0; i < to.size(); i++) if (to[i] != meshio::NONE) c[to[i]] = a[i]; a.swap(c); }; pack(P); pack(N); pack(UV); pack(C); pack(Q); for (auto& i : T) i = to[i]; dirty(); return fitted > 0 ? fit(fitted) : *this;
}
inline Mesh& Mesh::finer(int times) {
  while (times-- > 0) { std::map<std::pair<uint32_t, uint32_t>, uint32_t> mid; vector<uint32_t> T2; vector<int> part2; T2.reserve(T.size() * 4); auto half = [&](uint32_t a, uint32_t b) { auto k = std::make_pair(std::min(a, b), std::max(a, b)); auto it = mid.find(k); if (it != mid.end()) return it->second; uint32_t n = (uint32_t)P.size(); P.push_back((P[a] + P[b]) * .5f); N.push_back(norm(N[a] + N[b])); UV.push_back((UV[a] + UV[b]) * .5f); if (!C.empty()) C.push_back((C[a] + C[b]) * .5f); if (!Q.empty()) Q.push_back((Q[a] + Q[b]) * .5f); mid[k] = n; return n; };
    for (size_t i = 0; i + 2 < T.size(); i += 3) { uint32_t a = T[i], b = T[i + 1], c = T[i + 2], x = half(a, b), y = half(b, c), z = half(c, a); for (uint32_t q : {a, x, z, x, b, y, z, y, c, x, y, z}) T2.push_back(q); for (int k = 0; k < 4; k++) part2.push_back(triPart[i / 3]); } T.swap(T2); triPart.swap(part2); } return dirty();
}
inline string Mesh::info() const {
  char b[400]; V d = hi - lo; snprintf(b, sizeof b, "%s: %d triangles, %d points, %.3g wide x %.3g high x %.3g deep\n", name.c_str(), (int)(T.size() / 3), (int)P.size(), d.x, d.y, d.z); string s = b; int shown = 0, more = 0;
  for (size_t i = 0; i < parts.size(); i++) { const Part& p = parts[i]; if (!p.tris) continue; if (++shown > 40) { more++; continue; } auto c = [](float x) { return (int)(clamp(toScreen(x)) * 255 + .5f); }; snprintf(b, sizeof b, "  part %d \"%.60s\": %d triangles, colour #%02X%02X%02X, metal %.2f, rough %.2f", (int)i, p.name.c_str(), p.tris, c(p.mat.color.x), c(p.mat.color.y), c(p.mat.color.z), p.mat.metal, p.mat.rough); s += b; if (p.mat.pic) { snprintf(b, sizeof b, ", picture %d x %d%s", p.mat.pic->w, p.mat.pic->h, p.mat.cut < 0 ? "" : " with cut-outs"); s += b; } if (p.mat.normalPic) s += ", relief picture"; if (p.mat.glass > 0) s += ", see-through"; if (p.mat.lampLike()) s += ", glows"; s += "\n"; }
  if (more) s += "  and " + std::to_string(more) + " more parts\n";
  if (!C.empty()) s += "  the points carry colours\n";
  if (name.size() > 4 && meshio::lowerCase(name.substr(name.size() - 4)) == ".stl") s += "  (if it lies on its back, use upright('z'))\n";
  return s;
}

// ---------- ready shapes. In metres. They stand on y = 0 and are centred on x and z, except sphere, torus and ring (centre at 0)
namespace make {
inline Mesh done(Mesh& m, float smoothDeg = -1) { if (m.UV.size() != m.P.size()) m.UV.resize(m.P.size()); if (m.triPart.size() != m.T.size() / 3) m.triPart.assign(m.T.size() / 3, 0); if (m.parts.empty()) m.parts.resize(1); if (smoothDeg >= 0) m.smoothNormals(smoothDeg); m.dirty(); return std::move(m); }
inline void quad(Mesh& m, uint32_t a, uint32_t b, uint32_t c, uint32_t d) { for (uint32_t q : {a, b, c, a, c, d}) m.T.push_back(q); }
// a grid of points nu x nv, wrapped round in u and v if wanted
inline void grid(Mesh& m, int nu, int nv, bool wrapU = false, bool wrapV = false, bool flip = false) { const uint32_t b = (uint32_t)m.P.size() - nu * nv; const int eu = wrapU ? nu : nu - 1, ev = wrapV ? nv : nv - 1; for (int j = 0; j < ev; j++) for (int i = 0; i < eu; i++) { uint32_t p = b + j * nu + i, q = b + j * nu + (i + 1) % nu, r = b + (j + 1) % nv * nu + (i + 1) % nu, s = b + (j + 1) % nv * nu + i; if (flip) quad(m, p, s, r, q); else quad(m, p, q, r, s); } }

// box with rounded edges. round: 2 to 5 mm for furniture. Real edges are never sharp, and the light needs something to shine on
inline Mesh box(float w, float h, float d, float round = .003f, int seg = 3) {
  Mesh m; const V H{w / 2, h / 2, d / 2}; float r = clamp(round, std::min(w, std::min(h, d)) * 1e-4f, std::min(w, std::min(h, d)) * .4999f); const V in = H - V{r, r, r}; const int n = 2 * (seg + 1);
  for (int f = 0; f < 6; f++) { const float sg = f & 1 ? -1.f : 1.f; const int ax = f / 2; for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { auto off = [&](int k, float& side) { bool up = k > seg; side = up ? 1.f : -1.f; float a = up ? (float)(k - seg - 1) / seg : 1 - (float)k / seg; return side * tanf(a * PI / 4); }; float su, sv, u = off(i, su), v = off(j, sv); V dn, c; if (ax == 0) { dn = {sg, v, -sg * u}; c = {sg * in.x, sv * in.y, -sg * su * in.z}; } else if (ax == 1) { dn = {u, sg, -sg * v}; c = {su * in.x, sg * in.y, -sg * sv * in.z}; } else { dn = {sg * u, v, sg}; c = {sg * su * in.x, sv * in.y, sg * in.z}; } dn = norm(dn); V p = c + dn * r; m.P.push_back(p + V{0, H.y, 0}); m.N.push_back(dn); float U = ax == 0 ? -sg * p.z / d : ax == 1 ? p.x / w : sg * p.x / w, W = ax == 1 ? -sg * p.z / d : p.y / h; m.UV.push_back({.5f + U, .5f - W}); } grid(m, n, n); }
  return done(m);
}
inline Mesh ellipsoid(float rx, float ry, float rz, int detail = 48) { Mesh m; const int nu = detail * 2 + 1, nv = detail + 1; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { float a = TAU * i / (nu - 1), b = PI * j / (nv - 1); V n{sinf(b) * sinf(a), cosf(b), sinf(b) * cosf(a)}; m.P.push_back({n.x * rx, n.y * ry, n.z * rz}); m.N.push_back(norm(V{n.x / rx, n.y / ry, n.z / rz})); m.UV.push_back({(float)i / (nu - 1), (float)j / (nv - 1)}); } grid(m, nu, nv, false, false, true); return done(m); }
inline Mesh sphere(float r, int detail = 48) { return ellipsoid(r, r, r, detail); }
// turned on a lathe: bottles, vases, lamps, wheels, columns, chess pieces. Points are (radius, height) from bottom to top.
// curved = true draws a soft curve through the points; put a point twice to get a sharp edge there
inline Mesh lathe(vector<V2> pr, bool curved = false, int around = 72, float sharp = 40) {
  if (curved) { vector<V2> o; vector<V2> run; auto flush = [&] { auto c = run.size() > 2 ? shape::curve(run, 10) : run; for (auto& q : c) if (o.empty() || len(o.back() - q) > 1e-7f) o.push_back(q); run.clear(); }; for (size_t i = 0; i < pr.size(); i++) { run.push_back(pr[i]); if (i + 1 < pr.size() && len(pr[i] - pr[i + 1]) < 1e-7f) { flush(); } } flush(); pr = o; }
  Mesh m; const int n = (int)pr.size(); float L = 0; vector<float> at(n, 0.f); for (int j = 1; j < n; j++) at[j] = L += len(pr[j] - pr[j - 1]); for (int j = 0; j < n; j++) for (int i = 0; i <= around; i++) { float a = TAU * (i % around) / around; m.P.push_back({std::max(0.f, pr[j].x) * sinf(a), pr[j].y, std::max(0.f, pr[j].x) * cosf(a)}); m.N.push_back({}); m.UV.push_back({(float)i / around, 1 - at[j] / std::max(1e-9f, L)}); } grid(m, around + 1, n); return done(m, sharp); }
inline Mesh cylinder(float r, float h, float round = .002f, int around = 64) { round = std::min(round, std::min(r, h / 2) * .99f); vector<V2> p{{0, 0}}; for (int i = 0; i <= 4; i++) { float a = (-90 + 22.5f * i) * DEG; p.push_back({r - round + round * cosf(a), round + round * sinf(a)}); } for (int i = 0; i <= 4; i++) { float a = 22.5f * i * DEG; p.push_back({r - round + round * cosf(a), h - round + round * sinf(a)}); } p.push_back({0, h}); return lathe(p, false, around, 35); }
inline Mesh cone(float r1, float r2, float h, int around = 64) { return lathe({{0, 0}, {r1, 0}, {r2, h}, {0, h}}, false, around, 35); }
inline Mesh torus(float R, float r, int around = 96, int tube = 24) { Mesh m; for (int j = 0; j < tube; j++) for (int i = 0; i < around; i++) { float a = TAU * i / around, b = TAU * j / tube; V o{sinf(a), 0, cosf(a)}; V n = o * cosf(b) + V{0, sinf(b), 0}; m.P.push_back(o * R + n * r); m.N.push_back(n); m.UV.push_back({(float)i / around, (float)j / tube}); } grid(m, around, tube, true, true); return done(m); }
// flat floor. Big floors need no more triangles, the pattern comes from the material
inline Mesh floor(float w = 40, float d = 40) { Mesh m; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { m.P.push_back({(i - .5f) * w, 0, (j - .5f) * d}); m.N.push_back({0, 1, 0}); m.UV.push_back({(float)i, (float)j}); } grid(m, 2, 2, false, false, true); return done(m); }
inline Mesh card(float w, float h) { Mesh m; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { m.P.push_back({(i - .5f) * w, h * j, 0}); m.N.push_back({0, 0, 1}); m.UV.push_back({(float)i, 1.f - j}); } grid(m, 2, 2); return done(m); }  // upright sheet that looks along +z: signs, windows, pictures
// ground from a height function height(x, z), with cells of the given size
template <class F> Mesh terrain(F height, float x0, float z0, float x1, float z1, float cell) { Mesh m; const int nx = std::max(2, (int)((x1 - x0) / cell) + 1), nz = std::max(2, (int)((z1 - z0) / cell) + 1); m.P.resize((size_t)nx * nz); m.N.resize(m.P.size()); m.UV.resize(m.P.size()); rows(nz, [&](int j) { for (int i = 0; i < nx; i++) { float x = mix(x0, x1, (float)i / (nx - 1)), z = mix(z0, z1, (float)j / (nz - 1)), e = cell * .5f; size_t q = (size_t)j * nx + i; m.P[q] = {x, height(x, z), z}; m.N[q] = norm(V{height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)}); m.UV[q] = {(float)i / (nx - 1), (float)j / (nz - 1)}; } }); grid(m, nx, nz, false, false, true); return done(m); }
// a surface from a function f(u, v), u and v 0..1: flags, curtains, sails, waves, leaves. thick = 0 is a single skin
template <class F> Mesh sheet(F f, int nu = 80, int nv = 80, float thick = 0) { Mesh m; const size_t n = (size_t)nu * nv; const int L = thick > 0 ? 2 : 1; m.P.resize(n * L); m.N.resize(n * L); m.UV.resize(n * L); m.Q.resize(n * L); const float lu = len(f(1.f, .5f) - f(.5f, .5f)) + len(f(.5f, .5f) - f(0.f, .5f)), lv = len(f(.5f, 1.f) - f(.5f, .5f)) + len(f(.5f, .5f) - f(.5f, 0.f)); rows(nv, [&](int j) { for (int i = 0; i < nu; i++) { float u = (float)i / (nu - 1), v = (float)j / (nv - 1), e = 1e-3f; size_t q = (size_t)j * nu + i; V p = f(u, v), a = f(std::min(1.f, u + e), v) - f(std::max(0.f, u - e), v), b = f(u, std::min(1.f, v + e)) - f(u, std::max(0.f, v - e)), nn = norm(cross(a, b)); for (int l = 0; l < L; l++) { m.P[q + n * l] = p + nn * (L == 2 ? (l ? -.5f : .5f) * thick : 0); m.N[q + n * l] = l ? -nn : nn; m.UV[q + n * l] = {u, 1 - v}; m.Q[q + n * l] = {u * lu, v * lv, 0}; } } });
  for (int l = 0; l < L; l++) for (int j = 0; j + 1 < nv; j++) for (int i = 0; i + 1 < nu; i++) { uint32_t b = (uint32_t)(n * l + (size_t)j * nu + i); if (l) quad(m, b, b + nu, b + nu + 1, b + 1); else quad(m, b, b + 1, b + nu + 1, b + nu); } if (L == 2) { auto rim = [&](uint32_t a, uint32_t b) { quad(m, a, a + (uint32_t)n, b + (uint32_t)n, b); }; for (int i = 0; i + 1 < nu; i++) { rim(i, i + 1); rim((nv - 1) * nu + i + 1, (nv - 1) * nu + i); } for (int j = 0; j + 1 < nv; j++) { rim((j + 1) * nu, j * nu); rim(j * nu + nu - 1, (j + 1) * nu + nu - 1); } } return done(m); }
// a bent pipe, rope, branch, cable, rail. radius(u) with u 0..1 along it, or two numbers
template <class R> Mesh tube(vector<V> pts, R radius, int around = 20, int per = 10, bool closed = false) {
  vector<V> c; const int n = (int)pts.size(); if (n > 2) { for (int i = 0; i + 1 < n + closed; i++) { auto g = [&](int k) { return closed ? pts[(k + n) % n] : pts[std::max(0, std::min(n - 1, k))]; }; V a = g(i - 1), b = g(i), d = g(i + 1), e = g(i + 2); for (int k = 0; k < per; k++) { float t = (float)k / per, t2 = t * t, t3 = t2 * t; c.push_back((b * 2 + (d - a) * t + (a * 2 - b * 5 + d * 4 - e) * t2 + (b * 3 - a - d * 3 + e) * t3) * .5f); } } if (!closed) c.push_back(pts.back()); } else c = pts;
  Mesh m; const int N = (int)c.size(); float L = 0; for (int i = 1; i < N; i++) L += len(c[i] - c[i - 1]); V d = norm(c[1] - c[0]), x = norm(cross(d, fabsf(d.y) < .9f ? V{0, 1, 0} : V{1, 0, 0})); float at = 0; int ringsN = 0;
  auto ring = [&](V o, V dir, float r, float u, float back) { x = norm(x - dir * dot(x, dir)); V y = cross(dir, x); for (int i = 0; i <= around; i++) { float a = TAU * (i % around) / around; V q = x * cosf(a) + y * sinf(a); m.P.push_back(o + q * r); m.N.push_back(norm(q + dir * back)); m.UV.push_back({(float)i / around, u}); m.Q.push_back({u * L, r * cosf(a), r * sinf(a)}); } ringsN++; };
  for (int i = 0; i < N; i++) { if (i) at += len(c[i] - c[i - 1]); V dir = norm(c[std::min(N - 1, i + 1)] - c[std::max(0, i - 1)]); if (closed && (i == 0 || i == N - 1)) dir = norm(c[(i + 1) % N] - c[(i + N - 1) % N]); float u = L > 0 ? at / L : 0, r = radius(u); if (i == 0 && !closed) for (int k = 0; k < 4; k++) { float a = k * 22.5f * DEG; ring(c[0] - dir * (r * cosf(a)), dir, r * sinf(a), 0, -1.f * cosf(a) / std::max(.05f, sinf(a))); } ring(c[i], dir, r, u, 0); if (i == N - 1 && !closed) for (int k = 3; k >= 0; k--) { float a = k * 22.5f * DEG; ring(c[i] + dir * (r * cosf(a)), dir, r * sinf(a), 1, cosf(a) / std::max(.05f, sinf(a))); } }
  grid(m, around + 1, ringsN, false, closed); return done(m);
}
inline Mesh tube(vector<V> pts, float r0, float r1, int around = 20, int per = 10, bool closed = false) { return tube(pts, [=](float u) { return mix(r0, r1, u); }, around, per, closed); }

// ---- flat outlines with holes -> triangles (letters, gears, signs)
inline float area2(const vector<V2>& l) { float a = 0; for (size_t i = 0; i < l.size(); i++) { V2 p = l[i], q = l[(i + 1) % l.size()]; a += p.x * q.y - q.x * p.y; } return a * .5f; }
inline bool insideOf(const vector<V2>& l, V2 p) { bool in = false; for (size_t i = 0, j = l.size() - 1; i < l.size(); j = i++) if ((l[i].y > p.y) != (l[j].y > p.y) && p.x < (l[j].x - l[i].x) * (p.y - l[i].y) / (l[j].y - l[i].y) + l[i].x) in = !in; return in; }
// loops in, triangles of (loop, point) numbers out. Works on the running number of all points
inline vector<std::array<int, 3>> fill(vector<vector<V2>>& loops) {
  vector<std::array<int, 3>> out; const int n = (int)loops.size(); vector<int> depth(n, 0), first(n, 0); for (int i = 1; i < n; i++) first[i] = first[i - 1] + (int)loops[i - 1].size(); for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j && !loops[i].empty() && insideOf(loops[j], loops[i][0])) depth[i]++;
  for (int i = 0; i < n; i++) { bool wantCcw = depth[i] % 2 == 0; if ((area2(loops[i]) > 0) != wantCcw) std::reverse(loops[i].begin(), loops[i].end()); }
  struct P2 { V2 p; int id; }; for (int o = 0; o < n; o++) if (depth[o] % 2 == 0 && loops[o].size() > 2) {
    vector<P2> r; for (size_t k = 0; k < loops[o].size(); k++) r.push_back({loops[o][k], first[o] + (int)k}); vector<int> holes; for (int h = 0; h < n; h++) if (depth[h] == depth[o] + 1 && !loops[h].empty() && insideOf(loops[o], loops[h][0])) holes.push_back(h);
    auto maxX = [&](int h) { float x = -1e30f; for (auto& p : loops[h]) x = std::max(x, p.x); return x; }; std::sort(holes.begin(), holes.end(), [&](int a, int b) { return maxX(a) > maxX(b); });
    auto cr = [](V2 a, V2 b, V2 c) { return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); };
    for (int h : holes) { auto& H = loops[h]; int s = 0; for (size_t k = 1; k < H.size(); k++) if (H[k].x > H[s].x) s = (int)k; V2 a = H[s]; int best = -1; float bd = 1e30f; for (int k = 0; k < (int)r.size(); k++) { V2 b = r[k].p; float d = dot(b - a, b - a); if (d >= bd) continue; bool ok = true; auto cross2 = [&](V2 p, V2 q) { float d1 = cr(a, b, p), d2 = cr(a, b, q), d3 = cr(p, q, a), d4 = cr(p, q, b); return ((d1 > 0) != (d2 > 0)) && ((d3 > 0) != (d4 > 0)) && d1 != 0 && d2 != 0 && d3 != 0 && d4 != 0; }; for (size_t q = 0; q < r.size() && ok; q++) if (cross2(r[q].p, r[(q + 1) % r.size()].p)) ok = false; for (size_t q = 0; q < H.size() && ok; q++) if (cross2(H[q], H[(q + 1) % H.size()])) ok = false; if (ok) { best = k; bd = d; } } if (best < 0) continue; vector<P2> ins; for (size_t k = 0; k <= H.size(); k++) { int q = (int)((s + k) % H.size()); ins.push_back({H[q], first[h] + q}); } ins.push_back(r[best]); r.insert(r.begin() + best + 1, ins.begin(), ins.end()); }
    while (r.size() > 3) { const int m = (int)r.size(); int ear = -1; float be = -1; for (int i = 0; i < m; i++) { V2 A = r[(i + m - 1) % m].p, B = r[i].p, C = r[(i + 1) % m].p; float w = cr(A, B, C); if (w <= 0) continue; bool ok = true; for (int k = 0; k < m && ok; k++) { V2 q = r[k].p; if ((q.x == A.x && q.y == A.y) || (q.x == B.x && q.y == B.y) || (q.x == C.x && q.y == C.y)) continue; if (cr(A, B, q) >= 0 && cr(B, C, q) >= 0 && cr(C, A, q) >= 0) ok = false; } float g = w / (1e-20f + dot(C - A, C - A)); if (ok && g > be) { be = g; ear = i; if (m > 60) break; } } if (ear < 0) { ear = 0; float w = 1e30f; for (int i = 0; i < m; i++) { float q = fabsf(cr(r[(i + m - 1) % m].p, r[i].p, r[(i + 1) % m].p)); if (q < w) { w = q; ear = i; } } } const int m2 = (int)r.size(); out.push_back({r[(ear + m2 - 1) % m2].id, r[ear].id, r[(ear + 1) % m2].id}); r.erase(r.begin() + ear); }
    if (r.size() == 3) out.push_back({r[0].id, r[1].id, r[2].id}); }
  return out;
}
// cut from a board: outline in x and y (y up), thickness along z, small bevel all round. Several outlines may be nested, the inner ones become holes
inline Mesh board(vector<vector<V2>> loops, float thick, float bevel = .001f) {
  for (auto& l : loops) { vector<V2> c; for (auto& p : l) if (c.empty() || len(c.back() - p) > 1e-6f) c.push_back(p); while (c.size() > 1 && len(c.back() - c[0]) <= 1e-6f) c.pop_back(); l = c; }
  auto tri = fill(loops); Mesh m; bevel = clamp(bevel, 0, thick * .49f); vector<V2> flat, in; for (auto& l : loops) { const int n = (int)l.size(); for (int i = 0; i < n; i++) { V2 a = l[(i + n - 1) % n], b = l[i], c = l[(i + 1) % n]; V2 d1 = b - a, d2 = c - b; d1 = d1 * (1 / std::max(1e-9f, len(d1))); d2 = d2 * (1 / std::max(1e-9f, len(d2))); V2 n1{-d1.y, d1.x}, n2{-d2.y, d2.x}; V2 s = n1 + n2; float k = std::max(.35f, .5f * dot(s, s)); flat.push_back(b); in.push_back(b + s * (bevel / k)); } }
  const uint32_t n = (uint32_t)flat.size(); auto ring = [&](const vector<V2>& p, float z) { for (auto& q : p) { m.P.push_back({q.x, q.y, z}); m.N.push_back({}); } }; const float t = thick / 2; ring(in, t); ring(flat, t - bevel); ring(flat, -t + bevel); ring(in, -t);
  for (auto& q : tri) { for (int k : {0, 1, 2}) m.T.push_back((uint32_t)q[k]); for (int k : {0, 2, 1}) m.T.push_back((uint32_t)q[k] + 3 * n); }
  uint32_t f = 0; for (auto& l : loops) { const uint32_t c = (uint32_t)l.size(); for (uint32_t i = 0; i < c; i++) for (uint32_t r = 0; r < 3; r++) { uint32_t a = f + i, b = f + (i + 1) % c; quad(m, a + r * n, a + (r + 1) * n, b + (r + 1) * n, b + r * n); } f += c; }
  float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f; for (auto& p : flat) { x0 = std::min(x0, p.x); x1 = std::max(x1, p.x); y0 = std::min(y0, p.y); y1 = std::max(y1, p.y); } m.UV.clear(); for (auto& p : m.P) m.UV.push_back({(p.x - x0) / std::max(1e-9f, x1 - x0), 1 - (p.y - y0) / std::max(1e-9f, y1 - y0)}); return done(m, 50);
}
inline Mesh board(const vector<V2>& outline, float thick, float bevel = .001f) { return board(vector<vector<V2>>{outline}, thick, bevel); }
// solid letters: signs, titles that stand in the scene. size = height of a capital letter in metres. Stands on y = 0, centred on x
inline Mesh letters(const Font& f, const string& text, float size, float thick, float bevel = .002f) { TextStyle s; s.size = 100; s.align = Align::Center; const float k = size / (100 * f.cap); Text t = layout(f, text, 0, 0, s); Mesh m; for (auto& l : t.letters) { vector<vector<V2>> L = l.shape.loops; for (auto& o : L) for (auto& p : o) p = {p.x * k, -p.y * k}; Mesh one = board(L, thick, bevel); if (m.P.empty()) m = one; else m.add(one); } m.Q.clear(); return m; }
inline Mesh gear(int teeth, float r, float depth, float hole, float thick, float bevel = .001f) { vector<V2> o, h; for (int i = 0; i < teeth; i++) for (int k = 0; k < 4; k++) { float a = (i + (k == 0 ? 0 : k == 1 ? .16f : k == 2 ? .34f : .50f)) * TAU / teeth, q = (k == 1 || k == 2) ? r : r - depth; o.push_back({q * cosf(a), q * sinf(a)}); } for (int i = 0; i < 40; i++) h.push_back({hole * cosf(TAU * i / 40), hole * sinf(TAU * i / 40)}); return hole > 0 ? board({o, h}, thick, bevel) : board(o, thick, bevel); }

// ---- glass plate that breaks: every piece is its own mesh with the middle at 0, to be placed with at(piece.centre)
struct Piece { Mesh mesh; V centre; float size = 0; int id = 0; };
inline vector<Piece> shards(float w, float h, float thick, V2 hit, int count = 60, int seed = 1) {  // plate in x (centred) and y (0..h). hit = where it is struck. Small pieces there, long ones outside
  vector<V2> s; const float R = hypotf(w, h); for (int i = 0; i < count * 6 && (int)s.size() < count; i++) { float r = R * powf(rnd(i, seed, 1), 2.1f), a = TAU * rnd(i, seed, 2); V2 p{hit.x + r * cosf(a), hit.y + r * sinf(a)}; if (p.x > -w / 2 && p.x < w / 2 && p.y > 0 && p.y < h) s.push_back(p); }
  vector<Piece> out; for (size_t i = 0; i < s.size(); i++) { vector<V2> c{{-w / 2, 0}, {w / 2, 0}, {w / 2, h}, {-w / 2, h}}; for (size_t j = 0; j < s.size() && c.size() > 2; j++) if (j != i) { V2 m = (s[i] + s[j]) * .5f, n = s[j] - s[i]; vector<V2> o; for (size_t k = 0; k < c.size(); k++) { V2 a = c[k], b = c[(k + 1) % c.size()]; float da = dot(a - m, n), db = dot(b - m, n); if (da <= 0) o.push_back(a); if ((da < 0) != (db < 0) && da != db) o.push_back(a + (b - a) * (da / (da - db))); } c.swap(o); }
    { V2 mid; for (auto& p : c) mid = mid + p; mid = mid * (1.f / std::max<size_t>(1, c.size())); for (auto& p : c) { V2 e = mid - p; float l = len(e); if (l > 1e-7f) p = p + e * (std::min(.3f * l, thick * .02f + 2e-5f * R) / l); } }  // a hair of air between the pieces
    if (c.size() < 3 || fabsf(area2(c)) < 1e-9f) continue; V2 m; for (auto& p : c) m = m + p; m = m * (1.f / c.size()); float big = 0; for (auto& p : c) { p = p - m; big = std::max(big, len(p)); } Piece q; q.mesh = board(c, thick, std::min(thick * .12f, big * .05f)); q.centre = {m.x, m.y, 0}; q.size = big; q.id = (int)i; out.push_back(std::move(q)); }
  return out;
}
}  // namespace make

// ---------- a distance function becomes a mesh. fn(V p) returns a float, or a Surf when it has several materials (Surf.m = material number).
// lo..hi: a box around the form. res: cells along the longest side (100 soft forms, 250 hero, 500 fine). sharp = true keeps hard edges.
// Only the neighbourhood of the surface is measured, on all threads, so a moving hero can be made new for every picture.
namespace detail2 { inline Surf asSurf(float d) { Surf s; s.d = d; s.m = 0; return s; } inline Surf asSurf(const Surf& s) { return s; } }
template <class F> Mesh meshed(F fn, V lo, V hi, int res = 128, bool sharp = false) {
  const V S = hi - lo; const float h = maxOf(S) / std::max(4, res); const int B = 8; const int cx = std::max(1, (int)ceilf(S.x / h)), cy = std::max(1, (int)ceilf(S.y / h)), cz = std::max(1, (int)ceilf(S.z / h)), bx = (cx + B - 1) / B, by = (cy + B - 1) / B, bz = (cz + B - 1) / B;
  auto dist = [&](V p) { return detail2::asSurf(fn(p)).d; }; auto corner = [&](int i, int j, int k) { return lo + V{i * h, j * h, k * h}; };
  vector<int> slot((size_t)bx * by * bz, -1), act; { vector<char> on(slot.size(), 0); const float R = (B * .5f * 1.7320508f + 1) * h * 1.12f; rows((int)on.size(), [&](int q) { int i = q % bx, j = q / bx % by, k = q / bx / by; on[q] = fabsf(dist(corner(i * B + B / 2, j * B + B / 2, k * B + B / 2))) <= R; }, 16); for (size_t q = 0; q < on.size(); q++) if (on[q]) { slot[q] = (int)act.size(); act.push_back((int)q); } }
  struct Block { int vert[B * B * B]; uint8_t in[B * B * B][4]; vector<V> P, N, C, Q; vector<int> M; uint32_t base = 0; }; vector<Block> bl(act.size());
  auto grad = [&](V p, float e) { float a = dist(p + V{e, -e, -e}), b = dist(p + V{-e, -e, e}), c = dist(p + V{-e, e, -e}), d = dist(p + V{e, e, e}); return norm(V{a - b - c + d, -a - b + c + d, -a + b - c + d}); };
  rows((int)act.size(), [&](int a) {
    Block& b = bl[a]; const int q = act[a], X = q % bx * B, Y = q / bx % by * B, Z = q / bx / by * B; const int E = B + 1; float s[E * E * E]; for (int k = 0; k < E; k++) for (int j = 0; j < E; j++) for (int i = 0; i < E; i++) s[(k * E + j) * E + i] = dist(corner(X + i, Y + j, Z + k));
    for (int k = 0; k < B; k++) for (int j = 0; j < B; j++) for (int i = 0; i < B; i++) {
      const int c = (k * B + j) * B + i, o = (k * E + j) * E + i; float v[8]; int m = 0; for (int t = 0; t < 8; t++) { v[t] = s[o + (t & 1) + (t >> 1 & 1) * E + (t >> 2) * E * E]; m |= (v[t] < 0) << t; }
      b.in[c][0] = m & 1; b.in[c][1] = m >> 1 & 1; b.in[c][2] = m >> 2 & 1; b.in[c][3] = m >> 4 & 1; b.vert[c] = -1; if (m == 0 || m == 255) continue;
      static const int ed[12][2] = {{0, 1}, {2, 3}, {4, 5}, {6, 7}, {0, 2}, {1, 3}, {4, 6}, {5, 7}, {0, 4}, {1, 5}, {2, 6}, {3, 7}}; const V base = corner(X + i, Y + j, Z + k); V mean; int n = 0; V cp[12]; for (auto& e : ed) if ((v[e[0]] < 0) != (v[e[1]] < 0)) { float t = v[e[0]] / (v[e[0]] - v[e[1]]); auto at = [&](int c2) { return V{(float)(c2 & 1), (float)(c2 >> 1 & 1), (float)(c2 >> 2)}; }; cp[n] = base + mix(at(e[0]), at(e[1]), t) * h; mean = mean + cp[n++]; }
      V p = mean * (1.f / n), nn; const V c0 = base + V{.5f, .5f, .5f} * h;
      if (sharp) { float A[6] = {0, 0, 0, 0, 0, 0}; V r; for (int t = 0; t < n; t++) { V g = grad(cp[t], h * .04f); float d = dot(g, cp[t] - p) - dist(cp[t]); A[0] += g.x * g.x; A[1] += g.x * g.y; A[2] += g.x * g.z; A[3] += g.y * g.y; A[4] += g.y * g.z; A[5] += g.z * g.z; r = r + g * d; } const float L = .04f * n; A[0] += L; A[3] += L; A[5] += L; float c1 = A[3] * A[5] - A[4] * A[4], c2 = A[2] * A[4] - A[1] * A[5], c3 = A[1] * A[4] - A[2] * A[3], det = A[0] * c1 + A[1] * c2 + A[2] * c3; if (fabsf(det) > 1e-12f) { V x{(c1 * r.x + c2 * r.y + c3 * r.z) / det, (c2 * r.x + (A[0] * A[5] - A[2] * A[2]) * r.y + (A[1] * A[2] - A[0] * A[4]) * r.z) / det, (c3 * r.x + (A[1] * A[2] - A[0] * A[4]) * r.y + (A[0] * A[3] - A[1] * A[1]) * r.z) / det}; p = p + x; } V e = p - c0; float lim = h * .62f; p = c0 + V{clamp(e.x, -lim, lim), clamp(e.y, -lim, lim), clamp(e.z, -lim, lim)}; nn = {}; }
      else { nn = grad(p, h * .5f); p = p - nn * clamp(dist(p), -h * .6f, h * .6f); }
      Surf f = detail2::asSurf(fn(p)); b.vert[c] = (int)b.P.size(); b.P.push_back(p); b.N.push_back(nn); b.C.push_back(f.c); b.Q.push_back(f.moved ? f.q : p); b.M.push_back(std::max(0, f.m)); } }, 2);
  Mesh m; uint32_t total = 0; for (auto& b : bl) { b.base = total; total += (uint32_t)b.P.size(); } m.P.reserve(total); m.N.reserve(total); vector<int> M; M.reserve(total); bool col = false, moved = false; int top = 0;
  for (auto& b : bl) { m.P.insert(m.P.end(), b.P.begin(), b.P.end()); m.N.insert(m.N.end(), b.N.begin(), b.N.end()); m.C.insert(m.C.end(), b.C.begin(), b.C.end()); m.Q.insert(m.Q.end(), b.Q.begin(), b.Q.end()); M.insert(M.end(), b.M.begin(), b.M.end()); }
  for (auto& c : m.C) if (c.x != 1 || c.y != 1 || c.z != 1) { col = true; break; } for (size_t i = 0; i < m.P.size() && !moved; i++) moved = m.Q[i].x != m.P[i].x || m.Q[i].y != m.P[i].y || m.Q[i].z != m.P[i].z; if (!col) m.C.clear(); if (!moved) m.Q.clear(); for (int x : M) top = std::max(top, x);
  auto vid = [&](int i, int j, int k) -> uint32_t { if (i < 0 || j < 0 || k < 0) return meshio::NONE; int sl = slot[((size_t)(k / B) * by + j / B) * bx + i / B]; if (sl < 0) return meshio::NONE; int v = bl[sl].vert[((k % B) * B + j % B) * B + i % B]; return v < 0 ? meshio::NONE : bl[sl].base + v; };
  vector<vector<uint32_t>> qs(act.size()); rows((int)act.size(), [&](int a) { Block& b = bl[a]; const int q = act[a], X = q % bx * B, Y = q / bx % by * B, Z = q / bx / by * B; for (int k = 0; k < B; k++) for (int j = 0; j < B; j++) for (int i = 0; i < B; i++) { const uint8_t* s = b.in[(k * B + j) * B + i]; const int x = X + i, y = Y + j, z = Z + k; auto put = [&](uint32_t p0, uint32_t p1, uint32_t p2, uint32_t p3, bool flip) { if (p0 == meshio::NONE || p1 == meshio::NONE || p2 == meshio::NONE || p3 == meshio::NONE) return; if (flip) std::swap(p1, p3); auto& o = qs[a]; V d1 = m.P[p0] - m.P[p2], d2 = m.P[p1] - m.P[p3]; if (dot(d1, d1) <= dot(d2, d2)) o.insert(o.end(), {p0, p1, p2, p0, p2, p3}); else o.insert(o.end(), {p1, p2, p3, p1, p3, p0}); };
    if (s[0] != s[1]) put(vid(x, y, z), vid(x, y - 1, z), vid(x, y - 1, z - 1), vid(x, y, z - 1), !s[0]); if (s[0] != s[2]) put(vid(x, y, z), vid(x, y, z - 1), vid(x - 1, y, z - 1), vid(x - 1, y, z), !s[0]); if (s[0] != s[3]) put(vid(x, y, z), vid(x - 1, y, z), vid(x - 1, y - 1, z), vid(x, y - 1, z), !s[0]); } }, 4);
  for (auto& o : qs) m.T.insert(m.T.end(), o.begin(), o.end()); m.triPart.resize(m.T.size() / 3); for (size_t i = 0; i < m.triPart.size(); i++) { int a = M[m.T[i * 3]], b = M[m.T[i * 3 + 1]], c = M[m.T[i * 3 + 2]]; m.triPart[i] = b == c ? b : a; } m.UV.resize(m.P.size()); m.parts.resize(top + 1); if (sharp) m.smoothNormals(32); m.dirty(); return m;
}
// Any form in pieces. seeds: one point per piece (see seedsIn). Each piece has its middle at 0, place it with at(piece.centre)
template <class F> vector<make::Piece> shatter(F form, V lo, V hi, const vector<V>& seeds, int res = 90) {
  const float gap = maxOf(hi - lo) * .0004f;  // a hair of air between the pieces, or glass would not know where one ends
  vector<make::Piece> out(seeds.size()); for (size_t i = 0; i < seeds.size(); i++) { vector<std::pair<V, V>> cut; for (size_t j = 0; j < seeds.size(); j++) if (j != i) cut.push_back({(seeds[i] + seeds[j]) * .5f, norm(seeds[j] - seeds[i])}); auto cell = [&](V p) { float d = -1e9f; for (auto& c : cut) d = std::max(d, dot(p - c.first, c.second)); return d; };
    Box3 b; const int n = 24; V s = (hi - lo) * (1.f / n); for (int q = 0; q < (n + 1) * (n + 1) * (n + 1); q++) { V p = lo + V{(q % (n + 1)) * s.x, (q / (n + 1) % (n + 1)) * s.y, (q / (n + 1) / (n + 1)) * s.z}; if (cell(p) < maxOf(s)) b.add(p); } if (!b.any()) continue; b.lo = vmax(b.lo - s * 1.2f, lo); b.hi = vmin(b.hi + s * 1.2f, hi);
    const int r = std::max(12, (int)(res * maxOf(b.hi - b.lo) / maxOf(hi - lo))); Mesh m = meshed([&](V p) { return std::max(cell(p) + gap, detail2::asSurf(form(p)).d); }, b.lo, b.hi, r, true); if (m.T.size() < 12) continue; V c = (m.lo + m.hi) * .5f; m.Q = m.P; for (auto& p : m.P) p = p - c; m.dirty(); out[i].centre = c; out[i].size = len(m.hi - m.lo) * .5f; out[i].id = (int)i; out[i].mesh = std::move(m); }
  out.erase(std::remove_if(out.begin(), out.end(), [](const make::Piece& p) { return p.mesh.T.empty(); }), out.end()); return out;
}
// points for shatter: many near the place that is hit, few far away
inline vector<V> seedsIn(V lo, V hi, V hit, int count, float focus = 1.6f, int seed = 1) { vector<V> o; const float R = len(hi - lo); for (int i = 0; i < count * 40 && (int)o.size() < count; i++) { V d = norm(V{rnd(i, seed, 1) - .5f, rnd(i, seed, 2) - .5f, rnd(i, seed, 3) - .5f}); V p = hit + d * (R * powf(rnd(i, seed, 4), focus)); if (p.x > lo.x && p.y > lo.y && p.z > lo.z && p.x < hi.x && p.y < hi.y && p.z < hi.z) o.push_back(p); } return o; }
}  // namespace ht
