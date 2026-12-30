# The words of film.py

Units: the map lies flat, x = right, y = away from the camera, z = up; the land is at z = .10. The interesting part is x -6 to 6, y -3 to 5. A house is .6 high, a figure .9, a photograph 1.3 + frame. `t` = second of the film when it comes; `say("words", after)` gives it. `turn` in degrees. Every thing returns an object: `rise(tree(2, 1), say("geed"))`. **A model is not seen moving up unless you call `rise` or `place`: without it, it stands there from the beginning.**

```python
FILM = dict(aspect="16:9" or "9:16", voice="voice.m4a", footage=None or "footage.mp4", hud="Faylka kiiska 001", red=["key", "words"], theme="navy", sounds=True, subtitles=True)
scene(t0, t1, function)      # a 3D scene, 6 to 45 seconds
person(t0, t1)               # the speaker (needs footage)
```
`theme`: navy (the look of Case File; keep it) | sepia | teal, only when the person asks for other colours. In a scene `PORTRAIT` is True in 9:16.

## The ground (one of these is the first line of every scene)

* `world_map(lon0, lat0, lon1, lat1, width=13)` : the real map: the part between these corners is `width` units wide with its middle at (0, 0), north = away from the camera. Returns P(lon, lat) -> (x, y)
* `dark_table(w=15, d=11)` : no map: a dark raised table with a lit edge, for ideas, work, money, lessons, things without a place

## Words, numbers, photographs

* `year(n, t, x=0, y=-3.0, z=4.2, start=None, until=None)` : the big turning drums: a year or a number (2 to 5 figures) that stops at t. Best as the opening: the camera looks at it at height z, then dives under it. The map stays dark until then
* `letters(s, x, y, t, h=.34, turn=0, z=LZ, until=None)` : block letters that stand up out of the map: a place, a name, a year, a price
* `photo(src, x, y, t, caption='', h=1.3, turn=0, link=True)` : a photograph in a cream frame stands up out of the map at t; a glowing red thread runs from the photograph before it (link=False: no thread)
* `stamp(ph, s, t, turn=9, z=.62)` : a red rubber stamp comes down on a photograph (or on a folder, a note) at t
* `note(lines, x, y, t, h=1.05, turn=0, head='')` : a typed index card: 1 to 5 short lines of what is said

