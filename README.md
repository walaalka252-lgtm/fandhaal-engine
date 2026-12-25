# Fandhaal Editor 2

A voice, or a video in which a person talks, goes in. A film comes out in which **every sentence has its own picture, made for that sentence, and what happens in it happens on the word.**

You are the director, and you draw. You write one file, the film. The engine gives you light, matter, bodies, letters and a camera, and takes care of the voice, the words, the colours and the file. There are no ready scenes.
This is patient work: a kept film is 20 to 60 kB of code, one of its pictures 2 to 6 kB, and none of them was good in its first version (one finished picture took Claude Opus about 20 minutes).

## 0. What the person chooses
Four short questions, in the person's language (Somali given here), **ONE AT A TIME: one card with one question, wait for the answer, only then the next card. Never two questions together, never a list of all four.** (With a question tool: one call for each question, with exactly one question in it.) If the prompt that brought you here gives the words of the questions, use those words. Skip a question that the person has answered already. After the fourth answer ask nothing more: go to work. The second one decides how the film LOOKS; ask it in these words, never "2D or 3D":
1. *Cabbirka*: 9:16 | 16:9
2. *Muuqaalku sidee ha u ekaado?* **Laydh iyo qoraal** (sawirro habeen ah, ereyo waaweyn, hal shay) | **Shay kor laga eego** (warqado, qalin, miis, bad) | **Goob ama dhismo** (guri, dukaan, markab, dad) | **Claude ha doorto** (laba qaab oo kala duwan)
3. *Midabada*: muuqaalka ka qaado | storyboard kasta midabkiisa | kuwo aan ku siiyo
4. *Codad yaryar* (sound effects): haa, kuwo fudud | maya

**Then, in this order:** the words (section 2) -> `listen` -> `card` -> two storyboards, sent as two pictures (`board.py`) -> the person chooses 1 or 2 -> the whole film -> `motion` until it says MOTION OK, look at it while it moves -> send the MP4 with one or two sentences. Do not send the film before that. While you work, no reports about code.

Then `run.py card films/my.json --look laydh|kor|goob|claude` (two looks: `laydh+kor`). It draws **two design cards out of this person's own recording**: ground, light, how the words live, how the speaker lives, the ways, the events, the letters, and a door by which you come to the idea. Two people who say the same words get other cards. Storyboard 1 follows card 1, storyboard 2 follows card 2; one line of a card may be changed, with the reason in NOTES.md. The card is the look, never the idea.

## 1. The level

**Before you have any idea, open the sheets in `refs/` at full size** (`refs/level.jpg` shows the best of all of them, `01-…` to `11-…` one film each, the name says the kind). These are pictures from eleven films that the owner of Fandhaal kept. (Where a grey figure stands, the film shows the speaker.) **Then `refs/look-laydh.jpg`, `look-kor.jpg` or `look-goob.jpg`: the look that your card names; your picture must be at home on that sheet, and must not be one of its pictures again.** **Then open `refs/no.jpg`**: what he refused, with the reason under each. Your pictures must lie on the first pile. He looks at them on a phone and decides in a second.

### What the kept films are

Each of them can be told in one sentence, and this sentence holds a **world**, a **law** (how things are told in it) and a **turn** (what has changed at the end):

| sheet | the idea |
|---|---|
| 01 | A blue night with one warm light. What the story names is there as the real thing: his ticket, the ship, the ice below the water line, the ship cut open while the water climbs. |
| 02 | A year is a thing that can be measured: 365 bars in a ring, goals are mountains one behind the other, the ages of a life stand on steps under lamps. |
| 03 | What is outside is paper, what is inside is light. The papers go, the light stays. |
| 04 | A chart table at night: the papers of 1912 tell the story, and the sea seen from above. |
| 05 | One desk at night. The phone we were watching lies on it, and everything he says happens on paper, in ink and in brass. |
| 06 | Sand at night: what the soul is, is drawn in the sand; the wind takes away what is only a name. |
| 07 | Her own oak wall is the table, her plant throws its shadow on it. First everything is stuck, then the same things work. |
| 08, 08b | A night in 1912 told by the lamps of the ship: windows light up, the door takes the passengers in, the lights go out, one lantern stays with the women and children. |
| 09 | How money is made is a machine on her wall that nobody explains. A business goes up in a lift and does not know which door. The switch says HAA; the same machine runs, and the shop opens. |
| 10 | The circle: a cup from above, a stamp, a coin, the nought of ten. Nine round windows fill up and the tenth opens for you. |
| 11 | Painted porcelain: a jar falls and breaks, its pieces are joined with gold; everything that broke in a life stands on the same table with gold in its cracks, and at last it goes out to sea. |

