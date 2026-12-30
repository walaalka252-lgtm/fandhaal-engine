# Engine: every call you need

Header-only C++17 in `engine/`. It follows light like a real camera does (path tracing on the processor), so shadows, reflections, fog and blur come out right by themselves. No libraries, no graphics card. Build with `bash tools/build.sh my-film/film.cpp` (Windows PowerShell: `tools/build.ps1`), which makes the program `film` next to it. `style.hpp` holds the calls of this style (section 1), `models.hpp` vehicles and buildings. Open a header when you need more than this page.

## Contents
1. The calls of this style · 2. A film · 3. Commands · 4. Units and places · 5. Forms · 6. Materials · 7. Light · 8. Sky · 9. Air · 10. Camera · 11. Finish · 12. People and parts · 13. Things that move, bend and break · 14. Words · 15. Time · 16. Speed and noise · 17. Mistakes that cost time

## 1. The calls of this style
Everything stands in `namespace town`. One unit = one real metre. x goes right, z towards the camera. `film.look = town::look();` once.

**Lens and hero.** In this order, in every shot:
```cpp
f.cam = high(on, distance, yaw, pitch, mm, blur);          // 130 to 260 m, yaw 10..35, pitch 35..50, 85 mm, blur 1. The plane of focus leans against the ground
sharpAt(f, heroPlace, extra, width);                       // puts the thin sharp band on this point. extra .45 blur from the finish, width .20 of the page height
hero(f, heroPlace, colour, length, "name");                // for `check`: seen, sharp, long enough, the only one with its colour
smoothAt(way, t, seconds)                                  // way: a function of time that gives a place. The camera looks at the average of `seconds`
slow(u)                                                    // soft time for the camera
```
**Colours.** `Palette pal(heroColour); pal.pick(i)` clean colours without the hue of the hero. `gloss(paint, lamps, second)` = the eight materials of a vehicle in clean toy paint; with the default white paint `.colour(c)` of the thing gives the colour, so thousands of cars share one model. `hueOf(colour)`, `hueGap(a, b)`.

**Light.** `light(f, When::Day | Golden | Dusk | Night, turn)`. For glowing windows give the place `litOf(when)` when it is built, for street lamps call `site.show(f, lampsOf(when))`.

**Ready places.** Each gives a `Site`: `show(f, lampPower)`, `lanes` for cars, `walks` for people, `waters` for boats, `tracks` for trains. Build them once: `static const Site s = harbour(red, 1, litOf(When::Dusk));`
| Call | What stands there |
|---|---|
| `Grid g; g.build()` | a town: `nx nz` blocks, `bx bz` their size, `road`, `walk`, `low high` floors in front and at the back, `parks` and `squares` (block number = i + j * nx; squares stay empty for your own building), `seed`, `lit`, `hero` |
| `harbour(hero, seed, lit)` | land at z under 0, quay at height 1.4, three cranes, containers, road, sheds, mole with lighthouse at x = 118; the water is yours: `sea()` |
| `factory(hero, seed, lit)` | hall with chimney, silos, office, yard with a road around it (`lanes[0]`), conveyor at z = 14 (`Belt`) |
| `farm(hero, seed, lit)` | fields with rows, barn, silos, house, cows, bales, country road; `tracks[0]` leads a tractor through the field |
| `station(hero, seed, lit)` | four tracks, two platforms with roofs, station house, clock tower, street. Camera from the back: yaw 150 to 210 |
| `festival(hero, seed, lit)` | 48 stalls on a square, stage, trees; room for a `FerrisWheel` at (-34, 0, -26) |
They are starting points. Change them until they are the user's place: `const int k = s.kind(mesh, materials); s.put(k, at(..), tint);` `s.one(mesh, material, at(..));` `s.trees(points, seed, size); s.lamp(place, turn);`

