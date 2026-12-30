# Twelve visual styles inside the miniature documentary

Mix four to six of them in a film. Two shots in a row should not use the same one. The code is a sketch: models, places and timing come from the user's story. Everything stands in `namespace mini`.

| # | Style | Good for |
|---|---|---|
| 1 | The map table | where are we, who is where |
| 2 | The frozen moment | the second everything turns on |
| 3 | One figure | the person the sentence is about |
| 4 | Passing the line | many people, waiting, an army, a queue, a team |
| 5 | From him to him | two sides, cause and effect, a glance |
| 6 | The board of land | landscape, village, street, field, harbour |
| 7 | Arrows and lines | movements, fronts, spread, money flows |
| 8 | Pins and thread | connections, evidence, crimes, networks |
| 9 | The paper | orders, letters, contracts, headlines |
| 10 | Cotton and light | fire, smoke, explosion, dust, storm |
| 11 | The empty base | loss, absence, afterwards |
| 12 | Who gave the order | the end of the film |

## 1. The map table
A sheet on the table, two or three groups, slow push from the wide view. Opens most films.
```cpp
stage(f); f.add(sheet, chart.mat(), at(0, 0, 0).turn(-4));  light(f, Light::OneLamp, {0, .02f, 0}); farLights(f);
f.cam = push({0, .02f, 0}, 16, 24, .75f, .64f, u, 85, 5.6f); dateline(f, mono, "PLACE", "14 march 1912", t);
```
## 2. The frozen moment
All figures of the event in the middle of what they do. Slow `arc` of 8 to 14 degrees around them, low. Nothing else. The narration stops for two seconds.

## 3. One figure
`push` from .30 to .25 m on the face or the hands, 90 mm, f 8. Painted material. Someone else soft in front.

## 4. Passing the line
`slide` along ten or more figures at .30 m. Give them five different poses, turn each one a little (`turn(12 * (rnd(i, 1) - .5f))`), and one of them looks the other way: he is the story.

## 5. From him to him
Two things at different depth, camera nearly still, the focus goes over on the decisive word.
```cpp
f.cam = slide(mid, -8, 9, .30f, .02f, u, 90, 7); f.cam.focusOn(rack(eyesA, eyesB, t, 1.4f));
```
## 6. The board of land
A `Ground` with hills, road and trees on a wooden board, houses, vehicles. Window light (`Light::Dawn`). Start on the plywood edge, slide into the land.
```cpp
static const Ground g = [] { Ground q; q.height = [](float x, float z) { return .010f * vfbm({x * 9, 1, z * 9}, 4, 3) + .012f; }; return q; }(); static const Mesh land = ground(g);
f.add(land, {groundMat(), mat::wood(mat::pine())}, at(0, g.rim, 0));                        // a thing on it: y = g.rim + .004f + g.height(x, z)
```
## 7. Arrows and lines
`arrow({{x, z}, ...}, width)` and `frontLine(points)` in painted card. Arrows do not grow: the world is frozen. Cut to the next state instead, on the beat. One colour per side, the same in the whole film. For business and sport: market shares, passes, a run.

## 8. Pins and thread
`pin()`, `pinTop()`, `thread(a, b)`, small `sheetOf` photos and notes. Slide along the thread to the pin that matters. Good for crimes, money, spies, supply chains.

## 9. The paper
A page made with `Page` in type and with real wording from your sources, or a paper that is openly invented in an invented story. Push in on one line. A pen, a stamp, a shadow of a hand-sized thing at the edge.
```cpp
Page p(1050, 1480, {.62f, .55f, .43f}); p.text(bold, "HEADLINE", 110, 170, 60).text(regular, "Body text.", 110, 340, 44, {.04f, .04f, .05f}, Align::Left, .9f, 820).scribble(560, 900, 330, 120, 4);
f.add(sheetOf(.148f, .21f), written(p.done(), .148f, .21f), at(0, 0, 0).turn(-8));           // keep both static
```
## 10. Cotton and light
Smoke of cotton wool like model makers do it: `cotton(size, seed, wide)`, with `cottonMat(colour, fire)` for a glow from inside. It stands still. That is much stronger than moving smoke, and it is kinder: people see that it is a model.

## 11. The empty base
`emptyBase()` between standing figures, or a figure on its side (`.roll(88)`), alone, `Light::Night`, slow pull back. Two or three seconds without voice.

## 12. Who gave the order
The last shot leaves the small world. The camera rises from the figures to the desk around them, where things have real size: telephone, pen, signed paper, stamp, an empty chair in the dark, a coffee ring. The small figures stand on the edge of the paper.
```cpp
f.add(telephone(), telephoneMats(), at(-.21f, 0, -.10f).turn(30)); f.add(pen(), {mat::plastic({.012f, .012f, .014f}, .1f), mat::gold()}, at(.05f, .001f, .045f).turn(40));
const Xf lamp = at(.17f, 0, -.22f).turn(200); f.add(deskLamp(), deskLampMats(), lamp); lampIn(f, lamp);
f.cam = rise({0, .03f, -.10f}, {.01f, .004f, .03f}, 10, 12, 40, .30f, .58f, u, 75, 6.3f);     // from the figures to the paper
```
If it was no person but a rule, a machine or a calculation, end on that: a table of numbers, a switch, a contract. If nobody knows who decided, say that and end on the empty chair. Name a person only with a source.
