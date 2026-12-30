# Places that people recognise

## Contents
1. Study first · 2. Draw the plan · 3. Start from a ready place · 4. Houses · 5. Ways and traffic · 6. People · 7. The hero · 8. Free 3D models and map data · 9. Two tests

## 1. Study first
For a real place: look at a map, at pictures from the air and at three photos from the ground (research notes from step 2). Write down:
- the big order: where is water, the main street, the square, the tracks; which way is up in the picture,
- the three things that make it this place (a dome, a red bridge, a round market hall),
- height and colour of the usual houses, form of the roofs,
- what moves there, how often, on which side the traffic drives. `Grid g; g.left = true;` for Britain, India, Nepal, Japan and others; in the other places turn the lanes round: `l.path = flip(l.path)`.
For a system (how a parcel travels) list the stations in order and give each its own place.

## 2. Draw the plan
Before any code make a small plan from above with numbers in metres and put it into the shot plan: blocks, ways, hero stops, camera position. Leave out nine of ten things. A model shows a place, it does not copy it.

## 3. Start from a ready place
Take the nearest of the six places and change it: other colours, own buildings on `squares`, other ways. Or build your own `Site`:
```cpp
static const Site s = [] { Site q; const Palette pal(RED); q.one(make::floor(500, 500), turf());
  Path road({{-150, 0, 20}, {-40, 0, 12}, {40, 0, 26}, {150, 0, 18}}); q.one(ribbon(road, 11, .03f), mat::asphalt({.085f, .087f, .095f}).sized(3)); q.one(dashes(road), mat::plain({.72f, .71f, .68f}, .8f));
  for (int i = 0; i < 6; i++) { parts::HousePlan p; p.seed = i; p.w = 8 + i % 3; const int k = q.kind(parts::house(p), parts::houseMats(pal.pick(i) * .5f + V{.35f, .33f, .30f}, {.32f, .12f, .07f})); q.put(k, at(-60 + 22.f * i, 0, -6).turn(8 * (rnd(i, 1) - .5f))); }
  q.trees({{-20, 0, -14}, {4, 0, 34}}, 1); return q; }();
```
- Ground first, then ways, then houses along the ways, then trees and lamps in the gaps, last the small things: benches, crates, parked cars, boxes on roofs.
- One model, many uses: 8 to 14 different houses are enough for a town, with turns and colours nobody sees it.
- Fill the picture to its edges, also where it is blurred. Empty ground at the border looks unfinished.

## 4. Houses
`model::Block`: `w d floors high seed shops roofThings win winH lit style`. Roofs matter most, because we look from above: water tanks, chimneys, skylights and stair huts come with `roofThings`. Villages and suburbs: `parts::house`. A landmark: copy the nearest function from `models.hpp` into your film and change it, or put simple forms together with `model::Kit`.
Colours: light warm walls, two or three strong ones, never the hero's.

## 5. Ways and traffic
- Every way begins and ends outside the picture, or is a ring.
- Curves have a radius of 7 m or more, or cars turn like toys on a table.
- Too many cars make a jam that never ends: `drive(traffic, 6 to 10)` for a town of 5 x 4 blocks.
- The hero drives on the far lane of a street, then no house hides it. Look at three moments of the shot before you go on.
- Extra ones that do not follow rules (ambulance, bicycle, dog): their own `Path` and time, with `easeInOut` between stops.

## 6. People
`folk()` holds six kinds of simple people in eight steps of walking. From 100 m they are perfect, closer than 50 m they are too simple. Dress them for the place through `Palette`, or build your own with `parts::Person`. Groups look at something, single ones go somewhere.

## 7. The hero
Give it the most detail of all: lights, a number on the roof (`mat.printed(..., 'y')`), a load. We see it from above, so the roof is its face. Length under 3 m (a person, a dog, a parcel)? Then make it 1.5 times bigger, go closer, or give it a balloon, an umbrella, a flag.

## 8. Free 3D models and map data
- Models: Quaternius, Kenney, Poly Haven (all CC0) have simple cars, houses and trees that fit this style. Sketchfab with the CC0 filter, NASA for technical things. `Mesh::load("x.glb").fit(12)`, then own paint. Without Draco.
- House outlines and streets of a real quarter: OpenStreetMap (credit "OpenStreetMap contributors"). Turn an outline into a house with `make::board(points, height)` laid down with `.tip(-90)`.
- No brand logos, no famous characters.

## 9. Two tests
**One second:** can a stranger say what place this is and which thing is the hero?
**Squint:** the hero is still the first thing you see, the band still a band.