**Streets.** `Path w({{x, y, z}, ...})` is a smooth way with even speed (`w.point(u) w.dir(u) w.total`). For a ring begin and end in the middle of a straight part. `ribbon(w, width, y, side)` a road, path or river, `dashes(w, dash, gap, width, side, y)` lines, `flip(w)` the way back, `rightOf(direction)`, `placeOf(w, point)` metres along the way.
In a `Grid`: `g.X(i) g.Z(j)` crossings, `g.block(i, j)` middle of a block, `g.way({{-1, 1}, {3, 1}, {3, 5}})` a lane over crossings, on the right side (`g.left = true` for left traffic), with round corners and red lights; -1 and nx + 1 lie outside.

**Traffic.** The drive is worked out once, so it is the same in every picture.
```cpp
static const Traffic tr = [] { Traffic q; const int bus = q.kind(model::bus(), gloss(RED)); H = q.car(q.lane(g.way(..)), .3f, bus);   // first the hero: lane, start 0..1, model, tint, top speed in m/s
  g.drive(q, 9); q.pace = 1.35f; q.cycle = 15; q.run(shotSeconds + 1); return q; }();                                                 // 9 cars on every street; pace against real time; seconds of a red and green turn
tr.show(f, t);  tr.place(H, t);  tr.at(H, t).d;                                                                                       // show(f, t, up, true) adds head lamps
Lane l{path, {}};  const int a = tr.lane(l);  tr.fill(a, n, Grid::usual(tr), pal, seed);                                              // your own ways, for example site.lanes
```
**People.** `Crowd c; c.pal = pal; c.walk(path, count, width, speed, seed); c.group(middle, radius, count, lookAt, seed); c.stand(place, turn); c.show(f, t);` and `g.people(c, perBlock)`.

**Rest.** `Train t; t.cars.push_back({&loco, gloss(RED)}); t.show(f, site.tracks[1], metres);` with `arrive(t, start, length, from, to)` or `depart(..)` for `metres`. `Boats b; b.add(mesh, materials, path, start, speed, tint); b.show(f, t); b.place(i, t);` and `f.add(make::floor(900, 700), sea(colour, waves, b.wakes(t)), at(..))` draws the foam. `Belt`, `FerrisWheel`, `lightString(f, a, b)`, `turf()`, `rowsOf(plant, earth, step, alongX, grown)`, `tractor()`, `cow()`, `bale()`, `stall()`.
Steam: `f.air.puff(place, {4, 7, 4}, .5f, 2.2f, 1.6f)`.

**Models** (`models.hpp`, front to +z): `car(0 saloon, 1 round, 2 van, 3 small)`, `truck(Truck::Open | Canvas | Tanker | Box, sixWheels)`, `bus()`, `loco()`, `coach()`, `wagon(0..2)`, `rails(path)`, `ship(Ship::Freighter | Liner | Warship | Fishing, length)`, `plane(0, 1)`, `block(Block)`, `hall(columns, w, h, dome)`, `tower(h, kind)`, `factory(bays, w, chimney)`, `barn()`, `silo()`, `bridge()`, `gantry()`, `container()`, `lighthouse()`, `streetLamp()`, `crate()`, `barrel()`, `fence()`, `tent()`, `parts::house(HousePlan)` with `parts::houseMats`. Materials: `gloss(..)` for vehicles, `model::building(wall, roof, lit, trim, sign)` for buildings. Always `static const Mesh`.

`film check` also looks for: hero missing, hidden, too small, not in the band or not alone with its colour; too much sharp; fewer than 12 moving things; movement too fast or in jerks.