None of these ideas is a style, a material or a time of day. "Ships at night", "everything in copper", "a clean studio with podiums" are not ideas; films made that way were refused although they were well made.

### Three looks, not one
Films were sent back because every one of them was built like a house: floors, fronts, machines, a shelf full of things. Only 08, 09, 10, 11 live that way.
| look | films | what carries it |
|---|---|---|
| **laydh** light and lettering (2D) | 01 02 03 | deep colour and ONE large thing with its own light; much quiet dark round it; a word that IS the picture (written by a point of light, as tall as a third of the film, mirrored, cut); people as outlines with light in them. No room with furniture, no house front, no cut-open floors |
| **kor** things from above (2.5D) | 04 05 06 07 | one ground from edge to edge, real things on it with true shadows; the hand is there (ink, stamp, knots, folds); he lies among them as a picture. No standing walls |
| **goob** a place (3D) | 08 09 10 11 | we go in; one front, one machine, one shelf, one sea |
For laydh the points 2 and 4 below count differently: a word may stand free when it does what the sentence says, up to once in five seconds; rich means light, edge, grain and depth, not many parts.

### What makes their pictures

**1. The picture does the sentence.** Take the verb, not the noun. Something happens to a thing, and that is the meaning.

| said | kept | refused |
|---|---|---|
| a Japanese man, Masabumi Hosono, was among the passengers | his suitcase stands on the quay, his name on its label, he waits beside it (08) | a black figure before a sun |
| he worked for the government of Japan | the front of a ministry at dusk, the flag moves, lamps go on behind the windows (08b) | a bust and the word |
| the largest ship of the world | small houses with lit windows on the shore; behind them the ship goes by like a wall (08) | a ship with "the largest" written above it |
| they believed it could never sink | the ship in a bottle, three passengers bend over it (08) | |
| the damage could not be seen, slowly the water came in | the ship cut open: above everything is lit, below the water climbs from room to room (01) | |
| you do not know how money is made | a funnel for a coin, gears, three switches with question marks, a counter at 0000 (09) | the word MONEY as high as the film |
| you do not know where to upload it | a little shop on a lift, its arrow turns from door to door (09) | arrows |
| ten stamps, the tenth is free | a card with nine round windows and one large one; the stamp comes down and a window turns to gold (10) | the card as a sticker on rays |
| less than forty days are left | a ring of 365 thin bars: most lie down, forty still stand and glow (02) | "40" inside a light bulb |
| what you really are is inside | the papers with his name slide away, an outline stays with a light in its chest (03) | a finger print |

**2. It belongs to this talk only.** Its names, dates, numbers and places stand **on things**, as in life: on a label, a ticket, a gate, a brass plate, a counter, a card, a door, the side of a box, a page. **No headline above a picture**: a noun with a title over it is a poster, and posters were refused every time. The subtitle already says the words. (Letters in the air: at most once or twice in a film, for a date or a number, composed like "14 Abriil" in 01.)

**3. One thing, large.** It fills half to four fifths of the film, sometimes it is cut by the edge. Something small near the eye and something far away give depth. Many small things in the middle of an empty ground are nothing.

**4. Rich inside.** Look at 08 and 09 at full size: seams, rivets, hinges, printed borders, small lamps, somebody behind a window, a chain, a reflection. There is a second and a third thing to discover. A box, a ball and a cylinder are not things yet.

**5. One colour world, clean and strong.** One hue carries the film (deep blue, burnt orange, bottle green, warm oak and cream, rose), its own dark, one warm or cold opposite in few places. With a speaker it comes from his room and goes on in the pictures: her wall is oak and cream, so her machine is oak and cream. What faces the light is bright, the darkest place is really dark. Never dim brown, grey, milky, muddy.

**6. Light with a direction.** One key lamp, a second one of the other temperature from behind, a true shadow where things touch, something bright for metal and glass to mirror. A glow only where something really shines.

**7. It goes on.** One world for the whole film. What was changed stays changed: the card fills up, the water rises, the machine that stood still runs. The last picture answers the first.

