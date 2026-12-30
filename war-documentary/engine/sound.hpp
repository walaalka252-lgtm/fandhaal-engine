// sound.hpp - the sound of a printed film: metal type, paper, the press, and a small jazz trio.
// Everything is made here from sines and noise, so there is nothing to download and nothing to license.
//
//   Mix mix(12);                                          // a 12 second film
//   mix.voice(load("voice.mp3").level(-18), .3f);         // your narration, set to a normal speaking level
//   mix.music(tune::groove(92, 8, 38, 0).loop(12), 0);    // or load("my music.mp3").level(-24)
//   mix.add(sfx::thump(), 1.2f);                          // effect, time in seconds, gain, pan
//   mix.save("film.wav");                                 // ducks, limits, writes, and tells you how loud each part is
//
// Every effect is already set to a sensible loudness: start with gain 1 and only change what sticks out.
// strength 0..1 = how hard the thing is hit (it changes the tone too), pitch 1 = normal, 2 = an octave up.
// Use another seed each time you repeat an effect: no two real hits sound the same.
#pragma once
#include "core.hpp"
#include <initializer_list>

namespace ht {
constexpr int RATE = 48000;  // samples per second

// ---------- tools: dice and a filter
namespace snd {
struct Dice {  // repeatable random numbers: same seed, same sound
  uint32_t base, i = 0;
  Dice(int seed, int salt) : base(hashu((uint32_t)seed * 73856093u ^ hashu((uint32_t)salt * 19349663u))) {}
  float u() { return rnd(base + i++); }                 // 0..1
  float n() { return u() * 2 - 1; }                     // -1..1
  float in(float a, float b) { return mix(a, b, u()); }
};
struct Filter {  // state variable filter: low, band and high come out together, and hz may move while it runs
  float g = 0, k = 1, a1 = 0, a2 = 0, a3 = 0, s1 = 0, s2 = 0, low = 0, band = 0, high = 0;
  Filter() {}
  Filter(float hz, float q = .7071f) { set(hz, q); }
  void set(float hz, float q = .7071f) {
    g = tanf(PI * clamp(hz, 5, RATE * .45f) / RATE); k = 1 / q; a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2;
  }
  void run(float x) {
    float v = x - s2, b = a1 * s1 + a2 * v; low = s2 + a2 * s1 + a3 * v;
    s1 = 2 * b - s1; s2 = 2 * low - s2; band = k * b; high = x - band - low;
    if (fabsf(s1) + fabsf(s2) < 1e-18f) s1 = s2 = 0;     // very small numbers are slow on some processors
  }
};
inline float dB(float x) { return 20 * log10f(std::max(x, 1e-6f)); }
inline float undB(float d) { return powf(10, d / 20); }
inline float midiHz(float m) { return 440 * powf(2, (m - 69) / 12); }
// loudness of the loud part: the average power of all windows that are at most 10 dB under the loudest one
inline float loudPart(const vector<float>& power) {
  float top = 0; for (float p : power) top = std::max(top, p);
  double s = 0; int n = 0; for (float p : power) if (p >= top * .1f && p > 0) s += p, n++;
  return n ? sqrtf((float)(s / n)) : 0;
}
}  // namespace snd

// ---------- a piece of sound, stereo. Calls can be chained: sfx::paper().pitch(.8f).gain(.5f)
struct Clip {
  vector<float> l, r;
  float seconds() const { return l.size() / (float)RATE; }
  Clip& gain(float g) { for (auto& x : l) x *= g; for (auto& x : r) x *= g; return *this; }
  Clip& fade(float in, float out) {  // seconds, soft at both ends; the very first and last samples become 0
    const size_t n = l.size(), a = std::min(n, (size_t)(std::max(in, 0.f) * RATE)), b = std::min(n, (size_t)(std::max(out, 0.f) * RATE));
    for (size_t i = 0; i < a; i++) { float g = .5f - .5f * cosf(PI * i / a); l[i] *= g; r[i] *= g; }
    for (size_t i = 0; i < b; i++) { float g = .5f - .5f * cosf(PI * i / b); l[n - 1 - i] *= g; r[n - 1 - i] *= g; }
    return *this;
  }
  Clip& lowpass(float hz) { snd::Filter a(hz), b(hz); for (size_t i = 0; i < l.size(); i++) { a.run(l[i]); b.run(r[i]); l[i] = a.low; r[i] = b.low; } return *this; }    // duller, further away
  Clip& highpass(float hz) { snd::Filter a(hz), b(hz); for (size_t i = 0; i < l.size(); i++) { a.run(l[i]); b.run(r[i]); l[i] = a.high; r[i] = b.high; } return *this; }  // thinner
  Clip& bell(float hz, float db, float q = .8f) {  // push one region up or down, e.g. bell(2000, -3) makes room for a voice
    snd::Filter a(hz, q), b(hz, q); const float g = snd::undB(db) - 1;
    for (size_t i = 0; i < l.size(); i++) { a.run(l[i]); b.run(r[i]); l[i] += g * a.band; r[i] += g * b.band; } return *this;
  }
  Clip& pitch(float ratio) {  // like a tape played faster: 2 = an octave up and half as long
    if (ratio <= 0 || l.empty() || ratio == 1) return *this;
    if (ratio > 1) lowpass(RATE * .42f / ratio), lowpass(RATE * .42f / ratio);
    for (auto* v : {&l, &r}) {
      const long n = (long)v->size(); vector<float> o((size_t)(n / ratio));
      auto at = [&](long i) { return i < 0 || i >= n ? 0.f : (*v)[(size_t)i]; };
      for (size_t i = 0; i < o.size(); i++) {
        double p = i * (double)ratio; long k = (long)p; float f = (float)(p - k), a = at(k - 1), b = at(k), c = at(k + 1), d = at(k + 2);
        o[i] = b + .5f * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)));  // a smooth curve through 4 samples
      }
      v->swap(o);
    }
    return *this;
  }
  Clip& reverse() { std::reverse(l.begin(), l.end()); std::reverse(r.begin(), r.end()); return *this; }
  Clip& reverb(float size, float wet);                // size 0 = a small workshop, 1 = a big hall. wet 0..1. The clip gets longer
  Clip& cut(float from, float to) {                   // keep only this part, with tiny fades so it does not click
    size_t a = std::min(l.size(), (size_t)(std::max(from, 0.f) * RATE)), b = std::max(a, std::min(l.size(), (size_t)(std::max(to, 0.f) * RATE)));
    l = vector<float>(l.begin() + (long)a, l.begin() + (long)b); r = vector<float>(r.begin() + (long)a, r.begin() + (long)b); return fade(.004f, .004f);
  }
  Clip& loop(float sec) {                             // repeat until it fills sec seconds, with a fade at the end
    const size_t n = l.size(), m = (size_t)(sec * RATE); if (!n) return *this;
    l.resize(m); r.resize(m); for (size_t i = n; i < m; i++) { l[i] = l[i - n]; r[i] = r[i - n]; } return fade(0, std::min(1.2f, sec * .2f));
  }
  Clip& layer(const Clip& c, float at, float gain = 1, float pan = 0) {  // add another clip on top. pan -1 left, 1 right
    const float a = (clamp(pan, -1, 1) + 1) * PI / 4, gl = gain * cosf(a) * 1.41421f, gr = gain * sinf(a) * 1.41421f;
    const long s = lroundf(at * RATE), n = (long)l.size(), m = (long)std::min(c.l.size(), c.r.size());
    for (long i = std::max(0L, -s); i < m && s + i < n; i++) {
      float f = s < 0 ? clamp((s + i) / (.004f * RATE)) : 1;                                              // it starts before the film: ease in
      l[(size_t)(s + i)] += c.l[(size_t)i] * gl * f; r[(size_t)(s + i)] += c.r[(size_t)i] * gr * f;
    }
    return *this;
  }
  Clip& level(float db) {  // set how loud it is heard (RMS of the loud part, in dB below full). Voice about -18, music about -24
    const size_t w = RATE / 10, hop = w / 4; if (l.empty()) return *this;
    snd::Filter hl(90), hr(90), bl(1500), br(1500); vector<float> e((l.size() + hop - 1) / hop); float peak = 0;
    for (size_t i = 0; i < l.size(); i++) {                                                                // the ear hears less bass and more presence
      hl.run(l[i]); hr.run(r[i]); bl.run(hl.high); br.run(hr.high); float a = hl.high + .5f * bl.high, b = hr.high + .5f * br.high;
      e[i / hop] += (a * a + b * b) / (2 * w); peak = std::max(peak, std::max(fabsf(l[i]), fabsf(r[i])));
    }
    vector<float> p(e.size()); for (size_t i = 0; i < e.size(); i++) for (size_t j = i; j < std::min(e.size(), i + 4); j++) p[i] += e[j];
    float now = snd::loudPart(p); return now > 1e-6f ? gain(std::min(snd::undB(db) / now, .8f / peak)) : *this;  // and never near clipping
  }
  Clip& trim() {  // drop the silent tail
    float peak = 0; for (size_t i = 0; i < l.size(); i++) peak = std::max(peak, std::max(fabsf(l[i]), fabsf(r[i])));
    size_t n = l.size(); while (n > 1 && fabsf(l[n - 1]) < peak * 4e-4f && fabsf(r[n - 1]) < peak * 4e-4f) n--;
    l.resize(n); r.resize(n); return *this;
  }
};

