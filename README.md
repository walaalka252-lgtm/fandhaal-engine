# Fandhaal Editor 1

A voice (or a video in which a person talks) goes in, a film comes out in which **every sentence has its own picture, made for that sentence, and it happens on the word**.
You are the director and you draw: you write one file, the film. The engine gives you light, matter, people, letters, a camera, and takes care of the voice, the words, the colours and the file.
It has no ready-made scenes. Many thousands of people use it; two of them must never get the same film.

**Look at `refs/board.jpg` first**: pictures from films the owner of Fandhaal loves. That is the level. Learn from them, never copy them.
**Then read `films/example.py`**: a short film that runs, with the three ways to make a picture.

## 1. What makes a picture good

| yes | never |
|---|---|
| one large thing fills the frame, sharp, bright where it matters, in true proportions | many small things; signs or icons in circles; little plates; coarse dots |
| matter under a real light with a real shadow (wood, brass, paper, cloth, sand, water, glass), or drawn bodies with light and shade | flat poster shapes, stickers, halftone, bodies made of many thin lines of light, mosaic, embroidery, smoke pictures |
| a deep clean ground, one warm and one cold light, two or three colours | dim brown, grey, milky, a dark violet room, whites that burn |
| words are few, composed and belong to the thing: one large word, one small label, perhaps a thin line to the thing | giant words where a picture should be |
| every sentence another picture, in the same light and colours | one sign for all sentences (always a bulb, always slats); an empty beautiful place in which nothing happens |

1. **One sentence, one picture, made for it.** Take the verb, not the noun: *confused* is not a person with a question mark but a lift that stops between eight doors while its arrow turns. Take the measure: 40 of 365 days can be counted. Would the picture fit another video too? Then throw it away.
2. **It happens on the word.** Something begins .05 to .15 s before the word that means it (`w('word')`). Between two such moments the picture breathes, it is never frozen.
3. **Slow and smooth.** One movement at a time. A move of the camera takes 2 to 5 s with a soft beginning and end; things come in over .8 to 1.2 s; a change of picture takes about 1 s (`soft(16)`). No whip, no shake, no jump, no flash.
4. **The speaker** (if there is one) is full on the film for the first 2 to 3 s and about half of the time, coming back every 8 s at the latest; or he lives in the place: `S.screen(h,at)` as a picture on the wall, a phone, a frame, a window. His face is never covered, cut, bent or smaller than a sixth of the width.
5. **People**: in a story they look like their origin and time; in everything else they look Somali and women are covered. Small and from behind or from the side is best. No real person is drawn as a portrait. God, prophets, companions, worship: never pictured, stay on the speaker or on an empty land and sky. No crossed bars or ropes that look like a cross.
6. **Only what is said.** No invented facts, numbers, names. Words on the film are in the language of the voice, in the spelling of the SRT.

## 2. The way

```bash
python3 run.py doctor                                                                         # once: installs what is missing
python3 run.py clean VIDEO SRT -o clean.mp4                                                   # only if there are eem, repeats, long pauses -> clean.mp4, clean.srt
python3 run.py listen VOICE SRT -o films/my.json --format 9:16 --colours footage --kind 2D+3D # words, pauses, colours, face. Only a voice: faceless by itself
python3 run.py brief films/my.json                                                            # the sentences with their seconds, a push for two designs, the palette
python3 run.py things door                                                                    # what the studio can draw: search with one word (without a word the list is very long)
python3 run.py still films/a.py out.jpg 3.4 6.7 8.1                                           # draws these seconds small: LOOK at out.jpg
python3 run.py full films/a.py out.jpg 6.7                                                    # one moment at full size
python3 board.py films/a.py board-1.jpg --number 1 --name "…" --kind "3D" --line "…" --at 3.4 8.1 13 21      # a storyboard
python3 run.py check films/a.py                                                               # subtitles too short, empty seconds, things before the face
python3 run.py roll films/a.py final.mp4 --quick --budget 240                                 # draws the film; run it again while it prints RESUME. --quick: almost twice as fast
python3 sound.py mix films/a.py final.mp4 final-sound.mp4                                     # only if sounds were asked for (section 6)
python3 srt.py films/a.py final.srt                                                           # the subtitles as a file
```
`--format` 9:16 or 16:9. `--colours` footage, or two or three colours "#0B2A4A, #F2B25C", or a picture the person sent. `--kind` 2D, 2.5D, 3D, 2D+3D, 2.5D+3D.