## 2. A film
```cpp
#include "film.hpp"
using namespace ht;
int main(int argc, char** argv) {
  Film film("Title", 1920, 1080, 24);                    // page size, frames per second. Tall: 1080, 1920
  film.look = Look::tealOrange();                        // the finish for all shots; f.look changes one shot
  film.shot("table", 4, [=](Frame& f, float t, float u) {   // t: seconds in the shot, u: 0..1
    static const Mesh ball = make::sphere(.05f);
    f.add(make::floor(4, 4), mat::planks(mat::walnut()));
    f.add(ball, mat::brass(), at(0, .05f, 0));
    f.sky = Sky::studio({.8f, .9f, 1}, .06f);
    f.panel({-.6f, .5f, .2f}, {0, 0, 0}, .4f, .4f, .5f, kelvin(4200));
    f.cam = Cam::look({.1f, .2f, mix(.6f, .5f, easeInOut(u))}, {0, .05f, 0}, 65, 2.8f);
  });
  film.shot("next", 3, [=](Frame& f, float t, float u) { }, Join::Dissolve, .5f);   // Cut (default), Dissolve, Dip (black), Flash (white), Whip
  film.captionFont = font("BarlowSemiCondensed-SemiBold.ttf"); film.caption(.2f, 2.8f, "First line");   // also saved as .srt
  film.sound = [&](Mix& m) { m.add(sfx::thump(), film.start("next")); };            // see sound.md
  film.preview = {1.5f, 14, 27};                         // the three pictures for stop 3
  return film.run(argc, argv);
}
```
A shot is a function of `t` only: no `rand()`, no counters, nothing kept between pictures. Use `rnd(id)` for chance. The engine calls the function more than once per picture (also for the end of the exposure, to get movement blur), so it must do nothing but describe the picture. Keep things in the same order in every picture, and make meshes, fonts and lists of places `static`.

## 3. Commands
| Command | Does |
|---|---|
| `film info` | list of shots with times, and which cleaner is in use |
| `film still 4.2 a.png --draft` | half size, few samples, 1 to 3 seconds. For framing and light |
| `film still 4.2 a.png` | one picture in full quality. `--scale .5`, `--samples 32` |
| `film sheet sheet.png --per 3` | contact sheet, one row per shot |
| `film passes 4.2 p.png` | clay, directions, distance (green = sharp), own colours; light only, fog, before cleaning, finished |
| `film check` | black or burnt pictures, subject not sharp or outside, camera inside a thing, noise, flicker, jumps and fast turns of the camera, text rules |
| `film previews folder` | the three pictures |
| `film sound out.wav` | only the sound |
| `film render out.mp4` | the film. `--from 3 --to 6` a part, `--draft` a quick look, `--crf 17` quality, `--silent`, `--fresh` make everything again |

`render` works in pieces of two seconds in the folder `out.mp4.parts`. If it stops, start the same command again: finished pieces are used. A new build starts from the beginning. Long renders: run them in the background. `HT_THREADS=8` in the environment leaves room for other work.

## 4. Units and places
One unit is one metre. A coffee cup is .09 high, a person 1.8, a house 9. This matters: patterns, blur of the lens and fog are all in metres. If your scene has other units, set `f.metre` (100 = you build in centimetres).
x goes right, y up, z towards the usual camera place.
```cpp
at(x, y, z)                                  // put it there
at(1, 0, 0).turn(30).tip(-10).roll(5).size(2)   // turned to the side, tipped forward, rolled, twice as big. The object turns around its own origin
at(p).move(0, .1f, 0)                        // a step in the object's own directions
at(p).along(d)                               // its y axis points along d (bottles, rods).  .face(d): its z axis looks at d (people, cars)
at(0, 1, 0).spin(axis, degrees)
Xf car = at(..); f.add(wheel, rubber, car * at(.8f, .3f, 1.2f));   // a part on a bigger thing
```

## 5. Forms
`f.add(mesh, material, place)`. Several materials: `f.add(mesh, {a, b, c}, place)`, one per part number. `f.add(...)` gives the thing back: `.hidden()` the camera does not see it, but its shadow and reflection stay · `.noShadow()` · `.colour(V)` multiplies the colour · `.copy(n)` a fixed number for things that come and go.

