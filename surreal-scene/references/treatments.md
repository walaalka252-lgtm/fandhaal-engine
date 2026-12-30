# Twelve visual styles inside the surreal scene

Mix two to four of them in a film. Every entry says what it is good for and how to build it. The code is a sketch: place, thing, sizes and times come from the user's story.

| # | Style | Good for |
|---|---|---|
| 1 | The held frame | the beginning, everyday life, facts in the narration |
| 2 | The honest detail | the belief: a true picture that leaves something out |
| 3 | The slow pull-back | the world around it is wrong |
| 4 | The crane | shadows, number, patterns on the ground, great size |
| 5 | The turn | it stood next to us all the time |
| 6 | Too big, too small | power, childhood, worry, pride |
| 7 | The wrong place | homesickness, moving, work that comes home |
| 8 | The wrong up | a mind that is upside down, exhaustion |
| 9 | Far too many | statistics, waiting, memory |
| 10 | Cause without effect | absence, loss, guilt |
| 11 | Indoors is outdoors | feelings that fill a room |
| 12 | One thing has stopped | grief, a decision, the moment before |

## 1. The held frame
Eye height, 35 mm, nothing happens except one small movement. 6 to 10 seconds.
```cpp
mood(f, Mood::Overcast); place::street(f);
f.cam = Cam::look({1.4f, 1.6f, 22}, {-.4f, 2, -10}, 35, 8);
f.cam = Reveal::back(f.cam, f.cam, 99).at(t);        // both ends the same: only the creeping of a still camera
```

## 2. The honest detail
50 to 65 mm, close, f 2.8 to 4. Everything in it is true. Choose a cut-out that people complete by themselves: a rim, a leg, a shadow, water against wood. Use it as the start of the reveal, in the same shot.

## 3. The slow pull-back
```cpp
static const Reveal cam = Reveal::back(Cam::look(nearPos, thing, 50, 4), Cam::look(farPos, middle, 28, 8), 4, 7);
static const float when = cam.sees(lo, hi);          // corners of a box around the impossible thing
film.shot("..", 15, [=](Frame& f, float t, float) { thePlace(f); f.wrong("name", when, [&] { f.add(...); }); f.cam = cam.at(t); });
```
Go straight back, past an ordinary thing that enters from the side (a door frame, a bench). It tells the eye how far we went.

## 4. The crane
`Reveal::crane(low, high, 3.5f, 7.5f)`. The horizon leaves the picture and the ground becomes a sheet of paper. Snow, sand, asphalt and water are the best papers. End at 8 to 12 m height, looking down 25 to 40 degrees.

## 5. The turn
`Reveal::turn(cam, point, 4, 6)`. The camera stands still and turns 50 to 80 degrees, not more. Let the light or the mirror image of the thing lie in the first picture: `check` tells you if it does, and here it is a gift.

## 6. Too big, too small
```cpp
static const Mesh cup = prop::cup(); const float k = grown(cup, 14);                        // 14 metres tall
const Xf x = sit(cup, at(0, 0, -30).size(k), 0, .25f); f.add(cup, x);                       // true grain. For the blown-up look give it mat.sized(k)
f.add(ring(.026f * k, .5f, .22f), mat::soil(), at(0, 0, -30));
```
Put it where big things stand anyway: behind the houses, at the end of the road, in the bay. Small ones: a street lamp on a kitchen table, lit.

## 7. The wrong place
Build the ordinary place, then the foreign thing with its **own small ground**: a bed with a rug, a door with its frame and doormat, a bench with a square of pavement. The edge between both grounds is what makes people believe it.

## 8. The wrong up
```cpp
f.add(chair, ceiling(x, 2.65f, z, 30));                                                    // stands on the ceiling
f.wrong("street", when, [&] { f.group(hinge({0, 0, -20}, {1, 0, 0}, 80), [&] { place::street(f); }); });   // a whole street, folded up behind z = -20
```
Only one thing obeys the wrong up. Give the others something that shows the real one: a hanging lamp, a glass of water, a curtain.

## 9. Far too many
Start with one, treated with care. Then the same one again, and again, in the order in which a person would have put them down: rows, piles, a queue.
```cpp
for (int i = 0; i < 2000; i++) f.add(thing, at(1.1f * (i % 40) + .06f * rnd(i, 1), 0, -1.3f * (i / 40)).turn(8 * (rnd(i, 2) - .5f)));
```
The engine shows thousands of copies without getting slow. Small differences in place and turn, three or four colours, one that has fallen over.

## 10. Cause without effect
```cpp
f.wrong("shadow", 0, [&] { f.add(owner, place).hidden(); });                               // the camera does not see it, its shadow and mirror image stay
```
Low sun, plain ground, a large clear shadow. The other way round: `.noShadow()`, a body without a shadow, needs a second body with one next to it. Also footprints that end, a wet umbrella in a dry street, a cup that steams in an empty house.

## 11. Indoors is outdoors
Two places in one: `place::room(f)` and inside it `place::seaWater`, sand, snow, grass. Take the ground of the other place up to the skirting board, let furniture stand in it, let the window light fall on it. The other way round: carpet, lamp and sofa in a field. Mark the half that arrives late with `f.wrong`.

## 12. One thing has stopped
Everything moves with `t`, one thing uses a fixed time: `const float still = 2.4f;` in its formulas. Drops that hang under a tap while the water in the basin moves, a flag in the wind that is stiff, a clock that ticks and never moves on. Stop it in the middle of a movement that everybody knows.
