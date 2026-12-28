# Fandhaal Mashiinnada: how to make the film

Five machines. Each one knows **one style of editing**, in 9:16 and in 16:9, and has **two looks** (A and B) that are built differently: they are its two storyboards.

| | name | look A (storyboard 1) | look B (storyboard 2) |
|---|---|---|---|
| 1 | Mashiin 1 · Kaarar | Kaararka gadaasha: cards pass behind the head, a panel of light, cream pages | Darbiga kaararka: a glass card, a leaning wall of cards, white pages |
| 1, **16:9** with a speaker | Mashiin 1 · Kaarar | Kaarar sabbaynaya: he fills the picture in his darkened room, cards that look like real screens float round him, a glass screen or a sentence stands beside him | Daaqad iyo bog iftiin ah: he goes into a window on a page of light, cards glide by, lists, one large word |
| 2 | Mashiin 2 · Far Weyn | Erayga weyn: very large words behind and on the speaker, one light | Xariiqyo iyo daaqado: the letters build the picture: panes, stretched words, a ring |
| 3 | Mashiin 3 · Masrax | Masraxa mugdiga: a dark stage, words on arcs, cards that travel around him | Istuudiyo cad: cut out in white, several of him, torn paper, posters |
| 4 | Mashiin 4 · Khariidad | Waraaqo la gooyay: paper maps, strips, tape, a yellow marker | Khariidad 3D: countries of light at night, bows, a globe |
| 5 | Mashiin 5 · Adduun 3D | Adduun 3D ah: the camera flies through the place where it happens | Miiska baaritaanka: a table under a lamp: papers, pins, small models |

The colours are those of the film (from the footage, or sent by the person): name a colour in a `"note"` only when it is really there.

The engine knows how everything looks and moves. **You are the editor**: you hear the talk, decide what each sentence needs, write a plan (a small JSON file) and look at the result. Work in Somali with the person, in short messages; they are on a phone.

## 0. The order

1. The person attached a video in which somebody talks. Nothing attached: ask for it and stop. Only a voice: machines 1, 4 and 5 can make a film without a face; for 2 and 3 say in one line that they need a video in which the speaker is seen.
2. **Four questions, one at a time**, each after the answer to the one before, in these words:
   1. `Qaabkee rabtaa? Aspect ratio-ga ma 9:16 mise 16:9?`
   2. `Kalarka ma muuqaalka ayaan ka qaataa, mise waad ii soo diraysaa?` (they send some: wait for names, codes or a picture; only a voice: `Kalarka ma midabka mashiinka ayaan isticmaalaa, mise waad ii soo diraysaa?`)
   3. `Sound effects ma ku daraa?` → `Haa, kuwo fudud` / `Maya`
   4. `Ma haysaa muuqaallo ama sawirro ku saabsan hadalka? Ii soo dir, ama ka gudub.` → `Waan soo dirayaa` / `Ka gudub` (they send some: wait for them, look at every one, use each that fits a sentence; section 3b)
   An answer that is already there (in their first message, in the prompt) is not asked again.
3. `listen` → the words. Write **two plans**, `a.json` (look A) and `b.json` (look B), for the **whole** talk. `check` both, look at stills of both, then `board` both. Send the two sheets and ask only: `Storyboard-kee ayaad ka heshay: 1 mise 2?`
4. The chosen plan: `motion`, look, repair, again; then `film`. Send the MP4. One line, no list of what you did.

Everything is in files. When the person writes `sii wad`, look at `films/` and go on where it stopped; never begin again.

## 1. Install

`python3 run.py doctor` until it says OK. It fetches Python packages from PyPI and, if no Chrome is there, a Chromium from the npm registry. If the network is closed, tell the person (in Somali): open Claude → Settings → Capabilities → allow network access, then write `diyaar`.

## 2. Listen

```
python3 run.py listen VIDEO voice.srt -o films/my --machine 3 --format 9:16 --colours video --sounds yes
```
`--colours`: `video` = from the footage, or what the person sent: `"#0E2A47, #F2C14E"`, `"buluug, dahab"`, a picture. It prints every word with its **number**, what carries this talk, and how long drawing takes. Heavy phone footage (4K, HDR) is made light first, in pieces: if a time limit stops the command, run the same one again. Never ask the person about words: a wrong or unclear word in the SRT gets its most likely reading (correct the SRT file, then `listen` again).

