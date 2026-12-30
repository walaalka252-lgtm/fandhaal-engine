// mat.hpp - materials. One physical surface with a few plain numbers, a function that varies them from place to place, and ready presets.
#pragma once
#include "bvh.hpp"
#include <memory>
#define STB_IMAGE_IMPLEMENTATION
#define STB_IMAGE_STATIC
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STB_IMAGE_WRITE_STATIC
#ifndef _CRT_SECURE_NO_WARNINGS
#define _CRT_SECURE_NO_WARNINGS
#endif
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#pragma GCC diagnostic ignored "-Wdeprecated-declarations"
#endif
#include "third_party/stb_image.h"
#include "third_party/stb_image_write.h"
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif
namespace ht {

// ---------- colours. Inside the engine a colour is an amount of light (linear), so use these instead of typing numbers
inline float toLinear(float s) { return s <= .04045f ? s / 12.92f : powf((s + .055f) / 1.055f, 2.4f); }
inline float toScreen(float x) { return x <= .0031308f ? std::max(0.f, x) * 12.92f : 1.055f * powf(x, 1 / 2.4f) - .055f; }
inline V hex(const char* s) { if (*s == '#') s++; unsigned v = (unsigned)strtoul(s, nullptr, 16); return {toLinear((v >> 16 & 255) / 255.f), toLinear((v >> 8 & 255) / 255.f), toLinear((v & 255) / 255.f)}; }
inline V grey(float s) { s = toLinear(s); return {s, s, s}; }  // 0 black, .5 middle grey, 1 white, as the eye sees it
// colour of glowing things: 1900 candle, 2700 warm bulb, 4000 neutral, 5500 daylight, 7500 cold shade, 12000 blue sky. Always equally bright
inline V kelvin(float k) {
  float t = clamp(k, 1000, 20000) / 100, r = t <= 66 ? 255 : 329.698727f * powf(t - 60, -.1332047592f), g = t <= 66 ? 99.4708025861f * logf(t) - 161.1195681661f : 288.1221695283f * powf(t - 60, -.0755148492f), b = t >= 66 ? 255 : t <= 19 ? 0 : 138.5177312231f * logf(t - 10) - 305.0447927307f;
  V c{toLinear(clamp(r / 255)), toLinear(clamp(g / 255)), toLinear(clamp(b / 255))}; return c * (1 / std::max(.05f, lum(c)));
}
inline V saturate(V c, float s) { float l = lum(c); return vmax(V{l, l, l} + (c - V{l, l, l}) * s, {}); }

// ---------- a picture on a surface, 8 bit to save memory
struct Pic {
  int w = 0, h = 0; vector<uint8_t> d; bool colour = true; int wrapU = 0, wrapV = 0;  // outside the picture: 0 repeat, 1 hold the edge, 2 mirror
  static float lin(uint8_t c) { static const vector<float> t = [] { vector<float> l(256); for (int i = 0; i < 256; i++) l[i] = toLinear(i / 255.f); return l; }(); return t.data()[c]; }
  static int wrap(int i, int n, int m) { if (m == 1) return i < 0 ? 0 : i >= n ? n - 1 : i; if (m == 2) { i %= 2 * n; if (i < 0) i += 2 * n; return i < n ? i : 2 * n - 1 - i; } i %= n; return i < 0 ? i + n : i; }
  const uint8_t* px(int x, int y) const { return &d[((size_t)wrap(y, h, wrapV) * w + wrap(x, w, wrapU)) * 4]; }
  V at(V2 uv, float* alpha = nullptr) const {
    float x = uv.x * w - .5f, y = uv.y * h - .5f; x = clamp(x, -1e6f, 1e6f); y = clamp(y, -1e6f, 1e6f); const int X = (int)floorf(x), Y = (int)floorf(y); const float u = x - X, v = y - Y; const uint8_t* p[4] = {px(X, Y), px(X + 1, Y), px(X, Y + 1), px(X + 1, Y + 1)}; const float k[4] = {(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v}; V c; float a = 0;
    for (int i = 0; i < 4; i++) { if (colour) c = c + V{lin(p[i][0]), lin(p[i][1]), lin(p[i][2])} * k[i]; else c = c + V{(float)p[i][0], (float)p[i][1], (float)p[i][2]} * (k[i] / 255); a += p[i][3] * k[i] / 255; } if (alpha) *alpha = a; return c;
  }
  static std::shared_ptr<Pic> from(const unsigned char* rgba, int W, int H, bool colour, int most) {
    auto p = std::make_shared<Pic>(); int f = 1; while (std::max(W, H) / f > most) f++; p->w = std::max(1, W / f); p->h = std::max(1, H / f); p->colour = colour; p->d.resize((size_t)p->w * p->h * 4); Pic& q = *p;
    rows(q.h, [&](int y) { for (int x = 0; x < q.w; x++) { float s[4] = {0, 0, 0, 0}; for (int j = 0; j < f; j++) for (int i = 0; i < f; i++) { const unsigned char* c = rgba + ((size_t)std::min(H - 1, y * f + j) * W + std::min(W - 1, x * f + i)) * 4; for (int k = 0; k < 4; k++) s[k] += k < 3 && colour ? lin(c[k]) : c[k] / 255.f; } for (int k = 0; k < 4; k++) { float v = s[k] / (f * f); q.d[((size_t)y * q.w + x) * 4 + k] = (uint8_t)(255 * clamp(k < 3 && colour ? toScreen(v) : v) + .5f); } } });
    return p;
  }
  static std::shared_ptr<Pic> load(const string& path, bool colour = true, int most = 4096) { int W, H, c; unsigned char* b = stbi_load(path.c_str(), &W, &H, &c, 4); if (!b) { fprintf(stderr, "Cannot open the picture %s (%s)\n", path.c_str(), stbi_failure_reason()); exit(2); } auto p = from(b, W, H, colour, most); stbi_image_free(b); return p; }
};
using Picture = std::shared_ptr<Pic>;
inline Picture picture(const string& path) { return Pic::load(path); }

// ---------- the numbers of a surface at one place
struct Surface {
  V color{.5f, .5f, .5f};        // own colour. Real things lie between .02 (coal) and .85 (snow)
  float metal = 0;               // 0 or 1. Between only where dirt or rust begins
  float rough = .5f;             // 0 mirror, .25 polished, .5 satin, .9 chalk
  float shine = 1;               // strength of the reflection of things that are not metal (1 = normal)
  float coat = 0, coatRough = .06f;  // clear layer on top: lacquer, varnish, water film
  float sheen = 0; V sheenColor{1, 1, 1};  // soft light edge of cloth, dust, peach skin
  float skin = 0; float skinDepth = .004f; V bleed{1, .36f, .18f};  // light goes in and comes out next to it: skin, wax, marble, milk. How deep in metres, and how much of red, green, blue
  float through = 0;             // thin things: part of the light that comes out on the other side (leaf .5, paper .3, curtain .5)
  float glass = 0;               // 1 = see through, light bends
  float ior = 1.5f;              // how strongly it bends: water 1.33, glass 1.5, diamond 2.4
  float spread = 0;              // rainbow edges: .02 good glass, .06 prism. Needs more samples (32)
  V tint{1, 1, 1}; float tintDepth = .05f;  // colour of the light after this many metres of glass or water
  bool thin = false;             // a pane or a bubble: see through without bending
  V glow{0, 0, 0};               // sends out light
  float film = 0;                // oil or soap film, thickness in nanometres (200 to 600)
};

struct Hit;
struct Probe { const void* world = nullptr; float (*ray)(const void*, V o, V d, float far, uint32_t inside) = nullptr; };
struct Hit {
  V p;            // place on the object, in metres, the same on every copy: for stripes, labels, zones
  V q;            // the same, but shifted for every copy: for wood, stains, noise, so two copies never look the same
  V world;        // place in the scene: puddles, snow, dust that lies on everything
  V n;            // direction of the surface in the scene, n.y = 1 looks up
  V own;          // direction of the surface on the object itself
  V2 uv; V color{1, 1, 1};  // position in the picture; colour painted on the mesh
  float foot = 0; // size of one screen pixel here, in metres
  float dist = 0; // distance from the camera
  float time = 0; // seconds in the shot
  int id = 0; float rand = 0;   // number of the copy, and a random number 0..1 that belongs to it
  bool first = true;            // seen directly. false: only in a reflection or as bounced light, so small details may be left out
  // ---- small relief. height(q) is about -1..1, depth in metres
  template <class F> void bump(F height, float depth, float step = 0) {
    const float e = std::max(step, std::max(foot * .8f, 1e-6f)); V t = norm(cross(own, fabsf(own.y) < .9f ? V{0, 1, 0} : V{1, 0, 0})), b = cross(own, t); const float h0 = height(q), k = depth / e; float a = (height(q + t * e) - h0) * k, c = (height(q + b * e) - h0) * k;
    const float s = sqrtf(a * a + c * c); if (s > 1.2f) { a *= 1.2f / s; c *= 1.2f / s; }  // no slopes that turn black
    tilt(-a, -c, t, b);
  }
  void tilt(float a, float c, V t, V b) { V no2 = norm(own + t * a + b * c); n = norm(rx * no2.x + ry * no2.y + rz * no2.z); own = no2; }
  // ---- how hidden is this place? 1 = deep corner, 0 = open. For dirt and dust. size in metres. Costs one short ray
  float corner(float size) { return feel(size, false); }
  // ---- 1 = on an outside edge or a thin part. For worn paint and bright edges
  float edge(float size) { return feel(size, true); }
  float fade(float perMetre) const { return clamp(1.6f - foot * perMetre * 2.2f); }  // 1 = a pattern with so many repeats per metre can be seen, 0 = too fine for this distance
  // ---- flat coordinates for walls and floors: x along the wall, y up (or depth on a floor)
  V2 flat() const { V a = vabs(own0); return a.y > a.x && a.y > a.z ? V2{q.x, q.z} : a.x > a.z ? V2{q.z, q.y} : V2{q.x, q.y}; }
  V2 flatOwn() const { V a = vabs(own0); return a.y > a.x && a.y > a.z ? V2{p.x, p.z} : a.x > a.z ? V2{p.z, p.y} : V2{p.x, p.y}; }
  // filled by the engine
  V rx{1, 0, 0}, ry{0, 1, 0}, rz{0, 0, 1}, ng, own0; uint32_t dice = 1, inst = 0; float metre = 1; Probe probe;
  float roll() { dice = hashu(dice + 0x9e3779b9u); return (dice >> 8) * (1 / 16777216.f); }
 private:
  float feel(float size, bool inside) { if (!probe.ray) return 0; const float r = size * metre; V m = inside ? -ng : ng, t = norm(cross(m, fabsf(m.y) < .9f ? V{0, 1, 0} : V{1, 0, 0})), b = cross(m, t); float a = roll() * TAU, u = roll(), s = sqrtf(u); V d = t * (s * cosf(a)) + b * (s * sinf(a)) + m * sqrtf(1 - u); return probe.ray(probe.world, world + m * (r * .03f), d, r, inside ? inst + 1 : 0); }
};

struct Mat : Surface {
  std::function<void(Hit&, Surface&)> vary;                   // changes the numbers from place to place
  Picture pic, normalPic, roughPic, glowPic; float normalDepth = 1; float cut = -1;  // pictures from a model. cut >= 0: places with less alpha are holes
  float scale = 1; string name;
  bool lampLike() const { return maxOf(glow) > 0 || glowPic; }
  bool clear() const { return glass > 0 || cut >= 0; }
  // ---- change a preset: mat::wood().sized(.5f).wet(.6f)
  Mat sized(float s) const { Mat m = *this; m.scale *= s; return m; }                    // pattern bigger or smaller
  Mat with(V c) const { Mat m = *this; m.color = c; return m; }
  Mat roughness(float r) const { Mat m = *this; m.rough = r; return m; }
  Mat then(std::function<void(Hit&, Surface&)> f) const { Mat m = *this; if (auto a = m.vary) m.vary = [a, f](Hit& h, Surface& s) { a(h, s); f(h, s); }; else m.vary = f; return m; }
  Mat dirty(float amount = .6f, V dirt = {.045f, .035f, .025f}, float size = .08f) const;  // dark dirt in corners and stains
  Mat dusty(float amount = .5f, V dust = {.42f, .38f, .32f}) const;                       // light dust on everything that looks up
  Mat worn(float amount = .5f, V under = {.45f, .44f, .43f}, float underMetal = 1, float size = .01f) const;  // edges rubbed through
  Mat scratched(float amount = .5f) const;
  Mat wet(float amount = .8f, float puddles = .5f, float rain = 0) const;                 // rain on floors, walls and things
  Mat printed(Picture p, float x, float y, float w, float h, char axis = 'z') const;       // a label or a sign on the side that looks along axis, x y w h in metres
};

// ---------- weather and use, for every material
inline Mat Mat::dirty(float a, V dirt, float size) const { return then([=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * (.9f / size), 3, 91), c = h.corner(size), k = clamp(a * (.85f * c * (.45f + n) + .5f * smooth(.55f, 1.05f, n))); s.color = mix(s.color, dirt * (.7f + .6f * n), k); s.metal *= 1 - k; s.rough = mix(s.rough, .85f, k); s.coat *= 1 - k; }); }
inline Mat Mat::dusty(float a, V dust) const { return then([=](Hit& h, Surface& s) { float up = smooth(.15f, .95f, h.n.y), n = .5f + .9f * vfbm(h.q * 9.f, 3, 92), k = clamp(a * up * (.45f + n) + a * .35f * up * h.corner(.05f)); s.color = mix(s.color, dust, k); s.metal *= 1 - k; s.rough = mix(s.rough, .95f, k); s.coat *= 1 - k; s.sheen = std::max(s.sheen, .3f * k); }); }
inline Mat Mat::worn(float a, V under, float um, float size) const { return then([=](Hit& h, Surface& s) { float e = h.edge(size), n = .5f + .9f * vfbm(h.q * (.55f / size), 4, 93), k = smooth(1.02f - .62f * a, 1.12f - .50f * a, e * (.35f + n) + .12f * a) ; s.color = mix(s.color, under, k); s.metal = mix(s.metal, um, k); s.rough = mix(s.rough, um > .5f ? .34f : .8f, k); s.coat *= 1 - k; }); }
inline float scratchField(V q, float freq, int seed) { float o = 0; for (int i = 0; i < 3; i++) { V a = rotY(rotX(q, 23 + 61.f * i), 37 + 71.f * i + seed); float v = vnoise({a.x * freq, a.y * freq * .012f, a.z * freq * .05f}, 60 + i + seed); o = std::max(o, smooth(.80f, .93f, v)); } return o; }
inline Mat Mat::scratched(float a) const { return then([=](Hit& h, Surface& s) { if (!h.first) { s.rough = clamp(s.rough + .06f * a); return; } float k = scratchField(h.q, 420, 0) * a * h.fade(200); s.rough = clamp(s.rough + .28f * k); s.coat *= 1 - .7f * k; if (s.metal < .5f) s.color = mix(s.color, s.color * 1.35f + V{.03f, .03f, .03f}, k); h.bump([](V p) { return scratchField(p, 420, 0); }, .00004f * a); }); }
// rings of falling drops, 0..1 slopes
inline V2 rainRings(float x, float z, float t, float amount) { V2 o; for (int L = 0; L < 2; L++) { float G = .11f + .07f * L; int X = (int)floorf(x / G), Z = (int)floorf(z / G); for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { int a = X + i, b = Z + j; float ph = rnd(a, b, 7 + L), T = t * 1.7f + ph * 9; int cyc = (int)floorf(T); float f = T - cyc; if (rnd(a, b, cyc * 13 + L) > amount) continue; float dx = x - (a + .2f + .6f * rnd(a, b, cyc * 5 + 1)) * G, dz = z - (b + .2f + .6f * rnd(a, b, cyc * 5 + 2)) * G, r = sqrtf(dx * dx + dz * dz) + 1e-5f, R = f * .085f, w = sinf((r - R) * 520) * expf(-(r - R) * (r - R) / (.007f * .007f)) * (1 - f) * .30f; o.x += dx / r * w; o.y += dz / r * w; } } return o; }
inline Mat Mat::wet(float a, float puddles, float rain) const { return then([=](Hit& h, Surface& s) {
    const float up = smooth(.75f, .97f, h.ng.y); const V w = h.world * (1 / h.metre); float low = puddles > 0 ? .62f * vfbm({w.x * .42f + 3.1f, 0, w.z * .55f + 1.7f}, 3, 94) + .16f * vfbm({w.x * 2.6f, 1, w.z * 2.6f}, 2, 95) + (puddles - .5f) * .62f : -1, pool = up * smooth(-.02f, .07f, low), damp = clamp(a * (.55f + .6f * smooth(-.30f, .0f, low)));
    const float porous = (1 - s.metal) * (1 - s.glass) * smooth(.15f, .5f, s.rough); s.color = mix(s.color, s.color * s.color * .9f + s.color * .28f, damp * porous); s.coat = mix(std::max(s.coat, .85f * damp), 1, pool); s.coatRough = mix(mix(.34f, .14f, damp), .012f, pool); s.rough = mix(s.rough, s.rough * .7f, damp); s.sheen *= 1 - damp;
    if (pool > 0) { V2 r = rain > 0 && h.first ? rainRings(w.x, w.z, h.time, rain) : V2{}; V flat{.0022f * vnoise({w.x * 7, h.time * .7f, w.z * 7}, 5) + r.x, 1, .0022f * vnoise({w.x * 7, h.time * .7f + 9, w.z * 7}, 6) + r.y}; h.n = norm(mix(h.n, norm(flat), pool)); s.color = mix(s.color, s.color * .7f, pool); }
    else if (up < .5f && a > .5f && h.first) { float run = smooth(.25f, .6f, vnoise({w.x * 26 + w.z * 26, w.y * 1.6f + h.time * (rain > 0 ? .8f : 0), 3}, 8)); s.coatRough = mix(s.coatRough, .05f, run * (a - .5f)); } }); }
inline Mat Mat::printed(Picture p, float x, float y, float w, float H, char axis) const { return then([=](Hit& h, Surface& s) { V a = vabs(h.own0); float dom = axis == 'x' ? a.x : axis == 'y' ? a.y : a.z; if (dom < .7f) return; float u = axis == 'x' ? -h.p.z : h.p.x, v = axis == 'y' ? -h.p.z : h.p.y; if (axis == 'z' && h.own0.z < 0) u = -u; if (axis == 'x' && h.own0.x < 0) u = -u; u = (u - x) / w; v = (y + H - v) / H; if (u < 0 || v < 0 || u > 1 || v > 1) return; float al; V c = p->at({u, v}, &al); s.color = mix(s.color, c, al); s.metal *= 1 - al; }); }

// ---------- presets. Every pattern is in metres. If your scene is not in metres set frame.metre, or use .sized()
namespace mat {
inline Mat plain(V color = grey(.7f), float rough = .55f) { Mat m; m.color = color; m.rough = rough; return m; }
inline Mat clay() { Mat m = plain(grey(.72f), .75f); return m; }
inline Mat metalOf(V c, float rough) { Mat m; m.color = c; m.metal = 1; m.rough = rough; return m; }
// polished metal with hand marks, fine hairlines and slightly uneven surface
inline Mat polished(V c, float rough) { Mat m = metalOf(c, rough); m.vary = [](Hit& h, Surface& s) { float a = .5f + .9f * vfbm(h.q * 14.f, 3, 11), b = .5f + .9f * vfbm(h.q * 55.f, 2, 12); s.rough = clamp(s.rough * (.75f + .7f * a * a) + .05f * smooth(.55f, .9f, b), .03f, 1); s.color = s.color * (.93f + .1f * a); if (h.first) h.bump([](V p) { return .8f * vnoise(p * 21.f, 13) + .16f * vnoise(p * 330.f, 14); }, .00006f); }; return m; }
inline Mat steel(float rough = .22f) { return polished({.56f, .57f, .58f}, rough); }
inline Mat chrome() { return polished({.55f, .556f, .554f}, .05f); }
inline Mat silver(float rough = .16f) { return polished({.96f, .95f, .91f}, rough); }
inline Mat gold(float rough = .18f) { return polished({1.0f, .74f, .32f}, rough); }
inline Mat copper(float rough = .22f) { return polished({.95f, .60f, .46f}, rough); }
inline Mat aluminium(float rough = .3f) { return polished({.91f, .92f, .92f}, rough); }
// brass and bronze get dark in the corners and stay bright where hands touch them
inline Mat brass(float age = .4f, float rough = .22f) { Mat m = polished({.92f, .67f, .29f}, rough); if (age <= 0) return m; return m.then([=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 24.f, 4, 21), c = h.corner(.012f), k = clamp(age * (.55f * smooth(.35f, .9f, n) + 1.1f * c)); s.color = mix(s.color, V{.19f, .105f, .045f}, k * .85f); s.rough = clamp(s.rough + .28f * k); }); }
inline Mat bronze(float age = .5f) { Mat m = brass(age, .32f); m.color = {.62f, .37f, .17f}; return m; }
// fine parallel lines from grinding, along the x axis of the object
inline Mat brushed(V c = {.60f, .61f, .62f}, float rough = .28f) { Mat m = metalOf(c, rough); m.vary = [](Hit& h, Surface& s) { float l = vnoise({h.q.x * 9, h.q.y * 1900, h.q.z * 1900}, 15) * h.fade(900); s.color = s.color * (1 + .10f * l); s.rough = clamp(s.rough * (1 + .30f * l) + .05f * vfbm(h.q * 9.f, 2, 16)); h.bump([](V p) { return vnoise({p.x * 9, p.y * 1500, p.z * 1500}, 17); }, .000045f, .0002f); }; return m; }
inline Mat iron(float rust = .15f) { Mat m = metalOf({.20f, .195f, .19f}, .48f); m.vary = [=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 16.f, 4, 22), g = vnoise(h.q * 420.f, 23) * h.fade(420); s.color = s.color * (.75f + .5f * n + .12f * g); s.rough = clamp(s.rough + .22f * (n - .5f)); if (h.first) h.bump([](V p) { return .5f * vnoise(p * 95.f, 24) + .4f * vnoise(p * 380.f, 25); }, .00022f); if (rust > 0) { float k = smooth(1.05f - rust, 1.25f - .6f * rust, n + .45f * h.corner(.03f) + .1f * g); s.color = mix(s.color, mix(V{.115f, .038f, .014f}, V{.30f, .115f, .038f}, n), k); s.metal = mix(s.metal, 0, k); s.rough = mix(s.rough, .92f, k); } }; return m; }
inline V rustColor(float a, float b) { return mix(mix(V{.075f, .026f, .012f}, V{.245f, .085f, .024f}, clamp(a)), V{.42f, .20f, .075f}, clamp(b * b)); }
// amount 0..1: from first spots to eaten through
inline void rustOver(Hit& h, Surface& s, float amount, float size = 1) { V q = h.q * (1 / size); float a = .5f + .95f * vfbm(q * 5.5f, 5, 31), b = .5f + .95f * vfbm(q * 38.f, 3, 32), k = smooth(1.02f - amount, 1.10f - amount * .92f, a * .72f + b * .28f + .28f * h.corner(.05f * size)); if (k <= 0) return; s.color = mix(s.color, rustColor(a, b), k); s.metal *= 1 - k; s.rough = mix(s.rough, .93f, k); s.coat *= 1 - k; if (h.first) { float e = k; h.bump([=](V p) { return e * (vfbm(p * (60.f / size), 3, 33)); }, .0011f * size); } }
inline Mat rusted(float amount = .7f, V under = {.30f, .31f, .32f}) { Mat m = metalOf(under, .42f); m.vary = [=](Hit& h, Surface& s) { s.rough = clamp(s.rough + .15f * vfbm(h.q * 12.f, 2, 34)); rustOver(h, s, amount); }; return m; }
// painted metal: orange-peel lacquer, worn to steel on the edges, dirt in the corners, a little rust where it is worn
inline Mat painted(V color, float wear = .35f, float gloss = .6f) { Mat m; m.color = color; m.rough = .5f; m.coat = gloss; m.coatRough = .09f; m.vary = [=](Hit& h, Surface& s) {
    float n = .5f + .9f * vfbm(h.q * 7.f, 3, 41), f = .5f + .9f * vfbm(h.q * 60.f, 3, 42); s.color = s.color * (.86f + .28f * n); s.coatRough = clamp(s.coatRough + .10f * f * f + .12f * wear * n);
    if (wear > 0) { float e = h.edge(.006f), k = smooth(1.05f - .55f * wear, 1.14f - .45f * wear, e * (.30f + .5f * n + .5f * f) + .22f * f * wear), c = wear * .75f * h.corner(.03f) * (.4f + n); s.color = mix(s.color, V{.05f, .04f, .03f}, clamp(c)); s.coat *= 1 - clamp(c); if (k > 0) { float r = smooth(.45f, .75f, n); s.color = mix(s.color, mix(V{.42f, .42f, .42f}, V{.20f, .075f, .03f}, r), k); s.metal = k * (1 - r); s.rough = mix(s.rough, mix(.35f, .9f, r), k); s.coat *= 1 - k; } }
    if (h.first) h.bump([](V p) { return .7f * vnoise(p * 260.f, 43) + .8f * vnoise(p * 60.f, 44); }, .000035f); }; return m; }
