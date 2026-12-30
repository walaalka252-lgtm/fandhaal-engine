// sky.hpp - calculates the sky picture: sunlight scattered in real air (blue at noon, orange at the horizon, violet after sunset).
#pragma once
#include "scene.hpp"
namespace ht {

struct SkyMap {
  static constexpr int W = 384, H = 192, SW = 64, SH = 32;  // the picture (whole sphere), and a small table that says where the light comes from
  Sky s; vector<V> map; V sunLight{0, 0, 0}, sunRad{0, 0, 0}, sunDir{0, 1, 0}, mean; float sunCos = 2; bool peaky = false; vector<float> cdf, pdf; float gain = 1; bool dark = false;

  void build(const Sky& k) {
    s = k; map.assign((size_t)W * H, {}); sunDir = k.sunDir(); sunLight = {}; sunCos = cosf(.268f * DEG * std::max(.2f, k.sunSize)); gain = 1; peaky = false; dark = false; vector<V> base = map;
    auto dirOf = [](int x, int y) { float v = 1 - 2 * (y + .5f) / H, a = (x + .5f) / W * TAU; v = v * fabsf(v); float r = sqrtf(std::max(0.f, 1 - v * v)); return V{sinf(a) * r, v, cosf(a) * r}; };  // rows lie close together at the horizon
    if (k.kind == Sky::Air) air(dirOf); else if (k.kind == Sky::Plain) rows(H, [&](int y) { for (int x = 0; x < W; x++) { V d = dirOf(x, y); map[(size_t)y * W + x] = mix(k.low, k.color * (.62f + .38f * std::max(0.f, d.y)), smooth(-.12f, .10f, d.y)); } });
    // light on open ground = power
    if (k.kind != Sky::Picture) { V sum; double wsum = 0; for (int y = 0; y < H / 2; y++) for (int x = 0; x < W; x++) { V d = dirOf(x, y); float v = 1 - 2 * (y + .5f) / H, w = 2 * fabsf(v) * d.y; sum = sum + map[(size_t)y * W + x] * w; wsum += w; } V e = sum * (float)(PI / wsum); float total = lum(e) + (k.sun && k.kind == Sky::Air ? lum(sunLight) * std::max(.4f, sunDir.y) : 0);  // a low sun hits walls and faces, not the ground
      gain = total > 1e-12f ? k.power / total : 0; for (auto& c : map) c = c * gain; sunLight = sunLight * gain; if (k.kind == Sky::Air) { V g = (e * gain + sunLight * std::max(0.f, sunDir.y)) * (1 / PI); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V d = dirOf(x, y); if (d.y < .02f) { V hor = map[(size_t)(H / 2 - 4) * W + x]; map[(size_t)y * W + x] = mix(map[(size_t)y * W + x], mix(g * k.low, hor, .5f * smooth(-.25f, 0, d.y)), smooth(.02f, -.02f, d.y)); } } }); } }
    if (!(k.sun && k.kind == Sky::Air) || sunDir.y < -.02f) sunLight = {}; if (maxOf(k.extra) > 0) sunLight = k.extra; sunRad = sunLight * (1 / (TAU * (1 - sunCos)));
    // where the light comes from
    pdf.assign(SW * SH, 0); cdf.assign(SW * SH + 1, 0); mean = {}; float top = 0; for (int y = 0; y < SH; y++) for (int x = 0; x < SW; x++) { V c; for (int q = 0; q < 16; q++) c = c + look(cell(x, y, (q % 4 + .5f) / 4, (q / 4 + .5f) / 4), false); c = c * (1 / 16.f); pdf[y * SW + x] = lum(c) + 1e-12f; top = std::max(top, lum(c)); mean = mean + c * (1.f / (SW * SH)); }
    float sum = 0; for (float p : pdf) sum += p; for (int i = 0; i < SW * SH; i++) { cdf[i + 1] = cdf[i] + pdf[i] / sum; pdf[i] = pdf[i] / sum * (SW * SH) / (4 * PI); } cdf.back() = 1; peaky = k.kind == Sky::Picture || (k.kind == Sky::Air && k.height < 14); dark = sum <= 1e-9f;
  }
  static V cell(int x, int y, float u, float v) { float c = 1 - 2 * (y + v) / SH, a = (x + u) / SW * TAU, r = sqrtf(std::max(0.f, 1 - c * c)); return {sinf(a) * r, c, cosf(a) * r}; }
  V sample(V2 u, float& p) const { int i = (int)(std::upper_bound(cdf.begin(), cdf.end(), u.x) - cdf.begin()) - 1; i = i < 0 ? 0 : i >= SW * SH ? SW * SH - 1 : i; float f = clamp((u.x - cdf[i]) / std::max(1e-12f, cdf[i + 1] - cdf[i])); p = pdf[i]; return cell(i % SW, i / SW, f, u.y); }
  float pdfOf(V d) const { float a = atan2f(d.x, d.z) / TAU; a -= floorf(a); int x = std::min(SW - 1, (int)(a * SW)), y = std::min(SH - 1, std::max(0, (int)((1 - d.y) * .5f * SH))); return pdf[y * SW + x]; }
  // light from a direction, without the sun disc. fine: clouds and stars for the camera
  V look(V d, bool fine) const {
    if (s.kind == Sky::Picture) { float a = (atan2f(d.x, d.z) - s.turn * DEG) / TAU; a -= floorf(a); float x = a * s.hw - .5f, y = acosf(clamp(d.y, -1, 1)) / PI * s.hh - .5f; int X = (int)floorf(x), Y = (int)floorf(y); float u = x - X, v = y - Y; V c; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { int xx = ((X + i) % s.hw + s.hw) % s.hw, yy = std::min(s.hh - 1, std::max(0, Y + j)); const float* q = &(*s.hdr)[((size_t)yy * s.hw + xx) * 3]; c = c + V{q[0], q[1], q[2]} * ((i ? u : 1 - u) * (j ? v : 1 - v)); } return c * s.power; }
    float a = atan2f(d.x, d.z) / TAU; a -= floorf(a); float v = d.y >= 0 ? sqrtf(d.y) : -sqrtf(-d.y), x = a * W - .5f, y = (1 - v) * .5f * H - .5f; int X = (int)floorf(x), Y = (int)floorf(y); float fx = x - X, fy = y - Y; V c; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) c = c + map[(size_t)std::min(H - 1, std::max(0, Y + j)) * W + ((X + i) % W + W) % W] * ((i ? fx : 1 - fx) * (j ? fy : 1 - fy));
    if (s.clouds > 0 && d.y > .01f) c = clouds(d, c, fine ? 5 : 3); if (fine && s.stars > 0 && d.y > 0) c = c + starry(d); return c;
  }

 private:
  V clouds(V d, V sky, int oct) const { float k = 1 / (d.y + .10f); V p{d.x * k * 1.15f + 3, d.z * k * 1.15f + 7, 2}; auto den = [&](V q, int o) { return smooth(.30f - .62f * s.clouds, .62f - .50f * s.clouds, vfbm(q, o, 310) + .22f * vnoise(q * .45f, 311)); }; float a = den(p, oct); if (a <= 0) return sky; V sd{sunDir.x, sunDir.z, 0}; float b = den(p + sd * .22f, std::max(2, oct - 2)), lit = expf(-1.6f * b) * (.75f + .9f * powf(clamp(dot(d, sunDir)), 6)); V sunC = sunLight * (1 / PI) + mean * .2f, dark2 = mean * 1.35f; V c = dark2 * (1 - .35f * a) + sunC * lit * .85f; return mix(sky, c, a * smooth(.01f, .16f, d.y) * .96f); }
  V starry(V d) const { V p = d * 170.f; Cell c = cells(p, .9f, 312); float m = (c.id >> 4 & 1023) / 1023.f; if (m < .80f) return {}; float b = powf((m - .80f) * 5, 5) * s.stars * smooth(.16f, .03f, c.near) * smooth(0, .25f, d.y); return kelvin(4200 + 6000 * ((c.id >> 16 & 255) / 255.f)) * (b * s.power * 14); }
  template <class D> void air(D dirOf) {
    const float R0 = 6360, R1 = 6440; const V bR{.0058f, .0135f, .0331f}, bO{.00065f, .00188f, .00009f}; const float bM = .0042f * std::max(.05f, s.haze), g = .78f; const V S = sunDir;
    struct Dens { float r, m, o; }; auto dens = [](float h) { return Dens{expf(-h / 8.f), expf(-h / 1.2f), std::max(0.f, 1 - fabsf(h - 25) / 15)}; }; auto expV = [](V a) { return V{expf(-a.x), expf(-a.y), expf(-a.z)}; };
    // how much sunlight arrives at height h when the sun stands at cosine c there
    const int TH = 48, TC = 160; vector<V> lut((size_t)TH * TC); rows(TH, [&](int i) { float h = 80 * sqrf((i + .5f) / TH), r = R0 + h; for (int j = 0; j < TC; j++) { float c = -.35f + 1.35f * j / (TC - 1), sn = sqrtf(std::max(0.f, 1 - c * c)); float b = r * c, disc = b * b - (r * r - R0 * R0); if (c < 0 && disc > 0) { lut[(size_t)i * TC + j] = {}; continue; } float L = -b + sqrtf(std::max(0.f, b * b - (r * r - R1 * R1))); V od; const int N = 40; for (int k = 0; k < N; k++) { float t0 = L * sqrf((float)k / N), t1 = L * sqrf((k + 1.f) / N), t = (t0 + t1) / 2, x = t * sn, y = r + t * c; Dens q = dens(sqrtf(x * x + y * y) - R0); od = od + (bR * q.r + V{bM, bM, bM} * (q.m * 1.11f) + bO * q.o) * (t1 - t0); } lut[(size_t)i * TC + j] = expV(od); } });
    auto sunAt = [&](float h, float c) { float a = sqrtf(clamp(h / 80)) * TH - .5f, b = (c + .35f) / 1.35f * (TC - 1); if (b < 0) return V{}; int i = std::max(0, std::min(TH - 2, (int)a)), j = std::min(TC - 2, (int)b); float u = clamp(a - i), v = clamp(b - j); return mix(mix(lut[(size_t)i * TC + j], lut[(size_t)i * TC + j + 1], v), mix(lut[(size_t)(i + 1) * TC + j], lut[(size_t)(i + 1) * TC + j + 1], v), u); };
    rows(H, [&](int y) { for (int x = 0; x < W; x++) { V d = dirOf(x, y); d.y = std::max(d.y, .0015f); d = norm(d); const float r = R0 + .15f, b = r * d.y, L = -b + sqrtf(b * b - (r * r - R1 * R1)); V od, sum; const int N = 28; float mu = dot(d, S), pR = 3 / (16 * PI) * (1 + mu * mu), pM = (1 - g * g) / (4 * PI * powf(1 + g * g - 2 * g * mu, 1.5f));
      for (int k = 0; k < N; k++) { float t0 = L * sqrf((float)k / N), t1 = L * sqrf((k + 1.f) / N), dt = t1 - t0, t = (t0 + t1) / 2; V P = V{0, r, 0} + d * t; float R = len(P), h = R - R0; Dens q = dens(h); V ext = bR * q.r + V{bM, bM, bM} * (q.m * 1.11f) + bO * q.o; V tr = expV(od + ext * (dt * .5f)); od = od + ext * dt; V sun = sunAt(h, dot(P, S) / R); V one = (bR * (q.r * pR) + V{bM, bM, bM} * (q.m * pM)) * sun; V more = (bR * q.r + V{bM, bM, bM} * q.m) * (sunAt(std::min(60.f, h + 12), clamp(dot(P, S) / R + .16f, -.35f, 1)) * .030f); sum = sum + (one + more) * tr * dt; }
      map[(size_t)y * W + x] = sum * s.color * s.shade; } });
    if (s.haze > 1) { V m; for (int x = 0; x < W; x++) m = m + map[(size_t)(H / 2 - 6) * W + x] * (1.f / W); float k = clamp((s.haze - 1) * .12f, 0, .5f); for (int y = 0; y < H / 2; y++) for (int x = 0; x < W; x++) map[(size_t)y * W + x] = mix(map[(size_t)y * W + x], m, k); }
    sunLight = sunAt(.15f, std::max(-.05f, S.y)); 
  }
  static float sqrf(float x) { return x * x; }
};
}  // namespace ht
