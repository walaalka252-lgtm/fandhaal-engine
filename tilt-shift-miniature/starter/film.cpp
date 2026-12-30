// A test film with a plain red delivery van in a small town. It shows the main calls of the style, one idea per shot.
// Read it to learn the calls, then write your own film.cpp. Do not reuse the van, its way or these shots in a user's film.
#include "film.hpp"
using namespace ht; using namespace ht::town;

static const V RED = hex("#E5261F");                       // the hero owns this colour. Everything else takes its colours from Palette(RED)
struct Town { Grid grid; Site site; Traffic cars; Crowd people; int van = 0; };
static const Town& theTown() {                             // built and driven once, used in every picture
  static const Town town_ = [] {
    Town t; t.grid.hero = RED; t.grid.parks = {7}; t.grid.squares = {8}; t.site = t.grid.build();                       // streets, houses, trees, lamps. Real metres
    t.site.put(t.site.kind(model::tower(26), model::building(hex("#D8A24A"), {.16f, .28f, .27f})), at(t.grid.block(3, 1) + V{0, .16f, 0}));   // something on the empty square
    const int red = t.cars.kind(model::car(2), gloss(RED)); t.van = t.cars.car(t.cars.lane(t.grid.way({{6, 3}, {3, 3}, {3, 1}, {-1, 1}})), .30f, red);   // the hero first: its way over the crossings, where it starts (0..1)
    t.grid.drive(t.cars, 8); t.cars.run(14);               // other cars on all streets. run(): works out 14 seconds of traffic, with distance and red lights
    t.people.pal = Palette(RED); t.grid.people(t.people, 14); return t;
  }(); return town_;
}

int main(int argc, char** argv) {
  Film film("Test film", 1920, 1080, 24); film.look = look(); film.captionFont = font("BarlowSemiCondensed-SemiBold.ttf");
  static Font label(font("BarlowSemiCondensed-SemiBold.ttf"));

  // 1. The whole place from high up, the van is somewhere in it
  film.shot("the town", 5, [=](Frame& f, float t, float u) {
    const Town& w = theTown(); light(f, When::Day); w.site.show(f); w.cars.show(f, t); w.people.show(f, t);
    const V van = w.cars.place(w.van, t) + V{0, 1.2f, 0}; f.cam = high(mix(w.cars.place(w.van, 2.5f), V{0, 0, 0}, .45f), 235, 12 + 6 * slow(u), 44, 85);      // point, distance, yaw, pitch, lens
    sharpAt(f, van); hero(f, van, RED, 4.9f, "van");                                                                     // the thin sharp band lies on the hero
  });
  // 2. Follow the hero: the camera comes after it softly, the band stays exactly on it
  film.shot("follow", 5, [=](Frame& f, float t, float u) {
    const Town& w = theTown(); const float T = t + 5; light(f, When::Day); w.site.show(f); w.cars.show(f, T); w.people.show(f, T);
    auto way = [&](float x) { return w.cars.place(w.van, clamp(x, 0, 13)); }; const V van = way(T) + V{0, 1.2f, 0};
    f.cam = high(smoothAt(way, T), 135, 20 - 6 * slow(u), 42, 85); sharpAt(f, van); hero(f, van, RED, 4.9f, "van");
    V2 p = f.page(van + V{0, 3, 0}); TextStyle st; st.size = 40; st.align = Align::Center; f.label(label, "Stop 4 of 12", p.x, p.y - 60, st, {.02f, .02f, .025f}, {1, 1, 1}, .5f, part(t, .8f, .5f) * (1 - part(t, 3.6f, .4f)));
  });

  film.caption(.5f, 3.4f, "Twelve parcels, one morning.");
  film.caption(5.6f, 8.8f, "Every red light costs forty seconds.");
#ifdef HT_SOUND
  film.sound = [&](Mix& m) { m.add(sfx::roomTone(film.seconds()), 0); m.add(sfx::wind(film.seconds(), .3f), 0, .5f); m.music(tune::groove(96, 6, 43, 3).loop(film.seconds()), 0); m.add(sfx::pop(1.2f), film.start("follow") + .8f, .8f); };
#endif
  film.preview = {2, 6.5f, 9};
  return film.run(argc, argv);
}
