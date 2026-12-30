// finish.hpp - what a lens, a film stock and a colourist do to the light. Everything is set in struct Look, the default is a soft modern film look.
#pragma once
#include "clean.hpp"
namespace ht {

struct Look {
  // ---- brightness. The engine measures every shot once (in its middle) and keeps that setting for the whole shot, so nothing pumps
  float exposure = 0;          // stops brighter or darker than measured: -1 = half the light
  bool automatic = true;       // false: exposure is absolute, 0 = light 1 looks normal
  // ---- colour
  float contrast = 1, saturation = 1;
  float warmth = 0, tint = 0;  // -1 blue .. 1 orange, -1 green .. 1 pink. .1 to .3 is a lot
  V shadows{0, 0, 0}, lights{0, 0, 0};   // colour pushed into dark and bright parts, about -.05 .. .05: teal shadows {-.02f, .01f, .025f}
  float fade = 0;              // 0..1 lifts black to a matt grey, like an old print
  float bw = 0; V bwMix{.35f, .50f, .15f};  // 1 = black and white, and how bright red, green and blue become (red filter: {.8f,.2f,0} darkens the sky)
  enum Curve { Film, Hard, Straight } curve = Film;  // Film: soft highlights. Hard: deep blacks for noir. Straight: no curve, for graphics
  // ---- lens
  float bloom = .22f;          // light that spills around bright things
  float halation = .18f;       // the red-orange rim of film around lamps
  float streaks = 0; V streakColor{.35f, .55f, 1};  // long flat flares of an anamorphic lens
  float vignette = .28f, fringe = .12f, soft = .12f;  // dark corners, colour edges at the border, slight softness
  float band = 0, bandAt = .5f, bandWidth = .16f, bandTurn = 0;   // tilt-shift: blur strength (1 strong), height of the sharp line (0 top .. 1 bottom), half its width, angle
  // ---- film
  float grain = .30f;          // 0 clean digital, .3 fine, 1 coarse
  float damage = 0;            // scratches, dust, flicker and shake of an old print
  float bars = 0;              // black bars for a wide picture: 2.39f
  // ---- ready looks
  static Look natural() { Look l; l.bloom = .15f; l.grain = .15f; l.vignette = .18f; return l; }
  static Look noir() { Look l; l.bw = 1; l.curve = Hard; l.contrast = 1.12f; l.bloom = .45f; l.halation = 0; l.vignette = .5f; l.grain = .75f; l.fringe = 0; l.soft = .2f; l.exposure = -.25f; return l; }
  static Look miniature() { Look l; l.band = 1; l.saturation = 1.28f; l.contrast = 1.06f; l.vignette = .15f; l.grain = .08f; l.exposure = .15f; l.bloom = .15f; return l; }
  static Look archive() { Look l; l.saturation = .72f; l.warmth = .12f; l.fade = .35f; l.grain = .65f; l.halation = .3f; l.vignette = .4f; l.soft = .25f; return l; }
  static Look tealOrange() { Look l; l.shadows = {-.016f, .004f, .020f}; l.lights = {.020f, .006f, -.016f}; l.contrast = 1.05f; return l; }
  static Look underwater() { Look l; l.shadows = {-.02f, .008f, .014f}; l.bloom = .4f; l.vignette = .45f; l.contrast = 1.05f; return l; }
};

namespace fin {
struct Img { int W = 0, H = 0; vector<V> d; Img() {} Img(int w, int h) : W(w), H(h), d((size_t)w * h) {} V& at(int x, int y) { return d[(size_t)y * W + x]; } V get(int x, int y) const { x = x < 0 ? 0 : x >= W ? W - 1 : x; y = y < 0 ? 0 : y >= H ? H - 1 : y; return d[(size_t)y * W + x]; } V lin(float x, float y) const { int X = (int)floorf(x), Y = (int)floorf(y); float u = x - X, v = y - Y; return mix(mix(get(X, Y), get(X + 1, Y), u), mix(get(X, Y + 1), get(X + 1, Y + 1), u), v); } };
inline Img down(const Img& a) { Img o(std::max(1, (a.W + 1) / 2), std::max(1, (a.H + 1) / 2)); rows(o.H, [&](int y) { for (int x = 0; x < o.W; x++) { V s = a.get(2 * x, 2 * y) + a.get(2 * x + 1, 2 * y) + a.get(2 * x, 2 * y + 1) + a.get(2 * x + 1, 2 * y + 1); s = s * .125f; V r = a.get(2 * x - 1, 2 * y - 1) + a.get(2 * x + 2, 2 * y - 1) + a.get(2 * x - 1, 2 * y + 2) + a.get(2 * x + 2, 2 * y + 2); o.at(x, y) = s + r * .125f; } }); return o; }
inline void blur(Img& a, float s) { if (s < .35f) return; const int r = (int)(s * 2.6f) + 1; vector<float> k(2 * r + 1); float t = 0; for (int i = -r; i <= r; i++) t += k[i + r] = expf(-i * i / (2 * s * s)); for (float& x : k) x /= t; Img b(a.W, a.H); rows(a.H, [&](int y) { for (int x = 0; x < a.W; x++) { V q; for (int i = -r; i <= r; i++) q = q + a.get(x + i, y) * k[i + r]; b.at(x, y) = q; } }); rows(a.H, [&](int y) { for (int x = 0; x < a.W; x++) a.at(x, y) = {}; for (int i = -r; i <= r; i++) { const int yy = std::min(a.H - 1, std::max(0, y + i)); const V* s2 = &b.d[(size_t)yy * a.W]; V* o = &a.d[(size_t)y * a.W]; const float w = k[i + r]; for (int x = 0; x < a.W; x++) o[x] = o[x] + s2[x] * w; } }); }
// wide soft glow: many sizes added together
inline Img glow(const Img& a, float spread) { vector<Img> l{a}; while ((int)l.size() < 8 && std::min(l.back().W, l.back().H) > 8) l.push_back(down(l.back())); Img o = l.back(); for (int i = (int)l.size() - 2; i >= 1; i--) { Img u(l[i].W, l[i].H); const float w = powf(spread, 1.f); rows(u.H, [&](int y) { for (int x = 0; x < u.W; x++) u.at(x, y) = l[i].at(x, y) + o.lin((x + .5f) * .5f - .5f, (y + .5f) * .5f - .5f) * w; }); o = std::move(u); } float n = 0; for (int i = 0; i < (int)l.size() - 1; i++) n += powf(spread, (float)i); for (auto& v : o.d) v = v * (1 / n); blur(o, 1); return o; }
inline V filmCurve(V c) {  // AgX by Troy Sobotka, in the short form by Benjamin Wrensch: bright colours fade to white like on film
  V v{.842479f * c.x + .0784336f * c.y + .0792237f * c.z, .0423283f * c.x + .8784686f * c.y + .0791661f * c.z, .0423757f * c.x + .0784336f * c.y + .8791430f * c.z}; auto f = [](float x) { x = clamp((log2f(std::max(x, 1e-10f)) + 12.47393f) / 16.5f); float x2 = x * x, x4 = x2 * x2; return 15.5f * x4 * x2 - 40.14f * x4 * x + 31.96f * x4 - 6.868f * x2 * x + .4298f * x2 + .1191f * x - .00232f; }; return {f(v.x), f(v.y), f(v.z)};
}
inline V filmOut(V v) { return {1.196879f * v.x - .0980209f * v.y - .0990297f * v.z, -.0528969f * v.x + 1.1519031f * v.y - .0989612f * v.z, -.0529716f * v.x - .0980435f * v.y + 1.1510737f * v.z}; }
}  // namespace fin

// how bright should the picture be? Returns the factor that brings the scene to a normal brightness
inline float measure(const vector<V>& c) { vector<float> l; l.reserve(c.size()); for (auto& v : c) l.push_back(std::max(0.f, lum(v))); std::sort(l.begin(), l.end()); const size_t n = l.size(); if (!n || l[n - 1] <= 0) return 1; auto at = [&](float p) { return l[std::min(n - 1, (size_t)(p * n))]; }; const float mid = at(.5f), hi = at(.90f), top = at(.985f); const float e1 = .50f / std::max(1e-9f, hi), e2 = .15f / std::max(1e-9f, mid), e3 = 1.8f / std::max(1e-9f, top); float e = sqrtf(e1 * std::min(e2, e1 * 3)); e = std::min(e, e1 * 1.6f); return std::min(e, e3); }

// light in, screen values 0..1 out. frame = running number, for the grain
inline vector<V> finish(const vector<V>& light, int W, int H, const Look& L, float gain, int frame) {
  using namespace fin; Img a(W, H); a.d = light; const float u = H / 1080.f; const float ex = gain * exp2f(L.exposure); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V& c = a.at(x, y); c = vmax(c * ex, {}); } });
  if (L.band > 0) {  // tilt-shift: sharp line in the middle, more and more blur above and below. Three blurred pictures, mixed by distance
    const float R = 15 * u * L.band; vector<Img> b{a}; for (int i = 1; i <= 4; i++) { const float r = R * sq(i / 4.f), rp = i > 1 ? R * sq((i - 1) / 4.f) : 0; Img q = b.back(); blur(q, sqrtf(std::max(.01f, r * r - rp * rp))); b.push_back(std::move(q)); } const float t = tanf(L.bandTurn * DEG); rows(H, [&](int y) { for (int x = 0; x < W; x++) { float d = fabsf((y + .5f) / H - L.bandAt - t * ((x + .5f) - W * .5f) / H) - L.bandWidth * .5f, k = 4 * sqrtf(clamp(d / .42f)); if (k <= 0) continue; k = 4 * powf(clamp(d / .45f), .62f); int i = std::min(3, (int)k); a.at(x, y) = mix(b[i].at(x, y), b[i + 1].at(x, y), k - i); } }); }
  if (L.fringe > 0) { Img b = a; const float k = L.fringe * .0024f; rows(H, [&](int y) { for (int x = 0; x < W; x++) { float X = x - W * .5f, Y = y - H * .5f, r2 = (X * X + Y * Y) / (W * W * .25f), s = k * r2; V o = b.at(x, y); o.x = b.lin(W * .5f + X * (1 - s), H * .5f + Y * (1 - s)).x; o.z = b.lin(W * .5f + X * (1 + s), H * .5f + Y * (1 + s)).z; a.at(x, y) = o; } }); }
  if (L.soft > 0) { Img b = a; blur(b, 1.3f * u); const float k = L.soft * .75f; for (size_t i = 0; i < a.d.size(); i++) a.d[i] = mix(a.d[i], b.d[i], k); }
  if (L.bloom > 0 || L.halation > 0 || L.streaks > 0) {
    Img q = a; for (auto& c : q.d) { float m = maxOf(c); if (m > 24) c = c * (24 / m); } if (L.bloom > 0) { Img g = glow(q, .95f); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V v = g.lin((x + .5f) * .5f - .5f, (y + .5f) * .5f - .5f); a.at(x, y) = mix(a.at(x, y), v, L.bloom * .16f); } }); }
    if (L.halation > 0) { Img h = down(q); for (auto& c : h.d) { float l = std::max(0.f, lum(c) - .85f); c = {l, l, l}; } blur(h, 9 * u); rows(H, [&](int y) { for (int x = 0; x < W; x++) { float v = h.lin((x + .5f) * .5f - .5f, (y + .5f) * .5f - .5f).x; v = v / (1 + v * .5f); a.at(x, y) = a.at(x, y) + V{1, .28f, .07f} * (v * L.halation * .55f); } }); }
    if (L.streaks > 0) { Img h = down(down(q)); for (auto& c : h.d) { float l = std::max(0.f, maxOf(c) - 1.6f); c = c * (l / std::max(1e-6f, maxOf(c))); } Img s(h.W, h.H); rows(h.H, [&](int y) { for (int dir = -1; dir <= 1; dir += 2) { V c; const float k = expf(-1 / (h.W * .11f)); for (int i = 0; i < h.W; i++) { int x = dir > 0 ? i : h.W - 1 - i; c = c * k + h.at(x, y) * (1 - k); s.at(x, y) = s.at(x, y) + c; } } }); blur(s, .7f); rows(H, [&](int y) { for (int x = 0; x < W; x++) a.at(x, y) = a.at(x, y) + s.lin((x + .5f) * .25f - .5f, (y + .5f) * .25f - .5f) * L.streakColor * (L.streaks * 2.2f); }); }
  }
  const float fl = L.damage > 0 ? 1 + L.damage * .10f * (rnd(frame, 3) - .5f) : 1; const V wb{expf(.42f * L.warmth + .10f * L.tint), expf(-.20f * L.tint), expf(-.52f * L.warmth + .10f * L.tint)}; const float wl = 1 / lum(wb); const float barY = L.bars > 0 ? std::max(0.f, (H - W / L.bars) * .5f) : 0;
  vector<V> out(a.d.size()); const int shakeY = L.damage > 0 ? (int)roundf((rnd(frame, 9) - .5f) * 3 * L.damage * u) : 0;
  rows(H, [&](int y) { for (int x = 0; x < W; x++) {
    V c = a.get(x, y + shakeY); const float X = (x + .5f - W * .5f) / (W * .5f), Y = (y + .5f - H * .5f) / (W * .5f), r2 = X * X + Y * Y; c = c * wb * (wl * fl); { float f = 1 + r2 * .55f * L.vignette; c = c * (1 / (f * f * (1 + .35f * L.vignette * r2 * r2))); }
    if (L.bw > 0) { float g = dot(c, L.bwMix); c = mix(c, V{g, g, g}, L.bw); }
    V v; if (L.curve == Look::Film) { v = fin::filmCurve(c * 1.18f); float l = dot(v, V{.2126f, .7152f, .0722f}); v = V{l, l, l} + (v - V{l, l, l}) * (1.16f * L.saturation); v = fin::filmOut(v); auto cs = [](float q) { q = clamp(q); return mix(q, q * q * (3 - 2 * q), .22f); }; v = {cs(v.x), cs(v.y), cs(v.z)}; }
    else if (L.curve == Look::Hard) { auto f = [](float q) { q *= .92f; q = std::max(0.f, q - .004f); float t = q * (2.51f * q + .03f) / (q * (2.43f * q + .59f) + .14f); return powf(clamp(t), 1 / 2.05f); }; v = {f(c.x), f(c.y), f(c.z)}; float l = dot(v, V{.2126f, .7152f, .0722f}); v = V{l, l, l} + (v - V{l, l, l}) * L.saturation; }
    else { v = {toScreen(clamp(c.x)), toScreen(clamp(c.y)), toScreen(clamp(c.z))}; float l = dot(v, V{.2126f, .7152f, .0722f}); v = V{l, l, l} + (v - V{l, l, l}) * L.saturation; }
    if (L.contrast != 1) { auto f = [&](float q) { q = clamp(q); return q < .42f ? .42f * powf(q / .42f, L.contrast) : 1 - .58f * powf((1 - q) / .58f, L.contrast); }; v = {f(v.x), f(v.y), f(v.z)}; }
    const float l = clamp(dot(v, V{.2126f, .7152f, .0722f})); v = v + L.shadows * ((1 - l) * (1 - l) * std::min(1.f, l * 12 + .15f)) + L.lights * (l * l * (l < .98f ? 1.f : (1 - l) * 50)); if (L.fade > 0) v = v * (1 - .10f * L.fade) + V{.052f, .050f, .056f} * L.fade;
    if (L.damage > 0) { float k = L.damage; int col = (int)(x / (2.2f * u)); float s = rnd(col, frame / 5, 1) > 1 - .0016f * k ? .30f * smooth(.2f, .5f, vnoise({x * .4f, y * .006f / u, (float)(frame / 5)}, 401)) : 0; float dirt = vnoise({x * .07f / u, y * .07f / u, frame * 3.1f}, 402) > 1 - .10f * k && rnd(x / 40, y / 40, frame) > .985f ? -.45f : 0; float sp = rnd(x / std::max(1, (int)(2 * u)), y / std::max(1, (int)(2 * u)), frame) > 1 - .00006f * k ? .6f : 0; v = v + V{1, 1, 1} * (s + dirt + sp); }
    if (L.grain > 0) { const float gs = 1 / std::max(.6f, 1.15f * u); float g1 = vnoise({x * gs, y * gs, frame * 1.7f + .5f}, 403), g2 = vnoise({x * gs * .5f, y * gs * .5f, frame * 1.7f + 3.5f}, 404), g3 = rnd(x, y, frame) - .5f; float amp = L.grain * .062f * (.25f + 1.0f * sqrtf(clamp(4 * l * (1 - l)))); float g = (.60f * g1 + .30f * g2 + .5f * g3) * amp; v = v + V{g, g, g}; if (L.bw < .5f) v = v + V{rnd(x, y, frame + 71) - .5f, rnd(x, y, frame + 72) - .5f, rnd(x, y, frame + 73) - .5f} * (amp * .28f); }
    if (barY > 0 && (y < barY || y >= H - barY)) v = {};
    out[(size_t)y * W + x] = {clamp(v.x), clamp(v.y), clamp(v.z)}; } });
  return out;
}
}  // namespace ht