Made photographs for `photo(...)`: `empty_wall` (hooks where a picture hung), `corridor` (a man with a case against the light), `platform` (men beside a train), `palace` (a large old building), `trunk`, `desk` (a man at a lamp), `harbour` (steamship, dhow, people), `street` (flat houses, a mosque, people), `people` (a crowd), `dunes` (acacias, a traveller), `portrait` (a man's dark shape). Any model alone: `photo('model:clock', ...)`, `photo('model:ship(kind="dhow")', ...)`. Your own: a function of film.py that builds with the same models (real size: a figure of `figure(s=1)` is .9 high) and ends with `shoot`:

```python
def the_well():
    open_air(); cyl(.7, .6, model, None); figure(1.2, .3, 1, 20); figure(-1.1, .5, 1, -30, 'woman'); mist()
    shoot((0, -4.2, 1.3), (0, 0, .7), tall=False)
photo(the_well, 2, 1.5, say('ceelka'), 'ceelka')
```
* `room(wall=.36, floor=.22, light=-1, depth=0.1)` : a floor, a wall behind, one soft lamp from the left (-1) or right (1)
* `open_air(sky=.62, ground=.30)` : a pale sky, an open ground, soft daylight
* `mist(y0=-2, y1=16, n=7, v=.55, a=.10)` : thin veils one behind the other: distance
* `man_with_hat(x=0, y=0, h=1.85, m=None)` : a man in a long coat and a hat against the light (a flat dark shape: only from the front or the back)
* `shoot(pos, look, lens=40, tall=True, bright=0.0, blur_at=None, f=1.6)` : the photographer: where the camera is, what it looks at; tall=False: a wide picture; bright = lighter (+) or darker (-); always the last line

## Glowing red lines

* `place(name, x, y, t, what=None, h=.34, r=.85)` : a place of the map: target, model (rises 0.6 s before t) and its name in block letters in front
* `target(x, y, t, r=.85, high=None, until=None)` : the red target that closes round a place at t, and the mark that stands over it (high = its foot; None = no mark)
* `route(pts, t0, t1, rider=None, z=LZ, track=False, lead=.55)` : a glowing red dashed way over the map; rider = a train, ship, car, plane or person (or a list: the wagons after the engine) that travels on it from t0 to t1. track=True lays rails. Over the sea z=.02. Returns at(t) -> (x, y) of the front, for the camera
* `thread(a, b, t)` : a glowing red thread between two things (their tops) or points (x, y, z), from t on
* `dots(n, x, y, t0, t1, lost=0, t2=None, cols=None, wide=3.6, z=.45)` : an upright wall of glowing points that counts n between t0 and t1; then `lost` of them turn red (from t2 on, 1.5 s)

## Models

* `museum(x=0, y=0, s=1, turn=0)` : a palace with columns: museum, court, bank, parliament, university
* `house(x=0, y=0, s=1, turn=0)` : a small house with a gable roof and lit windows
* `flat_house(x=0, y=0, s=1, turn=0, seed=1)` : a house of East Africa, Arabia or an old town: flat roof with a low wall
* `town(pts, t, s=.9, seed=1, kind='flat')` : houses that come up one after the other from t: [(x, y), ...]; kind = flat | gable | tall
* `block(x=0, y=0, s=1, turn=0, floors=7, seed=1)` : a tall building of today: office, ministry, hotel, bank
* `mosque(x=0, y=0, s=1, turn=0)` : a mosque: dome and minaret
* `tower(x=0, y=0, s=1, turn=0)` : a round stone tower: fort, lighthouse, prison
* `factory(x=0, y=0, s=1, turn=0)` : a factory with two chimneys: work, industry
* `train(n=2, s=1.35)` : a steam engine with n wagons, for route(..., rider=train(2), track=True)
* `ship(x=0, y=0, s=1, turn=0, kind='steam')` : kind = steam (a steamship) | cargo (containers) | dhow (one slanting sail)
* `car(x=0, y=0, s=1, turn=0, kind='car')` : kind = car | truck | bus
* `plane(x=0, y=0, s=1, turn=0, high=1.3)` : an aeroplane; on a route it flies in a bow, `high` units above the map in the middle
* `figure(x=0, y=0, s=1, turn=0, kind='man', m=None)` : a standing figure without a face, about .9 high: kind = man | hat (long coat and hat, old times) | woman (long dress and headscarf) | child
* `crowd(pts, t, s=.75, seed=3, women=.4)` : people who come up one after the other from t: [(x, y), ...]
* `trunk(x=0, y=0, s=.52, turn=16)` : a leather trunk; open_(o, t) lifts the lid and light comes out
* `folder(x=0, y=0, s=1, turn=0, title='')` : a case folder lying on the map with papers in it, title on its cover; open_(o, t)
* `book(x=0, y=0, s=1, turn=0)` : an open book
* `clock(x=0, y=0, s=1, turn=0, t0=None, t1=None, hours=3)` : a round standing clock; its hands run `hours` hours between t0 and t1
* `coins(x=0, y=0, s=1, n=9, stacks=3, seed=2)` : stacks of coins
* `bars(values, x, y, t, names=(), wide=.5, high=1.7, gap=.18, last_red=True)` : standing columns that grow one after the other: numbers that are said
* `scales(x=0, y=0, s=1, turn=0, t0=None, t1=None, deg=14)` : a pair of scales: justice, a choice; tips by deg between t0 and t1
* `gavel(x=0, y=0, s=1, turn=-25, t=None)` : the hammer of a judge; strikes at t
* `lock(x=0, y=0, s=1, turn=0, t=None)` : a padlock; opens at t
* `phone(x=0, y=0, s=1, turn=0, text='', image=None)` : a standing phone with a lit screen: a picture (image=path) or a short word on it
* `laptop(x=0, y=0, s=1, turn=0, text='')` : an open laptop with a lit screen
* `photo_camera(x=0, y=0, s=1, turn=0)` : an old photo camera
* `bulb(x=0, y=0, s=1, turn=0, t=None)` : a light bulb; comes on at t (an idea, electricity)
* `tree(x=0, y=0, s=1, turn=0, kind='tree')` : kind = tree | palm | acacia
* `mountain(x=0, y=0, s=1, turn=0, seed=1, snow=True)` : a mountain
* `door(x=0, y=0, s=1, turn=0)` : a door in its frame, light behind it; open_(o, t)
* `ladder(x=0, y=0, s=1, turn=0, lean=14)` : a ladder: effort, steps
* `hourglass(x=0, y=0, s=1, turn=0)` : a sand glass: time runs out
* `cup(x=0, y=0, s=1, turn=0)` : a trophy: victory, success
* `envelope(x=0, y=0, s=1, turn=0)` : a standing letter with a red seal
* `flagpole(x=0, y=0, s=1, turn=0, m=None)` : a flag on a pole (plain red; no real flags are drawn)

## Movements (they add up; times are seconds of the film)

* `rise(o, t, d=1.1, deep=None)` : comes up out of the map at t
* `sink(o, t, d=1.0)` : goes back into the map at t
* `open_(o, t, d=1.8)` : opens a trunk, a folder, a door, a safe or a book at t
* `glide(o, t0, t1, dx=0, dy=0, dz=0, turn=0)` : from its place to another, soft at both ends
* `tip(o, t0, t1, deg, axis='x')` : leans or swings by deg degrees round its axis (x, y or z)
* `spin(o, deg=12)` : turns slowly all the time

## Camera

* `camera(keys, lens=None)` : one flight without a stop: [(t, (x, y, z) where the camera is, (x, y, z) what it looks at), ...]; begin before the scene and end after it

## Building your own model

When a thing is missing, build it from these (materials: `model dark steel cream ink pale red lamp_ warm leather brass green black`; `M(name, colour, roughness, metal=, em=)` makes a new one):

* `e = new_model('well', x, y, s, turn, top, r=.5)` : the root; top = its height, r = the circle without studs. Give it as parent (`par`) to all parts, return it
* `cube(w, d, h, m, par, loc, rot)` : stands on loc; `cyl(r, h, m, par, loc, rot, r2=)` ; `lathe([(r, z), ...], m, par, loc, rot)` : a turned shape
* `poly([(x, z), ...], thickness, m, par, loc)` : a flat cut-out standing up; `wire([(x, y, z), ...], r, m, par)` : a rod or rope; `quad(w, h, m, loc, rot, par)` ; `text3(words, h, loc, UP, m, par=par)`