inline Clip& Clip::reverb(float size, float wet) {
  // a few clear echoes from the nearest walls, then 8 delay lines that feed each other: the blurred rest of the room
  static const int D[8] = {1123, 1367, 1613, 1867, 2137, 2383, 2647, 2903}, P[3] = {149, 331, 523};
  static const float EL[5] = {.0053f, .0089f, .0137f, .0191f, .0263f}, ER[5] = {.0061f, .0101f, .0127f, .0207f, .0247f}, EG[5] = {.5f, -.42f, .34f, .27f, -.2f};
  if (l.empty()) return *this;
  size = clamp(size); const float scale = .4f + 1.1f * size, t60 = .2f + .4f * size + 2.2f * size * size, dull = .55f - .2f * size;
  const size_t n = l.size() + (size_t)(t60 * RATE); l.resize(n); r.resize(n);
  vector<float> line[8], pass[2][3]; size_t pos[8] = {}, pp[2][3] = {}; float keep[8], damp[8] = {}, el = 0, er = 0;
  for (int i = 0; i < 8; i++) { line[i].assign((size_t)(D[i] * scale), 0); keep[i] = powf(.001f, line[i].size() / (t60 * RATE)); }
  for (auto& c : pass) for (int i = 0; i < 3; i++) c[i].assign((size_t)(P[i] * (.6f + .4f * size)), 0);
  vector<float> dl = l, dr = r; snd::Filter hl(140), hr(140);                                                // bass would only make the room muddy
  const float gain = wet * 1.1f * sqrtf(.35f / t60 + .25f);
  for (size_t i = 0; i < n; i++) {
    hl.run(dl[i]); hr.run(dr[i]); float in[2] = {hl.high, hr.high}, a = 0, b = 0, sum = 0, o[8];
    for (int k = 0; k < 5; k++) {
      size_t ta = (size_t)(EL[k] * scale * RATE), tb = (size_t)(ER[k] * scale * RATE);
      if (i >= ta) a += EG[k] * (.7f * dl[i - ta] + .3f * dr[i - ta]);
      if (i >= tb) b += EG[k] * (.7f * dr[i - tb] + .3f * dl[i - tb]);
    }
    el += .45f * (a - el); er += .45f * (b - er);                                                            // walls soak up the highs
    for (int s = 0; s < 2; s++) for (int k = 0; k < 3; k++) {                                                // smear the attack
      float& z = pass[s][k][pp[s][k]]; float y = z - .6f * in[s]; z = in[s] + .6f * y; in[s] = y; if (++pp[s][k] == pass[s][k].size()) pp[s][k] = 0;
    }
    for (int k = 0; k < 8; k++) { o[k] = line[k][pos[k]]; sum += o[k]; }
    for (int k = 0; k < 8; k++) {
      damp[k] += (1 - dull) * (o[k] - sum * .25f - damp[k]);
      line[k][pos[k]] = damp[k] * keep[k] + in[k & 1] * .5f + 1e-20f; if (++pos[k] == line[k].size()) pos[k] = 0;
    }
    l[i] = dl[i] * (1 - .25f * wet) + gain * (.8f * el + .5f * (o[0] - o[2] + o[4] - o[6]));
    r[i] = dr[i] * (1 - .25f * wet) + gain * (.8f * er + .5f * (o[1] - o[3] + o[5] - o[7]));
  }
  return trim().fade(0, .02f);
}

// ---------- the three things every sound here is built from: a ringing body, a burst of noise, a moving stream of air
namespace snd {
constexpr float T0 = .002f;  // effects start 2 ms in, so the soft edge does not eat the attack
inline Clip blank(float sec) { Clip c; c.l.assign((size_t)(sec * RATE) + 1, 0.f); c.r = c.l; return c; }

// one vibrating mode: a sine that dies away. t60 = seconds to fall by 60 dB. It can start at hz * from and settle to hz (a bend),
// and after `stop` seconds a hand or damper stops it.
inline void ring(Clip& c, float at, float hz, float t60, float amp, float pan = 0, float attack = .0006f, float from = 1, float settle = .02f, float stop = 1e9f, float release = .09f) {
  if (hz <= 0 || hz > RATE * .4f) return;
  const float a = (clamp(pan, -1, 1) + 1) * PI / 4, gl = cosf(a) * 1.41421f, gr = sinf(a) * 1.41421f; const int rise = std::max(1, (int)(attack * RATE));
  double re = 1, im = 0; float env = amp; size_t i = (size_t)(std::max(at, 0.f) * RATE); int k = 0;
  while (i < c.l.size() && (k < rise || fabsf(env) > 1e-5f)) {
    const float t = k / (float)RATE, w = TAU * hz * (1 + (from - 1) * expf(-t / settle)) / RATE, die = powf(.001f, 1 / (RATE * (t < stop ? t60 : std::min(t60, release))));
    const double cs = cos((double)w), sn = sin((double)w);
    for (int j = 0; j < 32 && i < c.l.size(); j++, k++, i++) {
      float v = (float)im * env * (k < rise ? .5f - .5f * cosf(PI * k / rise) : 1); c.l[i] += v * gl; c.r[i] += v * gr;
      double q = re * cs - im * sn; im = re * sn + im * cs; re = q; env *= die;
    }
  }
}
// a body with several modes. Real things are never tuned: ratios are not whole numbers and every hit is a little different.
struct Mode { float ratio, amp, t60; };
inline void body(Clip& c, float at, float hz, std::initializer_list<Mode> m, float amp, Dice& d, float pan = 0, float attack = .0006f) {
  for (auto& x : m) {  // roll the dice one by one: inside a call their order differs between compilers, and then a Mac would not sound like a PC
    const float f = hz * x.ratio * d.in(.988f, 1.012f), t = x.t60 * d.in(.88f, 1.12f), a = amp * x.amp * d.in(.8f, 1.1f);
    ring(c, at, f, t, a, pan + d.in(-.08f, .08f), attack);
  }
}
// a burst of noise between lo and hi: paper slap, skin, contact. amp = its RMS at the top.
inline void hiss(Clip& c, float at, float attack, float t60, float amp, float lo, float hi, Dice& d, float pan = 0, float width = .35f) {
  Filter hp[2] = {{lo}, {lo}}, lp[2] = {{hi}, {hi}}; const int rise = std::max(1, (int)(attack * RATE)); const float die = powf(.001f, 1 / (RATE * t60));
  const float a = (clamp(pan, -1, 1) + 1) * PI / 4, g[2] = {cosf(a) * 1.41421f, sinf(a) * 1.41421f}, full = amp / (.577f * sqrtf(std::max(hi - lo, 100.f) / (RATE / 2)));
  size_t i = (size_t)(std::max(at, 0.f) * RATE); float env = full;
  for (int k = 0; i < c.l.size() && env > full * 3e-4f; i++, k++) {
    float m = d.n(), e = env * (k < rise ? .5f - .5f * cosf(PI * k / rise) : 1); if (k >= rise) env *= die;
    for (int s = 0; s < 2; s++) { hp[s].run(mix(m, d.n(), width)); lp[s].run(hp[s].high); (s ? c.r : c.l)[i] += lp[s].low * e * g[s]; }
  }
}
// a stream of noise that changes as it goes: fn(t seconds, u 0..1) says where the band is, how narrow, how loud and where in the stereo picture
struct Air { float hz, q, amp, pan; };
template <class F> void flow(Clip& c, float at, float len, float width, Dice& d, F fn) {
  Filter f[2][2]; const float wide = 1 / sqrtf((1 - width) * (1 - width) + width * width); float g[2] = {0, 0}; const int n = (int)(len * RATE); const size_t s0 = (size_t)(std::max(at, 0.f) * RATE);
  for (int k = 0; k < n; k += 32) {
    const Air a = fn(k / (float)RATE, k / (float)n); const float p = (clamp(a.pan, -1, 1) + 1) * PI / 4, full = a.amp / (.577f * sqrtf(.785f * a.hz / a.q / (RATE / 2)));
    for (auto& x : f) for (auto& y : x) y.set(a.hz, a.q);
    const float to[2] = {full * cosf(p) * 1.41421f, full * sinf(p) * 1.41421f};
    for (int j = 0; j < 32 && k + j < n && s0 + k + j < c.l.size(); j++) {
      const float m = d.n();
      for (int s = 0; s < 2; s++) { f[s][0].run((m * (1 - width) + d.n() * width) * wide); f[s][1].run(f[s][0].band); (s ? c.r : c.l)[s0 + k + j] += f[s][1].band * mix(g[s], to[s], j / 32.f); }
    }
    g[0] = to[0]; g[1] = to[1];
  }
}
// many tiny snaps, for fibres and creases: fn(u) gives {snaps per second, loudness}. Most are small, a few are big, as in real paper.
template <class F> void crackle(Clip& c, float at, float len, float lo, float hi, Dice& d, F fn) {
  for (float t = 0; t < len;) {
    const V2 a = fn(t / len); const float v = d.u(), dying = d.in(.002f, .009f), from = lo * d.in(.8f, 1.4f), to = hi * d.in(.6f, 1.1f), pan = d.in(-.4f, .4f);
    if (a.x > 0) hiss(c, at + t, .0002f, dying, a.y * (.12f + v * v * v), from, to, d, pan);
    t += a.x > 1 ? -logf(1 - d.u() * .999f) / a.x : len * .02f;
  }
}
inline float rough(float t, float hz, int seed) { return noise(t * hz, seed * 7.3f, seed); }  // 0..1, wandering hz times per second
inline float arc(float u) { return sinf(PI * clamp(u)); }                                     // 0, 1, 0
inline float hard(float strength) { return (clamp(strength) - .6f) * 14; }                    // strength to dB
// every effect ends here: soft top, no rumble under the audible, a small room around it, a known loudness, silent edges
inline Clip finish(Clip c, float db, float wet = .22f, float size = .1f, float top = 9000, float bottom = 32) {
  c.lowpass(top).highpass(bottom); if (wet > 0) c.reverb(size, wet);
  return c.trim().highpass(18).level(db).fade(.0012f, std::min(.03f, c.seconds() * .2f));
}
// shared parts
inline void sort(Clip& c, float at, float pitch, float v, Dice& d, float pan = 0) {  // one piece of lead type touching another
  const float f = 1900 * pitch * d.in(.93f, 1.07f);
  body(c, at, f, {{1, 1, .055f}, {1.47f, .7f, .042f}, {2.09f, .45f, .03f}, {2.83f, .28f, .022f}, {3.6f, .12f, .016f}}, .3f * v, d, pan);
  body(c, at, 410 * pitch, {{1, .7f, .05f}, {1.72f, .35f, .035f}}, .3f * v, d, pan, .001f);                                                 // the wooden case under it
  hiss(c, at, .0004f, .009f, .16f * v, 1800, 6500, d, pan);
}
inline void key(Clip& c, float at, float v, Dice& d, float pan = 0, bool space = false) {  // typewriter: finger, then the bar hits the roller, then it falls back
  hiss(c, at, .001f, .015f, .05f * v, 500, 2200, d, pan); body(c, at, 760, {{1, .5f, .03f}, {1.9f, .3f, .02f}}, .12f * v, d, pan);
  const float t = at + .02f, k = space ? .55f : 1;
  body(c, t, 1420 * (space ? .6f : 1), {{1, 1, .05f}, {1.61f, .7f, .036f}, {2.37f, .45f, .026f}, {3.3f, .22f, .018f}}, .2f * v * k, d, pan);
  body(c, t, 205, {{1, 1, .1f}, {1.66f, .6f, .07f}, {2.7f, .35f, .05f}}, .34f * v, d, pan, .0012f);                                      // the case
  hiss(c, t, .0005f, .022f, .2f * v * k, 900, 5200, d, pan);
  body(c, t + d.in(.055f, .075f), 1050, {{1, .6f, .03f}, {1.8f, .3f, .02f}}, .09f * v, d, pan);
}
}  // namespace snd