inline Mat plastic(V color, float rough = .32f) { Mat m; m.color = color; m.rough = rough; m.vary = [](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 22.f, 3, 45); s.rough = clamp(s.rough * (.8f + .45f * n)); if (h.first) h.bump([](V p) { return .6f * vnoise(p * 900.f, 46) + 1.2f * vnoise(p * 40.f, 47); }, .000018f); }; return m; }
inline Mat rubber(V color = {.022f, .022f, .023f}) { Mat m; m.color = color; m.rough = .72f; m.shine = .8f; m.vary = [](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 11.f, 3, 48); s.color = mix(s.color, s.color + V{.035f, .033f, .03f}, smooth(.4f, 1.f, n) * .6f); s.rough = clamp(s.rough + .16f * (n - .5f)); if (h.first) h.bump([](V p) { return vnoise(p * 700.f, 49); }, .00006f); }; return m; }

// wood: year rings around a slanted core, long fibres, pores. The grain runs along the x axis of the object; axis 'y' or 'z' turns it
struct WoodTone { V light, dark; };
inline WoodTone oak() { return {{.44f, .27f, .13f}, {.21f, .105f, .042f}}; }
inline WoodTone pine() { return {{.62f, .42f, .22f}, {.40f, .22f, .09f}}; }
inline WoodTone walnut() { return {{.18f, .095f, .048f}, {.055f, .026f, .013f}}; }
inline WoodTone mahogany() { return {{.25f, .085f, .036f}, {.085f, .022f, .010f}}; }
inline WoodTone greyed() { return {{.33f, .30f, .26f}, {.13f, .115f, .10f}}; }
inline float woodAt(V q, float* fibre = nullptr, float fine = 1) { V w = q + V{0, .012f * vnoise({q.x * 1.6f, q.y * 5, q.z * 5}, 51), .012f * vnoise({q.x * 1.6f + 7, q.y * 5, q.z * 5}, 52)}; float r = hypotf(w.y - .21f + q.x * .035f, w.z - .13f - q.x * .02f) * 95 + 1.3f * vnoise({q.x * 2.2f, q.y * 9, q.z * 9}, 53), f = r - floorf(r), ring = f < .82f ? powf(f / .82f, 2.2f) : 1 - (f - .82f) / .18f; ring *= .72f + .28f * vnoise({floorf(r) * 3.7f, 1, 1}, 54); if (fibre) *fibre = fine <= 0 ? 0 : fine * (.55f * vnoise({q.x * 14, q.y * 520, q.z * 520}, 55) + .55f * vnoise({q.x * 5, q.y * 170, q.z * 170}, 56)); return ring; }
inline V along(V q, char axis) { return axis == 'y' ? V{q.y, q.z, q.x} : axis == 'z' ? V{q.z, q.x, q.y} : q; }
inline Mat wood(WoodTone t = oak(), float lacquer = .5f, char axis = 'x') { Mat m; m.rough = .55f; m.coat = lacquer; m.coatRough = .16f; m.color = {1, 1, 1}; m.vary = [=](Hit& h, Surface& s) { V q = along(h.q, axis); float fb, r = woodAt(q, &fb, h.fade(240)), big = vfbm({q.x * 1.3f, q.y * 6, q.z * 6}, 3, 57); V c = mix(t.light, t.dark, clamp(.12f + .72f * r + .30f * big)); float pore = smooth(.42f, .75f, fb); s.color = s.color * c * (1 + .28f * fb) * (1 - .45f * pore); s.rough = clamp(s.rough + .12f * fb + .1f * big); s.coatRough = clamp(s.coatRough * (.8f + .8f * (.5f + vfbm(h.q * 12.f, 2, 58)))); if (h.first) { const float k = lacquer > .3f ? .35f : 1; h.bump([=](V p) { V a = along(p, axis); return .6f * vnoise({a.x * 14, a.y * 520, a.z * 520}, 55) + .5f * vnoise({a.x * 5, a.y * 170, a.z * 170}, 56); }, .00016f * k); } }; return m; }
// boards on a floor, a table or a wall: width of one board, length of one board
inline Mat planks(WoodTone t = oak(), float width = .14f, float length = 1.9f, float lacquer = .35f) { Mat m; m.rough = .6f; m.coat = lacquer; m.coatRough = .2f; m.color = {1, 1, 1}; m.vary = [=](Hit& h, Surface& s) {
    V2 f = h.flat(); int row = (int)floorf(f.y / width); float x = f.x + length * rnd(row, 71); int col = (int)floorf(x / length); float a = f.y - row * width, b = x - col * length, gap = std::min(std::min(a, width - a), std::min(b, length - b)); float id = rnd(row, col, 72);
    V q{x, a + 3.1f * rnd(row, col, 73), .35f * rnd(row, col, 74) + 1.7f * row}; float fb, r = woodAt(q, &fb, h.fade(240)), big = vfbm({q.x * 1.3f, q.y * 7, q.z * 6}, 3, 57); V c = mix(t.light, t.dark, clamp(.08f + .68f * r + .30f * big + .35f * (id - .5f))) * (.78f + .44f * rnd(row, col, 75)); float g = smooth(.0035f, .0012f, gap);
    s.color = s.color * c * (1 + .26f * fb) * (1 - .92f * g); s.rough = clamp(s.rough + .12f * fb + .2f * (.5f + vfbm(h.q * 2.3f, 3, 76)) - .1f); s.coat *= 1 - g; s.coatRough = clamp(s.coatRough + .25f * vfbm(h.q * 3.1f, 3, 77));
    if (h.first) { V t1 = fabsf(h.own0.y) > .7f ? V{0, 0, 1} : V{0, 1, 0}; float d = std::min(a, width - a) < .006f ? (a < width - a ? -1.f : 1.f) * (1 - std::min(a, width - a) / .006f) : 0; V bb = cross(h.own, t1); h.tilt(d * .35f, .05f * fb * h.fade(150), t1, bb); } }; return m; }

