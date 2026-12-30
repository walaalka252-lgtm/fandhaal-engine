// A test film with a plain suitcase that nobody collects. It shows the main calls of the style, one idea per shot.
// Read it to learn the calls, then write your own film.cpp. Do not reuse the suitcase, the car or these shots in a user's film.
#include "film.hpp"
using namespace ht;

// The things of a set in one function, so several shots use the same frozen world. Real metres on the table, the models are at 1:32
static void board(Frame& f) {
  using namespace mini; stage(f);                                                                  // table and dark room, the table top is y = 0
  static const Chart chart = [] { Chart c; c.seed = 7; c.w = .74f; c.d = .52f; c.sea = -.16f; c.roads = {{{-.34f, .06f}, {-.10f, .02f}, {.12f, .05f}, {.35f, -.08f}}}; return c; }();   // an invented map
  static const Mesh sheet = sheetOf(chart.w, chart.d, 2); static const Mat map = chart.mat(); f.add(sheet, map, at(0, 0, 0).turn(-4));
  static const Mesh car = toy(model::car(1)), box = toy(model::crate(.7f)), man = [] { Figure a(Pose::Carry); a.person.hat = parts::Hat::Fedora; a.person.top = parts::Top::Coat; return a.mesh(); }(), guard = [] { Figure a(Pose::Read, 2); a.cap = Cap::Peaked; return a.mesh(); }();   // static: built once
  Colours c; c.coat = {.16f, .10f, .055f}; c.hat = {.10f, .06f, .035f}; c.wood = {.42f, .05f, .03f};
  f.add(car, toyPaint({.06f, .13f, .15f}), at(.085f, .0008f, -.045f).turn(-62)); f.add(man, paintedFigure(c), at(-.02f, .0008f, .025f).turn(35)); f.add(guard, castFigure(pewter()), at(.055f, .0008f, .040f).turn(-40)); f.add(box, toyPaint({.2f, .15f, .1f}, {.30f, .19f, .10f}), at(-.085f, .0008f, -.05f).turn(20));
  static const V a{-.15f, .0008f, -.06f}, b{.17f, .0008f, -.11f}; static const Mesh needle = pin(), red = thread(pinTop(a), pinTop(b)); f.add(needle, pinMats(), at(a)); f.add(needle, pinMats(), at(b)); f.add(red, mat::fabric({.45f, .02f, .015f}, 6000));
}

int main(int argc, char** argv) {
  Film film("Test film", 1920, 1080, 24); film.look = mini::look(); film.captionFont = font("BarlowSemiCondensed-SemiBold.ttf");
  static Font mono(font("CourierPrime-Bold.ttf"));

  // 1. Wide: where are we? One warm lamp, slow push in, place and date
  film.shot("wide", 5, [=](Frame& f, float t, float u) {
    using namespace mini; board(f); light(f, Light::OneLamp, {0, .02f, 0}); farLights(f);
    f.cam = push({.01f, .020f, 0}, 16, 24, .72f, .62f, u, 85, 5.6f); f.cam.roll = dutch(0, 3, u); f.subject({-.02f, .03f, .025f}, "man");      // from .72 m to .62 m away, 85 mm, f 5.6
    dateline(f, mono, "A SMALL STATION", "tuesday, 6:40", t);
  });
  // 2. Closer: a macro lens, the focus goes from one to the other
  film.shot("closer", 4, [=](Frame& f, float t, float u) {
    using namespace mini; board(f); light(f, Light::OneLamp, {0, .02f, 0}); farLights(f);
    f.cam = slide({.02f, .034f, .03f}, -8, 9, .30f, .03f, u, 90, 7.1f); f.cam.focusOn(rack({-.02f, .045f, .028f}, {.055f, .045f, .042f}, t, 1.2f)); f.cam.roll = dutch(3, 5, u);
  });
  // 3. The table where it was decided: things in real size next to the small world
  film.shot("the desk", 5, [=](Frame& f, float, float u) {
    using namespace mini; stage(f); static const Mat page = [] { Font bold(font("CourierPrime-Bold.ttf")), regular(font("CourierPrime-Regular.ttf")); Page p(1050, 1480, {.62f, .55f, .43f}); p.text(bold, "LOST PROPERTY", 110, 170, 60).line({{110, 210}, {940, 210}}, 4, {.05f, .05f, .05f}); p.text(regular, "One suitcase, red.\nNot collected.", 110, 340, 46).scribble(560, 900, 330, 120, 4); return written(p.done(), .148f, .21f); }();
    static const Mesh sheet = sheetOf(.148f, .21f, 0, .004f, 3), phone = telephone(), nib = pen(), gone = emptyBase(); f.add(sheet, page, at(0, 0, 0).turn(-10)); f.add(phone, telephoneMats(), at(-.21f, 0, -.10f).turn(30)); f.add(nib, {mat::plastic({.012f, .012f, .014f}, .1f), mat::gold()}, at(.050f, .001f, .045f).turn(40)); f.add(gone, castFigure(pewter()), at(.10f, 0, -.055f).turn(12));
    light(f, Light::Night, {0, 0, 0}); farLights(f, 5); const V from{.10f, .004f, -.055f}, to{0, .004f, .02f}; f.cam = rise(from, to, 12, 22, 40, .34f, .56f, u, 75, 4.5f); f.subject(mix(from, to, slow(u)), "desk");
  }, Join::Dissolve, .6f);

  film.caption(1.6f, 4.6f, "Every morning, one case is left over.");
  film.caption(5.4f, 8.6f, "The guard writes it down.");
  film.caption(10.2f, 13.4f, "Nobody asks who sent him away.");
#ifdef HT_SOUND
  film.sound = [&](Mix& m) { m.add(sfx::roomTone(film.seconds()), 0); m.music(tune::pad(film.seconds(), 36, 1), 0); m.add(sfx::typeLine(15, .8f), .5f, .6f); m.add(sfx::pencil(1.2f), film.start("closer") + 1.4f, .6f); m.add(sfx::subDrop(), film.start("the desk") + .3f, .7f); };
#endif
  film.preview = {2.5f, 7.5f, 13};
  return film.run(argc, argv);
}