// ---------- effects
namespace sfx {
using namespace snd;

// one metal letter clicks into the composing stick. Good for a word or a number that lands.
inline Clip tick(float pitch = 1, float strength = .6f, int seed = 0) {
  Dice d(seed, 1); Clip c = blank(.25f); sort(c, T0, pitch, 1, d); sort(c, T0 + d.in(.012f, .02f), pitch * 1.06f, .25f, d);  // it bounces once
  return finish(c, -29 + hard(strength), .2f, .08f, 6500 + 4000 * strength);
}
// a soft round pop: a bubble closing, so the tone jumps up as it goes
inline Clip pop(float pitch = 1, float strength = .6f, int seed = 0) {
  Dice d(seed, 2); Clip c = blank(.3f); const float f = 600 * pitch * d.in(.95f, 1.05f);
  ring(c, T0, f, .13f, .6f, 0, .003f, .45f, .017f); ring(c, T0, f * 2.01f, .06f, .09f, 0, .003f, .45f, .017f); ring(c, T0, 190 * pitch, .07f, .3f, 0, .003f);
  hiss(c, T0, .0015f, .014f, .035f, 700, 2600, d);
  return finish(c, -25 + hard(strength), .16f, .06f, 5000 + 4000 * strength);
}
// many dots fall into place: soft taps on paper, few at first, then a shower, then the last ones
inline Clip dotRain(int count = 80, float seconds = 1.4f, float pitch = 1, float strength = .6f, int seed = 0) {
  Dice d(seed, 3); Clip c = blank(seconds + .15f); const int n = std::min(count, (int)(seconds * 120));  // more than 120 a second is only noise to the ear
  for (int i = 0; i < n; i++) {
    const float u = (i + d.u()) / n, at = T0 + seconds * (u + .11f * sinf(TAU * u)), v = .25f + .75f * powf(d.u(), 2), pan = d.in(-.8f, .8f), f = pitch * 480 * powf(2, d.in(0, 1.35f));
    ring(c, at, f, d.in(.035f, .06f), .22f * v, pan, .0016f, .9f, .01f); ring(c, at, f * 2.4f, .02f, .05f * v, pan, .0012f); ring(c, at, d.in(210, 290), .035f, .16f * v, pan, .002f);
    hiss(c, at, .0008f, .012f, .035f * v, 900, 3800, d, pan);
  }
  return finish(c, -30 + hard(strength), .2f, .1f, 7000);
}
// the printing plate comes down: a heavy bed, a wooden frame, and the slap of the sheet
inline Clip thump(float strength = .6f, float pitch = 1, int seed = 0) {
  Dice d(seed, 4); Clip c = blank(.7f); const float f = 61 * pitch;
  ring(c, T0, f, .42f, .62f, 0, .003f, 1.5f, .022f); body(c, T0, f * 1.62f, {{1, .55f, .24f}, {1.57f, .4f, .17f}, {2.4f, .3f, .12f}}, .8f, d, 0, .002f);
  body(c, T0, 262 * pitch, {{1, .5f, .08f}, {1.63f, .4f, .06f}, {2.6f, .26f, .04f}}, .75f, d, 0, .001f);
  hiss(c, T0 + .002f, .0012f, .07f, .16f + .26f * strength, 600, 3800, d, 0, .5f); hiss(c, T0, .002f, .1f, .14f, 150, 700, d);
  body(c, T0 + .034f, 1350, {{1, .5f, .06f}, {1.52f, .3f, .04f}}, .03f, d, .2f);                                             // something loose rattles
  return finish(c, -21 + hard(strength), .22f, .14f, 5500 + 4000 * strength);
}
// an old platen press at work: close, gear, open, sheet out, rollers over the ink. bpm = beats per minute, one print every 2 beats
inline Clip pressLoop(float seconds = 4, float bpm = 88, float strength = .6f, int seed = 0) {
  Dice d(seed, 5); Clip c = blank(seconds); const float turn = 120 / std::max(bpm, 20.f);
  for (float T = .02f; T < seconds; T += turn) {
    float v = d.in(.9f, 1.05f), t = T + d.in(0, .006f);
    ring(c, t, 66, .3f, .34f * v, 0, .004f, 1.35f, .02f); body(c, t, 108, {{1, .6f, .22f}, {1.6f, .4f, .15f}, {2.7f, .3f, .1f}, {4.1f, .16f, .07f}}, .5f * v, d, -.05f, .002f);    // the plates close
    hiss(c, t, .002f, .07f, .12f * v, 250, 2200, d);
    t = T + turn * .25f; body(c, t, 520, {{1, 1, .06f}, {1.58f, .7f, .045f}, {2.43f, .5f, .03f}, {3.7f, .25f, .02f}}, .2f * v, d, .25f); hiss(c, t, .0008f, .025f, .06f, 700, 3200, d, .25f);
    t = T + turn * .5f; body(c, t, 146, {{1, 1, .14f}, {1.61f, .7f, .1f}, {2.8f, .45f, .06f}}, .3f * v, d, -.15f, .0015f); body(c, t + .012f, 880, {{1, 1, .05f}, {1.7f, .6f, .03f}}, .11f, d, -.2f);  // and open
    t = T + turn * .56f; if (t < seconds) flow(c, t, std::min(turn * .24f, seconds - t), .4f, d, [&](float s, float u) { return Air{mix(1500, 2600, u), .7f, .055f * arc(u) * (.4f + rough(s, 90, seed + 3)), mix(-.3f, .5f, u)}; });  // the sheet
    t = T + turn * .74f; if (t < seconds) flow(c, t, std::min(turn * .3f, seconds - t), .3f, d, [&](float, float u) { return Air{mix(380, 620, u), 1.2f, .05f * arc(u), mix(.2f, -.2f, u)}; });                                    // the rollers
    for (int i = 0; i < 8; i++) if (i % 4) { t = T + turn * (i + d.in(-.04f, .04f)) / 8; body(c, t, 930, {{1, 1, .03f}, {1.66f, .6f, .02f}}, d.in(.03f, .06f), d, .3f); }                                                                 // gear teeth
  }
  flow(c, 0, seconds, .3f, d, [&](float s, float) { return Air{105, .8f, .018f * (1 + .35f * sinf(TAU * s / turn)), 0}; });                                                                                                     // the flywheel
  c.fade(.05f, std::min(.3f, seconds * .2f));
  Clip o = finish(c, -25 + hard(strength), .2f, .16f, 6500); o.l.resize((size_t)(seconds * RATE)); o.r.resize(o.l.size()); return o.fade(.02f, std::min(.3f, seconds * .2f));
}
// one sheet slides over another
inline Clip paper(float seconds = .45f, float strength = .6f, int seed = 0) {
  Dice d(seed, 6); Clip c = blank(seconds + .05f); auto env = [](float u) { return powf(arc(powf(u, .8f)), 1.3f); };
  flow(c, T0, seconds, .45f, d, [&](float t, float u) { return Air{mix(2100, 3300, u), .5f, .2f * env(u) * (.3f + .5f * rough(t, 26, seed) + .5f * rough(t, 130, seed + 1)), mix(-.3f, .3f, u)}; });
  flow(c, T0, seconds, .3f, d, [&](float t, float u) { return Air{mix(420, 620, u), .7f, .07f * env(u) * (.4f + rough(t, 20, seed + 2)), mix(-.2f, .2f, u)}; });
  crackle(c, T0, seconds, 2200, 7000, d, [&](float u) { return V2{70, .16f * env(u)}; });
  return finish(c, -30 + hard(strength), .14f, .08f, 7500);
}
// paper torn by hand: thousands of fibres snap, faster and higher as the strip gets short
inline Clip tear(float seconds = .7f, float strength = .6f, int seed = 0) {
  Dice d(seed, 7); Clip c = blank(seconds + .1f);
  auto env = [&](float t, float u) { return smooth(0, .06f, u) * (.55f + .45f * u) * (1 - smooth(.93f, 1, u)) * (.45f + .8f * rough(t, 11, seed)); };  // hands pull in small jerks
  crackle(c, T0, seconds, 1100, 6500, d, [&](float u) { return V2{mix(260, 750, u * u), .5f * env(u * seconds, u)}; });
  flow(c, T0, seconds, .3f, d, [&](float t, float u) { return Air{mix(1300, 2700, u * u), .7f, .13f * env(t, u) * (.25f + rough(t, 210, seed + 1)), mix(-.25f, .25f, u)}; });
  flow(c, T0, seconds, .2f, d, [&](float t, float u) { return Air{mix(380, 560, u), 1.1f, .06f * env(t, u) * (.3f + rough(t, 120, seed + 2)), 0}; });
  return finish(c, -27 + hard(strength), .16f, .08f, 7500);
}
// steel blades slide along each other, the paper crunches, the blades close
inline Clip scissors(int snips = 2, float seconds = .8f, float strength = .6f, int seed = 0) {
  Dice d(seed, 8); Clip c = blank(seconds + .15f); const float one = seconds / std::max(snips, 1);
  for (int i = 0; i < snips; i++) {
    const float t = T0 + i * one + d.in(0, .03f) * one, s = std::min(one * .55f, .26f), v = d.in(.85f, 1.05f);
    flow(c, t, s, .25f, d, [&](float a, float u) { return Air{mix(2500, 4300, u), 1.5f, .1f * v * powf(u, 1.4f) * (1 - smooth(.94f, 1, u)) * (.5f + rough(a, 160, seed + i)), .1f}; });
    crackle(c, t, s, 900, 4500, d, [&](float u) { return V2{190, .3f * v * u}; });
    body(c, t + s, 2350, {{1, 1, .1f}, {1.51f, .7f, .08f}, {2.13f, .4f, .05f}, {2.9f, .2f, .035f}}, .12f * v, d, .1f); body(c, t + s, 540, {{1, 1, .05f}, {1.7f, .6f, .035f}}, .2f * v, d, .1f, .001f);
    hiss(c, t + s, .0006f, .014f, .12f * v, 1200, 5500, d, .1f);
    flow(c, t + s + .05f, one * .22f, .25f, d, [&](float, float u) { return Air{mix(3200, 2300, u), 1.4f, .022f * arc(u), .1f}; });  // open again
  }
  return finish(c, -29 + hard(strength), .18f, .08f, 7500);
}
// a rubber stamp on a desk: a short dry knock, then the sticky ink lets go
inline Clip stamp(float strength = .6f, float pitch = 1, int seed = 0) {
  Dice d(seed, 9); Clip c = blank(.45f);
  ring(c, T0, 118 * pitch, .13f, .6f, 0, .0025f, 1.25f, .015f); body(c, T0, 196 * pitch, {{1, .8f, .1f}, {1.72f, .5f, .07f}, {2.9f, .4f, .045f}, {4.6f, .2f, .03f}}, .5f, d, 0, .001f);
  hiss(c, T0, .001f, .035f, .24f, 400, 3000, d);
  hiss(c, T0 + .15f, .012f, .025f, .03f, 900, 3200, d); body(c, T0 + .165f, 640 * pitch, {{1, .7f, .03f}, {1.6f, .4f, .02f}}, .05f, d, 0, .002f);
  return finish(c, -23 + hard(strength), .2f, .1f, 5500 + 3500 * strength);
}
// air moved by something big. dir 1 rises, -1 falls. The loudest moment is at 0.6 of its length: put that on the cut
inline Clip whoosh(float seconds = .7f, int dir = 1, float strength = .6f, int seed = 0) {
  Dice d(seed, 10); Clip c = blank(seconds + .05f); const float a = dir >= 0 ? 260.f : 1700.f, b = dir >= 0 ? 1700.f : 260.f;
  auto env = [](float u) { return powf(arc(powf(u, 1.35f)), 2.2f); };
  flow(c, T0, seconds, .35f, d, [&](float t, float u) { return Air{a * powf(b / a, smooth(.05f, .95f, u)), 1.1f, .22f * env(u) * (.7f + .6f * rough(t, 17, seed)), mix(-.55f, .55f, u) * dir}; });
  flow(c, T0, seconds, .5f, d, [&](float t, float u) { return Air{.42f * a * powf(b / a, u), .8f, .16f * env(u) * (.7f + .6f * rough(t, 9, seed + 1)), mix(-.3f, .3f, u) * dir}; });
  return finish(c, -24 + hard(strength), .2f, .2f, 5500 + 3000 * strength);
}
// a wide brush or ink roller follows a wipe across the page. from, to = where it starts and ends, -1 left .. 1 right
inline Clip roller(float seconds = .8f, float strength = .6f, float from = -.6f, float to = .6f, int seed = 0) {
  Dice d(seed, 11); Clip c = blank(seconds + .05f); auto env = [](float u) { return smooth(0, .16f, u) * (1 - smooth(.72f, 1, u)); };
  flow(c, T0, seconds, .4f, d, [&](float t, float u) { return Air{mix(950, 1500, u), .55f, .16f * env(u) * (.55f + .45f * rough(t, 34, seed) + .35f * rough(t, 140, seed + 1)), mix(from, to, u)}; });
  flow(c, T0, seconds, .3f, d, [&](float t, float u) { return Air{190, 1, .09f * env(u) * (.7f + .5f * sinf(TAU * 8.5f * t)), mix(from, to, u) * .6f}; });
  crackle(c, T0, seconds, 1200, 4200, d, [&](float u) { return V2{90, .07f * env(u)}; });
  return finish(c, -29 + hard(strength), .16f, .1f, 6000);
}
// graphite scribbling on a pad. rate = strokes per second
inline Clip pencil(float seconds = 1, float rate = 7, float strength = .6f, int seed = 0) {
  Dice d(seed, 12); Clip c = blank(seconds + .08f); int i = 0;
  for (float t = T0; t < seconds; i++) {
    const float s = std::min(d.in(.78f, 1.25f) / std::max(rate, .5f), seconds + .04f - t), v = d.in(.7f, 1.05f), f = (i & 1 ? 2500 : 3100) * d.in(.93f, 1.07f), p = i & 1 ? .2f : -.2f;
    flow(c, t, s * .94f, .2f, d, [&](float a, float u) { return Air{f * (1 + .12f * arc(u)), .75f, .13f * v * powf(arc(u), .6f) * (.35f + .9f * rough(a, 230, seed + i)), mix(-p, p, u)}; });
    flow(c, t, s * .94f, .2f, d, [&](float a, float u) { return Air{720, 2.2f, .055f * v * powf(arc(u), .7f) * (.4f + rough(a, 120, seed + i + 50)), 0}; });  // the pad and the desk answer
    hiss(c, t, .001f, .012f, .035f * v, 400, 2200, d, -p); t += s;
  }
  return finish(c, -30 + hard(strength), .14f, .06f, 7000);
}
// one typewriter key
inline Clip typeKey(float strength = .6f, int seed = 0) { Dice d(seed, 13); Clip c = blank(.3f); key(c, T0, 1, d); return finish(c, -28 + hard(strength), .2f, .09f, 6000 + 4000 * strength); }
// a line typed by a person: uneven, with spaces. The last letter lands at `seconds`
inline Clip typeLine(int letters = 14, float seconds = 1.6f, float strength = .6f, int seed = 0) {
  Dice d(seed, 14); letters = std::max(letters, 1); Clip c = blank(seconds + .3f); vector<float> at(1, 0.f); vector<char> space(1, 0); int word = 0;
  for (int i = 1; i < letters; i++) { bool sp = ++word > 2 && i < letters - 1 && d.u() < .28f; if (sp) word = 0; at.push_back(at.back() + d.in(.7f, 1.3f) * (sp ? 1.35f : 1)); space.push_back(sp); }
  for (int i = 0; i < letters; i++) key(c, T0 + (letters > 1 ? at[(size_t)i] / at.back() * std::max(seconds - .022f, 0.f) : 0), d.in(.65f, 1), d, mix(-.25f, .25f, i / (float)letters), space[(size_t)i]);
  return finish(c, -30 + hard(strength), .2f, .09f, 6000 + 3500 * strength);
}
// the little bell at the end of a typed line, and (if carriage) the slide back
inline Clip carriageBell(bool carriage = true, float ringing = 1.5f, float strength = .6f, int seed = 0) {
  Dice d(seed, 15); Clip c = blank(std::max(ringing, 1.f) + .1f); const float f = 2050 * d.in(.985f, 1.015f);
  for (float w : {1.f, 1.0017f}) { ring(c, T0, f * w, ringing, w > 1 ? .1f : .4f, .15f, .0012f); ring(c, T0, f * 2.71f * w, ringing * .42f, w > 1 ? .02f : .07f, .2f, .001f); }  // two almost equal tones: that is the shimmer
  ring(c, T0, f * 4.9f, ringing * .15f, .015f); hiss(c, T0, .0008f, .012f, .03f, 1500, 5000, d); body(c, T0, 480, {{1, .5f, .05f}, {1.7f, .3f, .04f}}, .1f, d);
  if (carriage) {
    const float t = .36f, s = .42f; for (int i = 0; i < 17; i++) { const float p = .72f * d.in(.96f, 1.04f), v = .24f * d.in(.7f, 1.1f); sort(c, t + s * powf(i / 17.f, .85f), p, v, d, mix(.4f, -.4f, i / 17.f)); }  // ratchet
    flow(c, t, s, .3f, d, [&](float a, float u) { return Air{mix(700, 1100, u), .8f, .018f * smooth(0, .2f, u) * (.6f + rough(a, 60, seed)), mix(.4f, -.4f, u)}; });
    body(c, t + s, 172, {{1, 1, .13f}, {1.63f, .7f, .09f}, {3.1f, .4f, .05f}, {6.8f, .2f, .035f}}, .2f, d, -.35f, .0012f); hiss(c, t + s, .001f, .03f, .06f, 500, 3000, d, -.35f);        // and stop
  }
  return finish(c, -28 + hard(strength), .22f, .2f, 9000);
}
// a mirror camera: mirror up, curtain, curtain, mirror down. open = how long the shutter stays open
inline Clip shutter(float open = .06f, float strength = .6f, int seed = 0) {
  Dice d(seed, 16); Clip c = blank(open + .4f); float t = T0;
  auto clack = [&](float at, float f, float v) { body(c, at, f, {{1, 1, .06f}, {1.74f, .8f, .045f}, {2.9f, .5f, .03f}, {4.6f, .25f, .02f}}, .3f * v, d, 0, .0008f); ring(c, at, f * .42f, .07f, .35f * v, 0, .0015f); hiss(c, at, .0006f, .02f, .16f * v, 700, 4500, d); };
  auto curtain = [&](float at, float v) { hiss(c, at, .0015f, .018f, .13f * v, 1600, 6000, d, .1f); body(c, at, 1750, {{1, 1, .03f}, {1.6f, .6f, .022f}}, .09f * v, d, .1f); };
  clack(t, 400, .85f); curtain(t + .032f, 1); ring(c, t + .02f, 930, .09f, .025f, 0, .004f); t += .032f + open; curtain(t, .9f); clack(t + .024f, 335, 1); body(c, t + .05f, 1240, {{1, 1, .04f}, {1.5f, .5f, .03f}}, .05f, d);
  return finish(c, -27 + hard(strength), .18f, .08f, 7500);
}
// a big newspaper page is lifted, swings through the air and lands
inline Clip pageTurn(float seconds = .8f, float strength = .6f, int seed = 0) {
  Dice d(seed, 17); Clip c = blank(seconds + .25f); const float land = seconds * .8f;
  flow(c, T0, land, .5f, d, [&](float t, float u) { return Air{mix(1700, 3000, arc(u)), .5f, .13f * powf(arc(powf(u, .75f)), 1.4f) * (.25f + .7f * rough(t, 22, seed) + .4f * rough(t, 110, seed + 1)), mix(.5f, -.4f, u)}; });
  flow(c, T0 + seconds * .15f, land - seconds * .12f, .4f, d, [&](float, float u) { return Air{mix(280, 720, arc(u)), .8f, .13f * powf(arc(powf(u, 1.4f)), 2), mix(.4f, -.3f, u)}; });  // the air under it
  crackle(c, T0, land, 1500, 6500, d, [&](float u) { return V2{mix(110, 40, u), .22f * arc(powf(u, .7f))}; });
  hiss(c, land, .006f, .12f, .24f, 260, 2600, d, -.35f, .5f); ring(c, land, 105, .11f, .22f, -.3f, .006f); body(c, land, 180, {{1, .7f, .08f}, {1.8f, .4f, .05f}}, .2f, d, -.3f, .004f);
  return finish(c, -26 + hard(strength), .16f, .12f, 7000);
}
// lub-dub, heard through a chest: only lows, soft edges
inline Clip heartbeat(int beats = 2, float bpm = 64, float strength = .6f, int seed = 0) {
  Dice d(seed, 18); const float beat = 60 / std::max(bpm, 20.f), gap = .31f * sqrtf(beat); Clip c = blank(beat * beats + .3f);
  auto beatAt = [&](float t, float f, float len, float v) {
    ring(c, t, f, len, .8f * v, 0, .014f, 1.35f, .03f); ring(c, t, f * 1.83f, len * .7f, .42f * v, 0, .01f, 1.2f, .03f); ring(c, t, f * 2.9f, len * .5f, .2f * v, 0, .008f, 1.2f, .03f);
    hiss(c, t, .012f, len * .6f, .07f * v, 70, 330, d, 0, .1f);
  };
  for (int i = 0; i < beats; i++) { float t = T0 + i * beat + d.in(0, .008f), v = d.in(.94f, 1); beatAt(t, 51, .3f, v); beatAt(t + gap, 64, .2f, .62f * v); }
  return finish(c, -26 + hard(strength), .08f, .1f, 900, 26);
}
// plip: a tiny splash, then the bubble under the surface sings upwards
inline Clip waterDrop(float pitch = 1, float strength = .6f, int seed = 0) {
  Dice d(seed, 19); Clip c = blank(.5f); const float f = 980 * pitch * d.in(.92f, 1.08f), t = T0 + .012f;
  hiss(c, T0, .0006f, .008f, .045f, 1500, 5500, d); ring(c, t, f, .2f, .5f, 0, .003f, .6f, .035f); ring(c, t, f * 2.02f, .08f, .05f, 0, .003f, .6f, .035f);
  ring(c, t + d.in(.07f, .1f), f * 1.42f, .13f, .17f, .15f, .003f, .7f, .025f); ring(c, t, 240 * pitch, .06f, .12f, 0, .004f);
  return finish(c, -26 + hard(strength), .42f, .42f, 7000);
}
// wind in long slow gusts, wide
inline Clip wind(float seconds = 4, float strength = .6f, int seed = 0) {
  Dice d(seed, 20); Clip c = blank(seconds); auto gust = [&](float t) { return smooth(.22f, .8f, .68f * rough(t, .7f, seed + 1) + .32f * rough(t, 1.9f, seed + 2)); };
  flow(c, 0, seconds, .8f, d, [&](float t, float) { float g = gust(t); return Air{210 + 480 * g, 1.4f, .035f + .17f * g * g, .3f * sinf(t * .7f + seed)}; });
  flow(c, 0, seconds, .8f, d, [&](float t, float) { float g = gust(t - .15f); return Air{560 + 700 * g, 4, .008f + .06f * g * g, -.35f * sinf(t * .5f + seed)}; });
  flow(c, 0, seconds, .7f, d, [&](float t, float) { return Air{120, .8f, .03f + .05f * gust(t + .1f), 0}; });
  c = finish(c, -31 + hard(strength), 0, 0, 3500, 45); return c.fade(std::min(.8f, seconds * .25f), std::min(.9f, seconds * .25f));
}
// the quiet of a print shop. Lay it under a whole film: without it the gaps sound like a broken file
inline Clip roomTone(float seconds = 10, float strength = .6f, int seed = 0) {
  Dice d(seed, 21); Clip c = blank(seconds);
  flow(c, 0, seconds, .8f, d, [&](float t, float) { return Air{150, .5f, .09f + .02f * rough(t, .4f, seed), 0}; });
  flow(c, 0, seconds, .8f, d, [&](float t, float) { return Air{620, .45f, .022f + .008f * rough(t, .3f, seed + 1), 0}; });
  flow(c, 0, seconds, .9f, d, [&](float, float) { return Air{2800, .5f, .0045f, 0}; });
  c = finish(c, -47 + hard(strength), 0, 0, 6000, 45); return c.fade(std::min(.5f, seconds * .2f), std::min(.6f, seconds * .2f));
}
// it builds and builds, then stops dead at `seconds`: put your hit exactly there. root = midi note
inline Clip riser(float seconds = 2, float strength = .6f, int root = 45, int seed = 0) {
  Dice d(seed, 22); Clip c = blank(seconds), tone = c; const float cut = 1 - .035f / seconds;
  flow(c, 0, seconds, .5f, d, [&](float t, float u) { return Air{220 * powf(12, powf(u, 1.25f)), mix(.9f, 1.5f, u), .13f * (.03f + powf(u, 2.1f)) * (.8f + .4f * rough(t, 12, seed)), .4f * sinf(TAU * u * 1.5f)}; });
  int v = 0; for (float iv : {0.f, 7.f, 12.f, 19.f, 24.f}) for (float cents : {-6.f, 5.f}) {                     // open fifths climb one octave, slowly beating
    double ph = d.u(); const float f = midiHz(root + iv + cents / 100), p = (v++ & 1 ? 1 : -1) * d.in(.2f, .6f), a = (cents > 0 ? .022f : .045f) / (1 + iv * .05f);
    for (size_t i = 0; i < tone.l.size(); i++) { float u = i / (float)tone.l.size(), s = sinf((float)(ph - floor(ph)) * TAU), g = a * powf(u, 1.8f) * (s + .3f * s * s * s); ph += f * powf(2, u * u) / RATE; tone.l[i] += g * (1 - p); tone.r[i] += g * (1 + p); }
  }
  c.layer(tone, 0); for (size_t i = 0; i < c.l.size(); i++) { float g = 1 - smooth(cut, 1, i / (float)c.l.size()); c.l[i] *= g; c.r[i] *= g; }
  c = finish(c, -23 + hard(strength), .1f, .15f, 6500); return c.fade(std::min(.2f, seconds * .2f), .03f);
}
// a deep falling tone under a big moment. The upper tones are there so that phones hear it too
inline Clip subDrop(float seconds = 1.2f, float strength = .6f, float pitch = 1, int seed = 0) {
  Dice d(seed, 23); Clip c = blank(seconds + .1f); const float f = 36 * pitch, s = seconds * .17f, t60 = seconds * 1.25f;
  ring(c, T0, f, t60, .75f, 0, .006f, 3, s); ring(c, T0, f * 2, t60 * .75f, .3f, 0, .006f, 3, s); ring(c, T0, f * 3.01f, t60 * .5f, .12f, 0, .005f, 3, s); ring(c, T0, f * 4.02f, t60 * .4f, .05f, 0, .005f, 3, s);
  hiss(c, T0, .003f, .07f, .05f, 120, 900, d);
  c = finish(c, -20 + hard(strength), .08f, .2f, 3000, 24); return c.fade(.001f, std::min(.25f, seconds * .25f));
}
}  // namespace sfx

