// frame.hpp - one picture. Your shot function gets a Frame: put things, lamps, camera and words into it. The engine does the rest.
#pragma once
#include "finish.hpp"
#include "parts.hpp"
#include <deque>
namespace ht {

struct FilmCache { std::map<string, std::shared_ptr<Mesh>> once; std::map<string, std::shared_ptr<SkyMap>> skies; std::mutex lock; };

struct Frame {
  World world; Cam cam; Look look; float t = 0, u = 0;     // seconds in the shot, and 0..1 through it
  float metre = 1;                                          // how many of your units are one metre. 100 = you build in centimetres
  int samples = 0; int bounces = 0; float shutter = .5f;    // 0 = the setting of the film. shutter .5 = normal movement blur, 0 = none
  Sky& sky; Fog& air;
  explicit Frame(FilmCache& c) : sky(world.sky), air(world.air), cache(c) {}
  Frame(const Frame&) = delete;

  // ---------- things. A mesh that is static (or comes from once / each) is used where it is; one that you make on the spot is kept for this picture
  Item& add(const Mesh& m, const Xf& x = {}) { return put(&m, {}, x); }                                       // with the materials it brought along
  Item& add(const Mesh& m, const Mat& a, const Xf& x = {}) { return put(&m, {a}, x); }
  Item& add(const Mesh& m, const vector<Mat>& a, const Xf& x = {}) { return put(&m, a, x); }                  // one material for every part of the mesh
  Item& add(Mesh&& m, const Xf& x = {}) { return put(hold(std::move(m)), {}, x); }
  Item& add(Mesh&& m, const Mat& a, const Xf& x = {}) { return put(hold(std::move(m)), {a}, x); }
  Item& add(Mesh&& m, const vector<Mat>& a, const Xf& x = {}) { return put(hold(std::move(m)), a, x); }
  // built once for the whole film. Every name stands for one mesh: const Mesh& rock = f.once("rock", [] { return meshed(...); });
  template <class F> const Mesh& once(const string& name, F make) { auto& p = cache.once[name]; if (!p) p = std::make_shared<Mesh>(make()); return *p; }
  // built again for every picture: a thing that bends. const Mesh& snake = f.each("snake", [=] { return meshed(...t...); });
  template <class F> const Mesh& each(const string& name, F make) { if (probe) { auto i = probe->made.find(name); if (i != probe->made.end()) return *i->second; } auto& p = made[name]; if (!p) p = hold(make()); return *p; }

  // the one impossible thing: everything added inside `make` is marked, so that `check` can watch it. from = second of the shot in which it may be seen
  struct Wrong { string name; float from; }; vector<Wrong> wrongs;
  template <class F> void wrong(const string& name, float from, F make) { const size_t a = world.items.size(); make(); wrongs.push_back({name, from}); for (size_t i = a; i < world.items.size(); i++) world.items[i].wrong = (int)wrongs.size(); }
  // everything added inside `make`, lamps too, is moved together: turn a whole street on its side, hang a room from the ceiling
  template <class F> void group(const Xf& x, F make) { const size_t a = world.items.size(), b = world.lamps.size(), c = world.windows.size(); make(); for (size_t i = a; i < world.items.size(); i++) { Item& q = world.items[i]; q.now = q.later = x * q.now; } const float k = x.scale(); for (size_t i = b; i < world.lamps.size(); i++) { Lamp& l = world.lamps[i]; l.pos = x.point(l.pos); l.dir = norm(x.dir(l.dir)); l.x = norm(x.dir(l.x)); l.y = norm(x.dir(l.y)); l.r *= k; l.w *= k; l.h *= k; l.power = l.power * (k * k); } for (size_t i = c; i < world.windows.size(); i++) { auto& q = world.windows[i]; q.c = x.point(q.c); q.x = x.dir(q.x); q.y = x.dir(q.y); } }

  // ---------- light. power = how much light arrives 1 metre away
  void sun(float height, float turn, float power = 1, V color = {1, .93f, .82f}, float size = 1) { sky.height = height; sky.turn = turn; if (sky.kind == Sky::Air) { sky.power = power; sky.sun = true; } else { sky.extra = color * power; } sky.sunSize = size; }  // also the moon: f.sun(40, 150, .02f, kelvin(8000))
  Lamp& panel(V pos, V target, float w, float h, float power, V color = {1, 1, 1}) { Lamp l; l.kind = Lamp::Panel; aim(l, pos, target); l.w = w * metre; l.h = h * metre; l.r = .5f * hypotf(l.w, l.h); l.power = color * (power * metre * metre); l.seen = false; world.lamps.push_back(l); return world.lamps.back(); }  // soft box or window light
  Lamp& spot(V pos, V target, float degrees, float power, V color = {1, 1, 1}, float size = .04f, float edge = .25f) { Lamp l; l.kind = Lamp::Spot; aim(l, pos, target); l.r = size * metre; float a = std::min(85.f, degrees * .5f) * DEG; l.cosOut = cosf(a); l.cosIn = cosf(a * (1 - clamp(edge, .01f, 1))); l.tanOut = tanf(a); l.power = color * (power * metre * metre); l.seen = false; world.lamps.push_back(l); return world.lamps.back(); }  // degrees = opening of the beam. size = radius of the lamp: small = hard shadows
  Lamp& bulb(V pos, float radius, float power, V color = kelvin(2700)) { Lamp l; l.kind = Lamp::Bulb; l.pos = pos; l.r = radius * metre; l.power = color * (power * metre * metre); world.lamps.push_back(l); return world.lamps.back(); }  // a glowing ball: light bulbs, candles, street lamps, fairy lights
  void window(V centre, float w, float h, V facing) { V n = norm(facing), x = cross(V{0, 1, 0}, n); x = dot(x, x) < 1e-6f ? V{1, 0, 0} : norm(x); V y = cross(n, x); world.windows.push_back({centre, x * (w * .5f * metre), y * (h * .5f * metre)}); }  // tells the engine where the sky comes into a room. Without it, rooms are noisy
  void subject(V p, const string& name = "subject") { subjects.push_back({p, name}); }                        // for `check`: must be sharp and in the picture

