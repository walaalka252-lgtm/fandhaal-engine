# The words of film.py

Units: the table is flat, x = right, y = away from the camera, z = up. A person is about 0.45 high, a house 1 to 1.8, a big ship 2.7 long. The camera stands at y = -4 to -7 and looks to y = 0. Behind y = 7 is background. `t` = second of the film when it comes; `say("words", after)` gives it. `look` of people: 0 = to the camera, 90 = right. Every thing returns an object: `rise(tree(2, 1), say("geed"))`.

```python
FILM = dict(aspect="16:9" or "9:16", voice="voice.m4a", footage=None or "footage.mp4", sounds=True, subtitles=True)
paper(t0, t1, function)      # a paper scene
person(t0, t1)               # the speaker (needs footage)
```

## Movements (they take an object and add up; times are seconds of the film)

* `rise(o, t, d=1.0)` : lies flat on the table and stands up at t
* `pop(o, t, d=1.2)` : grows out of the paper like a pop-up book at t
* `come(o, t, d=.9)` : small things: grow softly into place at t
* `lower(o, t, d=1.35, high=4.2, until=None)` : comes down from above on its strings at t (and goes up again at until)
* `drift(o, vx=0, vy=0, t0=0, rock=.0, bob=.0)` : moves slowly all the time (units a second); t0 = the moment when it is on the place where you put it; rock and bob for boats
* `glide(o, t0, t1, dx=0, dy=0, dz=0, turn=0)` : from its place to a new place between t0 and t1, soft at both ends; turn in degrees
* `tip(o, t0, t1, deg, axis='y')` : tilts by deg degrees (a scale, a lid, a door: axis x, y or z)
* `walk(o, v=.1, t0=0)` : a person or an animal walks into the direction it looks: v units a second
* `live(o, a=1.0)` : breathes a little, so nobody stands frozen
* `spin(o, deg=20, axis='z')` : turns all the time
* `route(pts, t0, t1, rider=None, dash=True, z=.035)` : a burnt-red dashed way is laid over the map from t0 to t1; the rider (a boat, a car, a person) goes at its tip

## Words in the picture

* `title(text, x, y, t, h=.8, z=.03, turn=0, step=.17)` : big die-cut letters that stand up one by one: a name, a year, a number. Returns their width
* `label(lines, x, y, z, t, w=1.4, turn=0, kraft=False, until=None)` : a torn paper with one or two lines that comes down on two red strings; z = its middle
* `flag(text, x, y, t, w=.85, z=.03, high=.72)` : a small paper on a stick, pinned on a place of the map
* `calendar(text, x, y, t, s=1, z=.03)` : a block calendar page with a big number or a short word (its leaf comes at t)

## The place: ground, wall, depth

* `table(m='darkwood', z=-.12)` : the table: darkwood | newspaper | kraft | cream
* `wall(kind='letters', y=10.5, x0=-15, x1=15, seed=2, n=60)` : the wall far behind: letters | newspapers | photos | maps | night | plain
* `map_sheet(lon0, lat0, lon1, lat1, width=16, x=0, y=2)` : a chart of a real part of the world on the table (north = back). Returns P(lon, lat) -> (x, y) on the table
* `shore(coast=None, w=18, h=13, x=0, y=1, seed=53)` : an invented place seen as a chart: sea left, land right; coast = [(y, x), ...] from front to back; None = only land
* `open_book(coast=((-3.5, -2.5), (0, -1.5), (3.5, -.3)), seed=55)` : a big open book (10.4 x 7); things stand on it at z = BOOK_Z. coast=None: only land
* `sheets(pts, seed=1, z=.06)` : loose old papers on the table: [(x, y, turn in degrees)]
* `edge(x, y, high, w=3, seed=1, paper='letter0')` : a torn strip standing close to the camera, out of focus: gives depth. high = its height
* `hills(y=7.5, paper='letter1', high=1.6, x0=-13, x1=13, seed=9)` : torn paper hills far behind
* `clouds(y=6.2, xs=(-5, -1.5, 2.5, 6), size=1.2, z=.6, papers=('blue', 'cream'), move=.04)` : flat paper clouds that drift
* `hang(kind, x, y, z, size=.2, paper='gold')` : on a thread from above: star | moon | sun | heart | drop | leaf
* `night_sky(y=8.6)` : the wall, moon, stars and clouds of a night (with light("night"))
* `ripples(x0, x1, y0, y1, n=20, z=.03, seed=3)` : small paper waves on a chart's sea
* `rolling_sea(papers=None, rows=((-2.5, .36), (-1.75, .33), (-1.05, .30), (-.35, .28), (1.05, .32), (1.8, .36), (2.7, .42), (3.7, .48), (4.8, .55)), w=17)` : rows of big curling waves cut from paper, foam on each crest, rolling against each other; a ship lies at y = .45

## Buildings and nature

* `house(x, y, w=1.1, d=.9, h=1.2, face=1, turn=0, z=.03)` : a stone house, flat roof with battlements; face 0 = wide with arches, 1 = three floors, 2 = low arcade, 3 = tower house
* `town(pts, t, z=.03, seed=1, span=1.4)` : houses that pop up one after the other from t on: [(x, y)]
* `mosque(x, y, s=1, z=.03)` : mosque with domes and a minaret (1.7 wide, 3 high)
* `round_tower(x, y, s=1, z=.03)` : a round stone tower (2.5 high)
* `modern_block(x, y, w=1, d=.9, h=2.4, z=.03, paper='grey')` : a tall building of today: rows of windows
* `tent(x, y, s=.9, turn=0, paper='cloth1', z=.02)`
* `palm_tree(x, y, s=.9, z=.03)`
* `tree(x, y, s=1, z=.03, paper='olive')` : a round tree of crossed paper discs
* `mountain(x, y, r=.9, h=1.0, paper='letter0', seed=3, z=.02)` : a crumpled paper mountain, r = radius, h = height
* `smoke(x, y, z, s=1.0, n=5)` : curls of grey paper smoke that rise (a chimney, a fire, incense)