The same mesh may be added thousands of times, it costs almost nothing.
```cpp
make::box(w, h, d, round)          make::sphere(r)            make::ellipsoid(a, b, c)     make::cylinder(r, h, round)   make::cone(r1, r2, h)
make::lathe({{0,0},{.03f,0},{.04f,.09f},{0,.1f}}, true)        // turned: (radius, height) from bottom to top, on the axis at both ends. true = soft curve; the same point twice = a sharp edge
make::board({{x,y},...}, thick, bevel)                         // cut out: outline with y up. board({outer, hole, hole}, ...) has holes
make::gear(teeth, r, depth, hole, thick)      make::letters(font, "TEXT", height, thick)      make::torus(R, r)
make::tube({p0, p1, p2}, r0, r1)                               // cables, handles, branches. Or a function of u for the radius
make::floor(w, d)      make::card(w, h)                        // flat ground; upright sheet
make::terrain([](float x, float z) { return height; }, x0, z0, x1, z1, cell)
make::sheet([=](float u, float v) { return V{...}; }, nu, nv, thick)      // curtains, flags, waves, leaves
meshed([](V p) { return distance; }, lo, hi, res, sharp)       // any form from distance functions: solid::sphere ellipsoid box cylinder cone rod lathe board, melt, cutSoft, shell, Tube
```
Boxes, cylinders and lathe forms stand on y = 0. Sphere, torus and board have their middle at 0. `res` = cells along the longest side: 100 soft forms, 250 hero, 450 fine skin. `sharp = true` keeps hard edges.
Several materials from one distance function: return a `Surf` and use `add(s, d, 0); add(s, d2, 1);`, `addMelt(s, d, 1, .02f)`. `s.c` colours the place.
Change a mesh once: `.add(other, place)` joins (many small static things become one fast thing), `.number(2)` gives the part number before joining, `.colour(f)`, `.push(f)` real relief, `.bend(f)`, `.finer()`, `.smoothNormals(deg)`.
Free 3D models (glb, gltf, obj, stl, ply) keep their colours, pictures and relief: `static Mesh m = Mesh::load("x.glb"); m.fit(.3f);` then `f.add(m, at(...))`. `printf("%s", m.info().c_str())` lists the parts; `m.paint("name", mat::steel())`, `m.drop("floor")`, `m.upright('z')`. Draco and meshopt files must be unpacked first; the message says how.

## 6. Materials
Ready ones in `mat::`, all with small faults, because perfect surfaces look false:
- metal: `steel(rough) chrome() silver() gold() copper() aluminium() brass(age) bronze(age) brushed() iron(rust) rusted(amount) painted(colour, wear, gloss) metalOf(colour, rough)`
- made: `plastic(colour, rough) rubber() paper() cardboard() leather(colour) porcelain() glazed(colour) wax(colour)`
- wood: `wood(tone, lacquer, axis)` one piece, `planks(tone, width, length, lacquer)` boards. Tones: `mat::oak() pine() walnut() mahogany() greyed()`. The grain runs along x; axis `'y'` for legs and posts
- building: `plaster(colour, age) concrete() stone(colour) marble() brick(colour) tiles(a, b, size, rough) asphalt() cobbles()`, `parts::roofTiles()`
- cloth: `fabric(colour, threadsPerMetre, fuzz) velvet(colour) curtain(colour)` (light comes through)
- nature: `soil() sand() snow() grass() leaf() bark() skin(tone 0..1) ice()`
- clear: `glass(tint) crystal() pane()` (window) `dirtyPane() water(waves, deepColour)`
- light: `glowing(kelvin(2700), power)`, `pictured(picture("a.png"))`, `screen(picture("a.png"))`, `plain(colour, rough)`