inline Mat paper(V color = {.80f, .77f, .70f}) { Mat m; m.color = color; m.rough = .85f; m.shine = .5f; m.through = .12f; m.vary = [](Hit& h, Surface& s) { float n = vfbm(h.q * 30.f, 3, 81), f = vnoise({h.q.x * 900, h.q.y * 260, h.q.z * 900}, 82) * h.fade(700); s.color = s.color * (1 + .05f * n + .05f * f); if (h.first) h.bump([](V p) { return .5f * vnoise(p * 1100.f, 83) + .8f * vnoise(p * 130.f, 84); }, .00004f); }; return m; }
inline Mat cardboard() { Mat m = paper({.40f, .26f, .145f}); m.through = 0; return m; }
inline Mat plaster(V color = {.72f, .69f, .63f}, float age = .3f) { Mat m; m.color = color; m.rough = .88f; m.shine = .6f; m.vary = [=](Hit& h, Surface& s) { float a = vfbm(h.q * 1.4f, 5, 85), b = vfbm(h.q * 11.f, 3, 86); s.color = s.color * (1 + .22f * a * (.4f + age) + .08f * b); if (age > 0) { float run = smooth(.1f, .7f, vfbm({h.q.x * 7, h.q.y * .7f, h.q.z * 7}, 3, 87)); s.color = mix(s.color, s.color * V{.62f, .56f, .48f}, age * run); s.color = mix(s.color, s.color * .35f, clamp(age * .7f * h.corner(.12f))); } if (h.first) h.bump([](V p) { return .7f * vfbm(p * 22.f, 3, 88) + .22f * vnoise(p * 260.f, 89); }, .0016f); }; return m; }
inline Mat concrete(V color = {.40f, .39f, .37f}) { Mat m = plaster(color, .55f); m.rough = .82f; return m.then([](Hit& h, Surface& s) { Cell c = cells(h.q * 26.f, 1, 5); float hole = smooth(.16f, .10f, c.near) * (c.id % 7 == 0); s.color = s.color * (1 - .6f * hole); }); }
inline Mat stone(V color = {.36f, .34f, .31f}, float rough = .8f) { Mat m; m.color = color; m.rough = rough; m.vary = [](Hit& h, Surface& s) { float a = vfbm(h.q * 3.1f, 5, 101), b = vnoise(h.q * 170.f, 102) * h.fade(170), v = smooth(.72f, .98f, ridges(h.q * 2.2f, 3, 103)); s.color = s.color * clamp(1 + .55f * a + .28f * b, .2f, 1.8f); s.color = mix(s.color, s.color * .45f, .7f * v); s.color = mix(s.color, s.color * .4f, .6f * h.corner(.08f)); if (h.first) h.bump([](V p) { return vfbm(p * 13.f, 5, 104) - .35f * smooth(.72f, .98f, ridges(p * 2.2f, 3, 103)); }, .006f); }; return m; }
inline Mat marble(V color = {.80f, .78f, .74f}, V vein = {.20f, .21f, .23f}) { Mat m; m.color = color; m.rough = .16f; m.coat = .5f; m.coatRough = .05f; m.skin = .5f; m.skinDepth = .003f; m.bleed = {1, .95f, .9f}; m.vary = [=](Hit& h, Surface& s) { V w = h.q * 2.1f; w = w + V{vfbm(w, 4, 105), vfbm(w, 4, 106), vfbm(w, 4, 107)} * 1.6f; float v = smooth(.70f, 1.0f, ridges(w, 3, 108)); s.color = mix(s.color * (1 + .10f * vfbm(h.q * 6.f, 3, 109)), vein, .75f * v); }; return m; }
// bricks in courses with sunk, lighter joints
inline Mat brick(V color = {.31f, .115f, .062f}, V joint = {.36f, .33f, .28f}, float w = .23f, float hgt = .072f) { Mat m; m.color = color; m.rough = .86f; m.vary = [=](Hit& h, Surface& s) {
    V2 f = h.flat(); f.x += .003f * vnoise(h.q * 9.f, 111); f.y += .003f * vnoise(h.q * 9.f, 112); int row = (int)floorf(f.y / hgt); float x = f.x / w + .5f * (row & 1); int col = (int)floorf(x); float a = (x - col) * w, b = f.y - row * hgt, e = std::min(std::min(a, w - a), std::min(b, hgt - b)) + .0025f * vnoise(h.q * 70.f, 113); float k = smooth(.0038f, .0075f, e), id = rnd(row, col, 114), n = vfbm(h.q * 13.f, 4, 115);
    V c = s.color * (.62f + .75f * id) * (1 + .5f * n); c = mix(c, V{.09f, .05f, .04f}, .75f * (rnd(row, col, 116) > .86f)); s.color = mix(joint * (1 + .35f * n), c, k); s.color = mix(s.color, s.color * .3f, .5f * h.corner(.1f)); s.color = s.color * (1 + .18f * vfbm(h.q * .9f, 3, 117));
    if (h.first) { V t1 = fabsf(h.own0.y) > .7f ? V{1, 0, 0} : fabsf(h.own0.x) > fabsf(h.own0.z) ? V{0, 0, 1} : V{1, 0, 0}, t2 = fabsf(h.own0.y) > .7f ? V{0, 0, 1} : V{0, 1, 0}; float r = .010f, sx = std::min(a, w - a) < r ? (a < w - a ? -1.f : 1.f) * (1 - k * .4f) : 0, sy = std::min(b, hgt - b) < r ? (b < hgt - b ? -1.f : 1.f) * (1 - k * .4f) : 0, vis = h.fade(90); h.tilt(.55f * sx * vis, .55f * sy * vis, t1, t2); h.bump([](V p) { return vfbm(p * 75.f, 3, 118); }, .0022f); } }; return m; }