// ---------- a small trio for films without music: upright bass, brushes, and felt piano or vibraphone
namespace tune {
using namespace snd;
struct Note { float at; int midi; float len, vel; int who; };  // who: 0 bass, 1 piano, 2 vibraphone, 3 kick, 4 brush, 5 hat, 6 stick, 7 brush circle

// the chords: how far the root is above the key note, and the four upper notes above that root (the bass plays the root itself)
struct Chord { int root, up[4]; };
inline const Chord& chord(int mood, int bar) {
  static const Chord C[4][8] = {
      {{0, {3, 7, 10, 14}}, {5, {4, 9, 10, 14}}, {0, {3, 7, 10, 14}}, {5, {4, 9, 10, 14}}, {3, {4, 7, 11, 14}}, {10, {4, 7, 11, 14}}, {2, {3, 7, 10, 17}}, {7, {3, 7, 10, 14}}},  // curious: dorian, a question that floats
      {{0, {3, 7, 10, 14}}, {0, {3, 7, 10, 14}}, {8, {4, 7, 11, 14}}, {8, {4, 7, 11, 14}}, {5, {3, 7, 10, 14}}, {5, {3, 7, 10, 14}}, {7, {4, 7, 10, 13}}, {7, {4, 7, 10, 13}}},    // tense: minor, long steps, a sharp dominant
      {{0, {4, 7, 11, 14}}, {9, {3, 7, 10, 14}}, {2, {3, 7, 10, 14}}, {7, {4, 9, 10, 14}}, {4, {3, 7, 10, 17}}, {9, {3, 7, 10, 14}}, {2, {3, 7, 10, 14}}, {7, {4, 9, 10, 14}}},    // warm: major, 1 6 2 5, then 3 6 2 5
      {{0, {4, 7, 9, 14}}, {9, {3, 7, 10, 14}}, {2, {3, 7, 10, 14}}, {7, {4, 9, 10, 14}}, {0, {4, 7, 9, 14}}, {5, {4, 7, 9, 14}}, {2, {3, 7, 10, 14}}, {7, {4, 9, 10, 14}}}};      // playful: major sixths
  return C[mood & 3][bar & 7];
}
inline bool inKey(int mood, int bar, int step) {  // step = semitones above the key note
  static const int K[4] = {0x6AD, 0x5AD, 0xAB5, 0xAB5}; step = ((step % 12) + 12) % 12;                            // dorian, minor, major, major
  if ((mood & 3) == 1 && chord(1, bar).root == 7) { if (step == 11) return true; if (step == 10) return false; }  // over the dominant the 7th is raised
  return K[mood & 3] >> step & 1;
}
// voice leading: of all inversions take the one where the four fingers move least
inline void voicing(const Chord& c, int key, int (&v)[4], bool first) {
  int pc[4], best[4] = {}; float cost = 1e9f; for (int i = 0; i < 4; i++) pc[i] = (key + c.root + c.up[i]) % 12;
  std::sort(pc, pc + 4);
  for (int turn = 0; turn < 4; turn++) for (int oct = 4; oct < 7; oct++) {
    int t[4]; float e = 0; for (int i = 0; i < 4; i++) t[i] = pc[(turn + i) % 4] + 12 * (oct + (turn + i) / 4);
    for (int i = 0; i < 4; i++) e += first ? std::abs(t[i] - (56 + i * 4)) : std::abs(t[i] - v[i]);
    if (t[0] < 53) e += (53 - t[0]) * 3.f;          // lower would be mud, higher would fight the voice
    if (t[3] > 72) e += (t[3] - 72) * 3.f;
    if (t[3] - t[2] == 1) e += 6;                   // a half step on top sounds sour
    if (e < cost) { cost = e; std::copy(t, t + 4, best); }
  }
  std::copy(best, best + 4, v);
}

// write the music as notes. Times in seconds.
inline vector<Note> score(float bpm, int bars, int root, int mood, int seed) {
  Dice d(seed, 40 + mood); mood &= 3; vector<Note> out; const float beat = 60 / bpm, swing = mood == 0 ? .62f : mood == 1 ? .52f : mood == 2 ? .6f : .66f;
  auto when = [&](int bar, int eighth) { return (bar * 4 + eighth / 2 + (eighth & 1 ? swing : 0.f)) * beat; };  // jazz eighths: the second one comes late
  auto put = [&](int bar, int e, int midi, float len, float vel, int who) { out.push_back({when(bar, e) + .006f + (who < 3 ? d.in(0, .009f) : d.in(0, .003f)), midi, len * beat, vel * d.in(.86f, 1.06f), who}); };
  const int key = ((root % 12) + 12) % 12; int bass = 33, hand[4] = {}, last = 74;
  const int feel = (int)(d.u() * 2.99f), shape = (int)(d.u() * 3.99f);
  for (int b = 0; b < bars; b++) {
    const Chord &c = chord(mood, b), &nx = chord(mood, (b + 1) % bars);
    auto low = [&](int step, int nearTo) { int p = (key + step) % 12 + 24; while (p < 28 || (std::abs(p + 12 - nearTo) < std::abs(p - nearTo) && p + 12 <= 43)) p += 12; return p; };
    // ---- bass
    const int r = low(c.root, bass), rn = low(nx.root, r), third = r + c.up[0] % 12, fifth = r + 7 <= 45 ? r + 7 : r - 5; int step = r;
    { bool above = d.u() < .5f; int cand[2] = {0, 0}; for (int s = 1; s < 4 && !(cand[0] && cand[1]); s++) { if (!cand[0] && inKey(mood, b, rn - s - key)) cand[0] = rn - s; if (!cand[1] && inKey(mood, b, rn + s - key)) cand[1] = rn + s; } step = cand[above]; if (step < 28 || step == r) step = cand[!above]; if (step == r) step = fifth; }  // a neighbour that leads to the next root
    if (mood == 0) { put(b, 0, r, 1.4f, .9f, 0); put(b, 3, fifth, .55f, .6f, 0); put(b, 6, step, .9f, .7f, 0); }
    if (mood == 1) { put(b, 0, r, .7f, .9f, 0); put(b, 3, r, .45f, .6f, 0); put(b, 6, b & 1 ? step : fifth, .5f, .68f, 0); }
    if (mood == 2) { put(b, 0, r, 1.8f, .85f, 0); put(b, 4, fifth, 1.4f, .7f, 0); if (b & 1) put(b, 7, step, .4f, .5f, 0); }
    if (mood == 3) { put(b, 0, r, .85f, .85f, 0); put(b, 2, third, .8f, .7f, 0); put(b, 4, fifth, .85f, .78f, 0); put(b, 6, step, .75f, .7f, 0); }
    bass = r;
    // ---- chords: short stabs with air around them
    voicing(c, key, hand, b == 0); const int who = mood == 2 ? 2 : 1;
    auto stab = [&](int e, float len, float vel, int from = 0) { for (int i = from; i < 4; i++) { put(b, e, hand[i], len, vel * (i == 3 ? 1 : .8f), who); if (mood == 2) out.back().at += i * .014f; } };
    if (mood == 0) { if (feel == 0) { stab(0, .5f, .5f); stab(3, .7f, .62f); } else if (feel == 1) { stab(3, .8f, .6f); if (b & 1) stab(6, .4f, .4f); } else { stab(b & 1 ? 2 : 3, .8f, .6f); stab(5, .35f, .38f); } }
    if (mood == 1) { for (int e : {0, 2, 3, 5, 6}) stab(e, .3f, e == 0 ? .5f : .36f, 2); if (!(b & 1)) stab(0, 2.6f, .3f); }
    if (mood == 2) { stab(0, 2.6f, .46f); if (b % 2 == feel % 2) stab(5, 1.2f, .34f, 1); }
    if (mood == 3) { stab(2, .35f, .52f); stab(6, .35f, .5f); if (b & 1) stab(5, .3f, .4f, 1); }
    // ---- a small tune on top, every second bar, made only of chord notes: the same shape asks (ends high) and then answers (ends low)
    static const int R[4][4] = {{2, 3, 5, -1}, {1, 3, 4, 6}, {2, 5, 6, -1}, {0, 3, 6, -1}}, S[4][4] = {{0, 3, 5, 2}, {5, 3, 0, 2}, {0, 5, 3, 0}, {4, 2, 4, 7}};
    const bool play = mood == 1 ? b % 4 == 3 : b % 2 == 1; const int line = (shape + (b % 8 == 7 ? 1 : 0)) & 3;
    if (play) for (int k = 0; k < 4; k++) if (R[line][k] >= 0) {
      const int want = 72 + S[shape][k] - (b % 4 == 3 && k > 1 ? 5 : 0); int p = want, dist = 99;
      for (int q = 67; q < 84; q++) for (int i = 0; i < 4; i++) if ((q - key - c.root - c.up[i]) % 12 == 0) { int e = std::abs(q - want) + (q == last ? 2 : 0); if (e < dist) dist = e, p = q; }
      put(b, R[line][k], p, mood == 3 ? .8f : 1.6f, (mood == 1 ? .3f : .42f) * (k ? .85f : 1), mood == 2 ? 1 : 2); last = p;
    }
    // ---- drums, played with brushes
    if (mood == 0) { put(b, 0, 0, 1, .7f, 3); put(b, 5, 0, 1, .4f, 3); }
    if (mood == 1) { put(b, 0, 0, 1, .75f, 3); put(b, 4, 0, 1, .5f, 3); }
    if (mood == 2) { put(b, 0, 0, 1, .55f, 3); put(b, 4, 0, 1, .4f, 3); }
    if (mood == 3) for (int e = 0; e < 8; e += 2) put(b, e, 0, 1, e ? .32f : .6f, 3);
    if (mood != 1) for (int e : {2, 6}) put(b, e, 0, 1, mood == 2 ? .4f : .58f, mood == 3 && e == 6 ? 6 : 4);
    if (mood != 1) for (int e : {0, 4}) put(b, e, 0, 1.9f, mood == 2 ? .8f : .6f, 7);
    if (mood == 1) for (int e = 0; e < 8; e++) put(b, e, 0, 1, e % 4 == 0 ? .75f : e & 1 ? .42f : .55f, e & 1 ? 5 : 6); else for (int e : {0, 2, 3, 4, 6, 7}) put(b, e, 0, 1, (e & 1 ? .34f : e & 2 ? .6f : .42f) * (mood == 2 ? .7f : 1), 5);
  }
  return out;
}
// ---- the instruments
inline void pluck(Clip& c, const Note& n, Dice& d) {  // upright bass: a thick string plucked a quarter from its end, over a big wooden box
  const float f = midiHz((float)n.midi);
  for (int h = 1; h < 11; h++) ring(c, n.at, f * h * sqrtf(1 + .00015f * h * h), 2.3f / (1 + .6f * (h - 1)), .25f * n.vel * sinf(PI * h * .23f) / powf((float)h, .6f) * expf(-.13f * h * (1.7f - n.vel)), 0, .0035f, 1.014f, .035f, n.len, .13f);
  hiss(c, n.at, .002f, .05f, .035f * n.vel, 90, 420, d, 0, .1f); hiss(c, n.at, .0015f, .018f, .022f * n.vel, 600, 2200, d, 0, .1f);  // the box and the fingertip
}
inline void felt(Clip& c, const Note& n, Dice& d) {  // piano with a strip of felt on the strings
  const float f = midiHz((float)n.midi), pan = clamp((n.midi - 66) / 28.f, -.5f, .5f), t = 2.6f * powf(2, (60 - n.midi) / 20.f);
  for (int h = 1; h < 8; h++) for (float s : {.9996f, 1.0005f}) ring(c, n.at, f * h * s * sqrtf(1 + .0004f * h * h), t / (1 + .5f * (h - 1)), .11f * n.vel * powf((float)h, -1.2f) * expf(-.42f * (h - 1) * (1.35f - n.vel)), pan, .0045f, 1, .02f, n.len, .16f);
  hiss(c, n.at, .002f, .035f, .012f * n.vel, 180, 900, d, pan, .2f);
}
inline void vibe(Clip& c, const Note& n, Dice& d) {  // vibraphone: metal bars tuned to 1, 4 and 10, soft mallets
  const float f = midiHz((float)n.midi), pan = clamp((n.midi - 68) / 24.f, -.55f, .55f);
  ring(c, n.at, f, 3, .15f * n.vel, pan, .003f, 1, .02f, n.len, .5f); ring(c, n.at, f * 3.99f, .8f, .026f * n.vel, pan, .002f, 1, .02f, n.len, .3f); ring(c, n.at, f * 9.8f, .13f, .006f * n.vel, pan, .001f);
  hiss(c, n.at, .0015f, .014f, .006f * n.vel, 400, 1800, d, pan);
}

// bars of music that loop without a seam: what still rings after the last bar is laid over the first.
// bpm 70..130, bars 4 or 8 (or more), root = midi note of the key (38 = D), mood 0 curious, 1 tense, 2 warm, 3 playful
inline Clip groove(float bpm = 92, int bars = 8, int root = 38, int mood = 0, int seed = 1) {
  bpm = clamp(bpm, 50, 180); bars = std::max(bars, 1); mood &= 3; Dice d(seed, 60);
  const float len = bars * 240 / bpm; Clip low = blank(len + 3), keys = low, vib = low, drum = low;
  for (const Note& n : score(bpm, bars, root, mood, seed)) switch (n.who) {
    case 0: pluck(low, n, d); break;
    case 1: felt(keys, n, d); break;
    case 2: vibe(vib, n, d); break;
    case 3: ring(low, n.at, 52, .2f, .2f * n.vel, 0, .004f, 1.7f, .018f); hiss(low, n.at, .003f, .03f, .02f * n.vel, 150, 900, d); break;                                                   // soft kick
    case 4: hiss(drum, n.at, .003f, .17f, .22f * n.vel, 900, 5200, d, -.12f, .6f); body(drum, n.at, 205, {{1, 1, .09f}, {1.6f, .6f, .07f}}, .06f * n.vel, d, -.12f, .002f); break;      // brush tap
    case 5: hiss(drum, n.at, .0015f, .08f, .14f * n.vel, 3800, 9000, d, .28f, .5f); break;                                                                                                  // brushed hat
    case 6: body(drum, n.at, 980, {{1, 1, .045f}, {1.52f, .5f, .03f}, {2.4f, .2f, .02f}}, .16f * n.vel, d, -.25f, .0008f); body(drum, n.at, 330, {{1, 1, .04f}}, .06f * n.vel, d, -.25f, .001f); break;  // stick on the rim
    default: flow(drum, n.at, n.len, .5f, d, [&](float, float u) { return Air{mix(1500, 2300, arc(u)), .7f, .02f * n.vel * powf(arc(u), 1.5f), mix(-.35f, .1f, u)}; });                 // brush drawn in a circle
  }
  const float trem = roundf(4.6f * len) / len;                                                                    // the vibraphone's slow fan. It fits the loop a whole number of times
  for (size_t i = 0; i < vib.l.size(); i++) { float s = .16f * sinf(TAU * fmodf(trem * i / RATE, 1)); vib.l[i] *= 1 + s; vib.r[i] *= 1 - s; }
  keys.layer(vib, 0).layer(drum, 0).reverb(.38f, .3f); low.reverb(.12f, .1f);
  Clip all = blank(len + 5); all.layer(low, 0).layer(keys, 0).highpass(36).bell(2200, -3).lowpass(7500);
  const size_t n = (size_t)lroundf(len * RATE); for (size_t i = n; i < all.l.size(); i++) { all.l[i % n] += all.l[i]; all.r[i % n] += all.r[i]; }
  all.l.resize(n); all.r.resize(n); return all.level(-24).fade(.004f, .004f);
}
// slow held chords, for a quiet or serious part. No beat, so it can start and stop anywhere
inline Clip pad(float seconds = 12, int root = 38, int mood = 2) {
  mood &= 3; Dice d(root, 80 + mood); Clip c = blank(seconds); const int key = ((root % 12) + 12) % 12, n = std::max(1, (int)lroundf(seconds / 6)); const float each = seconds / n; int hand[4] = {};
  static const int bar[4][4] = {{0, 1, 4, 7}, {0, 2, 4, 6}, {0, 1, 2, 3}, {0, 5, 2, 3}};
  for (int k = 0; k < n; k++) {
    const Chord& ch = chord(mood, k == n - 1 && n > 1 ? 0 : bar[mood][k & 3]); voicing(ch, key, hand, k == 0);           // it ends at home
    for (int v = -1; v < 4; v++) {
      const int m = v < 0 ? (key + ch.root) % 12 + 36 : hand[v]; const float f = midiHz((float)m), rise = std::min(each * .45f, 2.4f);
      for (float cents : {-5.f, 0.f, 6.f}) for (int h = 1; h < 5; h++) {
        const float bent = f * h * powf(2, (cents + d.n()) / 1200);
        ring(c, k * each, bent, 60, (v < 0 ? .1f : .05f) / powf((float)h, v < 0 ? 1.5f : 2.1f), cents * .09f, rise * d.in(.8f, 1.1f), 1, .02f, each * .95f, 3.2f);
      }
    }
  }
  flow(c, 0, seconds, .8f, d, [&](float t, float) { return Air{900, .6f, .006f + .006f * rough(t, .4f, root), 0}; });  // breath
  c.highpass(45).lowpass(1800).reverb(.6f, .35f); c.l.resize((size_t)(seconds * RATE)); c.r.resize(c.l.size());
  return c.level(-28).fade(std::min(1.5f, seconds * .25f), std::min(2.f, seconds * .3f));
}
}  // namespace tune

