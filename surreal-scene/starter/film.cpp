// A test film with two plain chairs. It shows the main calls of this style, nothing more.
// Read it to learn the calls, then write your own film.cpp. Do not reuse this room or this idea in a user's film.
#include "style.hpp"
using namespace ht;

// The ordinary place, in one function, so that every shot uses the same set
static void livingRoom(Frame& f) {
  static const Mesh chair = prop::chair(), table = prop::table(), cup = prop::cup();        // static: built once. Ordinary things in real size
  mood(f, Mood::Indoors, -75);                                                              // sky, air and look for one time of day. Sun from the left, through the window
  place::Room r; r.wall = {.55f, .58f, .54f}; place::room(f, r);                            // change the plan of a place before you build it
  f.add(table, at(-1.0f, 0, -.7f)); f.add(cup, at(-.8f, .74f, -.6f).turn(40));
  f.add(chair, at(.75f, 0, .1f).turn(-35));                                                 // the normal thing that people look at first
}

int main(int argc, char** argv) {
  Film film("Test room", 1920, 1080, 24);

  // Hold for 3 seconds, pull back for 6, then rest. The impossible thing hangs above the frame until the camera is far enough away
  static const Reveal cam = Reveal::back(Cam::look({.95f, .95f, 2.05f}, {.72f, .42f, .1f}, 50, 4), Cam::look({.35f, 1.35f, 5.0f}, {.05f, 1.28f, -1}, 25, 8), 3, 6);
  static const V high{.75f, 2.65f, .1f};                                                    // the place on the ceiling above the chair
  static const float when = cam.sees(high - V{.2f, .86f, .2f}, high + V{.2f, 0, .2f});      // the second in which the camera sees it for the first time

  film.shot("room", 13, [=](Frame& f, float t, float) {
    livingRoom(f);
    f.wrong("second chair", when, [&] {                                                     // the ONE impossible thing. `check` watches everything that is added in here
      static const Mesh chair = prop::chair();
      f.add(chair, ceiling(high.x, high.y, high.z, -35));                                   // same chair, same light, same wood: only the place is wrong
    });
    f.cam = cam.at(t); f.subject({.75f, .45f, .1f}, "chair");
  });

  // The narration, if there is one, lies in the captions file. No words in the picture: film.captionFont stays empty
  film.caption(.8f, 3.2f, "Nobody has moved in this room since Sunday."); film.caption(10.2f, 12.4f, "Almost nobody.");
#ifdef HT_SOUND
  film.sound = [&](Mix& m) { m.add(hush::hum(13), 0); m.add(hush::clock(8.6f), 0, .8f); m.add(hush::drone(7, 31), 6); };   // the clock stops when the camera arrives
#endif
  film.preview = {1.5f, 6.2f, 11.5f};
  return film.run(argc, argv);
}