**8. The speaker lives in the things**: in a round window of the ship's side, in the middle window of the house, on the card, on the phone that lies on the table, behind the machine on her own wall. His face is never covered, cut, bent or smaller than a sixth of the width.

### Never
A headline or a word where a picture should be · signs or icons in circles · posters, stickers, rays, halftone, coarse dots · a whole film or ground made of nothing but thin lines of light (lines are kept where they mean something: what is inside a person, a pulse, handwriting, 03 and 02) · a craft material as a trick (mosaic, embossed copper, embroidery, smoke) · the same sign for every sentence (always a bulb) · an empty beautiful place · podiums with words on boards · rows of black dolls · a dark violet room · a real person as a portrait.
God, prophets, companions, worship: never pictured; stay on the speaker, or on a quiet land and sky. In a story people look like their origin and time; in everything else they look Somali and women are covered. Only what is said: no invented facts, numbers, names. Words on things are in the language of the voice, spelled as in the SRT.

## 2. From the words to the pictures

**Are the words right?** One transcription is not enough: a film was once drawn about "cagsi meesid", and she had said "lacag sameysid". Ask Fandhaal's `transcribe_to_srt` twice for the same voice (free), then `run.py words a.srt b.srt -o voice.srt`; where they part in a word that carries the meaning, a third time. Then read every sentence aloud in your mind: would a person say this? If one word is still not sure, never ask the person about it: take the most likely reading and build no picture on that word. (Without the Fandhaal tools read the SRT you were given in the same way.) No idea before the words are read.

`run.py brief` prints the sentences with their seconds. Write `films/NOTES.md` before any code:

1. **What changes** between the beginning and the end of this talk? What did people hold in their hands, where did it happen, what can be counted, in which one place could all of it be seen? What in the speaker's room can take part?
2. **Five ideas for each card**, one sentence each: a world, a law, a turn. Cross out the first two: they are the ones that everybody gets. Cross out what stands on the list of worn-out pictures that `card` prints. Cross out every idea that would fit another talk, that is only a material, a look or a time of day, or that has no turn. If nothing is left, think again: this is the most important quarter of an hour of the film.
3. **The table**: seconds | what is meant (the verb) | the picture | what happens, on which word | which word or number stands on which thing | what is left from the picture before | where is the speaker. Read down the column of pictures: is each another thing in the same world? Does the last answer the first? A line that says "shows a …" instead of "… does …" is not finished.
4. **Two moments** for each storyboard: the richest picture, and the turn (or the end). For each choose the second **in which it is happening**: the stamp two centimetres above the paper, the door half open, the counter rolling. Never the moment before, never the finished state.

Two storyboards are two cards and two ideas: another world, another law, another turn, other colours, letters and light. Not one idea in two colours.

## 3. How a picture gets there

Read **one** of the kept films in `models/` from beginning to end before you write: the one that is nearest to your kind of picture (on the short way, section 7, one function for each picture). You see how a thing is built and how much work is in it. Take the way, a lamp, a skin, a helper function; never take a scene.

| you need | look at (read one function: `awk '/^def bottle/{f=1;print;next} /^def /{f=0} f' models/titanic_full.py`) |
|---|---|
| side of a ship with plates and rivets, lit round windows, the speaker in a brass window | `models/titanic_full.py`: `plates pane portrings window_him` |
| sea at night, a bow, ice; boats with people and a lantern | `sea bow` … `boats` |
| people on a quay, a gate with a name and a date; a town before a ship | `pier dusk` |
| front of a house with lit windows, a flag; an office at night: desk, lamp, books | `ministry flag desk` |
| a machine with gears, funnel, counter whose figures roll, gauge, switch; a lift; a shop whose shutter goes up | `models/dukaan_full.py`: `machine odo gauge switch lift shop_back`, labels: `face_ lettering ncut` |
| food, a card whose windows turn, a stage with waves of light, a round window with footage | `models/morla.py` |
| painted vessels that break and are joined with gold, a small boat, under water, a plate with the speaker | `models/weelka.py` with `studio/clay.py` |
| papers, a chart, a plan on blue paper, the sea and ships from above | `models/titanic_desk.py` |
| a calendar, a watch, gold letters, ink that writes, phones on leather | `models/forty.py` |
| sand, stones, long shadows of people | `models/nafta.py` |
| things on an oak wall in the sun, a phone with a shop, a maze | `models/dukaan_deck.py` with `studio/shop.py` |
| drawn (2D): ticket, globe, bow of a ship, ship cut open, ice, ring of bars, mountains, cards, a figure in window light | `models/2D/` (they stand alone: read how a thing is drawn, do not import them) |