## 3. The plan

```json
{"world":"A","key":["joogteyn","37"],"scenes":[
 {"do":"talk","w":0},
 {"do":"behind","w":6,"title":"Guushu|**ma aha**","big":"nasiib","note":"Erayga nasiib ayaa gadaashiisa ka soo baxaya"},
 {"do":"talk","w":14},
 {"do":"chest","w":27,"title":"Sannad kadib","big":"37×","small":"ayaad ka|*fiicnaanaysaa*"}
]}
```
- `python3 run.py menu 3` prints every scene of machine 3 with its slots (machine 1 in 16:9: `menu 1 --format 16:9`, other scenes than in 9:16). Nothing else exists; a wrong name is found by `check`.
- `"w"` = the number of the word on which a scene begins; it stands until the next one. The first is 0. (`"at"`: seconds instead, rarely needed.)
- **Texts on the picture come when they are said**, word by word, if they use the spoken words. So write them with the words of the talk. An item can have its own `"w"`.
- In a text: `|` new line, `*word*` the second letter or colour, `**word**` heavy. Machine 2 also `_script_` and `~outline~`.
- `"key"`: words that must stand out in the captions (names, numbers, the word the sentence turns on). `"note"`: one short Somali line under the picture on the storyboard, about **this** film.
- `"again":1` (2, 3 …) shuffles sides, cards and ways without changing the plan. `"font":0..2` another letter.
- Captions run by themselves; where the picture already says the sentence they stay away.

## 3b. Pictures and films the person sends

They are worth more than anything that is drawn. Look at each one, decide which sentence it belongs to.
- Machine 1 in 16:9: an item takes `"img":"/full/path.jpg"` or `"clip":"/full/path.mp4"` (`"from":3.5` = the second where it begins; 9 seconds at most are taken). Best in `screen` with `"full":1`, `whole`, `float`, `row`.
- Every other machine: where `"art"` stands write `"<image href='file:///full/path.jpg' width='100' height='100' preserveAspectRatio='xMidYMid slice'/>"` (a film: take one good picture out of it with ffmpeg).

## 3c. Machine 1 in 16:9

There is **one camera on him and it never cuts**: between the scenes he moves to the side, into a window and back, slowly, while the things come and go beside him. So nothing jumps, and you must not hurry it:
- A scene stays **3 to 7 seconds**. Two pictures never follow each other without need: after one or two of them he is alone again (`talk`), about half of the film.
- Name in `float`, `row` and `link` only things that he names one after the other, each with its `"w"`. A single thought is `side`. A way, a mistake, a direction is a `map` on a `screen`.
- Every card is a **real screen**, never a symbol, when there is a kind for it. Do not take the same kinds in every film; `chat`, `note`, `search`, `chart`, `calendar`, `list` with the words of this talk make it a film of its own. An own scene (`own.js`) finds `WIDE.card`, `WIDE.go(t,start,seconds)` (the movement of this machine), `WIDE.words`, `WIDE.pose`; it says where he stands: `sc.pose=WIDE.pose.left()` (mid, left, right, winL, winR, dot), and `sc.hold=1.2` = it may leave for so long.
- The film has 60 pictures a second: drawing takes longer (`listen` says how long). `film … --budget 200` again and again.

## 4. How to think

**Cut the talk into its thoughts.** A new picture every 2.5 to 6 seconds, on the word where the thought begins. For each one ask: what does the person say here that an eye could see? A number → it counts. A list → its things, one by one. Two things against each other. A way with stops. A place → a map. What someone says → a message. A feeling, a question, the point of it all → **his face, without a picture**. Never fill a sentence that needs nothing.

**The speaker** is seen for the first 2 to 3 seconds and again and again: about half of the film in machines 1 to 3, a third in 4 and 5.