// ---------- read any audio file (mp3, wav, m4a, the sound of a video). ffmpeg does the work and hands the samples over directly: no temporary file
inline Clip load(const string& path) {
  Clip c; string q;
#ifdef _WIN32
  q = "\"" + path + "\"";
#else
  q = "'"; for (char ch : path) { if (ch == '\'') q += "'\\''"; else q += ch; } q += "'";
#endif
  const string cmd = "ffmpeg -nostdin -v error -i " + q + " -vn -f f32le -acodec pcm_f32le -ac 2 -ar " + std::to_string(RATE) + " -";
#ifdef _WIN32
  FILE* f = _popen(cmd.c_str(), "rb");
#else
  FILE* f = popen(cmd.c_str(), "r");
#endif
  if (f) {
    vector<float> b(1 << 16); size_t have = 0, got;                                              // a pipe may break anywhere, also inside a sample
    while ((got = fread((char*)b.data() + have, 1, b.size() * 4 - have, f)) > 0) {
      have += got; const size_t n = have / 8; for (size_t i = 0; i < n; i++) { c.l.push_back(b[2 * i]); c.r.push_back(b[2 * i + 1]); }
      memmove(b.data(), (char*)b.data() + n * 8, have - n * 8); have -= n * 8;
    }
#ifdef _WIN32
    _pclose(f);
#else
    pclose(f);
#endif
  }
  if (c.l.empty()) fprintf(stderr, "sound: could not read \"%s\". Is the name right, and does the command ffmpeg work in this window?\n", path.c_str());
  return c;
}