`python3 run.py things WORD` finds what the studio can make. What it does not have you build in the film file from its shapes.

**The order of work for one picture**
1. *Block it*: the large thing, the camera, the ground, one lamp. Look at it small. Is it the thing at once? Does it fill half of the film or more?
2. *Build the thing properly*: 8 to 40 parts in true proportions. How is it made in reality, where are its edges, hinges, seams, screws, handles, labels? A soft edge on every edge. Printed faces with a real layout: border, name, date, number, small lines, a stamp.
3. *Matter*: how rough, how shiny, which grain, in which scale; a little wear.
4. *Light and place*: section 1.6. What stands behind it, out of focus, darker or lighter than the thing? What is near the eye?
5. *The event*, on its word.
6. **Look at it at full size, then beside the kept films**: `python3 beside.py films/a.py out.jpg 3.4 8.1 --ref 08-titanic-3D 09-dukaan-3D`. Write its **three weakest points** into NOTES.md (not what is good) and change them. Then again.

**At least three such rounds for every picture that you show** (two on the short way). Stop only when you have to search for the difference to the kept ones. Usual weak points: the thing is too small · one sees the box, the ball, the cylinder · nothing behind it · light from everywhere, no shadow · all one brown or grey · nothing to discover at full size · letters in the air · people like pawns · nothing happens · I have seen this before. A picture that is poor after two rounds has a poor idea: draw another one, do not repair it.

## 4. Commands

```bash
python3 run.py doctor                                                                         # once: installs what is missing
python3 run.py clean VIDEO SRT -o clean.mp4                                                   # only if there are eem, repeats, long pauses -> clean.mp4, clean.srt
python3 run.py words a.srt b.srt [c.srt] -o voice.srt                                         # FIRST: two transcriptions of the same voice against each other, a third where they part
python3 run.py listen VOICE SRT -o films/my.json --format 9:16 --colours footage             # words, pauses, colours, face. Only a voice: faceless by itself
python3 run.py brief films/my.json                                                            # the sentences with their seconds, the colours, the kind
python3 run.py card films/my.json --look claude                                               # two design cards out of this voice (section 0)
python3 run.py things door                                                                    # what the studio can draw: search with one word
python3 run.py still films/a.py out.jpg 3.4 6.7 8.1                                           # draws these seconds small: LOOK at out.jpg
python3 run.py full films/a.py out.jpg 6.7                                                    # one moment at full size: LOOK
python3 beside.py films/a.py out.jpg 3.4 6.7 --ref 08-titanic-3D 10-morla-3D                  # yours beside the kept films: LOOK
python3 board.py films/a.py board-1.jpg --number 1 --name "…" --kind "Laydh iyo qoraal" --line "…" --at 8.1 21             # a storyboard: two moments
python3 run.py strip films/a.py out.jpg 6 11 0.2                                              # how it moves
python3 run.py motion films/a.py                                                              # BEFORE EVERY ROLL: the whole film as a small draft, measured and looked at while it moves
python3 run.py check films/a.py                                                               # subtitles too short, empty seconds, things before the face, headlines
python3 run.py roll films/a.py final.mp4 --quick --budget 240                                 # draws the film; run it again while it prints RESUME
python3 sound.py mix films/a.py final.mp4 final-sound.mp4                                     # only if sounds were asked for (section 8)
python3 srt.py films/a.py final.srt                                                           # the subtitles as a file
```
`--format` 9:16 or 16:9. `--colours` footage, `own` (each film file brings its own colours), or two or three colours "#0B2A4A, #F2B25C", or a picture the person sent. `--kind` 2D, 2.5D, 3D, 2D+3D, 2.5D+3D.
The kind comes from the look: laydh = 2D, kor = 2.5D, goob = 3D. If the two storyboards have two looks, write `F.kind='2D'` or `F.kind='2.5D'` under `F=Film(…)` in each film file.
**2D** = drawn pictures, the camera slides and never goes in. **2.5D** = things on a surface seen from above with a real lamp and shadows. **3D** = places in space, the camera goes in. Mixed = one design made in two ways: 3D for sentences with a place or a body, the other way for what is measured, compared, laid out, travelled.
For the storyboard only the two moments must be drawn; other seconds may stay empty until the film is chosen. **Never two drawings at the same time**: one picture can need 2 to 4 GB of memory.

