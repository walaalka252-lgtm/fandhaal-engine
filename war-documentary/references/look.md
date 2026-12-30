# The look: numbers and reasons

One unit is one real metre on the table. The models are at 1:32, so a person is 56 mm high and a lorry 20 cm long.

## Contents
1. Why it works · 2. Lens and focus · 3. Light · 4. Materials · 5. Framing · 6. Camera movement · 7. Colour · 8. Words · 9. What breaks the look

## 1. Why it works
The eye knows macro photos: a sharp zone of a few centimetres, everything else soft, dust in the lamp light, tool marks and chipped paint. If all of that is right, the brain believes in a real table and starts to play with the figures by itself. The frozen world gives it time for that. So every number below serves two goals: real table, frozen time.

## 2. Lens and focus
| Shot | Distance | Lens | f-stop |
|---|---|---|---|
| The whole board | .60 to .80 m | 75 to 85 mm | 5.6 |
| A group of figures | .35 to .50 m | 85 to 90 mm | 6.3 to 8 |
| One figure | .22 to .32 m | 90 mm | 7 to 9 |
| A detail: hand, wheel, signature | .12 to .20 m | 100 mm | 9 to 13 |

- About a quarter of the picture is sharp, never more than half. The closer you go, the higher the f-stop has to be, or only a nose is sharp.
- Focus on eyes or hands of the figure that the sentence is about: `f.cam.focusOn(point)`.
- A rack focus is the only "action" this style has. Use it on a word: from the soldier to the officer, from the phone to the paper. 1.2 to 2 seconds, `mini::rack`.
- Put one large soft shape at an edge in most shots (`mini::nearLens`): the shoulder of a figure, a book, a bush. It should catch a little light, a black blob looks like a mistake.

## 3. Light
Three ready set-ups, `mini::light(f, Light::..., place, side)`:
| Set-up | Mood | What it is |
|---|---|---|
| `OneLamp` | the plan, the facts, evening | small warm lamp from the side, weak cold rim from behind, dark room |
| `Dawn` | the day it happened | a window throws its shape over the table, cold light behind |
| `Night` | the decision, loss, secrets | a pool of light from above, black around it |

- One lamp makes the shadows. Do not add a second strong one. If the dark side is too dark, raise the weak sky, not a lamp.
- The lamp stands at 40 to 60 degrees to the side. From the camera side everything looks flat.
- Keep the lamp on the same side for a whole chapter. Change it when the story changes sides or time.
- Dust in the light (`f.air.dust`) sells the scale. Fog stays under .1 for OneLamp and Dawn, up to .2 for Night. More makes grey soup.
- `mini::farLights` puts a few soft discs far behind. Six or seven, not twenty.

## 4. Materials
Give every group its own material, so that people can tell them apart without words:
- pewter, iron, bronze, silver, gold (`mini::pewter()` and so on) for the powerful, for institutions, for monuments,
- one-colour plastic (`mini::castPlastic`) for masses, armies, teams,
- hand-painted (`mini::paintedFigure`) for persons that the viewer should care about,
- paint with chips (`mini::enamel`, `mini::toyPaint`) for vehicles; more chips = older and poorer.
Real tables have wood, paper, thread, pins, plywood edges, books. Show the edge of the board now and then: it is honest, and it reminds people that this is a reconstruction.

## 5. Framing
- Low: 9 to 25 degrees above the table. At the height of the figures they become people, from above they become pieces of a game. Use that on purpose.
- Groups in depth, not in a row: one near, one in focus, one far.
- Leave the lowest fifth of the page calm. The captions stand there.
- Sizes from shot to shot: board, group, one, detail. Then back out once, before the end.

## 6. Camera movement
| Move | Speed that feels right |
|---|---|
| Push in | 3 to 8 percent of the distance per second |
| Slide | 1 to 3 cm per second for a group, less for a detail |
| Arc | 1 to 3 degrees per second |
| Dutch tilt | under 1 degree per second, 3 to 6 degrees at the end |
All `mini::` moves already run when the shot begins and still run when it ends, so a cut never lands on a standing camera. One move per shot, plus the tilt. Shots last 4 to 7 seconds; this style is slow, and that is its strength.

## 7. Colour
Warm light, dark walnut, cold shadows, a little less colour than life (`mini::look()` does it). One strong accent for the thing the story follows, usually red: a thread, an arrow, one coat. Not two accents.

## 8. Words
- Place and date, typed, bottom left: `mini::dateline`. Only when they change.
- Words on real things look better than words on the picture: a page, a tag, a newspaper (`mini::Page`).
- Captions: `film.caption`, one short line. Nothing else.

## 9. What breaks the look
| It looks like | Because | Do this |
|---|---|---|
| A video game | everything sharp, light from everywhere | closer, longer lens, one lamp |
| Toys, funny | figures in perfect rows, bright colours, high camera | lower camera, chips, wash, depth |
| Grey soup | too much fog | fog under .1 |
| A computer picture | clean edges, no dust, empty table | scratches, folded paper, things from the desk |
| Floating models | feet above the paper or in it | things stand at y = .0008 on a sheet, 0 on the table |
| Restless | tilt or push too fast | the numbers in section 6 |
| Tasteless | weapons as heroes, effects as fun | go to the people and to the decision |
