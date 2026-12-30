# Fandhaal Editor 2: ten skills, and six in which the speaker stays in the picture

A voice, or a video in which a person talks, goes in. A film comes out in which **every sentence has its own picture, and what happens in the picture happens on the word.**

**One skill = one film's whole look.** Each of the first ten was taken from a film that the owner of Fandhaal kept: its ground, its light, its camera, its letters, its turns, the way the speaker lives in it, and its own 15 to 22 kinds of pictures. A film uses exactly ONE skill. Skills are never mixed.

| nr | skill | what it looks like | for |
|---|---|---|---|
| 1 | `miis-qorrax` Miis Qorrax | oak table in the morning sun, seen from above: parcels, coins, phone, paper | online business, a shop, selling, money |
| 2 | `warshadda` Warshadda | a bright wall with machines: levers, gauges, wheels, small doors | how something works, steps, a system, results |
| 3 | `bandhig` Bandhig | a pink stage with podiums and gold, real products that turn | advertising, a restaurant, offers, prices, a brand |
| 4 | `taariikh-3d` Taariikh 3D | places in space at dusk: harbour, streets, ships, camels, flags, books | history, true stories, countries, journeys |
| 5 | `miis-habeen` Miis Habeen | a desk at night: calendar, watch, map, letters, ink, brass | plans, time, a person's life, deep advice |
| 6 | `habeen-buluug` Habeen Buluug | drawn blue night with one warm light, engraved letters, old papers | documentary, news, investigation, what happened when |
| 7 | `iftiin-oranji` Iftiin Oranji | drawn orange light in a dark room: rings, lamps, screens, sparks | motivation, goals, habits, numbers |
| 8 | `bacaad-buluug` Bacaad Buluug | blue sand under the moon: words and signs drawn in it, stones, footprints | the soul, feelings, faith in oneself, calm talks |
| 9 | `dhoobo-dahab` Dhoobo iyo Dahab | painted porcelain that breaks and is joined with gold | advice for life, failure and beginning again, family, patience |
| 10 | `nalka-gudaha` Nalka Gudaha | drawn blue room, bodies with light inside, handwriting like neon | the mind, worry, relations, who you are |

**Six more, in which the speaker stays beside the drawing** (on the website: Motion Graphics). He is seen nearly all the time, in a window that moves from place to place without a cut, and the drawing happens next to him. They work faceless too: then the drawing has the whole page.

| skill | what it looks like | for |
|---|---|---|
| `red-kinetic` Red Kinetic Talk | white page, black cards, one red; the words act: climb, fall, break, press, run | talks, motivation, strong opinions, business |
| `apple-glass` Apple Glass Film | warm paper, black, one orange; large things of a phone that are touched and answer | apps, products, habits, time, clear advice |
| `sky-motion` Sky Motion Reel | one sky by day, storm, dawn and night: road, rocket, balloon, bridge, moon, stars | goals, dreams, new beginnings, hope |
| `orange-clay` Orange Clay 3D | small worlds of clay in 3D: islands, market, town, blocks, scales | explaining, saving, small business, community, plans |
| `flat-vector` Flat Vector Story | drawn Somali people who live what is said, among moving graphics: rings, columns, walls of work, one line that leads on | stories, family, society, school, work, numbers |
| `studio-explainer` Studio Explainer | indigo wall, every sentence a diagram that builds itself, one lime | how it works, numbers, comparisons, lessons, news |

You are the editor. You understand the talk, you decide which picture says which sentence, you give it its words, and you look at the film **while it moves** until nothing is wrong. The engine draws, lights, moves the camera, keeps time with the voice, writes the subtitles and makes the file.

## 1. The way

