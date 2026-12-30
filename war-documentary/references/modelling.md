# Models that people believe

## Contents
1. Study first · 2. Which way to build · 3. Figures · 4. Vehicles and houses · 5. Your own models · 6. Land and small things · 7. Free 3D models · 8. Two tests

## 1. Study first
Look at three or more real photos of the thing (research notes from step 2) and write down: proportions as numbers, the three features that make it this thing and not another, colours of that year, typical damage and dirt. Then look at one photo of a good scale model of it. Notice what the model maker left out: that is your guide.

## 2. Which way to build
| Subject | Best way |
|---|---|
| People of any time | `mini::Figure` with new pose, clothes, metal or paint |
| Common vehicles, ships, planes, houses | `models.hpp`, then change numbers and colours |
| A certain type that viewers know (a famous ship, a certain tank) | copy the function from `models.hpp` into your film and change it after photos, or a free 3D model |
| A famous building | the nearest building as a base plus its two best known features, or a free 3D model |
| Hero object: a key, a lever, a bottle, a trophy | own model in code, in real size |
| Documents, maps, photos | `Page`, or a free picture on `written()` |

## 3. Figures
- Think in weight: one hip higher, shoulders against hips, the head turned to something. Start from the nearest `Pose` and move hands and head: `a.person.handR = {x, y, z}` in the person's own metres (shoulder 1.42 high, reach .55), `look`, `nod`, `lean`, `twist`.
- Never two equal ones next to each other: other seed, other `turn`, other hat, `a.height = .94f`.
- Clothes from your research: `top` (Shirt, Coat, Jacket, Dress), `hat` (Fedora, Flat, Bowler, Beanie, Helmet), `cap` (Peaked, TopHat), `hair`. A nurse is a dress, a bun and white paint. A footballer is a shirt, no hat, `Hold::Ball`. A banker is a coat, a top hat and pewter.
- The faces have simple features. That is right for this scale. Below about .20 m distance show hands, backs, hats, shoulders instead.
- Rank by material and size of the base, not by bigger people.
- A group of more than twelve: build five to seven meshes and use them again with other materials and turns.

## 4. Vehicles and houses
They have eight materials each: 0 paint, 1 dark metal, 2 rubber, 3 glass, 4 second colour (canvas, wood), 5 lamps, 6 red parts, 7 trim. Houses: 0 wall, 1 roof, 2 window, 3 trim, 4 door, 5 stone, 6 window with light, 7 awning. Change single ones: `auto m = toyPaint(..); m[4] = enamel(..);`
Print a number or a word on a side: `m[0] = m[0].printed(page.done(), x, y, w, h, 'x')`, sizes in table metres.
Chips .2 for new, .5 for used, .8 for wrecked. Set it down with a little turn, never parallel to the picture edge.

## 5. Your own models
```cpp
static const Mesh lever = [] { model::Kit k; k.put(make::box(.30f, .10f, .20f, .01f), 1); k.put(model::rodOf({0, .1f, 0}, {.18f, .9f, 0}, .02f), 0); k.put(make::sphere(.045f), 6, at(.18f, .92f, 0)); return toy(k.done()); }();
```
1. Big masses first, two to six forms. Look at a draft from the final camera. Is the outline right? Fix it now.
2. The parts that make it recognisable.
3. Edges: everything has a small round edge (`round` value), highlights live there.
4. Rows of small things (rivets, bolts, windows) sell the scale. Put them where a real one has them.
Forms: `make::lathe` for turned things, `make::board` for cut-out things, `make::tube` for bent things, `meshed` with `solid::` for soft ones.

## 6. Land and small things
- Land is gentle. Hills of 2 to 4 cm on the table are already high. Put the road into the height function, flat and a little lower.
- Trees in groups of odd numbers with other sizes, thicker at the back edge.
- Between the models put what a table has: a pencil, a ruler, a cup, paper clips, a book under the edge of the map. Two or three, in real size, half out of focus.
- Snow: ground colour `{.7f, .72f, .75f}` and `.dusty(.9f, {.75f, .77f, .8f})` on roofs. Mud: dark ground, `.dirty()` on the lower parts. Water: `make::floor` with `mat::water(.002f, deep, .05f)`, or blue painted card for the honest model look.

## 7. Free 3D models
Good sources: Smithsonian 3D and NASA (public domain items), Poly Haven (CC0), Quaternius and Kenney (CC0, simple), Sketchfab (login, filter by CC0 or CC-BY, give credit), Scan the World. Formats glb, gltf, obj, stl, ply without Draco.
```cpp
static const Mesh ship = [] { Mesh m = Mesh::load("assets/ship.glb"); m.fit(.42f); return m; }();       // biggest side 42 cm on the table
f.add(ship, vector<Mat>(ship.parts.size(), enamel(hex("#5A6A70"), .4f)), at(..));                      // new paint for all parts makes it a scale model
```
A photo-real model looks wrong next to painted ones. Always give it model paint or cast metal. No famous characters, no game rips.

## 8. Two tests
**One second:** look at a still for one second. Can a stranger name place, people and problem? If not, change camera and outline first, detail last.
**The table test:** does something in the picture prove that this is a table: an edge, a fold, a seam, dust, a pencil? If nothing does, it is a bad computer picture of a real place instead of a good picture of a model.