// flat tiles or paving with thin joints. bevel lines catch the light
inline Mat tiles(V a_ = {.62f, .60f, .55f}, V b_ = {.62f, .60f, .55f}, float size = .3f, float rough = .25f, V joint = {.16f, .15f, .14f}) { Mat m; m.rough = rough; m.vary = [=](Hit& h, Surface& s) { V2 f = h.flat(); int X = (int)floorf(f.x / size), Y = (int)floorf(f.y / size); float a = f.x - X * size, b = f.y - Y * size, e = std::min(std::min(a, size - a), std::min(b, size - b)), k = smooth(.0016f, .0032f, e); float n = vfbm(h.q * 5.f + V{rnd(X, Y, 1) * 9, 0, rnd(X, Y, 2) * 9}, 4, 121); s.color = ((X + Y) & 1 ? b_ : a_) * (1 + .20f * n + .16f * (rnd(X, Y, 122) - .5f)); s.color = mix(joint, s.color, k); s.rough = mix(.9f, clamp(rough * (.8f + .7f * (.5f + n))), k); if (h.first) h.bump([](V p) { return vfbm(p * 3.f, 2, 123); }, .0010f); }; return m; }
inline Mat asphalt(V color = {.052f, .052f, .055f}) { Mat m; m.color = color; m.rough = .88f; m.vary = [](Hit& h, Surface& s) { float big = vfbm(h.q * .8f, 4, 131), f = h.fade(110); Cell c = f > 0 ? cells({h.q.x * 95, h.q.y * 95, h.q.z * 95}, 1, 6) : Cell{.5f, .5f, 0, {}}; float peb = (c.id & 255) / 255.f; s.color = s.color * (1 + .35f * big) * mix(1, .45f + 1.35f * peb * smooth(.0f, .25f, c.border), f); s.rough = clamp(s.rough - .18f * peb * f); float crack = smooth(.955f, .985f, ridges(h.q * .55f, 3, 132)); s.color = s.color * (1 - .75f * crack); if (h.first && f > 0) h.bump([](V p) { Cell k = cells({p.x * 95, p.y * 95, p.z * 95}, 1, 6); return smooth(.75f, .1f, k.near) + .3f * vnoise(p * 260.f, 133); }, .0016f * f); }; return m; }
inline Mat cobbles(V color = {.20f, .19f, .185f}, float size = .12f) { Mat m; m.color = color; m.rough = .7f; m.vary = [=](Hit& h, Surface& s) { V2 f = h.flat(); auto H = [=](V2 g, float* id) { float row = floorf(g.y / size); V2 u{g.x / size + .5f * fmodf(fabsf(row), 2), g.y / size}; int X = (int)floorf(u.x), Y = (int)row; float a = (u.x - X - .5f) * 2 + .16f * (rnd(X, Y, 141) - .5f), b = (u.y - Y - .5f) * 2 + .16f * (rnd(X, Y, 142) - .5f), r = powf(powf(fabsf(a), 4) + powf(fabsf(b), 4), .25f); if (id) *id = rnd(X, Y, 143); return sqrtf(std::max(0.f, 1 - powf(clamp(r / .97f), 3.2f))); };
    float id, z = H(f, &id), n = vfbm(h.q * 24.f, 3, 144); s.color = s.color * (.6f + .8f * id) * (1 + .4f * n); s.color = mix(V{.03f, .027f, .022f}, s.color, smooth(.05f, .45f, z)); s.rough = clamp(s.rough - .15f * z + .2f * n); if (h.first) { float e = std::max(.004f, h.foot); V t1 = fabsf(h.own0.y) > .7f ? V{1, 0, 0} : fabsf(h.own0.x) > fabsf(h.own0.z) ? V{0, 0, 1} : V{1, 0, 0}, t2 = fabsf(h.own0.y) > .7f ? V{0, 0, 1} : V{0, 1, 0}; float gx = (H({f.x + e, f.y}, nullptr) - z) / e * .022f, gy = (H({f.x, f.y + e}, nullptr) - z) / e * .022f; h.tilt(clamp(-gx, -.9f, .9f), clamp(-gy, -.9f, .9f), t1, t2); h.bump([](V p) { return vfbm(p * 60.f, 3, 145); }, .0016f); } }; return m; }
