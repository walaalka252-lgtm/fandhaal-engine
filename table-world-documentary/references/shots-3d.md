# shots.py: the 3D scenes

**Read `references/worlds.md` too:** models on a table, towns through a tilted lens and one thing far too big belong into every film; this page is about real places and about everything that all shots share.

One function for each shot. `from kit import *` brings everything. Look at `references/look_3d.jpg` first: **that is the level every shot must reach**. Under each picture stands where its code is (`scenes` = `examples/scenes.py`, the other two = `shots.py` in that example). `grep -n "^def" examples/scenes.py` lists all sets; read the two or three nearest ones; names of all stuffs are in `references/stuff.md`.

What makes a picture look rich, in this order: (1) light with a direction and a dark side, (2) a real place with 10-20 things that belong to it, (3) stuffs instead of plain colours, (4) something near, the subject, something far, (5) a slow camera at the height of a person. A box on a flat ground never looks good, whatever the light.

```python
from kit import *
CLERK=dict(seed=3,av='bm3',hair='side',haircol='dark',glasses='round',dress=dict(top='tweed:brown,black,camel',tie='plain:wine'))   # one person, the same in every shot

def _office(s):   # the place: built once, filmed from several sides (a helper; its name begins with _)
    s.air('room_day'); g=s.g; g.bev=.003                                               # 1 the hour; soft edges on all boxes
    ow=dict(side='left',u=.3,y=.95,w=1.25,h=1.45)                                      # 2 the room: openings first
    W=walls(g,6.,5.,3.,'wash:green','parquet','paint:cream',op=(ow,),dado='walnut_panel',dado_h=.95)
    win,_=window(g,W['left'],ow,'paint:white',pic='town',em=2.4); desk(g,0,-.8); office_chair(g,0,-1.6); bookcase(g,1.7,-2.3,w=2.2); bank_lamp(g,.6,-.8); telephone(g,-.6,-.9); papers(g,0,-.65)   # 3 what stands there
    q=np.array(win); s.lamp(q+[-3.6,3.0,.9],q+[.6,-.55,-.25],520,(1.,.86,.64),9,18,vol=.7,res=2048,bias=.012)            # 4 the sun through the window
    s.softbox((1.6,2.7,2.6),(0,1.1,-1.2),2.2,1.5,4.5,(1.,.93,.82))                                                       #   and soft light from the camera's side

def he_writes(s):   # wide: where are we, who is it
    _office(s); H=s.person('suit','desk',(0,0,-1.55),0.,**CLERK); s.cam((1.5,1.45,2.2),(0,1.1,-1.2),(1.2,1.42,1.9),(0,1.1,-1.2),fov=40,focus=H,lens=.010)

def the_paper(s):   # near: the thing that matters
    _office(s); sheet(s.g,.02,-.62,written(['Berri','saacadda 5'],620,400,size=84,bold=1.8),.17,.784,.1); s.lamp((.3,1.5,-.4),(0,.76,-.62),.8,inn=20,out=44,bias=.004); s.cam((.25,1.25,-.05),(0,.77,-.6),(.2,1.18,-.12),(0,.77,-.6),fov=34,focus=.72,lens=.006)
```
Metres, `y` is up, the camera usually stands at +z and looks towards -z. `yaw` 0 = faces +z (towards the camera), `np.pi` = away from it, `np.pi/2` = towards +x. Frames: 24 a second, `s.n` frames in the shot. Everything is decided by fixed numbers or `s.rng` (never the clock or `random`), because the frames are made by several processes. The bounced light of a shot is worked out once (5-40 s) and kept.

## 1 Shots: build a place, then cover it
* Shots of **2.4-5 s**, 6-9 in a film part. One **place** gets 2-3 shots from other sides: wide - the person at half length - a thing or hands from near - over a shoulder. Then the next place. That is how a scene feels real; six places with one shot each feel like a slide show.
* The thing the words speak about must be seen: the letter, the money, the lamp, the key, the empty chair.
* Change size and side from shot to shot, never two alike. Every place has its own hour and weather.