## 5. The film file

```python
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.folk import *; from studio.turns import *     # 3D
from studio.shop import *                                 # 2.5D
from studio.draw import Drawn,Sheet,glaze                 # 2D
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'my.json'),font=('hanken-grotesk-700','young-serif-400'),style='gold',accent='#F2B25C')
w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
…
# with a speaker: S.screen(3.2,at=(0,4,0)) in the place, S.go((1.1,2.3,Eye…),…,(9.6,3.0,None),(13.4,2.2,Eye…)); one place can carry the whole film
F.shoot(place1,0.,11.2,1690,into=1.2,soak=circle((540,900))); F.shoot(place2,11.2,F.dur+.1,1690)
if __name__=='__main__': F.main()
```
- `w('word',near)` = the second in which the word is said (near: the one nearest to that second). `P(t,t0,d,SOFT)` runs 0→1. `mix(a,b,k) clamp cmix(col,col,k) bez(…)`. Units in 2D and 2.5D: pixels of the film, y down; in 3D: metres, x right, y up, z towards us.
- `F.shoot(f,t0,t1,y,into=…,soak=…)`: f is a function that returns a World, a Place or `Drawn(F,paint)`; y = height of the subtitles (9:16: 1640 to 1700, 16:9: about 1000). `into` = the last seconds of this picture flow into the next. **Faceless: the pictures must cover every second.** With a speaker: he hangs in the place as `S.screen(…)` and the camera draws back from him and returns to him. Never `soft` over him. Only a 2D picture that has no screen may open with `wet=circle(at),turn=1.3`.
- The subtitles make themselves (short lines, parted at the breaths). Only if you want other lines, write `F.say([...])`: every spoken word one token, in order, all of them; a line is 2 to 4 words in 9:16, up to 40 letters in 16:9. `[x]` stands out, `_x` is hidden because the picture shows it, `x*3` = three spoken words, `a~b` = shown as two.
- `style` gold, box, line, loud, plain, typed, neon. Fonts are in `assets/fonts` (file name without .ttf): gloock-400, young-serif-400, instrument-serif-400i, playfair-display-700, bricolage-grotesque-800, sofia-sans-condensed-900, big-shoulders-display-800, unbounded-600, syne-800, onest-700, urbanist-800, hanken-grotesk-700 …
- Colours: `F.col.main[0..3]` dark to light (or your own '#rrggbb' in the film file: a faceless storyboard has its own colour world), `F.col.other[0..3]`, `.warm .cold .accent .metal .light` (True: a bright room). Large surfaces main, one or two things other, ONE thing the accent, the rest keeps the colour of its matter.
- Letters over a picture (rare: a date, a number, once or twice in a film; words belong on things): `write(S,draw)` with `draw(cv,t,at)`; in it `word(cv,'Berbera',font,150,x,y,t,w('Berbera'),col,'c')`, `label(…)`, `leader(cv,x0,y0,x1,y1,k,col)`; `at((x,y,z))` = where a point of the space is on the film now. Letters stand clear of the thing and of the subtitle.

