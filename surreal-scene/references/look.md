# The look: numbers and reasons

It should look like a careful photograph of a place you know. All sizes are in metres, one unit is one metre.

## Contents
1. Light · 2. Lens and place of the camera · 3. The reveal · 4. Size and contact · 5. Colour · 6. Air · 7. Framing · 8. Movement · 9. What breaks the look

## 1. Light
- **One source that people can name:** the window, the overcast sky, one row of tubes. `mood(f, Mood::Overcast)` and its sisters set sky, air and finish in one call.
- Soft and low contrast is safest: overcast, haze, a window without direct sun, late sun. Soft light hides nothing and proves everything. Hard noon light only if the shadow is the idea.
- **The same light touches the impossible thing.** Build it before you light it, never give it a lamp of its own, unless it is itself a lamp. If it glows, its light falls on the ordinary things from the first second on, and people take it for a lamp.
- Leave shadows alone. The shadow is the proof. Check that it falls the same way as all others.
- Interiors: window light from the side, one weak warm lamp in the back, walls that get darker into the corners. Rooms without `f.window` are noisy; the places set it for you.

| Mood | Sun | Good for |
|---|---|---|
| `Overcast` | none, even sky | streets, beaches, big things |
| `Morning` | 13 degrees, haze | streets, fields, long soft shadows |
| `Noon` | 52 degrees | heat, emptiness, hard short shadows |
| `LateSun` | 8.5 degrees | fields, shadows as actors |
| `Dusk` | below the horizon | lit windows, one lamp, sea |
| `Night` | none | street lamps, car parks from outside |
| `Indoors` | 24 degrees through the window | rooms |
| `Fog` | none | sea, jetties, things that come out of nothing |

`turn` says where the sun stands: 0 behind the camera, 90 right, -65 half from the left (default), 180 against the camera. Side light shows form, light from behind shows long shadows.

## 2. Lens and place of the camera
- 28 to 50 mm, eye height (1.4 to 1.7 m), straight. Rooms 24 to 28 mm. A long lens (65 mm and more) for the belief shot, because it leaves out most of the world.
- f-stop 5.6 to 11 for the wide picture: everything sharp, like a photo somebody took to remember. f 2.8 to 4 only in the first close view.
- No wide-angle distortion near the edges: keep people and round things in the middle third under 24 mm.
- No tilt. Verticals stay vertical: look straight and use `cam.shiftY` for high things.

## 3. The reveal
Three parts: hold 3 to 4 s, move 6 to 9 s, rest 3 to 5 s. `Reveal` does the timing, with a soft start and a soft stop.

| Move | Use it when | Call |
|---|---|---|
| Pull back | the world around the thing is the surprise | `Reveal::back(near, far, hold, move)` |
| Crane | the ground shows it: shadows, patterns, number, size | `Reveal::crane(low, high, hold, move)` |
| Turn | it stands beside us all the time | `Reveal::turn(cam, to, hold, move)` |
| Walk past | something ordinary hides it: a pillar, a car, a door | a `Path` or `Reveal::back` along the wall |
| Nothing moves | light, a door or fog uncovers it | the camera stands still, the thing in front moves |

- The impossible thing should enter in the **second half of the move**, from the edge of the frame, and be complete just before the camera stops.
- The camera does not aim at it. It arrives at a picture in which the thing has its place, usually off-centre.
- Speed grows with the distance. A pull-back that covers the same metres every second looks like it starts with a jump; `Reveal` grows the distance by the same share every second instead.
- `cam.sees(point)` tells you the second in which a point comes into the frame. Use it for `f.wrong()`, for the sound and for the narration.

## 4. Size and contact
People measure with things they know. Every wide picture needs two of them near the impossible thing: a door (2.04), a chair (seat .45), a step (.17), a kerb (.12), a car (4.2), a cup (.075), a person.

A thing that is far too big is believed when
1. **the material has its real grain.** Patterns are in metres, so `at(..).size(40)` keeps scratches and wood grain at true size. This says: somebody built it that big. `mat.sized(40)` blows the pattern up too. This says: we have become small. Decide.
2. **it touches the ground.** `sit(mesh, place, ground)` puts it down exactly and sinks it in a little. `pressed(ground, at, radius)` darkens the ground around it, `ring(radius, width, height)` is the earth it pushed aside. Heavy things sink 1 to 3 percent of their height.
3. **there is air in front of it.** Haze makes the far side paler. A thing 40 m tall without any haze looks 40 cm tall.
4. **everything is in focus.** Blur behind a big thing says "miniature".
5. **it is partly hidden** by something ordinary: a roof, a wire, a branch.

A thing that is too small, too many, upside down or in the wrong room needs the same: contact, shadow, dust, and something ordinary in front of it.

## 5. Colour
- Quiet: saturation .8 to .9, one colour family for the place, one small warm accent. `calm()` is the finish behind all moods.
- The impossible thing has an ordinary colour. If it is the only red thing, everybody waits for it.
- No teal and orange, no purple, no vignette that you can see.
- Snow, sand and white rooms: the measured brightness makes them grey. Raise `f.look.exposure` by .5 to 1.

## 6. Air
Very little: `f.air.fog` .002 to .005 outside, 0 to .01 inside. It gives depth and size. Visible fog only when the weather is fog. No light shafts: they say "miracle".

## 7. Framing
- Calm geometry: horizon level, a third of the picture empty (wall, sky, sand). The empty part is where people start to listen.
- First picture: medium close, simple, almost dull. Last picture: wide, ordered, everything in its place.
- The impossible thing takes 8 to 35 percent of the last picture. Smaller is missed on a phone, larger has no world around it.
- Leave it a border: complete in the frame, or cut off on purpose by something ordinary.

## 8. Movement
- The camera moves slowly or not at all. `Reveal` lets even a still frame creep a little, so it never feels like a photo.
- One thing in the picture lives: curtain, steam, water, a lamp that hums, leaves, a slow cloud. One, not five.
- The impossible thing usually does nothing. If it moves, then as if it always did.
- 24 frames per second. Cuts are hard and rare. No dissolves, no speed changes.

## 9. What breaks the look
| It looks like | Because | Do this |
|---|---|---|
| A fantasy poster | glow, purple, fog, wide dramatic sky | overcast light, plain colours, normal lens |
| A computer picture | everything new, clean and straight | wear, dirt in corners, one chair not pushed back, slightly turned things |
| A collage | the thing has other light or no contact | same lamp, `sit`, `pressed`, dust, something in front of it |
| A joke | the reveal is fast, or the thing is funny | 7 s of movement, silence, a thing with weight |
| A riddle | nobody sees what is wrong | bigger, simpler, more contrast to its surroundings |
| A toy | blur, no haze, giant grain | deep focus, haze, true grain, real things for scale |
