---
name: fandhaal-red-kinetic
description: "The speaker stays in the picture, and beside him the words act: they climb, fall, break, press, run. White page, black cards, one red. For talks, advice, motivation, strong opinions, business."
---
# Red Kinetic Talk (`red-kinetic`, one of the six skills in which the speaker stays beside the drawing)

**The words do what they mean.** "Kor" climbs a stair, "jab" is cut in two, "deyn" presses "adiga" flat.

**Use it for:** A talk to the camera with force: motivation, mistakes, warnings, a strong opinion, business, sport.  
**Not for:** Quiet or sad things, stories with places and people: take `flat-vector` or an Editor 2 skill.

Look at `refs.jpg` (9:16) or `refs-wide.jpg` (16:9) before you choose: every picture stands there twice, in the middle and at its end. The grey figure is where the speaker will be; the line "halkan waa sadarka" is where the subtitle stands. A finished plan is in `plan.json`.

## The look: fixed, the engine keeps it

- **Ground:** a white page with a breath of red that drifts.
- **Things:** black glossy cards that hang in space with a red line running round their edge; tiles of glass; a black stage.
- **Colours:** black, white, one red. Storyboard 2 (an even seed): a deeper, wine red.
- **Letters:** Archivo Black, very heavy, one word in red: put it in [ ].
- **Subtitles:** slanted Montserrat, no box: white on him, black on the page, the key word red.
- **Camera:** comes a little nearer all the time; cards swing slowly.
- **The speaker:** stays beside the drawing: he goes from the whole film into a window (a panel, a rounded box, a circle), moves on from window to window without a cut and comes back; the engine chooses the window. Without a speaker the same pictures take the whole sheet.
- **What the person's own colours change:** the red takes your first colour; black and white stay.

## The pictures

| picture | for sentences about | what is seen | seconds | its words (default, longest) |
|---|---|---|---|---|
| **shay** | something begins or stands in the middle: one thing, one idea, a time, a problem, a tool (icon = an english word) | a glass tile with a drawing lands on a black stage, two small ones float, the word below | 2.4 | `word` "dib u [dhac]" (22); `icon` "hourglass" (18); `icons` clock · calendar (0 to 2, 18 letters) |
| **koris** | something goes up: growth, progress, better, more, success, income | the letters of the word climb like a stair, a red arrow draws itself above them | 2.5 | `word` "kor" (9); `label` none (24) |
| **dhac** | something goes down: loss, failure, falling, giving up, prices drop, tired | the word stands, then its letters come loose one after another, fall and stay lying | 2.7 | `word` "hoos" (10); `label` none (24) |
| **goyn** | something breaks or is parted: a promise, a habit, a relation, a rule, the end of something | a red cut goes through the word, its two halves slide apart | 2.4 | `word` "jab" (10); `label` none (26) |
| **culays** | weight and pressure: debt, stress, work that is too much, a problem on somebody | a large black block with the heavy word comes down and squeezes the small word under it | 2.6 | `heavy` "deyn" (12); `under` "adiga" (12) |
| **orod** | speed: fast, now, do not wait, time runs, urgent | the word races in with lines of wind, brakes, leans and trembles; a row of arrows runs on | 2.3 | `word` "degdeg" (12); `label` none (26) |
| **tirtir** | what did not work, what to stop, mistakes, plans that were left (each is crossed out on its word) | a black card with rows; on the word a red line runs through the row and a ✕ springs up | 3.0 | `items` Qorshe · Hadaf · Yool (2 to 4, 20 letters); `label` "Horay u dhacay" (26); `icons` file · target · flag (0 to 4, 18 letters) |
| **cabbir** | how much, how high, danger, level, limit, quality: a needle on a scale (value 0 to 100) | a black card with a round scale; the needle swings to the value, a red stamp falls on it | 2.8 | `value` "30%" (5); `label` "Halista" (20); `low` "hoose" (12); `high` "sare" (12); `stamp` "uma ahan" (16) |
| **waddo** | a choice, a turn in the road, what was planned and what happened, one leads up and one leads down | a black card with a path that parts: one side goes on to a flag, the other bends down in red | 3.0 | `start` "bilow" (14); `up` "hadaf" (16); `down` "dib u dhac" (18); `label` none (24) |
| **tiro** | a number that counts: money, people, days, years, views (one large number) | each digit is a drum that turns and stops; a red board under it says what it is | 2.4 | `number` "1500" (8); `label` "qof" (24) |
| **xalqad** | a habit, repetition, a circle that begins again, every day the same, the parts of a routine | words stand on a ring that turns; the one that is said comes to the front and is red | 3.0 | `words` shaqo · hurdo · cunto · telefoon (3 to 5, 12 letters); `icon` "repeat" (18); `label` none (22) |
| **labo** | two against each other: this or that, before and now, them and you, wrong and right | two cards in space, a black and a red one, with a drawing and a word each; the one that counts comes forward | 2.8 | `a` "shaki" (14); `b` "ficil" (14); `a_icon` "mood-sad" (18); `b_icon` "rocket" (18) |
| **kaarar** | steps, stages, first second third, a row of examples | cards stand one behind the other in depth; each comes to the front on its word and turns red | 3.0 | `items` Qorshe · Bilow · Joogtee (3 to 5, 14 letters); `icons` pencil · player-play · repeat (0 to 5, 18 letters) |
| **suaal** | a question to the one who looks: why, what, who, how | a giant question mark whose dot is a red ball that drops and rolls in; the question beside it | 2.4 | `q` "maxaa kuu [diiday]" (30) |
| **albaab** | a secret, the answer, what nobody tells you, the reason: something is opened | two black doors swing open; red light falls out and the word stands in it | 2.6 | `word` "sirta" (14); `label` none (24) |
| **buuxi** | percent, progress, how much is left, almost done, half (value 0 to 100) | the word is a glass that fills with red up to the value; the number climbs with the level | 2.6 | `word` "dadaal" (10); `value` "75%" (5) |
| **isaga** (speaker) | he says something himself that counts: his promise, his advice, his opinion (only with the speaker) | he is large in the picture, a very heavy word comes up above him letter by letter | 2.6 | `word` "waa inaad [bilowdaa]" (28) |

## How a film is built with it

1. Begin with `suaal` (a question) or `shay` (the subject on a stage).
2. What went wrong: `tirtir`, `dhac`, `culays`, `cabbir`.
3. The turn: `goyn` (it breaks), `waddo` (two ways), `labo`, `albaab` (the secret).
4. Numbers and effort: `tiro`, `buuxi`, `koris`, `orod`. Steps: `kaarar`, `xalqad`.
5. End with `koris`, `orod`, `albaab` or, with the speaker, `isaga`.

This is a stock, not an order: the talk decides. Two storyboards from the same talk take different pictures for at least half of the sentences.

## Never here

- three single words one after another (`koris`, `dhac`, `goyn`, `orod`, `buuxi`): put a card between them.
- words of more than about nine letters in `koris`, `dhac`, `goyn`, `buuxi`.
- anything that the README forbids (section 3): invented facts, worship as a picture, the same kind twice in a row.

## Before you send it

`run.py check` says OK · `run.py motion` says MOTION OK and you have looked at its sheet · one `strip` for each event: it happens on its word · one moment at full size: letters are not cut, nothing covers a face.