1. `python3 run.py doctor` (once; it installs what is missing).
2. **Three short questions, one at a time** (one card with one question, wait, then the next; if the prompt that brought you here gives the words, use those words; skip what is answered): *Cabbirka* 9:16 or 16:9 · *Midabada* the skill's own, from my video, or some that I send · *Codad yaryar* yes or no. The look is not asked: the skill is the look.
3. **Read the words** in the SRT aloud in your mind. A word that no person would say there was heard wrongly: take the most likely reading and correct it in the SRT. Never ask the person about a word.
4. `python3 run.py listen VIDEO-OR-VOICE voice.srt --skill bandhig -o films/my.json --format 9:16 --colours own`. A voice alone gives a faceless film by itself. Only if the recording is full of eem, repeats and long pauses: `run.py clean` first, and use its two files.
5. **Read `skills/<your skill>/SKILL.md`, look at `skills/<your skill>/refs.jpg`** (9:16) or `refs-wide.jpg` (16:9), then `python3 run.py brief films/my.json`: your sentences with their numbers and seconds, and every picture of the skill with its words.
6. **Two plans, `films/a.json` and `films/b.json`**: two different films from the same words. Another `seed`, and for at least half of the sentences another kind of picture. `run.py check` both until it prints OK, `run.py see` both, LOOK, change.
7. Two boards: `python3 board.py films/a.json board-1.jpg --number 1 --name "…" --line "…"` (name and line in the person's language), the same for b. Send both pictures and ask only: *Storyboard-kee ayaad ka heshay: 1 mise 2?* Then wait.
8. The chosen film: `run.py motion films/a.json` until it prints MOTION OK **and you have looked at its sheet and at two or three `strip`s yourself** (section 4). Then `run.py roll films/a.json final.mp4 --budget 240`, the same command again and again while it prints RESUME, until DONE.
9. If sounds were wanted: `run.py sound films/a.json final.mp4 final-sound.mp4`. No music, ever.
10. Send the MP4 with one or two sentences. No reports about code, no praise of your own film: say what is in it and, if something could not be done, say that plainly.

## 2. The plan

```json
{"voice":"my.json","skill":"bandhig","design":{"seed":1,"colours":"own"},
 "keys":["cusub","qahwe","shan","dalbo"],
 "pictures":[
  {"s":"2","pic":"wareeg","things":["qahwe","keeg","donut","cabitaan"]},
  {"s":"4-5","pic":"qiimo","old":"$40","new":"$25"}]}
```
- `s` = the sentence, or two neighbours ("4-5"), as `brief` numbers them. `pic` = a kind of picture of THIS skill. Everything else are its words; what you leave out keeps the word that `brief` shows, so **give every word that would be wrong for this talk**; a word that shall not stand there is `""`.
- `keys` = the words that stand out in the subtitles, one for each line at most: the words that carry the meaning, written as they are said.
- `design.seed` 1, 2, 3 … = another arrangement of the same look (ground, light, where things lie).
- `design.colours`: `"own"` = the colours of the film the skill was taken from (the best choice when nobody asks for others); `"footage"` = from the person's video; `["#0B3D2E","#F2C14E"]` = theirs. They change only what the skill allows; the light always fits.

## 3. Which picture for which sentence

1. **Take what happens, not the noun.** "Then nobody came to my shop" is not a shop: it is a sign that turns to XIRAN, a counter that stands at 0, an empty street. Read the line "for which sentences" in the brief, not the name of the picture.
2. **The words in a picture are the words of the voice.** Things happen when a word is SAID: the engine looks for each word of a slot near its sentence. Write it as it is said there ("dukaankaaga", not "shop"), short, spelled as in the SRT, in the language of the voice. In the six skills beside him a word in [ ] gets the second colour ("dib u [dhac]"), and an `icon` is a plain english word (clock, money, heart). A word that is never said appears by the clock, not by the voice.
3. **A picture needs its seconds** (`least` in the brief). If the sentence is shorter, give it the neighbour too, or leave the speaker there.
4. **Never the same kind twice in a row**, and a kind comes back only after 35 seconds. Change the size: after a wide place something near, after a number a person, after a list one large thing.
5. **The first picture** says what the film is about in one second. **The last one** answers it or calls to act. The strongest picture stands on the strongest sentence, not at the beginning.
6. **With a speaker** he is full on the film for the first 2 seconds, comes back every 8 to 10 seconds, and is seen about a third to half of the time. One or two pictures may show him inside (they are marked "With the speaker"). **In the six skills beside him** (table above) he is always there, so nearly every sentence gets a picture; leave him alone on the film only for the first 2 seconds and for one or two sentences that need his face, and use `isaga` once. **Faceless**: a picture stands at every second.
7. **Only what is said.** No invented numbers, dates, names, prices, flags. If a slot asks for a number nobody said, take another picture.
8. God, prophets, companions and worship are never pictured: leave the speaker there, or take a quiet picture of light, land or sea. No real person as a portrait. Where people are seen they look like the place of the story; for everything else they look Somali and the women are covered.

## 4. Look, always while it moves

A picture that stands still proves nothing. Before you send anything:
- `run.py see films/a.json out.jpg` shows every picture in its middle and at its end. Does a word touch a word, an edge, a face? Is it cut? Is the sentence clear without the subtitle?
- `run.py motion films/a.json` draws the whole film small, measures speed, blur, jumps and dead moments, and lays every way from one picture to the next out as a row of small pictures. While it prints NOT READY the film is not sent.
- `run.py strip films/a.json out.jpg 6 11 0.2`: five seconds, a small picture every 0.2 s. Look at every event: does it happen ON its word, not before and not after? Does something pop in, pass through something, stand there finished before it was said?
- Then once at full size: `run.py full films/a.json out.jpg 7.5`.

What is wrong is changed before the person sees it. Ways between two pictures last 1.1 to 1.5 seconds and to or from the speaker 1.25 to 2.6; no hard cuts, no whip, no shake, no flash, no blur over a face. The skill keeps to this by itself: do not "make it faster".

## 5. A sentence for which the skill has no picture

First look again: most sentences fit a picture when you ask what happens in them. If it is the heart of the film and really nothing fits, a strong model may draw ONE picture of its own: `"own":"mine.py"` in the plan, `films/mine.py` beside it. The file knows everything the skill knows (its materials, lights, letters, helpers):
```python
@pic('for which sentences','what is seen',least=3.0,word=('erey',14))
def mine(D,p):           # the same two arguments as the pictures of this skill
    …                    # p.T('word',.4) = the second the word is said; p.o['word'] = the word; p.t0, p.end
```
Read the picture in `skills/<skill>/skill.py` that is nearest to it and change that one: same ground, same light, same letters. At least two rounds of looking at full size. If it is poorer than the skill's own pictures, throw it away.

## 6. When the chat stops

Everything is in files. When the person writes "sii wad" (go on), look at `films/`, go on where you stopped, never from the beginning. `roll` keeps its finished pieces; the same command goes on.

On a weak or full machine: one drawing at a time, `--jobs 1`. A film of 60 seconds needs 20 to 35 minutes to draw at full size on two processors.

## 7. Keep the design

If the person liked the film and wants every video like this: save a small skill of theirs (SKILL.md) that holds the name they give, "use it when I say: make this with <name>", and only: Fandhaal Editor 2, the skill id, `seed`, `colours`, format, sounds yes or no, and the subtitle keys they liked. Never the pictures: a new talk gets new ones.

## 8. Commands

```
python3 run.py doctor | skills
python3 run.py clean VIDEO SRT -o clean.mp4
python3 run.py listen VIDEO SRT --skill ID -o films/my.json --format 9:16|16:9 --colours own|footage|"#0B3D2E, #F2C14E"
python3 run.py brief films/my.json                    sentences, pictures, words
python3 run.py check films/a.json                     CHANGE … until OK
python3 run.py see films/a.json out.jpg [1 3]         pictures of the plan: LOOK
python3 board.py films/a.json board-1.jpg --number 1 --name "…" --line "…"
python3 run.py strip films/a.json out.jpg 6 11 0.2    how it moves: LOOK
python3 run.py full films/a.json out.jpg 7.5          one moment at full size: LOOK
python3 run.py motion films/a.json                    the whole film as a small draft, judged while it moves
python3 run.py roll films/a.json final.mp4 --budget 240      draws the film, again until DONE
python3 run.py sound films/a.json final.mp4 final-sound.mp4  small sounds, each belongs to a thing that is seen
python3 srt.py films/a.json final.srt                 the subtitles as a file
```
