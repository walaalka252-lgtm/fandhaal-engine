// scene.hpp - what stands in front of the camera: things, lamps, sky, air and the camera itself.
#pragma once
#include "mesh.hpp"
namespace ht {

// ---------- camera. Real numbers: focal length in mm on full-frame film (36 x 24), f-stop, focus distance.
struct Cam {
  V pos{0, 1.6f, 6}, target{0, 1, 0}; float mm = 40, fstop = 8, focus = 0;  // focus 0 = sharp at the target. mm: 18 wide, 35 normal, 85 portrait, 100+ macro and far
  float roll = 0;                      // Dutch angle in degrees
  float tilt = 0;                      // leans the plane of focus like a tilt-shift lens, in degrees. - : against the ground, only a thin band stays sharp. + : along the ground, all of a table can be sharp. 0 = normal lens
  float shiftX = 0, shiftY = 0;        // lens shift, share of the picture height: keeps house walls straight when you look up
  int blades = 0; float bladeTurn = 15; float catEye = .35f, squeeze = 1;   // light spots: 0 = round, 5..9 = corners. catEye: oval at the edges of the picture. squeeze 1.8 = tall ovals of an anamorphic lens
  V up{0, 1, 0};
  static Cam look(V from, V to, float mm = 40, float fstop = 8) { Cam c; c.pos = from; c.target = to; c.mm = mm; c.fstop = fstop; return c; }
  // around a point: yaw 0 = from the front (+z), 90 = from the right (+x), pitch = degrees above
  static Cam orbit(V target, float distance, float yaw, float pitch, float mm = 50, float fstop = 8) { float a = yaw * DEG, b = pitch * DEG; return look(target + V{sinf(a) * cosf(b), sinf(b), cosf(a) * cosf(b)} * distance, target, mm, fstop); }
  Cam& focusOn(V p) { focus = std::max(1e-4f, dot(p - pos, norm(target - pos))); return *this; }
  Cam& dutch(float deg) { roll = deg; return *this; }
  // breathing of a hand-held camera. amount 1 = a calm hand, 3 = running. Smooth, depends only on t
  Cam& handheld(float t, float amount = 1, int seed = 1) { float d = len(target - pos); auto n = [&](float f, int k) { return vnoise({t * f, k * 7.31f, seed * 3.7f}, 77); }; V z = norm(target - pos), x = norm(cross(z, up)), y = cross(x, z); target = target + (x * (.0050f * n(.55f, 1) + .0018f * n(2.1f, 2)) + y * (.0042f * n(.5f, 3) + .0016f * n(2.4f, 4))) * (d * amount); pos = pos + (x * n(.4f, 5) + y * n(.45f, 6)) * (.0025f * d * amount); roll += .35f * n(.35f, 7) * amount; return *this; }
  // ---- used by the engine
  float lens(float metre) const { return fstop > 0 ? mm * .0005f / fstop * metre : 0; }
  struct Rig { V o, x, y, z; float px = 1, foc = 1, ap = 0, lean = 0; float focAt(float y0) const { return lean == 0 ? foc : foc / std::max(.02f, 1 - lean * y0); } };   // y0: height in the picture, as a slope. The sharp distance there
  Rig rig(float w, float h, float metre) const { Rig r; r.o = pos; r.z = norm(target - pos); V X = cross(r.z, up); X = dot(X, X) < 1e-10f ? V{1, 0, 0} : norm(X); V Y = cross(X, r.z); float c = cosf(roll * DEG), s = sinf(roll * DEG); r.x = X * c + Y * s; r.y = Y * c - X * s; r.px = 36 / mm / std::max(w, h * 1.2f); r.foc = focus > 0 ? focus : std::max(1e-4f, len(target - pos)); r.ap = lens(metre); r.lean = tilt == 0 ? 0 : tanf(clamp(tilt, -88, 88) * DEG); return r; }
  // where a point of the scene lands on the page (page units). z = distance along the view, negative = behind the camera
  V project(V p) const { V2 s = pageSize(); Rig r = rig(s.x, s.y, 1); V e = p - r.o; float d = dot(e, r.z), k = 1 / (std::max(1e-5f, fabsf(d)) * r.px); return {s.x / 2 + dot(e, r.x) * k - shiftX * s.y, s.y / 2 - dot(e, r.y) * k + shiftY * s.y, d}; }
};
// ---- camera moves. A path is a list of points; the camera glides through them at an even speed
struct Path {
  vector<V> p; vector<float> at; float total = 0;
  Path() {}
  Path(const vector<V>& k) { const int n = (int)k.size(), per = 40; for (int i = 0; i + 1 < n; i++) { V a = i ? k[i - 1] : k[0] * 2 - k[1], b = k[i], c = k[i + 1], d = i + 2 < n ? k[i + 2] : k[n - 1] * 2 - k[n - 2]; float t0 = 0, t1 = t0 + powf(std::max(1e-6f, len(b - a)), .5f), t2 = t1 + powf(std::max(1e-6f, len(c - b)), .5f), t3 = t2 + powf(std::max(1e-6f, len(d - c)), .5f); for (int q = 0; q < per; q++) { float t = mix(t1, t2, (float)q / per); V A1 = mix(a, b, (t - t0) / (t1 - t0)), A2 = mix(b, c, (t - t1) / (t2 - t1)), A3 = mix(c, d, (t - t2) / (t3 - t2)), B1 = mix(A1, A2, (t - t0) / (t2 - t0)), B2 = mix(A2, A3, (t - t1) / (t3 - t1)); p.push_back(mix(B1, B2, (t - t1) / (t2 - t1))); } } p.push_back(k.back()); at.push_back(0); for (size_t i = 1; i < p.size(); i++) at.push_back(total += len(p[i] - p[i - 1])); }
  V point(float u) const { float d = clamp(u) * total; size_t i = std::upper_bound(at.begin(), at.end(), d) - at.begin(); if (i == 0) return p[0]; if (i >= p.size()) return p.back(); return mix(p[i - 1], p[i], (d - at[i - 1]) / std::max(1e-9f, at[i] - at[i - 1])); }
  V dir(float u) const { return norm(point(std::min(1.f, u + .012f)) - point(std::max(0.f, u - .012f))); }
  // a flight: looks ahead along the path and leans into the turns like a drone. ahead = metres, lean 1 = natural, 1.6 = racing
  Cam fly(float u, float mm = 18, float ahead = 4, float lean = 1, float fstop = 8) const { const float k = ahead / std::max(1e-6f, total), s = .05f; auto soft = [&](float x) { V a{}; float w = 0; for (int i = -4; i <= 4; i++) { float g = expf(-i * i / 6.f); a = a + point(x + i * s * .25f * k) * g; w += g; } return a * (1 / w); }; Cam c = Cam::look(soft(u), soft(std::min(1.f, u + k)), mm, fstop); if (u + k > 1) c.target = c.pos + mix(norm(p.back() - point(1 - k)), norm(c.target - c.pos + V{0, 0, 1e-6f}), clamp((1 - u) / k)) * ahead; V a = dir(u - .5f * k), b = dir(u + .5f * k); float bend = asinf(clamp(cross(a, b).y, -1, 1)) / DEG; c.roll = clamp(bend * .55f * lean, -50, 50); c.focus = ahead * 2; return c; }
};

// ---------- sky. Sun height in degrees decides the colours: 60 noon, 25 afternoon, 6 golden, -4 blue hour, -12 night
struct Sky {
  enum Kind { Air, Plain, Picture } kind = Air;
  float height = 38, turn = -50;      // where the sun stands: degrees above the ground, and the side it comes from (0 = from +z, usually behind the camera; 90 = from the right, +x; 180 = against the camera)
  float power = 1;                    // light on open ground, sky and sun together
  float haze = 1, clouds = 0, stars = 0; bool sun = true; float sunSize = 1;  // sunSize 1 real, 4 softer shadows
  V color{1, 1, 1}, low{.35f, .33f, .30f};  // Plain: colour above and below. For Air: tint, ground colour
  float shade = 1;                    // how strong the sky is against the sun. .5 = harder shadows
  V extra{0, 0, 0};                   // a sun or moon of your own for the skies without one, see frame.sun()
  V back{-1, 0, 0};                   // another colour that only the camera sees (x < 0 = off)
  std::shared_ptr<vector<float>> hdr; int hw = 0, hh = 0;
  static Sky at(float sunHeight, float sunTurn = -50, float power = 1) { Sky s; s.height = sunHeight; s.turn = sunTurn; s.power = power; return s; }
  static Sky hour(float h, float sunTurn = -50) { float e = 58 * sinf((h - 6) / 12 * PI); if (h < 6 || h > 18) e = 58 * sinf((h - 6) / 12 * PI) * .55f; return at(e, sunTurn, e > 8 ? 1 : e > 0 ? .55f : e > -8 ? .06f : .006f); }  // 12 noon, 17.5 golden, 18.5 blue hour
  static Sky day(float sunTurn = -50) { return at(42, sunTurn); }
  static Sky golden(float sunTurn = -60) { Sky s = at(7, sunTurn, .7f); s.haze = 1.6f; return s; }
  static Sky blueHour(float power = .05f) { Sky s = at(-4.5f, 160, power); return s; }
  static Sky overcast(float power = .8f) { Sky s; s.kind = Plain; s.power = power; s.color = {.86f, .93f, 1.05f}; s.low = {.32f, .31f, .30f}; s.sun = false; return s; }
  static Sky night(float power = .006f) { Sky s; s.kind = Plain; s.power = power; s.color = {.30f, .48f, 1.0f}; s.low = {.12f, .14f, .20f}; s.stars = .6f; s.sun = false; return s; }
  static Sky black() { Sky s; s.kind = Plain; s.power = 0; s.color = s.low = {0, 0, 0}; s.sun = false; return s; }
  static Sky studio(V color = {.9f, .95f, 1}, float power = .25f) { Sky s; s.kind = Plain; s.power = power; s.color = color; s.low = color * .25f; s.sun = false; return s; }
  static Sky picture(const string& hdrFile, float turn = 0, float power = 1) { Sky s; s.kind = Picture; s.turn = turn; s.power = power; s.sun = false; int c; float* d = stbi_loadf(hdrFile.c_str(), &s.hw, &s.hh, &c, 3); if (!d) { fprintf(stderr, "Cannot open the sky picture %s\n", hdrFile.c_str()); exit(2); } s.hdr = std::make_shared<vector<float>>(d, d + (size_t)s.hw * s.hh * 3); stbi_image_free(d); return s; }
  V sunDir() const { float a = turn * DEG, b = height * DEG; return {sinf(a) * cosf(b), sinf(b), cosf(a) * cosf(b)}; }
};

// ---------- lamps. power: the light it gives at a distance of 1 metre. Twice as far = a quarter of the light
struct Lamp {
  enum Kind { Bulb, Panel, Spot, Shape } kind = Bulb;
  V pos, dir{0, -1, 0}, x{1, 0, 0}, y{0, 0, 1}; float r = .03f, w = .1f, h = .1f; V power{1, 1, 1}; bool seen = true; int item = -1;
  float cosIn = .9f, cosOut = .85f, tanOut = .6f; float doors[4] = {9, 9, 9, 9};  // spot: cone, and barn doors left right top bottom in shares of the cone
  std::function<float(float, float)> gobo;     // spot: a pattern in the beam, (x, y) from -1 to 1: window bars, leaves, blinds
  bool inAir = true;                           // lights up the fog
  Lamp& visible(bool v = true) { seen = v; return *this; }
  Lamp& pattern(std::function<float(float, float)> g) { gobo = g; return *this; }
  Lamp& barn(float left, float right, float top, float bottom) { doors[0] = left; doors[1] = right; doors[2] = top; doors[3] = bottom; return *this; }  // 0 = closed to the middle, 1 = open
  Lamp& noFog() { inAir = false; return *this; }
};
namespace gobo {
inline std::function<float(float, float)> blinds(int n = 9, float open = .55f, float soft = .10f) { return [=](float, float y) { float f = y * n * .5f; f -= floorf(f); return smooth(0, soft, f) * smooth(open + soft, open, f); }; }
inline std::function<float(float, float)> window(int nx = 2, int ny = 3, float bar = .05f, float w = .62f, float h = .8f) { return [=](float x, float y) { if (fabsf(x) > w || fabsf(y) > h) return 0.f; float a = (x / w * .5f + .5f) * nx, b = (y / h * .5f + .5f) * ny; a = fabsf(a - roundf(a)) / nx * 2 * w; b = fabsf(b - roundf(b)) / ny * 2 * h; return smooth(bar * .5f, bar * .5f + .02f, a) * smooth(bar * .5f, bar * .5f + .02f, b); }; }
inline std::function<float(float, float)> leaves(float size = 1, int seed = 1) { return [=](float x, float y) { float n = vfbm({x * 3.2f / size, y * 3.2f / size, seed * 3.1f}, 4, 300); return .06f + .94f * smooth(-.05f, .12f, n); }; }
}

// ---------- air
struct Fog {
  float fog = 0;                    // share of light lost per metre: .01 haze, .05 mist, .2 thick fog, 1 dirty water
  float height = 0, floor = 0;      // height > 0: ground fog, thinner towards the top
  V color{1, 1, 1};                 // colour of the fog itself
  V soak{0, 0, 0};                  // light that the air swallows, per metre and colour: murky green water {.5f, .12f, .2f}
  float forward = .45f;             // 0 = glows evenly, .8 = strong glow around lamps that shine at you
  float patchy = .35f;              // clouds in the fog
  float wind = .15f;                // how fast they drift, metres per second
  float lift = 1;                   // brightness of the lit fog, for taste
  struct Puff { V c, r; float dens, size, seed, rise; V color; }; vector<Puff> puffs;
  // steam, smoke, breath: centre, half size, thickness (2 thin .. 30 solid), size of the swirls in metres, how fast it rises
  Fog& puff(V centre, V half, float dens = 6, float size = .25f, float rise = .3f, V color = {1, 1, 1}, float seed = 0) { puffs.push_back({centre, half, dens, size, seed, rise, color}); return *this; }
  float dust = 0; V dustLo{-3, 0, -3}, dustHi{3, 3, 3}; float dustSize = .0011f;   // floating specks per cubic metre (300 = visible in a beam), and where
  float rain = 0, rainSpeed = 7.5f, rainSlant = .06f; V rainLight{.6f, .7f, .9f};   // rain 0..1
  float snow = 0;
};

// ---------- a thing in the scene
struct Item {
  const Mesh* mesh = nullptr; Xf now, later, inv, invLater; bool moving = false; vector<Mat> mats; const Mesh* own = nullptr;  // own: take the materials of the mesh
  int id = 0, lamp = -1; uint8_t mask = 7; V tint{1, 1, 1}; bool opaque = true, holes = false, glows = false; float scale = 1; V lo, hi; string label; vector<Surface> rough;
  enum { Camera = 1, Shadow = 2, Bounce = 4 };
  Item& noShadow() { mask &= ~Shadow; return *this; }
  Item& hidden() { mask &= ~Camera; return *this; }           // the camera does not see it, but its shadow, reflection and light stay
  Item& colour(V c) { tint = c; return *this; }                // multiplies the colour of the material
  Item& copy(int n) { id = n; return *this; }                  // number for the pattern shift. Things that come and go need a fixed one
  Item& name(const string& s) { label = s; return *this; }
  const Mat& mat(int part) const { static const Mat plain = mat::plain(); if (own && mats.empty()) return part < (int)own->parts.size() ? own->parts[part].mat : plain; return mats.empty() ? plain : mats[std::min(part, (int)mats.size() - 1)]; }
};
}  // namespace ht
