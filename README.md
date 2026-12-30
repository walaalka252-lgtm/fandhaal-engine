# Fandhaal Mashiinnada: how to make the film

Five machines. **Each one is ONE style of editing**, and each makes it in 9:16 and in 16:9. Never mix two machines in a film.

| | name | the style |
|---|---|---|
| 1 | Mashiin 1 · Kaarar | he speaks, his words small below him; a page of light glides in with cards, numbers, steps; one camera, everything soft and slow |
| 2 | Mashiin 2 · Dukumenteri | a documentary: he sits in a dark teal room, then the film leaves him for photographs with a red thread, a typed page, years, a globe, a thing with measurements in the air; he stays as a small window in it |
| 3 | Mashiin 3 · Far iyo Iftiin | his room is lit in one deep colour, his words stand on him and behind his head in letters of different kinds, light burns through the film between the scenes |
| 4 | Mashiin 4 · Buluug | his room melts into blue light while he goes on; white cards, app signs, pictures, a list that is ticked; he glides from place to place without a cut |
| 5 | Mashiin 5 · Qolka Cas | a red room, very large solid words behind and before him, words on a ring; between them a calendar, a telephone, a cinema, a red stage; very fast |

A film has two storyboards: `"world":"A"` and `"world":"B"`. They are the **same style** with other scenes and other light, not two styles.

The engine knows how everything looks and moves. **You are the editor**: you hear the talk, decide what each sentence needs, write a plan (a small JSON file) and look at the result. Work in Somali with the person, in short messages; they are on a phone.

## 0. The order

1. The person attached a video in which somebody talks. Nothing attached: ask for it and stop. Only a voice: machines 1, 2, 4 and 5 can make a film without a face; machine 3 needs a video in which the speaker is seen (say it in one line).
2. **Three questions, one at a time**, each after the answer to the one before, in these words:
   1. `Qaabkee rabtaa? Aspect ratio-ga ma 9:16 mise 16:9?`
   2. `Kalarka ma muuqaalka ayaan ka qaataa, mise waad ii soo diraysaa?` (they send some: wait for names, codes or a picture; only a voice: `Kalarka ma midabka mashiinka ayaan isticmaalaa, mise waad ii soo diraysaa?`)
   3. `Sound effects ma ku daraa?` → `Haa, kuwo fudud` / `Maya`
   An answer that is already there (in their first message, in the prompt) is not asked again. Nothing else is asked. Pictures or films that they sent on their own are used (section 3b).
3. `listen` → the words. Write **two plans**, `a.json` (world A) and `b.json` (world B), for the **whole** talk. `check` both, look at stills of both, then `board` both. Send the two sheets and ask only: `Storyboard-kee ayaad ka heshay: 1 mise 2?`
4. The chosen plan: `motion`, look, repair, again; then `film`. Send the MP4. One line, no list of what you did.

Everything is in files. When the person writes `sii wad`, look at `films/` and go on where it stopped; never begin again.

## 1. Install

`python3 run.py doctor` until it says OK. It fetches Python packages from PyPI and, if no Chrome is there, a Chromium from the npm registry. If the network is closed, tell the person (in Somali): open Claude → Settings → Capabilities → allow network access, then write `diyaar`.

## 2. Listen

```
python3 run.py listen VIDEO voice.srt -o films/my --machine 3 --format 9:16 --colours video --sounds yes
```
`--colours`: `video` = from the footage, or what the person sent: `"#0E2A47, #F2C14E"`, `"buluug, dahab"`, a picture. It prints every word with its **number**, which scenes carry which storyboard, and how long drawing takes. Heavy phone footage (4K, HDR) is made light first, in pieces: if a time limit stops the command, run the same one again. Never ask the person about words: a wrong or unclear word in the SRT gets its most likely reading (correct the SRT file, then `listen` again).

## 3. The plan

```json
{"world":"A","line":"Sanadka cusub|40 maalmood","scenes":[
 {"do":"chest","w":0},
 {"do":"tall","w":6,"big":"nasiib","note":"Erayga nasiib ayaa gadaashiisa ka soo kacaya"},
 {"do":"talk","w":14},
 {"do":"neon","w":27,"big":"37","small":"jeer"}
]}
```
- `python3 run.py menu 3` prints every scene of machine 3 with its slots and the seconds it needs (machine 1 has other scenes in 16:9: `menu 1 --format 16:9`). Nothing else exists; a wrong name is found by `check`.
- `"w"` = the number of the word on which a scene begins; it stands until the next one. The first is 0.
- **Texts on the picture come when they are said**, word by word. In most scenes you write no text at all: the scene sets his own words. Where you write one, take the words of the talk. An item can have its own `"w"`.
- Begin a scene close to the word that carries it: a picture whose big word comes two seconds later stands empty (`check` says LATE).
- `"note"`: one short Somali line under the picture on the storyboard, about **this** film. `"line"` (machine 3, and as a small print in 2 and 5): the name of the film and a small line, `"A|B"`.
- `"again":1` (2, 3 …) shuffles sides and ways without changing the plan.