## 2 Air: `s.air(kind, sun=None, haze=1, ev=None)`
gold (late afternoon) · noon · desert · dawn · dusk · overcast · storm · night (stars) · room_day · room_night · void (black nowhere).
`sun` = direction **to** the sun. Behind the camera or at its side (z positive) everything is clear and modelled; in front of it (z negative, low y) people and ships become dark shapes in glowing haze. `haze` 1.3-3 = thicker air (fog in a wood 2.6, dawn street 3.4). `ev` = brightness. Rain and snow: `s.rain((x0,x1,y0,y1,z0,z1),n,speed)`, `s.snow(..)`: a box round what is seen, with a lamp beside or behind it; rain wants `asphalt_wet` or `cobble_wet`.

**The look of the film** (`look=` in FILM, or for one part, or `s.look='bw'` in one shot): `film` plain · `teal` cold, little colour: crime, war, secrets · `seventies` yellow, orange, soft glow · `bluenight` · `amber` lamps, low sun, old times · `dust` pale desert · `bw` looking back. One look for most of the film, a second one for nights or memories.

## 3 Light (this decides the quality)
Light bounces by itself: a sun patch on the floor lights the room, a red wall reddens its neighbour. You place the sources:
* **Day in a room**: the sun as a lamp 4-6 m outside each window (code above; i 500-1100, `inn` 8-10, `out` 16-19), the view `pic=` with `em` 2-2.6, one `s.softbox` from the camera's side (i 3-6). Dark wood and big halls need twice as much.
* **Evening in a room**: one lamp that is seen (`b=pendant(..)`, `shade_lamp`, `bank_lamp`, `tube_light` give back the place of the bulb), `s.lamp(b,(b[0],0,b[2]),..)` at that place, `s.glow_(b,.5-2)`, and a weak cool softbox from the other side.
* **A person**: key light from the front side, 20-45 from 2.5-3 m, `inn` 16, `out` 38, `r=.3,vol=0,res=1024,bias=.008`; a cool lamp behind the shoulder for the edge. `s.face(H,side,i)` sets both for faces nearer than 3 m.
* **Night outside**: `s.streetlamps`, lit windows and shops, wet ground, one warm and one blue lamp on the person.
* `s.lamp(p,to,i,col,inn,out,r=,vol=,res=,bias=)`: **light falls with the square of the distance**. For the same brightness: 30 cm over a paper i=.4 · 1.2 m over a table 2.5-7 · 3 m from a face 30 · 7 m to a stage 150 · 14 m 300-600 · an aeroplane at 50 m 6000. `vol` .3-1.2 shows the beam in the air. Warm (1,.8,.55), day (1,.88,.68), cool (.7,.84,1).
* `s.softbox(p,to,w,h,i,col)`: a big soft lamp that is not seen; `i` is how bright its face is, larger = more light.
* What a lamp or screen burns out is held back by itself, but a lamp that is five times too strong still looks wrong.