Change one: `mat::brick().wet(.6f)`, `.wet(amount, puddles, rain)`, `.dirty(.5f)` corners, `.dusty(.4f)` tops, `.worn(.5f)` edges, `.scratched(.5f)`, `.with(colour)`, `.roughness(.2f)`, `.sized(.1f)` pattern ten times smaller, `.printed(picture, x, y, w, h)` a label.
Colours: `hex("#A03020")`, `grey(.5f)`, `kelvin(3000)`, or light amounts `{.2f, .05f, .02f}`. Real things lie between .02 and .85.

Your own: a `Mat` with numbers and a function that varies them.
```cpp
Mat m = mat::plain(hex("#7A8B5A"), .5f);       // fields: color metal rough coat coatRough sheen skin skinDepth bleed through glass ior tint tintDepth glow
m.vary = [](Hit& h, Surface& s) {
  float n = vfbm(h.q * 20.f, 4);               // clouds, about -.6 .. .6. Also vnoise, ridges (veins), cells (scales, pebbles)
  s.color = s.color * (1 + .4f * n);  s.rough += .2f * n;
  s.color = mix(s.color, V{.03f, .02f, .01f}, h.corner(.02f));       // dirt in corners, size in metres. h.edge(.01f): outside edges
  if (h.p.y > .5f) s.metal = 1;                                       // h.p: place on the object, for zones. h.q: shifted for every copy, for patterns
  if (h.first) h.bump([](V p) { return vnoise(p * 300.f); }, .0002f); // small relief, depth in metres. Last, after the colour
};
```
Skin, wax, milk, marble: `skin` = share of light that goes in (.3 to 1), `skinDepth` in metres (.002 to .01), `bleed` which colour travels furthest.

## 7. Light
Power is the light that arrives 1 metre away; twice as far is a quarter. So a lamp at .5 m needs power .25 for the same light. Only the relations matter, because every shot is measured and set to a normal brightness (section 11).
```cpp
f.panel(from, to, w, h, power, colour);                       // soft box, window light. Big and near = soft
f.spot(from, to, degrees, power, colour, radius, edge);       // a beam. radius .01 hard shadows, .1 soft. edge 0 sharp .. 1 soft
f.bulb(at, radius, power, colour);                            // glowing ball: bulbs, candles, street lamps. Out of focus it becomes a clean light spot
f.sun(height, turn, power, colour, size);                     // sun or moon. turn: 0 from the camera side (+z), 90 from the right, 180 against the camera
f.window(centre, w, h, facing);                               // not a lamp: says where the sky enters a room. Rooms need it
f.spot(...).pattern(gobo::blinds(9))   gobo::window(2, 3)   gobo::leaves()   .barn(.3f, .3f, 1, 1)   .visible()   .noFog()
```
Anything with a glowing material lights the scene too: neon letters, screens, lit windows. Hundreds of lamps are fine, a whole street at dusk is only a list of bulbs.
Start with one lamp. Key from the side or from behind, then a weak sky so shadows are not dead, then small lamps in the background.

## 8. Sky
`Sky::at(height, turn, power)` real sky and sun: 60 noon, 25 afternoon, 6 golden, below 0 twilight. `Sky::hour(17.5f, turn)`, `Sky::day() golden() blueHour() overcast() night() black()`, `Sky::studio(colour, power)` even weak light for tables and interiors. Fields: `haze` 0..3, `clouds` 0..1, `stars`, `sunSize` (4 = softer shadows), `shade` (.5 = harder contrast), `back` = plain colour behind everything, only for the camera.

