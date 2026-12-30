# Twelve visual styles inside tilt-shift

Mix four to six of them in a film. Two shots in a row should not use the same one. The code is a sketch: place, hero and timing come from the user's story. Everything stands in `namespace town`.

| # | Style | Good for |
|---|---|---|
| 1 | The whole place | opening, overview, last picture |
| 2 | Follow the hero | the main line of the film |
| 3 | The busy crossing | rules, systems, rush hour |
| 4 | The assembly line | how something is made, steps |
| 5 | Loading and unloading | trade, logistics, exchange |
| 6 | Arrival and departure | stations, harbours, beginnings and ends |
| 7 | The crowd | markets, festivals, votes, statistics |
| 8 | Rows and seasons | farming, growth, patience |
| 9 | One day | morning, noon, dusk and night of the same place |
| 10 | The wave | something spreads: light, news, power cut, trend |
| 11 | Compare | two places, before and after, more and less |
| 12 | The quiet corner | the human moment, the last line |

## 1. The whole place
220 to 300 m away, slow turn of 6 degrees. The hero is already there, small, in the band.
```cpp
static const Grid g; static const Site s = g.build(); light(f, When::Day); s.show(f);
f.cam = high({0, 0, 0}, 250, 14 + 6 * slow(u), 44, 80); sharpAt(f, heroPlace); hero(f, heroPlace, red, 9.4f, "bus");
```
## 2. Follow the hero
The camera follows a smoothed way, the band follows exactly.
```cpp
auto way = [&](float x) { return traffic.place(bus, clamp(x, 0, 8)); };
f.cam = high(smoothAt(way, t) + V{0, 2, 0}, 180, 20, 40, 85); sharpAt(f, traffic.place(bus, t) + V{0, 1.5f, 0});
```
## 3. The busy crossing
A `Grid` with full lanes (`g.drive(traffic, 6, 2)`), camera above one crossing, 130 m, 45 degrees. The hero stops at red, everything else flows. Good for rules: one label, one sentence.

## 4. The assembly line
`factory()` with a `Belt`: things travel along, the hero is the one in another colour. One shot per step, always from left to right.
```cpp
Belt b; b.show(f, t, box, gloss(), pal);     // your own hero box: same line, its own place mix(b.a, b.b, u)
```
## 5. Loading and unloading
`harbour()`: ship at the quay (`z = 13`, `turn(90)`), cranes, containers. Let one container travel with a `Path` from ship to lorry, slow, with a rest at every corner (`easeInOut(part(t, 1, 1.5f))` between points).

## 6. Arrival and departure
`station()` seen from the back (yaw 150 to 210), `Train::show` with `arrive()` or `depart()`. People on the platform wait in `group()`s and look at the track. Hold the camera nearly still, the train is the movement.

## 7. The crowd
`festival()` or an own square, `Crowd` with 150 to 300 people. For a statistic: one person is one unit, a group in the hero's colour walks out of the crowd and stands apart. Say it on screen.

## 8. Rows and seasons
`farm()`: rows, a tractor on `tracks[0]`, animals. The `grown` value of `rowsOf()` from .2 to .8 in three shots shows growing. Hard cuts, same camera.

## 9. One day
The same camera four times, with `When::Day`, `Golden`, `Dusk`, `Night` and `Join::Dissolve` of 1 second. The hero is on another part of its way each time. Build the place once per light, because windows glow differently (`lit`).

## 10. The wave
Something runs over the place from one point: windows go on, umbrellas open, stalls get colour. Give every thing its own time from its distance: `float k = easeOut(part(t, 1 + len(p - start) / 40, .6f));` and use `k` for size, height or `.colour()`.

## 11. Compare
Two shots with exactly the same camera and one difference: with and without trees, one lane more, before and after the bridge. Or two places side by side as two shots, with the hero at the same spot on the page.

## 12. The quiet corner
70 to 90 m, 32 degrees, few things: a bench, a tree, one person, the hero has arrived. Movement nearly stops. The last line of the narration, then two seconds of nothing but wind.