// ---------- the mixing desk
struct Mix {
  float duckEffects = .45f, duckMusic = .28f;       // what is left of effects and music while the voice speaks
  float attack = .04f, release = .35f, hold = .25f;  // seconds: down just before a word, up after it, and stay down between words
  int bits = 24;                                     // 24 or 16
  explicit Mix(float seconds) : n((size_t)std::max(1L, lroundf(seconds * RATE))) {}
  void add(const Clip& c, float at, float gain = 1, float pan = 0) { put(fx, c, at, gain, pan); }
  void music(const Clip& c, float at, float gain = 1) { put(mu, c, at, gain, 0); }
  void voice(const Clip& c, float at, float gain = 1) { put(vo, c, at, gain, 0); }

  bool save(const string& wav) {
    using namespace snd; const size_t B = RATE / 1000, nb = (n + B - 1) / B; const float top = .891f;  // work in steps of 1 ms. top = -1 dBFS
    // 1. where does the voice speak? Louder than 24 dB under its own normal level counts as speech
    vector<float> talk(nb, 0.f), slow(nb, 0.f); vector<char> on(nb, 0);
    if (!vo.l.empty()) {
      for (size_t i = 0; i < n; i++) talk[i / B] += (vo.l[i] * vo.l[i] + vo.r[i] * vo.r[i]) / (2 * B);
      double s = 0; for (size_t b = 0; b < nb + 10; b++) { if (b < nb) s += talk[b]; if (b >= 20 && b - 20 < nb) s -= talk[b - 20]; if (b >= 10) slow[b - 10] = (float)std::max(s, 0.) / 20; }
      const float line = std::max(powf(loudPart(slow) * undB(-24), 2), 1e-6f); for (size_t b = 0; b < nb; b++) on[b] = slow[b] > line;
    }
    // 2. the hand on the fader: down before the word begins, so nothing covers its first letter
    vector<float> duck(nb + 1, 0.f); const long early = (long)(attack * 1000), late = (long)(hold * 1000); long until = -1; float x = 0;
    for (long b = 0; b < (long)nb; b++) {
      if (b == 0) for (long j = 0; j < std::min(early, (long)nb); j++) if (on[(size_t)j]) until = std::max(until, j + late);
      if (b + early < (long)nb && on[(size_t)(b + early)]) until = b + early + late;
      x = clamp(x + (b <= until ? 1 / std::max(attack * 1000, 1.f) : -1 / std::max(release * 1000, 1.f))); duck[(size_t)b] = x * x * (3 - 2 * x);
    }
    duck[nb] = duck[nb - 1];
    auto mixAt = [&](size_t i, float* e, float* m, float* v) {
      const size_t b = i / B; const float k = mix(duck[b], duck[b + 1], (i % B) / (float)B), ge = 1 - (1 - duckEffects) * k, gm = 1 - (1 - duckMusic) * k;
      const float edge = std::min(1.f, std::min(i / (.003f * RATE), (n - 1 - i) / (.012f * RATE)));   // the film itself starts and ends without a click
      e[0] = fx.l.empty() ? 0 : fx.l[i] * ge * edge; e[1] = fx.l.empty() ? 0 : fx.r[i] * ge * edge; m[0] = mu.l.empty() ? 0 : mu.l[i] * gm * edge; m[1] = mu.l.empty() ? 0 : mu.r[i] * gm * edge;
      v[0] = vo.l.empty() ? 0 : vo.l[i] * edge; v[1] = vo.l.empty() ? 0 : vo.r[i] * edge;
    };
    // 3. measure
    const size_t W = 100, nw = (nb + W - 1) / W; vector<float> pk(nb, 0.f), pe(nw, 0.f), pm(nw, 0.f), pv(nw, 0.f), said(nw, 0.f); float peak = 0, e[2], m[2], v[2];
    for (size_t i = 0; i < n; i++) {
      mixAt(i, e, m, v); const size_t b = i / B, w = b / W; const float q = 1.f / (2 * B * W);
      for (int s = 0; s < 2; s++) { pk[b] = std::max(pk[b], fabsf(e[s] + m[s] + v[s])); pe[w] += e[s] * e[s] * q; pm[w] += m[s] * m[s] * q; pv[w] += v[s] * v[s] * q; }
    }
    for (size_t b = 0; b < nb; b++) { peak = std::max(peak, pk[b]); said[b / W] += on[b] / (float)W; }
    // 4. only if it is too loud: a limiter takes up to 3 dB off single peaks, and if that is not enough everything is turned down
    const float all = peak > top * 1.41f ? top * 1.41f / peak : 1; const long R = 25; vector<float> lim(nb + 1, 1.f);
    if (peak * all > top) {
      vector<float> lo(nb, 1.f); for (long b = 0; b < (long)nb; b++) for (long j = std::max(0L, b - R - 1); j <= std::min((long)nb - 1, b + R + 1); j++) lo[(size_t)b] = std::min(lo[(size_t)b], std::min(1.f, top / std::max(pk[(size_t)j] * all, 1e-9f)));
      for (long b = 0; b < (long)nb; b++) { float s = 0; for (long j = b - R; j <= b + R; j++) s += lo[(size_t)std::min(std::max(j, 0L), (long)nb - 1)]; lim[(size_t)b] = s / (2 * R + 1); }
      lim[nb] = lim[nb - 1];
    }
    // 5. write
    FILE* f = fopen(wav.c_str(), "wb"); if (!f) { fprintf(stderr, "sound: cannot write %s\n", wav.c_str()); return false; }
    const int by = bits == 16 ? 2 : 3; const uint32_t data = (uint32_t)(n * 2 * by); vector<unsigned char> o; bool ok = true; float out = 0; Dice d(1, 99);
    auto u32 = [&](uint32_t z, int c = 4) { for (int i = 0; i < c; i++) o.push_back((unsigned char)(z >> 8 * i)); }; auto str = [&](const char* s) { while (*s) o.push_back((unsigned char)*s++); };
    str("RIFF"); u32(36 + data); str("WAVEfmt "); u32(16); u32(1, 2); u32(2, 2); u32(RATE); u32(RATE * 2 * by); u32(2 * by, 2); u32(8 * by, 2); str("data"); u32(data);
    for (size_t i = 0; i < n; i++) {
      mixAt(i, e, m, v); const size_t b = i / B; const float g = all * mix(lim[b], lim[b + 1], (i % B) / (float)B), full = by == 2 ? 32767.f : 8388607.f;
      for (int s = 0; s < 2; s++) {
        const float y = clamp((e[s] + m[s] + v[s]) * g, -.999f, .999f); out = std::max(out, fabsf(y));
        u32((uint32_t)(int32_t)lroundf(y * full + (by == 2 && i > 0 && i + 1 < n ? d.u() - d.u() : 0)), by);          // 16 bit gets a grain of noise, that hides the steps
      }
      if (o.size() > 1 << 18 || i + 1 == n) { ok = ok && fwrite(o.data(), 1, o.size(), f) == o.size(); o.clear(); }
    }
    ok = fclose(f) == 0 && ok; if (!ok) { fprintf(stderr, "sound: writing %s failed. Is the disk full?\n", wav.c_str()); return false; }
    // 6. tell the user
    printf("sound: %s  %.2f s  peak %.1f dBFS", wav.c_str(), n / (float)RATE, dB(out)); if (all < 1) printf("  (it was too loud: all of it turned down %.1f dB)", -dB(all)); else if (peak > top) printf("  (single peaks limited)"); printf("\n");
    const float V = loudPart(pv) * all;
    if (V > 0) { size_t s = 0; for (char c : on) s += c != 0; printf("  voice    %6.1f dB RMS, speaks %.0f %% of the time\n", dB(V), 100.f * s / nb); }
    auto tell = [&](const char* name, const vector<float>& p, float need, const char* fix) {
      const float A = loudPart(p) * all; if (A <= 0) return;
      printf("  %-8s %6.1f dB RMS", name, dB(A)); vector<float> under; size_t worst = 0; float hot = 0;                    // the fair test: only the moments when the voice speaks
      for (size_t w = 0; w < nw; w++) if (said[w] > .5f) { under.push_back(p[w]); if (p[w] > hot) hot = p[w], worst = w; }
      const float U = loudPart(under) * all; if (V > 0 && U > 0) { const float gap = dB(V) - dB(U); printf(", under the voice by %.1f dB (closest %.1f dB at %.1f s)  %s", gap, dB(V) - dB(sqrtf(hot) * all), worst * .1f, gap >= need ? "ok" : fix); }
      printf("\n");
    };
    tell("effects", pe, 8, "TOO LOUD: use lower gains or a smaller duckEffects"); tell("music", pm, 10, "TOO LOUD: use a lower gain or a smaller duckMusic");
    return true;
  }

 private:
  size_t n; Clip fx, mu, vo;
  void put(Clip& bus, const Clip& c, float at, float gain, float pan) { if (bus.l.empty()) { bus.l.assign(n, 0.f); bus.r.assign(n, 0.f); } bus.layer(c, at, gain, pan); }
};
}  // namespace ht
