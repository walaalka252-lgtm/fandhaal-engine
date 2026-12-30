# The look: numbers and reasons

One unit is one real metre. A car is 4.4 long, a house of three floors 11 high, a person 1.8.

## Contents
1. Why it works · 2. The lens and the band · 3. Height and distance · 4. The hero · 5. Colour · 6. Light · 7. Movement · 8. Camera · 9. Words · 10. What breaks the look

## 1. Why it works
A close-up photo of a model has a sharp zone of a few millimetres. A photo of a real town from the air is sharp everywhere. Give a town the thin zone and it becomes a model. Everything else helps the same lie: view from above, clean colours, clear shadows, simple shapes, small quick movements.

## 2. The lens and the band
`town::high()` is a real lens: enormous for the size of the town, with its plane of focus leaning against the ground. So roofs that stand up into the picture blur correctly, which a simple blur over the picture cannot do. `town::sharpAt(f, point)` puts the line on the hero and adds a light band blur in the finish, which hides noise and makes the edges softer.

| Number | Good | Effect |
|---|---|---|
| `blur` in `high()` | .7 to 1.2 | 1 strong. Over 1.4 nothing can be recognised, under .5 the toy feeling is gone |
| `width` in `sharpAt()` | .14 to .26 | height of the band as a share of the picture |
| `extra` in `sharpAt()` | .3 to .7 | additional blur from the finish |

Lamps in the blur become soft discs. That makes dusk and night so pretty in this style.

## 3. Height and distance
| What | Distance | Angle | Lens |
|---|---|---|---|
| The whole place | 220 to 300 m | 38 to 50 | 70 to 85 mm |
| A quarter, the hero in traffic | 150 to 210 m | 35 to 45 | 85 mm |
| The hero and the people around it | 70 to 120 m | 30 to 40 | 85 to 100 mm |
- Under 25 degrees you see the horizon and houses hide the streets. Over 60 it becomes a map.
- A street is visible when houses in front of it are lower than its distance to them: low houses in front, high ones at the back. `Grid` does this with `low` and `high`.
- `yaw` 10 to 35 degrees gives diagonal streets, which look better than straight ones.

## 4. The hero
- At least 60 units long on the page, better 80 to 140.
- Its colour is strong and appears nowhere else. Its form is simple: a bus, a boat, a balloon, a crate, a coat.
- It is in the picture from the first second to the last, and it does something: starts, turns, waits, arrives.
- It enters from a side and looks into the free part of the picture. Two thirds of the space lies in front of it.

## 5. Colour
- `town::Palette(heroColour)` gives 10 to 12 clean colours without the hue of the hero. Use `pick(i)` for everything: cars, roofs, awnings, shirts.
- Ground and streets stay quiet and a little cool. Houses light and warm. Small things carry the strong colours.
- Yellow hero: no wheat fields, no yellow lines. Green hero: no parks. Red is the easiest, orange and yellow work at sea, white works at night.

## 6. Light
| `town::light(f, When::...)` | Mood | Needs |
|---|---|---|
| `Day` | clear, cheerful, explaining | nothing |
| `Golden` | arrival, end of work | long shadows, `lit` a little |
| `Dusk` | the best light for towns: blue air, warm windows | `lit = litOf(When::Dusk)`, `site.show(f, lampsOf(When::Dusk))` |
| `Night` | quiet, secret, neon | the same with `When::Night` |
The sun stands at the side (`turn` -40 to -75), so every small thing has a long clear shadow. Shadows are half of what one sees from above.

## 7. Movement
- Everything moves on paths, with easing: `Traffic` works out the drive once, with distance, braking and red lights. `Crowd` walks in lanes. `Boats` and `Train` follow their ways.
- Speed: `pace` 1.3 to 2. That is the time-lapse feeling. More than 2.5 looks like insects. For a real time-lapse of a day, change the light in cuts or dissolves, not the speed.
- No thing moves more than 1 to 2 percent of the picture width per picture. `check` warns.
- 60 to 200 moving things are plenty. Movement in all three zones, also in the blur.

## 8. Camera
- One slow movement: turn 4 to 8 degrees in a shot, or drift along with the hero (`town::smoothAt`), or come 10 percent closer.
- The camera follows softly and late. The hero may wander in the picture, the band follows exactly.
- Between chapters: a hard cut to another place, with the hero at the same spot on the page.

## 9. Words
Few. A small label at the hero or at a building: take the page position from `f.page(point)`, a short line, `f.label(...)` with even padding. Labels in the sharp band only. Captions at the bottom, over the blur, are easy to read.

## 10. What breaks the look
| It looks like | Because | Do this |
|---|---|---|
| A drone photo | too much is sharp | blur 1, narrower band |
| A city game | flat light, everything same size, no blur | sun from the side, long lens, band |
| A photo with a filter | blur only in the finish | `high()` with real blur, less `extra` |
| Ants | things too small, too fast | closer, `pace` 1.35 |
| Jumps | positions from steps or random numbers per picture | paths, `Traffic`, `rnd(id)` |
| Chaos | five strong colours in big areas | quiet ground, colour only on small things |
| Where is the hero? | hidden, small, same colour as others | change `yaw`, go closer, `Palette` |
| Empty | houses without life | people, parked things, crates, trees, lamps |