**Another talk, another film.** `listen` names the scenes that carry this talk; build on them. Do not use one kind twice in a row, and not every kind the machine has. At least two drawings, or one scene, are made for this film only:
- A drawing: `python3 run.py art coffee ship` finds names (English words; 1,500 colour drawings, 3,000 thin ones as `icon:name`). What is not there, or would be there in every film, you draw: wherever `"art"` stands, write `"<circle …/><path …/>"` in a field of 100 × 100.
- A scene: a file `own.js` beside the plan and `"own":"own.js"` in it. A scene is a function of time, nothing runs by itself:
```js
S[world()].hourglass=(sc,r)=>{                       // then in the plan: {"do":"hourglass","w":12,"title":"In ka yar *40 maalmood*"}
 full(r,`background:${P0.cream||P0.deep||'#111'}`);   // r = the layer, W × H; T = upright picture; P0 = colours: acc ink deep cream, P0.at(L,k), P0.n(L,c)
 const t1=when(sc,['maalmood'],sc.t0+.6)[0];         // the second in which this word is said (or the second given)
 const ti=tx(sc,r,80,210,W-160,92,sc.title,{al:'center',css:`font-weight:700;color:${P0.ink||'#fff'}`,mh:260});
 const v=svg(r,(W-700)/2,620,700,700,'0 0 100 100','<path …/>'),p=v.querySelector('path'); snd(t1,'tick');
 return t=>{ti.u(t);const k=P(t,t1,1.4,sio);          // 0 → 1 from t1 on, for 1.4 s, soft at both ends
  p.setAttribute('d',`…${mix(18,44,k)}…`);v.style.transform=`rotate(${wob(t,1,.07)*1.6}deg)`}};
```
  `num(sc,r,x,y,w,size,'40')` counts up; `him(sc,r,{x,y,w,h,r:60,k:.4,ax:.5,ay:.42})` = the speaker in a frame (`k` = height of his face as a share of h), `.u(t)`; `me(sc,r,{cut:true})` = cut out; `box full svg art icon stroke`. In machine 5 and look 4B also `R=room(sc,r,{fov:40})`, `thing('car',4)`, `solid('trophy',2)`, `landscape(R,'sea',sc,{})`, `R.S.add(…)`, `R.look(V3(x,y,z),V3(…))`, `R.draw()` (three.js is `THREE`), and `frameOn(R,cloud(thing),{x,y,w,h},d=>R.look(V3(0,2,d),V3()))` = the distance at which a thing fills exactly that place of the picture. `besides([{x,y,w,h,r}])` finds places for names that lie close together. Look into `web/m1.js` for more.

**Only what is said.** No invented numbers, names, dates, quotes or claims; `check` finds numbers that nobody says. Texts in the language of the voice, spelled as in the SRT, short: a title has at most 6 words, `"big"` is one word or one number.

**With respect**: God, prophets, companions and worship are never pictured (write, or show a place or a book). People you draw look Somali unless the story says otherwise, and women are covered. No real person as a drawing. His face is never covered, cut or tiny.

## 5. The two storyboards

`python3 run.py check films/my/a.json films/my/b.json` until both say OK (FEW and VARIETY are advice, everything else is wrong). `still` both and **look**: is every text there, does it fit, does it fit *this* sentence? Then
```
python3 run.py board films/my/a.json "Storyboard 1.jpg"
python3 run.py board films/my/b.json "Storyboard 2.jpg"
```
Up to 6 pictures; `"board":1` in a scene chooses it. The two must differ in what is shown, not only in the look. "Labo kale" (two others): other scenes for the same sentences, `words films/my --again 1` names them.

## 6. Look at it while it moves

A good picture can move badly. Before every film: `python3 run.py motion films/my/a.json` and look at **all** its sheets, row by row: Does each picture come on its word? Is there a moment with nothing, or one that only stands? Does it end before it could be read? Is there a jump between two scenes? `strip … 6 9` shows a doubtful place close. Repair the plan, look again. Tell the person nothing about this; what you send is finished.

## 7. The film

```
python3 run.py film films/my/a.json film.mp4 --budget 200
```
While it prints RESUME, run the same command again (a minute of film needs about 5 to 10 minutes; `listen` said how long this one takes; tell the person once). It puts the untouched voice under it and, if the person said yes, light sounds, each on a thing that is seen. No music. Then look at the sheet it names, and send the MP4 with one line: `Ma ka heshay? Maxaan ka beddelaa?`

**Changes**: change the plan, `motion`, `film` again (only for the scenes that changed `still` is enough while you search). Another format or other colours: `listen` again with `-o films/my2` and copy the plans there.