  // ---------- words and flat graphics on top of the picture. Page units, y goes down
  struct Ink { Shape s; V color; float alpha; float x0 = -1e9f, y0 = -1e9f, x1 = 1e9f, y1 = 1e9f; float shade = 0; }; vector<Ink> inks;
  struct Box { string text; float x0, y0, x1, y1, size; bool safe; }; vector<Box> texts;
  void fill(const Shape& s, V color, float alpha = 1) { if (alpha > .002f) inks.push_back({s, color, alpha}); }
  void line(const vector<V2>& q, float width, V color, float upTo = 1, float alpha = 1) { fill(shape::line(q, width, upTo), color, alpha); }
  Text text(const Font& f, const string& s, float x, float y, const TextStyle& st, V color = {1, 1, 1}, float alpha = 1, bool safe = true) { Text t2 = layout(f, s, x, y, st); fill(t2.all(), color, alpha); if (alpha > .05f) note(s, t2, st.size, safe); return t2; }
  // letters come in one after another. u 0..1. how: 0 fade in softly, 1 rise from the base line, 2 typed
  Text textIn(const Font& f, const string& s, float x, float y, const TextStyle& st, float a, V color = {1, 1, 1}, int how = 0, float alpha = 1) {
    Text T = layout(f, s, x, y, st); const int n = std::max(1, (int)T.letters.size()); for (int i = 0; i < n && i < (int)T.letters.size(); i++) { auto& g = T.letters[i]; float k = how == 2 ? (a * n > i ? 1.f : 0.f) : clamp((a - .65f * i / n) / .35f); if (k <= 0) continue; Shape q = g.shape; Ink ink{q, color, alpha}; if (how == 0) { k = k * k * (3 - 2 * k); ink.alpha *= k; ink.s.move((1 - k) * st.size * .10f, 0); } else if (how == 1) { ink.s.move(0, (1 - easeOut(k)) * f.cap * st.size * 1.4f); ink.y1 = g.y - f.desc * st.size * .9f; } inks.push_back(ink); }
    note(s, T, st.size, true); return T;
  }
  // text on a bar with even padding. u opens the bar
  Shape label(const Font& f, const string& s, float x, float y, TextStyle st, V bar = {.01f, .01f, .012f}, V ink = {1, 1, 1}, float pad = .42f, float open = 1, float alpha = .82f) { Text T = layout(f, s, x, y, st); float P = pad * st.size, L = T.x0 - P * 1.25f, r = T.x1 + P * 1.25f, W1 = (r - L) * easeOut(open), X = st.align == Align::Right ? r - W1 : st.align == Align::Center ? (L + r - W1) / 2 : L; if (W1 < 1) return {}; Shape b = shape::rect(X, T.y0 - P, W1, T.height() + 2 * P); fill(b, bar, alpha); Ink q{T.all(), ink, 1}; q.x0 = X; q.x1 = X + W1; inks.push_back(q); note(s, T, st.size, true); return b; }
  V2 page(V p) const { V q = cam.project(p); return {q.x, q.y}; }  // where a point of the scene is on the page: for labels and arrows
  // a caption with a soft shadow behind it, readable on every picture
  void shadowed(const Font& f, const string& s, float x, float y, const TextStyle& st, float alpha = 1) { Text T = layout(f, s, x, y, st); Ink q{T.all(), {0, 0, 0}, .75f * alpha}; q.shade = st.size * .22f; inks.push_back(q); fill(T.all(), {.97f, .97f, .95f}, alpha); note(s, T, st.size, true); }

  // ---------- used by the engine
  struct Subject { V p; string name; }; vector<Subject> subjects; FilmCache& cache; const Frame* probe = nullptr; std::map<string, const Mesh*> made; std::deque<Mesh> held; vector<V> lampLater;
  void note(const string& s, const Text& T, float size, bool safe) { texts.push_back({s, T.x0, T.y0, T.x1, T.y1, size, safe}); }

 private:
  const Mesh* hold(Mesh&& m) { held.push_back(std::move(m)); return &held.back(); }
  Item& put(const Mesh* m, const vector<Mat>& a, const Xf& x) { Item i; i.mesh = m; i.now = i.later = x; i.mats = a; i.own = a.empty() && m->own ? m : nullptr; i.id = (int)world.items.size() + 1; world.items.push_back(std::move(i)); return world.items.back(); }
  static void aim(Lamp& l, V pos, V target) { l.pos = pos; l.dir = norm(target - pos); V x = cross(l.dir, V{0, 1, 0}); l.x = dot(x, x) < 1e-6f ? V{1, 0, 0} : norm(x); l.y = cross(l.x, l.dir); }
};
}  // namespace ht