### 3D: `World`
```python
S=World(F,env=around('#8FA3B5','#5A5F66','#3A332C',.8),sky=sky(…) or None,fill=.45,fog=.01,fogc='#…')
S.add(mesh,skin,at=(x,y,z),rot=(rx,ry,rz),sc=1.,move=lambda t:((x,y,z),(rx,ry,rz),sc) or None)
S.sun(direction,colour,k,size,reach); S.spot(at,to,degrees,colour,k,img=bars() or leafshade()); S.lamp(at,colour,k,reach)
S.go((0,0,Eye(at,to,fov)),(leaves,seconds,Eye(…),dict(ease=SLOW)),…); S.look=dict(vig=.25,bloom=.10,exp=1.,con=1.05); S.mirror=0 (a floor that mirrors: water(), wet stone)
S.screen(h,at) = the speaker's living picture; then S.go((leaves,seconds,Eye…),…,(leaves,seconds,None)) starts and ends on him
```
Shapes: `box(w,h,d,r) lathe([(radius,height)…]) tube(points,r) ballm(r) rodm(r,h) wall(w,h) floor(w,d) card(w,h) grid(P) merge(…)`, `S.cut(path,depth,k,skin)` = any drawn shape or letters as a body. Skins: `paint(col,rough,coat) wood oak boards plaster concrete brick stones tiles marble cobble sandy water velvet linen paper gold steel copper iron glass glow(col,k)`, `Skin(col,rough=,metal=,coat=,emit=)`.
Things with moving parts (open, run, level, grow… = number or f(t)): `Sdoor Swindow Schest Scoins Slock Skey Sscales Sclock Shourglass Sbars Sword Sflap Sphone Slaptop Sbook Splant Smic Sglobe Ssign Scar Splane Sbirds Swheel Sdomino Sjar Scandle Ssack Sstall Sroom Sladder Stable Schair Slantern Slampshade Sbulbs Sshelf Sframe Stv Sgear Sdhow Shouse Sflags Smast`; nature `tree palm land(hills()) rock grass snow`; people `Sfolk(S,'nin',at,rot,walk=f)`: `nin nin_macawis oday gabadh hooyo gabadh_yar wiil` (Somali), `thobe abaya` (Arab), `dame gent worker sailor officer hosono` (1912). Also `studio/fleet.py` (sambuuq, boxship, crane), `herd.py` (camel, sheep, man), `clay.py` (vessels that break and come together), `night.py`, `earth.py`, `lume.py`.
The sun or moon painted into `sky(…,sun=(direction,colour,k,degrees))` appears half a turn away from that direction: look, and turn it. One strong lamp, little fill, a second lamp of the other temperature; a wall about 90 % white at most. A counted world is better than a wide one: one wall, one house front, one side of a ship.

### 2.5D: `Place`
```python
S=Place(F,ground('stone','#C9A47E'),him=False,sun=(-.62,-.46,.46),light=1.9)     # ground: stone wood linen leather sand snow, or Water(); without sun: a lamp at night
S.add(thing,…); S.ticks.append(lambda t:setattr(thing,'rot',…)); S.gobo=Palms((x,y,degrees,length),…); S.way=Way(Cam(x,y,zoom,tilt,roll),(leaves,seconds,Cam(…)))
```
Things: `watch compass magnifier calendar cup spectacles chain letters passport idcard letter photo picture nameplate parcel tag cord leafy pot Plant bottle earring Maze Shop Bar DoorSign Chart Thread pin coin toss`, sea `liner Wake berg lifeboat Rings`, sand `carved Shades bury`, shore `Shore Chart`, strand `amphora coin cowrie pressed basket Sail`, above `View Casts`. Your own: `t=Thing(w,h,q); t.solid(path,top,edge,'bevel',col=,rough=,metal=,coat=)`, `t.draw(lambda cv:…,t.A)`. Not in every film: a desk, a pen that writes, paper, a phone lying there, a camera that glides like a drone.

### 2D: `Drawn`
`Drawn(F,paint)`, `paint(t)` gives the whole picture: `S=Sheet(W,H)`: `S.cv` = paint, `S.lt` = what shines, `S.done(background,glow,wide)`; `glaze(W,H,stops,at,r,seed)` = a deep soft ground. Paths: `poly spline ribbon tpath`, `fill stroke lin`, people as outlines `studio/people.py` `tall('nin',430)`. `studio/cutaway.py`: the world cut open from the side: `Deep(W,H,line,hour)` sky and sea from night to day, `Ground2` layers of the ground, `dhow_section box_section white_house tower_house palm acacia lamp`. Bodies with light side, shade side and depth, never bare outlines. `from studio.pen import *`: brushes for this: `slab` a board with edges, `cast` a soft shadow, `grain` matter, `foot(cv,F.foot(int(t*F.fps)),x,y,w,h,r)` his living picture in any window or card, `man` head and shoulders, `person`, `turn3` a flat thing that turns in space and has a back.

## 6. The film