## 3b. Pictures and films the person sends

They are worth more than anything that is drawn. Look at each one, decide which sentence it belongs to: an item takes `"img":"/full/path.jpg"` instead of `"art"`. Machine 1 also takes `"clip":"/full/path.mp4"` (`"from":3.5` = the second where it begins). From a film for the other machines take one good picture with ffmpeg.

## 4. How to think

**Cut the talk into its thoughts.** How often a new picture comes: machine 1 every 3 to 7 seconds, 2 every 3 to 6, 3 every 2 to 4, 4 every 3 to 5, 5 every 1 to 3. Always on the word where the thought begins. For each one ask: what does the person say here that an eye could see? A number → it counts. A list → its things, one by one. Two things against each other. A way with stops. A place → a map or the globe. A feeling, a question, the point of it all → **his face**. Never fill a sentence that needs nothing.

**The speaker** is seen for the first 2 to 3 seconds and again and again.

**Another talk, another film.** `listen` shares the scenes out between the two storyboards; build on them. Do not use one kind twice in a row. Drawings: `python3 run.py art coffee ship` finds names (English words; 1,500 colour drawings, 3,000 thin ones as `icon:name`); in machines 2 to 5 most of them come as solid things. Choose the thing that is *said*, not a symbol that fits everything. What is not there you draw: wherever `"art"` stands, write `"<circle …/><path …/>"` in a field of 100 × 100.

A scene of your own, when a sentence needs one: a file `own.js` beside the plan and `"own":"own.js"` in it. A scene is a function of time, nothing runs by itself:
```js
S[world()].hourglass=(sc,r)=>{                       // then in the plan: {"do":"hourglass","w":12}
 full(r,`background:${P0.deep||'#111'}`);             // r = the layer, W × H; T = upright picture; P0 = the colours of the film
 const t1=when(sc,['maalmood'],sc.t0+.6)[0];         // the second in which this word is said (or the second given)
 const v=svg(r,(W-700)/2,H*.3,700,700,'0 0 100 100','<path …/>'),p=v.querySelector('path'); snd(t1,'tick');
 return t=>{const k=P(t,t1,1.4,sio);                 // 0 → 1 from t1 on, for 1.4 s, soft at both ends
  p.setAttribute('d',`…${mix(18,44,k)}…`);v.style.transform=`rotate(${wob(t,1,.07)*1.6}deg)`}};
```
`tx(sc,r,x,y,w,size,'text')` = words that come when they are said, `num(sc,r,x,y,w,size,'40')` counts up, `me(sc,r,{cut:true})` = he, cut out, `box full svg art icon`. It must look like the machine it stands in: open `web/m2v.js` … `web/m5v.js` and take its parts.

**Only what is said.** No invented numbers, names, dates, quotes or claims; `check` finds numbers that nobody says. Texts in the language of the voice, spelled as in the SRT, short.

**With respect**: God, prophets, companions and worship are never pictured (write, or show a place or a book). People you draw look Somali unless the story says otherwise, and women are covered. No real person as a drawing. His face is never covered, cut or tiny.

## 5. The two storyboards

`python3 run.py check films/my/a.json films/my/b.json` until both say OK (FEW and VARIETY are advice, everything else is wrong). `still` both and **look**: is every text there, does it fit, does it fit *this* sentence? Then
```
python3 run.py board films/my/a.json "Storyboard 1.jpg"
python3 run.py board films/my/b.json "Storyboard 2.jpg"
```
Up to 6 pictures; `"board":1` in a scene chooses it. The two must show different scenes. "Labo kale" (two others): `words films/my --again 1` shares the scenes out anew.

## 6. Look at it while it moves

A good picture can move badly. Before every film: `python3 run.py motion films/my/a.json` and look at **all** its sheets, row by row: Does each picture come on its word? Is there a moment with nothing, or one that only stands? Does it end before it could be read? Is there a jump between two scenes? `strip … 6 9` shows a doubtful place close. Repair the plan, look again. Tell the person nothing about this; what you send is finished.

## 7. The film

```
python3 run.py film films/my/a.json film.mp4 --budget 200
```
While it prints RESUME, run the same command again (`listen` said how long this one takes; tell the person once). It puts the untouched voice under it and, if the person said yes, light sounds, each on a thing that is seen. No music. Then look at the sheet it names, and send the MP4 with one line: `Ma ka heshay? Maxaan ka beddelaa?`

**Changes**: change the plan, `motion`, `film` again. Another format or other colours: `listen` again with `-o films/my2` and copy the plans there.