## 9. Air
```cpp
f.air.fog = .03f;                       // share of light lost per metre. Street .02, hall with shafts .03, table top .3, dirty water near the lens 1
f.air.height = 1.5f;                    // ground fog, thinner towards the top. 0 = everywhere
f.air.color, .soak = {.5f, .12f, .2f};  // colour of the fog; light it swallows per metre (water)
f.air.forward = .6f; .patchy = .5f; .lift = 1.5f; .wind   // glow around lamps that shine at you, clouds in it, brighter, drift
f.air.puff(centre, halfSize, density, swirl, rise);       // steam, smoke, breath: density 1 thin .. 10 solid
f.air.dust = 300; f.air.dustLo = {..}; f.air.dustHi = {..}; f.air.dustSize = .001f;   // specks per cubic metre. Table top: 10000 and .0002f
f.air.rain = .7f;  f.air.snow = .5f;    // falls around the camera. For wet ground add .wet(.9f, .6f, .7f)
```
Light shafts need three things: some fog, a strong lamp or sun, and something with holes in front of it. Look towards the light.

## 10. Camera
```cpp
f.cam = Cam::look(from, to, mm, fstop);               // 18 wide, 35 normal, 65 to 100 objects. fstop 2 shallow, 8 deep, 0 = everything sharp
f.cam = Cam::orbit(target, distance, yaw, pitch, mm, fstop);   // yaw 0 = from the front, 90 = from the right
f.cam.focusOn(point);  f.cam.focusOn(mix(a, b, easeInOut(part(t, 1, .8f))));       // rack focus
f.cam.dutch(5);  f.cam.handheld(t, .6f);  f.cam.shiftY = .2f;  f.cam.blades = 7;   // tilt, breathing hand, straight house walls, light spots with corners
static const Path way({p0, p1, p2, p3});  f.cam = way.fly(mix(.02f, .95f, u), mm, ahead, lean);   // one flight: looks ahead, leans into turns, even speed
f.subject(point, "name");                             // `check` tests that it is sharp and in the picture
V2 q = f.page(point);                                 // where a point is on the page, for labels
```
Blur is physical: a real macro distance (.2 m, 80 mm, f 4) has a few millimetres of sharpness. If too little is sharp, use a higher f-stop. Movement blur comes by itself, `f.shutter = 0` switches it off.

## 11. Finish
The engine measures the brightness of every shot once, in its middle, and keeps it for the whole shot. `f.look.exposure = -.5f` makes it half a stop darker. `f.look.automatic = false`: no measuring, for shots that must share one brightness or where a lamp is switched on.
`Look`: `exposure contrast saturation warmth tint shadows lights fade bw bwMix · bloom halation vignette fringe soft · band bandAt bandWidth bandTurn` (tilt-shift line) ` · grain damage bars` (2.39f) and `curve` (Film, Hard, Straight). Ready: `Look() natural() noir() miniature() archive() tealOrange() underwater()`.

## 12. People and parts
```cpp
parts::Person p; p.walk(t * .9f); p.hat = parts::Hat::Fedora; p.coat = mat::fabric(hex("#3A3A40"));
f.add(f.each("man", [&] { return p.mesh(); }), p.mats(), at(x, 0, z).turn(30));       // moves: each. Stands still: once
```
1.8 m tall, feet on y = 0, looks along +z. Pose: `stand() walk(phase) sit(height)`, `handL handR footL footR` (targets, elbows and knees follow), `hips bend lean twist nod look tilt curl`, `handsInPockets`. Clothes: `top` (Shirt, Coat, Jacket, Dress), `hair`, `hat`, `collarUp`, `belt`, `folds`, `swing` and `sway` for the hem. Materials: `skin coat trousers hairMat hatMat shoes shirt`. Good from about 3 metres away, in side light, with a hat or turned away; the faces are simple. For a face that fills the picture load a free scan or a CC0 model.
Free people without strings: Quaternius and Kenney (CC0, simple), MakeHuman exports (CC0), "Ready to use" scans on Sketchfab with the CC0 filter, statues from Scan the World and museum collections. Write the source in `credits.md`.
`parts::Hand` (`curl[]`, `pointing()`, `pinch()`, `.mesh()`), `parts::Eye` (`shape` Round Bar Slit, `open`, `gaze`, `pupil`, `irisIn irisOut`, `relief`, `.mesh(400)`, `.mats()`), `parts::tree(height, seed, leaves, leafSize)`, `fir`, `bush`, `grass(size, blades)`, `rock(size, seed)`, `house(HousePlan)` with `houseMats(wall, roof, lit)`. They are raw material: change them for every story.