## Ships and vehicles

* `boat(x, y, look=0, s=1, seed=1, z=.02, crew=0)` : a small dhow (look: 0 = to the right); give it to route() as rider, or glide / drift it
* `big_dhow(x=0, y=.45, look=0, s=1, z=.05, lamp=False, traveller=True)` : a large sailing dhow with two sails and a crew (2.7 long, 2.4 high); lamp = a burning lantern (for the night)
* `steamship(x=0, y=.55, look=0, s=.8, crew=True)` : a steamship with masts, funnels and paper smoke (4.6 long, 3.2 high before s)
* `car(x, y, look=0, s=1, paper='red', z=.03)` : a small old car (0 = to the right)
* `paper_plane(x, y, z, s=1, look=0)` : flies: use glide on it

## People and animals

* `someone(x, y, look=0, s=1.0, kind='man', pose='stand', z=.03, robe=False, light=False, clothes=None, par=None)` : a small person. look: 0 = to the camera, 90 = right, -90 = left, 180 = away. kind man | woman (covered); pose stand | wave | carry | staff; robe = long white dress; light = fair skin; clothes = (lower, upper) stuffs
* `crowd(pts, z=.03, s=.92, seed=5, women=.35)` : several small people: pts = [(x, y)]
* `a_camel(x, y, look=180, s=1, z=.03, load=True)`
* `a_sheep(x, y, look=180, s=1, z=.03)`

## Things

* `a_barrel(x, y, s=1, z=.03)`
* `a_crate(x, y, s=1, turn=0, z=.03)`
* `a_sack(x, y, s=1.2, z=.03)`
* `books(x, y, n=4, turn=0, z=-.05, seed=1)` : a stack of old books (put them behind)
* `compass(x, y, s=1, z=.05)` : a compass rose lying on the table
* `coins(x, y, n=8, r=.16, z=.03, stack=True)` : a stack (or a loose handful) of paper coins
* `banknotes(x, y, n=5, z=.03, turn=0)`
* `clock(x, y, s=1, t0=0, t1=8, hours=3, z=.03)` : a standing paper clock; its hands turn by `hours` between t0 and t1
* `balance(x, y, t0, t1, deg=14, s=1, z=.03)` : a pair of scales; the beam tips by deg between t0 and t1 (positive: the right side goes down)
* `ladder(x, y, h=2.2, s=1, z=.03, lean=12)`
* `door(x, y, t0, t1, s=1, z=.03, deg=-75)` : a door in a frame that opens between t0 and t1, warm light behind it
* `bars(values, x, y, t, w=.55, gap=.2, high=1.8, z=.03, papers=('grey', 'grey', 'red'), names=())` : paper columns that grow one after the other from t: values = the numbers that are said; names = small papers on them
* `arrow(x, y, z, t, w=1.2, deg=0, paper='red')` : a thick paper arrow that points to the right (deg turns it: 90 = up, 180 = left)
* `envelope(x, y, s=1, z=.05, turn=0)` : a letter with a red seal, lying
* `cloth_roll(x, y, L=.8, r=.10, paper='cloth1', turn=0, z=.03)`

## Pictures of the user

* `photo(path, x, y, t, w=1.6, z=.03, turn=0, standing=True)` : a picture of the user as an old print on card; stands (or lies) on the table from t on
* `cutout(path, x, y, t, h=1.8, z=.0, turn=0)` : a person or thing of the user (PNG with a transparent background) as an old printed cut-out with a white rim and a red paper behind it; stands up at t

## Light and camera

* `light(name)` : "left" (day) | "right" | "evening" | "cold" | "night": one in every scene
* `camera(keys)` : [(time, (x, y, z), (look at x, y, z), sharp on (x, y, z) or None)]: one slow, unbroken move. Times in seconds of the film

## Papers (for every `paper=` and `clothes=`)
`kraft cream grey red wood darkwood lightwood stone white teal foam blue navy gold leather ink olive sea news0-3 letter0-3 cloth0-3`

## Your own models
Make an `empty("name", (x, y, z))` as its root, put parts on it with `par=root`, return `mover(root)`; then every movement works on it. `stuff("red")` gives a paper.
* `box(width, depth, height, stuff, root, (x, y, z), (rx, ry, rz))` : stands on its z
* `lathe([(radius, z), ...], stuff, root, (x, y, z), (rx, ry, rz))` : round things: pots, lamps, wheels, cups
* `poly([(x, z), ...], thickness, stuff, root, (x, y, z), edge=WH)` : a flat shape cut from card, standing, with a pale cut edge: signs, fish, leaves, flames, shields, silhouettes
* `wire([(x, y, z), ...], radius, stuff, root)` : string, sticks, ropes (red string: `STR`)
* `torn(width, height, stuff, seed, par=root, loc=(x, y, z), rot=UP)` : a sheet with torn edges; `rot=UP` stands, without it lies
```python
def fish(x, y, z=.6):
    r = empty("fish", (x, y, z))
    poly([(-.5, 0), (-.7, .2), (-.7, -.2), (-.5, 0), (-.2, .2), (.3, .15), (.5, 0), (.3, -.15), (-.2, -.2)][3:], .05, stuff("blue"), r, edge=WH)
    poly([(-.45, 0), (-.72, .2), (-.66, 0), (-.72, -.2)], .05, stuff("red"), r, edge=WH)
    return mover(r)
drift(fish(0, 0), vx=.15, t0=6, rock=.05, bob=.04)
```