# Three worlds for the 3D film

Open `references/look_worlds.jpg` first: that is the level.

The 3D parts are not filmed in one plain "real size" all the time. A story is seen in **three worlds**, and a film mixes them. The people are the same in all of them (their faces, cloth, hair and movement do not change); the size of the things round them, the stuffs, the lens and the camera do.

| world | what one sees | take it for |
|---|---|---|
| **model** (`s.table`) | people and vehicles as models on a map table, with pins, coins, thread, books as big as houses round them; macro lens, dark room, one warm lamp | who is who, a meeting, a deal, a journey, a fight before it begins, evidence, power |
| **town** (`Town`, `s.high`) | a whole town, harbour or market from above through a tilted lens: one sharp strip, soft above and below, bright clean colours, everything moves | where are we, trade, traffic, many people, a city waking up, change |
| **too big** (`s.giant`, `s.reveal`) | an ordinary place at eye height; the camera goes back and one thing stands there far too big | the idea of the sentence: money, debt, a secret, fame, time, fear |
| real size (`shots-3d.md`) | rooms, streets, sea | what happened, faces, hands, talk |

**A film part of 6-9 shots:** 2-3 model shots, 1-2 town shots, at most 1 too-big shot, the rest real size. Two shots of one world in a row only when they show the same place from another side. The first and last shot of a part are small pictures on the table for a moment: model and town read best there.

## 1 The model on the table
```python
def the_council(s):
    s.table('table_walnut',seamap(),light='lamp'); g=s.g; g.bev=.004; y=.14          # table, map on it (a picture array), light. y: the top of the map
    A=s.person('robe','talk',(-1.5,disc(g,-1.5,.1,.60,.12,'walnut_gloss',y),.1),1.1,seed=3)   # disc() is the wooden foot and gives back its height
    a=pin(g,-3.2,-1.6,y=y); b=pin(g,3.9,-2.6,y=y); thread(g,a,b); coin(g,.2,1.7,.55,'gold_cast',y); tableprop(g,'books',6.6,-7.6,-.35,2.2)
    s.arc((.3,1.0,-.2),-14,6,13,11.8,focus=A); s.roll(0,2.5); s.face(A,1,1.3,d=4.5)
```
* **Size:** people stay 1.7 m; 1 m here is 3 cm on the table. A pin is 1.2 m high, a coin 1 m wide, a pencil 6 m long, a sheet of paper 6 x 8.5 m, a book 7 m. That difference is the whole charm: **in every picture at least one thing of the table's own size**, best half out of focus in front (z 1.5-4) and one behind (z -5..-9).
* `s.table(top, map=None, size=(30,22), ry, air='table'|'table_cold', light='lamp'|'window'|'pool'|'two', i=1, cool=.6)`. tops: `table_walnut table_oak table_mahogany table_teak table_ebony table_grey`, `velvet:green`, `leather:40-58-48`. A map is a picture: `np.asarray(GM.chart(GM.Map((west,south,east,north),3400),'sepia',names))[...,:3].astype(np.uint8)` (`import geomap as GM`).
* **Light:** `lamp` warm from the left, thin cold edge · `window` morning sun with the shadow of the bars · `pool` from straight above, for deals and interrogations · `two` warm against cold, for two sides. Faces turn dark under a table lamp: `s.face(person,side,i=1.3-2.2,d=4)` after the camera for the one it is about.
* **Things:** `disc(g,x,z,r,h,mat,y)` foot · `pin(g,x,z,mat,h,y)` gives its head · `thread(g,a,b,mat)` · `coin` · `ring` (`flat=False` stands) · `pencil` · `casing` (empty case, only for war and crime) · `wedge(g,x,z,w,h,ry,pic=)` standing card · `paper(g,x,z,w,d,ry,pic=)` · `tableprop(g,name,x,z,ry,k,y)`: compass magnifier ruler books coins key candle cup hourglass glasses rope opener stampblock envelope (k 1.4-2.3).
* **Stuffs of models** for vehicles, statues, bases, never for the people: `enamel:green,.7` (chipped model paint, second number = chips 0..1), `toy:red`, `card:cream`, `plywood`, `pewter lead iron bronze brass_cast gold_cast copper_cast silver_cast iron_rusty`. `car(s.M,'jeep','enamel:green,.7',True)` on a big `disc`, `s.thing(dhow(s.M,13,'sail'),(0,y+.7,0),.25,k=.46)` on two blocks of wood.
* **Smoke** is cotton wool and stands still: `cotton(s,(x,y,z),r,n,col,dens)`.
* **Lens:** `s.table` sets a macro lens (85 mm, f 5.6). `s.lens_macro(f,mm)`: f 4 = very soft, 8-11 = more is sharp; mm 60 wide, 100 near. About a quarter of the picture is sharp. Far lights and dust come by themselves (`s.farlights(n)`, `s.dust(n)`).
* **Camera** low, 9-16 degrees over the table, 9-20 m away. `s.push(to,az,el,d0,d1)` slowly nearer (10-20 % of the way in one shot) · `s.slide(to,az,el,d,by)` sideways 2-3 m · `s.arc(to,az0,az1,el,d)` round it, 10-20 degrees · `s.roll(a,b)` leans by 2-4 degrees · `s.rack(A,B,second,1.4)` the sharpness goes from one person to the other on the word that names him.
* **Test:** cover the people with a finger: does the rest prove that this is a table? If not, put in a pin, a pencil, the edge of the map.