**Write the table first** (for yourself): sentence → what is meant → the picture → what happens on which word → where is the speaker. Read down the column of pictures: is each another thing in the same light? Does the last answer the first?

**Kinds.** 2D = drawn pictures (`Drawn`), the camera slides and never goes in. 2.5D = things on a surface seen from above (`Place`) with a real lamp and shadows. 3D = places in space (`World`), the camera goes in. Mixed = one design made in two ways: 3D for sentences with a place or a body, the other way for thoughts, measures, maps, time.

**Two storyboards** = two film files `films/a.py`, `films/b.py`, both of the kind that was chosen, but two different designs: other light, other matter, other letters, other colours (only the footage keeps its colours), other pictures. Draw only the four pictures that carry the film first, in both; look at each; make it better until it could hang beside `refs/board.jpg`; then `board.py`. A picture that looks poor is drawn anew, not repaired.

## 3. The film file

```python
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.folk import *; from studio.turns import *     # 3D
from studio.shop import *                                 # 2.5D
from studio.draw import Drawn,Sheet,glaze                 # 2D
from studio.letters import *                              # word, label, leader, write
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'my.json'),font=('hanken-grotesk-700','young-serif-400'),style='gold',accent='#F2B25C')
w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
…
F.shoot(place1,0.,7.6,1690,into=1.,soak=soft(16)); F.shoot(place2,7.6,15.2,1690,into=1.,soak=soft(16)); F.shoot(place3,15.2,F.dur+.1,1690)
F.say(['Subax kasta','[albaab] cusub','ayaa furma,'])
if __name__=='__main__': F.main()
```
- `w('word',near)` = the second in which the word is said (near: the one nearest to that second). `P(t,t0,d,SOFT)` runs 0→1. `mix(a,b,k) clamp cmix(col,col,k) bez(…)`. Units in 2D and 2.5D: pixels of the film, y down; in 3D: metres, x right, y up, z towards us.
- `F.shoot(f,t0,t1,y,into=…,soak=…)`: f is a function that returns a World, a Place or `Drawn(F,paint)`; y = height of the subtitles (9:16: 1640 to 1700, 16:9: about 1000). `into` = the last seconds of this picture flow into the next. **Faceless: the pictures must cover every second.** With a speaker: where no picture stands, he is full on the film; leaving and coming back: `wet=soft(16),turn=1.1`.
- `F.say([...])`: every spoken word one token, in order, all of them; a line is 2 to 4 words in 9:16, up to 40 letters in 16:9. `[x]` stands out, `_x` is hidden because the picture shows it, `x*3` = three spoken words, `a~b` = shown as two.
- `style` gold, box, line, loud, plain, typed, neon. Fonts are in `assets/fonts` (file name without .ttf): gloock-400, young-serif-400, instrument-serif-400i, playfair-display-700, bricolage-grotesque-800, sofia-sans-condensed-900, big-shoulders-display-800, unbounded-600, syne-800, onest-700, urbanist-800, hanken-grotesk-700 …
- Colours: `F.col.main[0..3]` dark to light, `F.col.other[0..3]`, `.warm .cold .accent .metal .light` (True: a bright room). Large surfaces main, one or two things other, ONE thing the accent, the rest keeps the colour of its matter.
- Letters: `write(S,draw)` with `draw(cv,t,at)`; in it `word(cv,'Berbera',font,150,x,y,t,w('Berbera'),col,'c')`, `label(…)`, `leader(cv,x0,y0,x1,y1,k,col)`; `at((x,y,z))` = where a point of the space is on the film now. Letters stand clear of the thing and of the subtitle.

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
One strong lamp, little fill, a second lamp of the other temperature; a wall about 90 % white at most. A counted world is better than a wide one: one wall, one house front, one side of a ship.