## 4 Rooms
`W=walls(g,w,d,h,wall,floor,ceiling,op=(..),dado=lower wall,dado_h=,panels=width,skirt=,cornice=,rail=)`: x from -w/2 to w/2, z from -d/2 (back wall) to d/2 (open, there is the camera). `op` = openings `dict(side='left'|'back'|'right',u=from the middle of that wall,y=,w=,h=)`. Then with the same dict: `window(g,W['left'],o,frame colour,bars=(1,2),pic='city'|'town'|'garden'|'sea' or view('city',3,night=True),em=)` → place of the window; `door(g,W['back'],o,'walnut',open_=0..1.5)`, `shutters(g,W['left'],o)`, `lattice(g,W['left'],o)` (carved screen).
Everything stands on `y` (table height .76), looks along +z, `ry` turns it:
* sit: `office_chair` `wood_chair` `stool` `armchair(..,seats=3)` = sofa `cushion2` `seatrow(g,x,z,n)` (waiting hall) `majlis(g,w,z)` `hbed` (hospital) `bed` `throne`
* tables, cupboards: `desk` (who works there sits at z-.75) `low_table` `side_table` `cabinet` `bookcase(g,x,z,ry,w=,h=)` `rack` (steel shelves with boxes) `counter` (bank, post, hotel) `console` (control desk) `safe(open_=)` `vault` `coat_stand` `radiator` `podium` `benches`
* lamps: `pendant(g,x,z,ceiling,drop,r)` `shade_lamp` `bank_lamp` `tulip_lamp` `arm_lamp` `tube_light` `lantern(g,x,y,z)` `fan(M)`
* on tables: `telephone` `typewriter` `radio` `taperec` `mic` `mug` `tea_glass` `teapot` `dallah` (coffee pot) `ashtray` `papers` `bookpile` `laptop` `monitor` `crt` `tvset`
* on walls: `frame(g,x,y,z,w,h,ry,pic=)` `clock(..,h=9,m=40)` `corkboard` `curtain` `rail` `blind` `cctv`; a map: `wallmap` in scenes.py; `plant` `bin_` `cardboard` `rug` `jar` `bars(g,x0,x1,z,h)` (prison) `arcade(g,x0,x1,z,n)` (arches)
* near things: `sheet(g,x,z,picture,w,y,ry)` lays a paper down; pictures for it: `written([lines],W,H,size=,bold=)` handwriting, `printed([(label,value),..],head=,stamp=)` a typed file, `flapboard(rows,head=)` a departure board; `money(g,x,z,y,ry,nx,nz,n)` `loose_notes` `attache(..,open_=1.7)` `parapack` `tie`. Few words, in the language of the voice.
`room(g,w,d,h,style,window,..)` of older versions still works, but `walls` looks better.

## 5 Outside
* `y=ground(g,kind,size=260,hills=0,seed=1,flat=(x,z,r),y=0,bumps=.03,shore=None,sea='front')` → height function `y(x,z)`; people on it at `(x,float(y(x,z)),z)`. kinds: sand sand2 earth grass dry snow rock pave, or a stuff. `flat` stays level. `shore=z` = the water's edge (`sea='back'`: water behind the land; `'front'`: on the camera's side), with `y=.7` and `s.sea()`: wet sand and foam come by themselves. A street or airfield: `g.quad((-60,0,60),(60,0,60),(60,0,-120),(-60,0,-120),'asphalt_wet')`.
* `s.sea(calm=.12,scale=1,color=..)`: `calm` .035 river · .06 bay · .12 sea · .3 rough. Ships and shores mirror in it.
* `tree(g,x,z,kind,h,y,seed,near)` acacia palm round fir cypress dead; `near` 1 within ten metres of the camera, .5 middle, .2 far (that saves time). `bush` `fern` `tufts(g,s.rng,n,(x0,x1,z0,z1),(h0,h1),y)` `reeds` `litter` (fallen branches) `rocks(g,s.rng,[(x,y,z),..],(r0,r1))` `mountains(g,mat,z,h=)`. Put tufts, stones or branches on every natural ground near the camera.
* `street(g,style,width,z0,z1,seed=,floors=,lit=)`, `town(g,style,n,x0,x1,z0,z1,seed,floors,lit,y=,keep=)`, `house(g,x,z,w,d,floors,style,ry,seed,y,lit)`: coral mud europe brick modern villa. **City of the 20th century**: `facade(g,x,z,side,w,floors,seed,shop=True,lit=.4)` in a row on both sides (see `night_street`). `hut(..,'aqal'|'mundul'|'tent',..)`.
* `stall(g,x,z,ry,seed,y,kind='cloth'|'fruit'|'pots')` `jar` `basket` `sacks` `clothrolls` `s.streetlamps([(x,z),..],h,y,i=)` `s.campfire(x,z,k,y,i)`; `CL.barrel(g,x,z,y)` `CL.crate(g,x,z,w,h,d,ry,y)` `CL.lamp` (street lamp post) `CL.crane` `CL.warehouse`.
* `car(M,kind,colour,lights)`: sedan70 wagon70 old50 jeep van modern taxi (with seats and glass; people can sit in them, see `car_night`), pickup truck 1912 (simple). `jet(M,'tri'|'twin'|'quad',L,lit=,gear=,stairs=)` stands at y=.108*L, `stairfoot(L,stairs)` = its lowest step; `plane(M,'prop'|'small',..)`. **Inside an airliner** `S=cabin(g,rows,mat=,win='day'|'evening'|'night')`, seats `S(row,place)` with place -3..-1, 1..3. Ships: `dhow(M,L,furled=)`, `CL.ship(g,lit=)` (269 m steamer along x), `CL.openboat`. `animal(M,'camel'|'horse'|'cow'|'goat',load='pack'|'saddle')` (they only stand).
* `put(arrays,pos,yaw,roll,pitch)` moves finished arrays; `s.thing(arrays,pos,yaw)` places them for good; moving: `s.move(lambda i: put(q,(x0+v*i/24,0,z),yaw))`. Ships: `P=s.rocking(arrays,(x,0,z),yaw,speed=(.8,0,0))`, then `s.aboard(P,[people])` with places on the deck.
* In the sky: no ground, `s.clouds(n,(x0,x1,z0,z1),y,(r0,r1),lit)`. Smoke: `s.puffs.append(lambda i: smoke(i,(x,y,z),wind=(-1.5,1,.2)))`.