**The way from one picture to the next decides whether the film is calm.** This was sent back: five or six changes in 20 seconds, every one the same blur of half a second over the speaker's face. This was kept (09): two changes in 20 seconds, everything else is the camera that travels in ONE place.
Measured in the eleven kept films: **goob** the camera never runs faster than about one film width a second; **kor** it slides from thing to thing, two to three widths at the fastest moment, 1.0 to 1.4 s with very soft ends, seven times in 20 s (07), and only between two things; **laydh** the camera nearly stands (0.02 widths a second), what changes is the light: a line opens the picture, a round thing grows, the old thing passes us out of focus. `run.py motion` knows these numbers.
- **Think of one place for the film**, two at most in 20 seconds, one more for every 7 seconds after that. The next sentence happens in the same place, further to the right, below, behind a door; the camera goes there. What changes is the thing.
- **From the speaker and to him only by the camera**: he hangs in the place, the camera draws back from him in 2.0 to 2.6 s and shows what stands there. A long way to him and back takes 3 s.
- **In a long film he goes along**: `S.screen(h,at,move=his)` with `his(t)->(at,rot,sc)` starts and ends at the place where the camera leaves and reaches him, and in between hangs, about a third of the film wide, on the free side of every view, travelling with the same seconds and ease as the camera (`films/jaran.py` way: a list `GOES` beside `S.go`). So he is never away. `real(S,im,e,t)` of `models/dukaan_full.py` in `S.over` keeps his face sharp while the camera moves.
- Between two places: the camera goes through something, a thing covers the film, or `circle(at)` opens the next one out of a round thing. `soft` at most twice, never over a face, never shorter than 1.1 s.
- A move of the camera begins and ends softly; things come in over .8 to 1.2 s; a large door takes 1.8 s. While the camera travels only one other thing moves. No whip, no shake, no jump, no flash.

**Pictures that stand still prove nothing about a film.** `run.py motion` draws all of it small, measures speed, blur, jumps and dead moments, and lays every way out as a row of pictures. While it prints NOT READY the film is not sent. After it prints MOTION OK, look at the rows yourself: does a thing pass through another one, does something pop in, is a hand or a face cut, does the event happen before or after its word?
**On the word.** Something begins .05 to .15 s before the word that means it (`w('word')`).
**The speaker** is full on the film for the first 2 to 3 s and about half of the time, coming back every 8 s at the latest; best he stays in the picture while the thing works under or beside him.
Look at every event, every way in and out, and at three moments at full size. Is the sentence still there without the subtitle? Does a text touch a text, an edge, a face? Does a body float or cut through another?

## 7. Small steps, and the short way
Everything is in files, so nothing is lost: when the person writes "sii wad" (go on), look at the files and `films/NOTES.md` and continue where you stopped, never from the beginning. After every step write one line into NOTES.md: what is done, what comes next. Write the film file in pieces of about 60 lines. `roll` keeps its finished pieces: the same command goes on.

**The short way** is for Claude Sonnet and Haiku, for a free plan, and for a chat that has stopped once already. The idea costs little and decides everything, so sections 1 and 2 stay as they are. Save elsewhere:
1. Look at `refs/level.jpg` and `refs/no.jpg`; of the single sheets only at the one that is nearest to your picture.
2. Do not read a whole film: for each picture read the one function that is nearest to it (table in section 3), and see how many parts a thing has there.
3. `films/start.py` holds the calls that every film needs: copy it to `films/a.py`, throw its grey box away, put your things in.
4. Two storyboards with two pictures each. For each picture at least two rounds of: `still` (small), `beside.py`, three weakest points into NOTES.md, change.
5. The film: fewer and better pictures. With a speaker 20 to 30 seconds need three to five of them, he is seen between them.

## 8. Sounds, only when they are asked for
`films/a_sound.py` beside `films/a.py`:
```python
def sounds(S,M):                     # M = the film file; M.w('word',near) = the second of a word
    S('wood-touch',2.30,x=300)       # python3 sound.py list wood    the point of contact lies on that second; light, scaled to the size of the thing
    S.air(.80,2.35,db=-7)            # a slow move of the camera or of a large thing
    S.bed('sea',10,16,db=-4)         # sea, wind, rain … softly under a picture
```
No music. The voice stays as it is (a very quiet voice may be made louder).

## 9. Keep the design (when the person says yes and gives a name)
Save it as a skill of that person: SKILL.md with the name, "use it when I say: make this with <name>", and the design only: kind, light, matter, colours, fonts and subtitle style, how things come and go, how the camera moves, two or three short pieces of your code for the light and the ground. Never the scenes: a new video gets new pictures in this design.