### 2.5D: `Place`
```python
S=Place(F,ground('stone','#C9A47E'),him=False,sun=(-.62,-.46,.46),light=1.9)     # ground: stone wood linen leather sand snow, or Water(); without sun: a lamp at night
S.add(thing,…); S.ticks.append(lambda t:setattr(thing,'rot',…)); S.gobo=Palms((x,y,degrees,length),…); S.way=Way(Cam(x,y,zoom,tilt,roll),(leaves,seconds,Cam(…)))
```
Things: `watch compass magnifier calendar cup spectacles chain letters passport idcard letter photo picture nameplate parcel tag cord leafy pot Plant bottle earring Maze Shop Bar DoorSign Chart Thread pin coin toss`, sea `liner Wake berg lifeboat Rings`, sand `carved Shades bury`, shore `Shore Chart`, strand `amphora coin cowrie pressed basket Sail`, above `View Casts`. Your own: `t=Thing(w,h,q); t.solid(path,top,edge,'bevel',col=,rough=,metal=,coat=)`, `t.draw(lambda cv:…,t.A)`. Not in every film: a desk, a pen that writes, paper, a phone lying there, a camera that glides like a drone.

### 2D: `Drawn`
`Drawn(F,paint)`, `paint(t)` gives the whole picture: `S=Sheet(W,H)`: `S.cv` = paint, `S.lt` = what shines, `S.done(background,glow,wide)`; `glaze(W,H,stops,at,r,seed)` = a deep soft ground. Paths: `poly spline ribbon tpath`, `fill stroke lin`, people as outlines `studio/people.py` `tall('nin',430)`. `studio/cutaway.py`: the world cut open from the side: `Deep(W,H,line,hour)` sky and sea from night to day, `Ground2` layers of the ground, `dhow_section box_section white_house tower_house palm acacia lamp`. Bodies with light side, shade side and depth, never bare outlines.

## 4. Look, then look again
Ask of each picture: is the sentence still there without the subtitle? Is it on the word? Does a text touch a text, an edge, a face, a thing? Is it flat, milky, empty, crowded, too dark on a phone? Does a body float or cut through another? Could anybody say "I have seen this"? Then change the world, not a colour.

## 5. Work in small steps (the chat may have a limit)
Everything is in files, so nothing is lost: when the person writes "sii wad" (go on), look at the files and continue where you stopped. Write one film file in pieces of about 60 lines. Look at small stills, two or three times per storyboard. `roll` keeps its finished pieces: the same command goes on.

## 6. Sounds, only when they are asked for
`films/a_sound.py` beside `films/a.py`:
```python
def sounds(S,M):                     # M = the film file; M.w('word',near) = the second of a word
    S('wood-touch',2.30,x=300)       # python3 sound.py list wood    the point of contact lies on that second; light, scaled to the size of the thing
    S.air(.80,2.35,db=-7)            # a slow move of the camera or of a large thing
    S.bed('sea',10,16,db=-4)         # sea, wind, rain … softly under a picture
```
No music. The voice stays as it is (a very quiet voice may be made louder).

## 7. Keep the design (when the person says yes and gives a name)
Save it as a skill of that person: SKILL.md with the name, "use it when I say: make this with <name>", and the design only: kind, light, matter, colours, fonts and subtitle style, how things come and go, how the camera moves, two or three short pieces of your code for the light and the ground. Never the scenes: a new video gets new pictures in this design.