**Your own things**: `g.box(w,h,d,mat,x,y,z,R,r=soft edge)`, `g.soft(w,h,d,mat,x,y,z,R,r=,puff=)` (cushions, bags), `g.lathe([[r,y],..],mat,(x,y,z),segments)`, `g.tube(points or curve([..],n),r,mat)`, `g.quad(a,b,c,d,mat)`, `g.grid(P,mat)`, `L=Loc(g,(x,y,z),ry)` with the same words for a thing that is turned as a whole. Rims, legs, folds, joints, handles: that is what makes a thing real.

## 6 People: `s.person(role,pose,(x,y,z),yaw,...)`
Smooth faces without features, real cut and cloth, hair of single strands, slow living movement. **The skin** is set for the whole film: `skin='brown'` (Somali, African), `'olive'` (Arab, Asian, southern), `'light'`, or `'white'` = porcelain statues; one person: `skin='light'`.

**The main person must be known at once in every shot**: write a dict (`CLERK` above) with `seed, av, hair, haircol, beard, glasses, hat, dress` and use it everywhere; or `hero=True`: the main piece of cloth is red. Nobody else wears that colour. A second important person gets another fixed dress.

roles: `khamiis` (Somali/Muslim man in long shirt) `robe` (old times: long robe, turban) `thobe` (Gulf) `macawiis` `king` (a man of rank in old times: turban, robe, silk sash, cloak) `monarch` (crown) `jilbab` `hijab` `girl` `boy` `suit` `modern` `worker` `soldier` `soldier_old` (world wars) `officer` `police` `man1912` `woman1912` `cowboy`.
poses: stand calm talk angry speech sad wave cheer nervous sit desk (sits, hands on a table) sit_think crouch walk hurry run hurt phone write read work (the last four standing).
* `dress=dict(top=,shirt=,tie=,trousers=,skirt=,scarf=,hat=,over=,sash=,shoes=)` with stuffs. For a robe `top` and `skirt` are the same stuff. `av` for suits: bm1-bm5 (jacket), mm3 (long coat; white = doctor); women: `av='fa6'`.
* `hair=` side back short crop curl afro wave balding bob, `haircol=` black dark brown chestnut grey white blond henna red, `beard=` beard longbeard goatee, `stache=` chevron brush handlebar, `glasses=` round square dark aviator.
* `hat=` turban kufi fez cap bowler homburg top straw helmet brodie peaked cowboy crown '' ; `over=()` or some of `('shawl','cloak','sash')`: a cloth over the shoulder, a cloak (arms that reach out push its edge back by themselves), a sash tied round the robe with two hanging ends; `rate=` (.16-.30, speed of the movement); `scale=`; `seed=` (another movement and dress).
* Look and gesture: `edit=lambda p,i: look(p,yaw,pitch)`, `nod(p,a)`, `bend(p,a)`, `reach(p,'R',(x,y,z))` (hand to a place in the person's own space: x minus = the person's right, z in front; within .65 m of the shoulder); several: `lambda p,i: (nod(p,.2),reach(..))`.
* In the hand: `e,p=carry(suitcase(s.M))`, `carry(attache_hand(s.M))`, `hold(notes_hand(s.M,written('..',300,380)))`, `hold(held_lantern(s.M))`, `held_book`, `held_staff`, `paperinhand`; then `s.person(...,edit=e,props=p)`. `s.carried(H)` = the light of a carried lantern.
* Sitting: the pose needs a seat .45 m high under the place; on the floor use `crouch`. Walkers move about .3 m a second: free ground in front of them.
* `s.crowd(n,(x0,x1,z0,z1),roles,poses,face=,y=,keep=((x,z,r),))` after `s.cam`. `face=(x,z)` all look there; None = small groups. 8-30 people; nobody nearer than 2.5 m to the camera unless meant.