## 13. Things that move, bend and break
- Moves as a whole: change its place with `t`. That is all.
- Bends or changes form: `const Mesh& m = f.each("name", [=] { return meshed(...t...); });` new for every picture. About .05 to .3 s for a hero.
- Built once: `static const Mesh`, or `f.once("name", [] { ... })`.
- Pattern on a bending form: give the resting place, `add(s, d, 0, restPoint)`, and use `h.q` or `h.p` in the material.
- A plate breaks: `static const auto p = make::shards(w, h, thick, hit, 60);` then `for (auto& q : p) f.add(q.mesh, glass, at(q.centre + way).spin(axis, deg));`
- Any form breaks: `shatter(form, lo, hi, seedsIn(lo, hi, hit, 40), 200)`, same use. Move every piece from its own `centre` and `id`, start pieces near the hit first. There is a hair of air between the pieces, so together they look cracked: show the whole form until the hit, then swap it for the pieces.

## 14. Words
Page units, y down. `f.text(font, "Text", x, y, style, colour)`, `f.textIn(..., part(t, .3f, .8f), colour, how)` (0 soft, 1 rise, 2 typed), `f.label(font, "Text", x, y, style, barColour, textColour, pad, open)` with even padding, `f.fill(shape::rect(...), colour, alpha)`, `f.line(points, width, colour, u)`. `TextStyle`: `size align tracking leading maxWidth`. Words that stand in the scene: `make::letters`.
Fonts: `DMSerifDisplay-Regular.ttf` film titles, `Anton-Regular.ttf` loud, `BarlowSemiCondensed-SemiBold.ttf` and `-Medium.ttf` labels and captions, `CourierPrime-Bold.ttf` and `-Regular.ttf` places and dates. Other scripts (Devanagari, Arabic, Thai) need joined letters this engine cannot make: keep them for the captions file.

## 15. Time
`part(t, start, length)` gives 0..1. Wrap it: `easeOut easeIn easeInOut overshoot spring`. `mix(a, b, x)`, `smooth(a, b, x)`, `remap`.

## 16. Speed and noise
A full picture takes about 5 to 12 seconds on 14 threads. Heaps of glass pieces are slower (30 seconds and more), so frame them for fewer layers behind each other. Set quality in this order: light it well, then `film.samples` (12; 24 to 32 for glass and dark rooms) or `f.samples` for one shot, then `film.bounces` (3; 2 outdoors is enough).
- Noise comes from light that is hard to find: a room without `f.window`, a tiny strong lamp seen only through glass or in mirrors, much `spread`. Change the light, not the samples.
- `film.steady = 1` lets every picture borrow from its neighbours, which removes flicker in `render`. 2 for hard cases, 0 off.
- Optional cleaner: Intel Open Image Denoise gives cleaner pictures with fewer samples. `tools/get_denoiser` shows what it would download; ask the user before you run it with `--yes`. Without it the built-in cleaner is used.
- Join static small things into one mesh, use the same mesh many times, keep `res` as low as the picture allows.

## 17. Mistakes that cost time
- Walls that only touch let sunlight through the crack. Let them overlap by a few centimetres.
- Closed forms only for glass: a glass needs an inside and an outside wall. A flat window is `mat::pane()`.
- Things float or sink: most forms stand on y = 0, a sphere needs `at(x, r, z)`.
- A new random number per picture (from `t`) makes things jump. Use `rnd(id)`.
- A `Mesh` made inside a shot without `static`, `once` or `each` is built again for every picture. Fine for a box, slow for a hero.
- Everything too clean and evenly lit looks like a computer picture. One lamp from the side, worn edges, some dust, shallow focus.