inline Mat soil(V color = {.105f, .066f, .040f}) { Mat m; m.color = color; m.rough = .95f; m.vary = [](Hit& h, Surface& s) { float a = vfbm(h.q * 2.3f, 5, 151), b = vfbm(h.q * 30.f, 3, 152); s.color = s.color * clamp(1 + .7f * a + .6f * b, .25f, 2.f); if (h.first) h.bump([](V p) { return vfbm(p * 28.f, 5, 153); }, .012f); }; return m; }
inline Mat sand(V color = {.50f, .37f, .22f}) { Mat m; m.color = color; m.rough = .95f; m.vary = [](Hit& h, Surface& s) { float a = vfbm(h.q * 1.1f, 4, 154), g = vnoise(h.q * 900.f, 155) * h.fade(900); s.color = s.color * (1 + .22f * a + .35f * g); if (h.first) h.bump([](V p) { float w = sinf(p.x * 55 + 3 * vnoise(p * 3.f, 156) + 1.5f * vnoise(p * 9.f, 157)); return .7f * w + .3f * vnoise(p * 700.f, 158); }, .0035f); }; return m; }
inline Mat snow() { Mat m; m.color = {.86f, .88f, .92f}; m.rough = .8f; m.skin = .6f; m.skinDepth = .01f; m.bleed = {.7f, .85f, 1}; m.sheen = .2f; m.vary = [](Hit& h, Surface& s) { s.color = s.color * (1 + .03f * vfbm(h.q * 6.f, 3, 159)); if (h.first) h.bump([](V p) { return vfbm(p * 9.f, 4, 160) + .3f * vnoise(p * 500.f, 161); }, .006f); }; return m; }
inline Mat grass(V color = {.085f, .15f, .032f}) { Mat m; m.color = color; m.rough = .8f; m.shine = .4f; m.sheen = .35f; m.sheenColor = {.5f, .7f, .25f}; m.vary = [](Hit& h, Surface& s) { float a = vfbm(h.q * .35f, 4, 162), b = vfbm(h.q * 5.f, 3, 163), c = vnoise({h.q.x * 160, h.q.y * 20, h.q.z * 160}, 164) * h.fade(160); s.color = mix(s.color, V{.20f, .19f, .06f}, clamp(.5f * a + .25f * b + .12f)) * clamp(1 + .45f * b + .5f * c, .3f, 2.f); if (h.first) h.bump([](V p) { return vfbm({p.x * 60, p.y * 10, p.z * 60}, 3, 165); }, .012f); }; return m; }
// woven cloth: threads per metre 600 fine shirt, 250 coat, 90 sack
inline Mat fabric(V color, float threads = 350, float fuzz = .5f) { Mat m; m.color = color; m.rough = .9f; m.shine = .35f; m.sheen = fuzz; m.sheenColor = mix(V{1, 1, 1}, color * 2.f, .5f); m.vary = [=](Hit& h, Surface& s) { V q = h.q; float f = h.fade(threads); auto weave = [=](V p) { float x = p.x * threads, y = p.y * threads, z = p.z * threads; float a = sinf((x + z) * PI) * cosf(y * PI * .5f), b = cosf((x + z) * PI * .5f) * sinf(y * PI); return .6f * std::max(fabsf(a), fabsf(b)); }; float n = vfbm(q * 7.f, 3, 171), z = vnoise(q * 420.f, 172) * h.fade(420); s.color = s.color * (1 + .16f * n + .25f * z * fuzz); if (f > 0) s.color = s.color * mix(1, .55f + .75f * weave(q), .55f * f); if (h.first) h.bump([=](V p) { return f * weave(p) + .5f * fuzz * vnoise(p * 520.f, 173) + .4f * vnoise(p * 110.f, 174); }, .28f / std::max(threads, 200.f)); }; return m; }
inline Mat velvet(V color) { Mat m = fabric(color * .5f, 900, 1); m.sheen = 1.2f; m.sheenColor = color * 1.6f + V{.05f, .05f, .05f}; m.shine = .2f; return m; }
inline Mat curtain(V color) { Mat m = fabric(color, 600, .3f); m.through = .45f; return m; }
inline Mat leather(V color = {.095f, .040f, .020f}, float wear = .3f) { Mat m; m.color = color; m.rough = .42f; m.coat = .25f; m.coatRough = .28f; m.vary = [=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 9.f, 4, 181); Cell c = cells(h.q * 420.f + V{vnoise(h.q * 90.f, 182), vnoise(h.q * 90.f, 183), 0} * 1.4f, 1, 8); float line = smooth(.02f, .16f, c.border); s.color = s.color * (.65f + .7f * n) * mix(1, .62f + .38f * line, h.fade(420)); s.rough = clamp(s.rough + .2f * (n - .5f)); if (wear > 0) { float k = wear * h.edge(.008f) * (.4f + n); s.color = mix(s.color, s.color * 2.4f + V{.05f, .035f, .02f}, clamp(k * .8f)); s.rough = clamp(s.rough + .15f * k); } if (h.first) h.bump([](V p) { Cell k = cells(p * 420.f + V{vnoise(p * 90.f, 182), vnoise(p * 90.f, 183), 0} * 1.4f, 1, 8); return smooth(.0f, .22f, k.border) + .8f * smooth(.6f, .95f, -ridges(p * 26.f, 2, 184)); }, .00022f); }; return m; }
// human skin. tone: 0 very light .. 1 very dark
inline V skinTone(float tone) { const V c[5] = {{.72f, .46f, .345f}, {.60f, .345f, .23f}, {.42f, .21f, .125f}, {.21f, .095f, .052f}, {.085f, .036f, .021f}}; float x = clamp(tone) * 4; int i = std::min(3, (int)x); return mix(c[i], c[i + 1], x - i); }
inline Mat skin(float tone = .25f) { Mat m; m.color = skinTone(tone); m.rough = .42f; m.shine = .8f; m.skin = .85f; m.skinDepth = .0035f; m.vary = [](Hit& h, Surface& s) { float a = vfbm(h.q * 24.f, 4, 191), b = vfbm(h.q * 130.f, 2, 192) * h.fade(130); s.color = s.color * V{1 + .10f * a + .05f * b, 1 - .10f * a + .07f * b, 1 - .12f * a + .07f * b}; s.rough = clamp(s.rough + .16f * a + .08f * b); if (h.first) h.bump([](V p) { return -.8f * smooth(.35f, .1f, cells(p * 900.f, 1, 9).near) + .45f * vnoise(p * 1500.f, 193) + .5f * vnoise(p * 380.f, 194); }, .000075f); }; return m; }
inline Mat wax(V color = {.78f, .66f, .46f}) { Mat m; m.color = color; m.rough = .42f; m.skin = 1; m.skinDepth = .008f; m.bleed = {1, .72f, .38f}; m.vary = [](Hit& h, Surface& s) { s.rough = clamp(s.rough + .15f * vfbm(h.q * 40.f, 3, 195)); if (h.first) h.bump([](V p) { return vfbm(p * 60.f, 3, 196); }, .0004f); }; return m; }
inline Mat porcelain(V color = {.80f, .79f, .76f}) { Mat m; m.color = color; m.rough = .5f; m.coat = 1; m.coatRough = .025f; m.skin = .35f; m.skinDepth = .002f; m.bleed = {1, .95f, .85f}; m.vary = [](Hit& h, Surface& s) { float n = vfbm(h.q * 14.f, 3, 197); s.color = s.color * (1 + .03f * n); if (h.first) h.bump([](V p) { return vnoise(p * 30.f, 198); }, .00009f); }; return m; }
inline Mat glazed(V color, float crackle = .3f) { Mat m = porcelain(color); return m.then([=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm(h.q * 9.f, 4, 199); s.color = s.color * (.6f + .7f * n); if (crackle > 0) s.color = s.color * (1 - crackle * smooth(.05f, .015f, cells(h.q * 75.f, 1, 10).border)); }); }
inline Mat glass(V tint = {.90f, .97f, .94f}, float rough = 0) { Mat m; m.color = {0, 0, 0}; m.glass = 1; m.rough = rough; m.tint = tint; m.tintDepth = .12f; m.ior = 1.5f; return m; }
inline Mat pane(V tint = {1, 1, 1}) { Mat m = glass(tint); m.thin = true; m.spread = 0; return m; }  // window glass made of one flat sheet
inline Mat dirtyPane(float dirt = .4f) { Mat m = pane(); m.vary = [=](Hit& h, Surface& s) { float n = .5f + .9f * vfbm({h.q.x * 6, h.q.y * 2.2f, h.q.z * 6}, 4, 201), k = clamp(dirt * smooth(.45f, 1.f, n) + .7f * dirt * h.corner(.06f)); s.glass = 1 - k; s.color = {.16f, .15f, .13f}; s.through = .5f; s.rough = mix(s.rough, .8f, k); }; return m; }
inline Mat crystal() { Mat m = glass({.97f, .98f, 1}); m.ior = 1.62f; m.spread = .05f; return m; }
inline Mat ice() { Mat m = glass({.62f, .84f, .93f}, .06f); m.ior = 1.31f; m.tintDepth = .25f; m.vary = [](Hit& h, Surface& s) { float c = smooth(.80f, .97f, ridges(h.q * 7.f, 3, 202)); s.rough = clamp(s.rough + .3f * c); s.glass = 1 - .45f * c; s.color = {.75f, .85f, .9f}; if (h.first) h.bump([](V p) { return vfbm(p * 16.f, 3, 203); }, .002f); }; return m; }
// water: waves in metres. deep = colour of the light after one metre
inline Mat water(float waves = .02f, V deep = {.10f, .34f, .36f}, float size = 1) { Mat m; m.color = {0, 0, 0}; m.glass = 1; m.ior = 1.33f; m.rough = .0f; m.tint = deep; m.tintDepth = 1; m.vary = [=](Hit& h, Surface&) { const float t = h.time, k = 1 / size; h.bump([=](V p) { p = p * k; return .55f * vnoise({p.x * 1.1f + t * .35f, t * .30f, p.z * 1.6f}, 211) + .28f * vnoise({p.x * 3.1f - t * .4f, t * .6f, p.z * 3.7f + t * .3f}, 212) + .12f * vnoise({p.x * 8.3f + t * .5f, t * 1.1f, p.z * 9.1f}, 213) + .04f * vnoise({p.x * 23, t * 1.9f, p.z * 25}, 214); }, waves * size); }; return m; }
inline Mat leaf(V color = {.075f, .17f, .030f}) { Mat m; m.color = color; m.rough = .42f; m.through = .45f; m.vary = [](Hit& h, Surface& s) { float n = vfbm(h.q * 22.f, 3, 221); s.color = s.color * V{1 + .5f * n + .6f * (h.rand - .5f), 1 + .25f * n + .25f * (h.rand - .5f), 1 + .3f * n}; s.rough = clamp(s.rough + .15f * n); }; return m; }
inline Mat bark(V color = {.13f, .088f, .058f}) { Mat m; m.color = color; m.rough = .95f; m.vary = [](Hit& h, Surface& s) { auto H = [](V p) { return ridges({p.x * 26, p.y * 5, p.z * 26}, 3, 222); }; float r = H(h.q); s.color = s.color * clamp(.55f + .7f * r + .5f * vfbm(h.q * 40.f, 2, 223), .15f, 2.f); if (h.first) h.bump(H, .008f); }; return m; }
inline Mat glowing(V color = kelvin(2900), float power = 5) { Mat m; m.color = {0, 0, 0}; m.glow = color * power; return m; }  // makes light itself
inline Mat pictured(Picture p, float rough = .6f) { Mat m; m.pic = p; m.rough = rough; m.color = {1, 1, 1}; return m; }
inline Mat screen(Picture p, float power = 2) { Mat m; m.color = {.01f, .01f, .01f}; m.glowPic = p; m.glow = V{power, power, power}; m.rough = .15f; return m; }
}  // namespace mat
}  // namespace ht