## 7 Camera: one slow way in every shot
* `s.cam(p0,t0,p1,t1,fov=,focus=,lens=)`: from p0 looking at t0 to p1 looking at t1. Move .15-.5 m in 3 s near people, 1-3 m in wide shots, 10+ m from the air. `s.orbit(centre,r,height,a0,a1,look=)`: 5-12 degrees. `s.path(lambda i: (eye,target))`.
* `fov` 28-34 portrait and things, 36-43 rooms and streets. Eye height 1.2-1.6 m; low (.9) makes somebody great, high (6-25) shows a place.
* `focus`: a person, a point or metres. `lens` = blur of what is out of focus: .006 near things · .010 rooms · .016 streets · .03 ships. `s.soft=2.5..3.5` = extra soft background for portraits.
* Something near (a shoulder, a rail, a jar), the subject a third off the middle, depth behind it.

## 8 Look at `make.py shots` pictures and correct
| you see | do |
|---|---|
| dark, muddy | softbox i x2, key lamp on the person, sun lamp stronger, `ev` +.2 |
| burnt white places | that lamp i / 3; paper and white cloth need little |
| flat, empty, cheap | light from one side only, 5 more things, stuffs instead of plain colours, tufts or stones on the ground, something near the camera |
| subject small or hidden | nearer camera, other side, `keep` in the crowd |
| people float or sink | `y=float(y(x,z))` of the ground; seat height |
| main person not known at once | his fixed dict, stronger colour against the wall behind him |
| all sharp like a toy | nearer focus, larger `lens` |
| light patches, noise | `s.N=28` in that shot |
| more than 4 s a picture | fewer lamps with `shadow`, `near=.3` for far trees, smaller crowd or town |

## Truth and respect
Dress, houses, ships, weapons and lamps of the story's own place and year; if a role is missing take the nearest and change dress and hat. Women and girls always covered: jilbab, hijab, girl with scarf, woman1912 (long dress, hat). No religious signs unless the story is about them; `mosque` only when needed. Prophets and their companions are never shown: show the place, the light, an object, people from behind who listen. Death and violence are shown by what is left behind (an empty chair, a hat on the water, smoke far away), never by blood. Real people are statues without a face: do not try to copy one. No real brands, logos or bank notes.