## 2 A town through the tilted lens
```python
def harbour(s):
    s.model('model_gold'); T=Town(s,4,2,seed=9,sea='front',style=('coral','villa'),market=(1,1),park=None,cars=24,people=150)
    B=dhow(s.M,16.,'sail'); s.rocking(B,(4,-1.5,T.quay+26),2.9,heave=.1,speed=(-1.4,0,0)); s.high((2,0,T.quay-4),190,-18,38,az1=-10,band=.18)
```
* `s.model('model'|'model_gold'|'model_night')` morning, late afternoon, night. `Town(s,nx,nz,bx,bz,rd,style,seed,park=(i,j)|None,market=(i,j)|None,sea='front'|None,cars,people,lit,floors,old)`: blocks of houses, a park with a fountain, a market of striped stalls, moving cars and walking people. styles: coral (white and sand-coloured houses of the coast), europe, brick, modern, villa. **`old=True` for stories before cars**: streets of sand, palms, camels. After it `T.X, T.Z` are the middles of the blocks, `T.rx, T.rz` of the streets, `T.quay` the edge of the quay.
* `s.high(to,d,az,el,az1,d1,band,blur,sharp)`: `d` 110-130 one market, 170-210 a quarter; `el` 36-48, never the horizon; `band` .15-.22 = how much of the height is sharp; it lies on `to` or on `sharp` (a place, or `lambda i:` a place that moves).
* **One hero** in a colour that nothing else has, in the sharp strip (a red bus: `s.move(lambda i: put(BUS,(x+v*i/24,0,z),yaw))`).
* Night: `lit=.7`, small lamps (`s.lamp(..,shadow=0)`) over market and crossings, a colour with `em=` for bulbs.
* Slow turn or slow sinking, never a fast flight. Clean bright colours; no haze.

## 3 One thing far too big
```python
def the_coin(s):
    s.air('dawn',ev=1.35); ground(s.g,'sand2'); town(s.g,'coral',46,-70,60,-34,-86,keep=((6,-50,33),))
    s.giant(lambda G: coin(G,0,0),42.,(6,0,-60.),yaw=-.16,sink=5.,mark='sand2'); s.person('robe','stand',(-1.2,0,3.),3.,seed=8)
    s.reveal((-2.2,1.55,5.6),(-.55,.45,2.4),(-2.4,2.3,17.),(1.,9.5,-30.),.2,.25,fov0=25,fov1=44,focus=22.,lens=0.)
```
* An ordinary place, believable down to the doors, quiet colours, soft light, haze. **One** wrong thing, 13-45 m high, not magic: no glow, no floating. It has weight: `sink` sets it into the ground, `mark` is the stuff that it has pushed up (`asphalt_t`, `sand2`, `snow_t`).
* `s.giant(build,h,pos,yaw,sink,mark)`: `build(G)` draws the thing in its own small size; `tableprop(G,'key',0,0)`, `mug(G,0,0,0.)`, `telephone(G,0,0,0.)`, `papers`, your own.
* `s.reveal(p0,t0,p1,t1,hold,rest,fov0,fov1)`: first an honest detail (feet, a hand, a door) where **nothing** is seen of it, then one unhurried move back that shows it, then rest. 5-7 s long; it is the longest shot of the part. Deep sharpness (`lens=0`).
* A door, a person, a car stand beside it: without a measure it is only a thing. At most once in a film part, on the sentence with the idea in it.

Only the way of looking is taken from model films, tilted-lens photographs and dream pictures. Never copy a scene, and never set the example scenes into a film unchanged.
