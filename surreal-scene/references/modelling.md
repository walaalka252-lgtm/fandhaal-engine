# Building places people believe

## Contents
1. Study first · 2. Which way to build · 3. The ordinary place · 4. The impossible thing · 5. Solid forms · 6. People · 7. Free 3D models · 8. The two tests

## 1. Study first
Look at three or more real photos of that kind of place and of the hero object (research notes from step 2). Write down before you code:
- sizes as numbers: room 3.4 x 4.1 m, ceiling 2.5, window sill .85, table .74,
- what the floor, the walls and the ceiling are made of, and where they are worn,
- where the light comes from at that hour, and what it does not reach,
- five things that always lie there and nobody notices: cable, doormat, calendar, bin, leaves in the gutter,
- the three features that make the hero object this thing and not another.

## 2. Which way to build
| Subject | Best way |
|---|---|
| Street, field, room, beach, corridor, car park, sea | `place::`, changed by its plan, then your own five things on top |
| Another place: kitchen, bus stop, stairwell, classroom | walls and floors from boxes, real sizes, `f.window` for each opening. Copy the way `place::room` is written in `style.hpp` |
| Furniture, tools, crockery, signs | `prop::` or solid forms in code |
| Hero object in close-up | solid forms, `res` 250 and more, or a scanned CC0 model |
| People | far away, from behind or in silhouette with `parts::Person`; near: a scanned model |
| Animals, statues, complex machines | free 3D model |

## 3. The ordinary place
Build in this order and look after every step: ground, walls, sky and light, big things, small things, wear.
- **Not parallel, not perfect.** Turn chairs by 5 to 20 degrees, cars by 1, pictures by .5. `rnd(id)` for small differences.
- **Wear where hands and feet go:** `.dirty(.4f)` for corners, `.worn(.4f)` for edges, `place::worn(material, .3f)` for big soft stains on large floors.
- **Three depths:** something near the camera, the place, something far away (a window with daylight, trees in haze).
- **An anchor for size** in every wide picture: door, chair, kerb, step.
- **Lamps that exist:** a visible lamp for light that needs one.
- Signs, clocks, calendars and number plates are read by everybody. Leave them blank or make them right.

## 4. The impossible thing
Build it like the ordinary things, with the same care and the same wear. Then decide:
- **Where does it touch?** `sit()`. A hanging thing needs what holds it, or plain air around it, never an unclear spot near a wall.
- **What does it do to its surroundings?** Pressed ground, a wet edge, a shadow over the houses, snow on top, birds on it. One of these is enough.
- **How long has it been there?** If moss grows on it, it was always there. If the wheat is still standing around it, it came this morning. Both are good, choose one.
- Change only the broken law. A huge cup is a real cup in form, glaze and stain.

## 5. Solid forms
1. Big masses first (2 to 6 forms). Render from the final camera. Is the outline right? Fix it now.
2. Second level: the parts that make it recognisable.
3. Then edges and joints: nothing real is razor sharp, give every box a `round` value. Highlights live on round edges.
4. Then screws, seams, stitches, labels, with `vary` instead of geometry where possible.

Recipes:
- *Turned things* (bottle, lamp, bell, vase, wheel): `make::lathe`. Cups and bowls: a profile that goes up outside and down inside.
- *Cut-out things* (sign, key, leaf, wall with a window): `make::board` with holes.
- *Bent things* (handle, cable, branch, rail): `make::tube`.
- *Cloth* (curtain, flag, sheet, sail): `make::sheet` with folds from a few sines, `mat::curtain` lets light through.
- *Soft things* (cushion, bread, stone, snow drift): `meshed` with `solid::box` rounding, `melt` and a little `vfbm`.
- *Wood:* the grain runs along x; use `mat::wood(tone, lacquer, 'y')` for upright boxes, cylinders and lathe forms, `'z'` for depth. In a `make::tube` it already runs along the tube, so no axis there.
- *Many copies:* one `static const Mesh`, added often.
- *Small static things of a set* go into one `Kit`.

Keep distances honest: if you bend, scale or fold space inside `meshed`, multiply the result by .6 to .9, otherwise holes appear. Never let a formula take the root or the power of a negative number: one bad point stops the program.

## 6. People
`parts::Person` holds from about 4 metres, turned away or in side light, with real things to do: sitting at a bus stop, hanging up washing, carrying a bag. Nobody looks at the impossible thing. One person is enough, and gives size. Dress people correctly for place and time, from your research, not from clichés.

## 7. Free 3D models
Good sources: Poly Haven (CC0), Smithsonian 3D (CC0 items), Scan the World, Quaternius and Kenney (CC0, simple), Sketchfab (needs a login, filter by CC0 or CC-BY and give credit). Formats that load: glb, gltf, obj, stl, ply, without Draco compression.
```cpp
static Mesh m = Mesh::load("assets/armchair.glb"); m.fit(.95f); printf("%s", m.info().c_str());    // biggest side .95 m
f.add(m, sit(m, at(1, 0, -2).turn(-30)));      m.paint("leg", mat::wood(mat::oak(), .3f, 'y'));      m.drop("floor");      m.upright('z');
```
Give all models of a set the same finish: a new material for the worst one, `.dirty(.3f)` for all. Do not use models of famous characters, brands or game rips. Write title, author, link and licence into `credits.md`.

## 8. The two tests
1. **The boring test.** Render the place without the impossible thing and show it to somebody: "Where is this?" They should answer with a place ("a car park"), not with a comment on the picture.
2. **The one-second test.** Render the last picture, look at it for one second, look away. Can you say the sentence from the concept? If not, change in this order: camera, size, contrast to the background, light. Detail comes last.
