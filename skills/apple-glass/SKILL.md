---
name: fandhaal-apple-glass
description: "The speaker stays in the picture, beside him large calm things of a phone that are touched and answer: switch, slider, clock, calendar, messages, battery. Warm paper, black, one orange. For apps, products, habits, time, clear advice."
---
# Apple Glass Film (`apple-glass`, one of the six skills in which the speaker stays beside the drawing)

**Everything can be touched.** A finger switches it on, pulls it up, opens it; the picture answers at once.

**Use it for:** An app or a service, habits and time, clear explanations, advice in points, customers and messages.  
**Not for:** Drama, history, feelings.

Look at `refs.jpg` (9:16) or `refs-wide.jpg` (16:9) before you choose: every picture stands there twice, in the middle and at its end. The grey figure is where the speaker will be; the line "halkan waa sadarka" is where the subtitle stands. A finished plan is in `plan.json`.

## The look: fixed, the engine keeps it

- **Ground:** warm paper with soft daylight.
- **Things:** white cards, milky glass, black pieces, one orange; a finger tip that presses.
- **Colours:** paper, black, orange. Storyboard 2 (an even seed): a lighter, amber orange.
- **Letters:** Unbounded, very wide, one word orange: put it in [ ]; Onest for small words.
- **Subtitles:** Onest, no box: white on him, black on the page, the key word orange.
- **Camera:** nearly stands, comes a little nearer; without a speaker the next page comes up like a sheet.
- **The speaker:** stays beside the drawing: he goes from the whole film into a window (a panel, a rounded box, a circle), moves on from window to window without a cut and comes back; the engine chooses the window. Without a speaker the same pictures take the whole sheet.
- **What the person's own colours change:** the orange takes your first colour; paper, black and glass stay.

## The pictures

| picture | for sentences about | what is seen | seconds | its words (default, longest) |
|---|---|---|---|---|
| **daar** | a decision, switch it on or off, begin, stop, activate, say yes | a very large switch; a finger touches it, the knob slides over and the colour comes on | 2.4 | `on` "BILOW" (12); `off` "SUGIN" (12); `title` none (26) |
| **jiid** | more, less, volume, effort, price up, quality: something is raised to a value (0 to 100) | a glass slider; the finger pulls it up, the number runs along | 2.5 | `value` "80%" (6); `label` "Dadaal" (18); `icon` "flame" (18); `title` none (26) |
| **ogeysiis** | news, messages, somebody writes, many things ask for you, the phone does not stop | messages drop in one after another as glass, the older ones move down and get small | 2.8 | `items` Fariin cusub · Shaqo degdeg ah · Kulan 10:00 (2 to 4, 24 letters); `icons` message-circle · mail · calendar (0 to 4, 18 letters); `sub` "hadda" (16); `title` none (26) |
| **saacad** | time, an hour, how long, soon, late, waiting | a large clock with an orange ring; its hands run to the time, the ring closes | 2.5 | `time` "08:30" (5); `label` "saaka" (18); `title` none (26) |
| **bil** | days, a month, a date, every day, a deadline, keep going day after day (days = how many are done) | a calendar sheet; day after day is filled with orange, the last one is circled | 2.8 | `month` "Janaayo" (12); `days` "21" (2); `label` "maalmood" (18) |
| **raadi** | searching, a question to the internet, how do I…, looking for something | a glass search field; the question is typed, answers slide out under it | 2.8 | `q` "sida loo bilaabo" (28); `rows` Talaabada 1aad · Qalabka · Tusaale (1 to 3, 24 letters); `title` none (26) |
| **jasiirad** | something is running, being made, on its way, or is ready: an order, a delivery, a download | a small black island at the top opens like water into a black card with a running line; at the end a tick | 2.7 | `name` "Shaqadaada" (18); `state` "Way socotaa" (22); `done` "Waa diyaar" (18); `icon` "package" (18) |
| **furfur** | a secret, private, safe, access, only for you: something is unlocked | a lock on glass; six points fill one after another, the lock springs open and the word appears | 2.7 | `word` "Waa furan" (16); `label` "Geli furaha" (20) |
| **weynee** | look closely, a detail, the important word, pay attention, focus | a round glass moves over grey words and makes the one word large and orange | 2.6 | `word` "XAQIIQDA" (12); `around` "waxaad aragto maaha mar walba" (46) |
| **heerar** | levels, growing step by step, reaching the top, comparing amounts | rounded bars rise like a stair; a small walker goes up over them, the last one is orange | 2.8 | `items` Bilow · Barasho · Xirfad · Guul (3 to 5, 12 letters); `title` none (26) |
| **jid** | a way to a goal, a journey, from here to there, patience | a dotted way over the paper; a walker goes along it, passes signs and reaches the flag | 2.8 | `start` "hadda" (14); `goal` "hadaf" (16); `stops` qorshe · shaqo (0 to 3, 14 letters) |
| **nal** | an idea, understanding, a solution, something becomes clear | a bulb of glass; the wire glows, the paper round it gets warm light | 2.4 | `word` "Fikrad" (14); `label` none (24) |
| **beddel** | not this but that: the old way goes, the new one comes; a mistake and its correction | two cards; the old one is crossed out, turns away and goes, the new one slides in front with a tick | 2.7 | `old` "Sugitaan" (16); `new` "Ficil" (16); `old_icon` "clock" (18); `icon` "bolt" (18) |
| **sheeko** | a talk between two, what people ask and what you answer, a customer | bubbles as in messages: three dots, then the words; the answers are orange (an answer begins with >) | 3.0 | `msgs` Ma ii caawin kartaa? · >Haa, dabcan · Mahadsanid! (2 to 4, 30 letters); `who` "Macmiil" (16) |
| **xulo** | choosing one among many, tools, apps, possibilities, kinds of something | a grid of icons; the finger touches one, it grows out of the grid and shows its name | 2.6 | `pick` "Barasho" (16); `icons` camera · music · map · book · chart-bar · message · shopping-cart · heart (4 to 9, 18 letters); `at_icon` "book" (18); `title` none (26) |
| **baytari** | energy, tired, strength, how much is left, charging, rest (value 0 to 100, from = where it begins) | a large battery that charges (or runs empty) to the value | 2.5 | `value` "90%" (5); `start` "15%" (5); `label` "Tamar" (18); `title` none (26) |
| **liis** | things to do, conditions, advice in points, what you need: each is ticked on its word | a white card with rows; each circle is touched and gets its tick | 2.9 | `items` Qor hadafka · Bilow maanta · Ha joojin (2 to 5, 24 letters); `title` "Liiska" (22) |
| **isaga** (speaker) | he says something himself that counts: his promise, his advice, his opinion (only with the speaker) | he is large in the picture; above him very wide black letters with one orange word | 2.6 | `word` "waa [adiga]" (26) |

## How a film is built with it

1. Begin with `saacad`, `raadi` (a question is typed) or `ogeysiis`.
2. Decide and do: `daar`, `xulo`, `jiid`, `liis`, `beddel`.
3. Time and way: `bil`, `jid`, `heerar`, `jasiirad`.
4. People: `sheeko`. What counts: `weynee`, `nal`, `furfur`, `baytari`.
5. End with `bil`, `daar`, `nal` or, with the speaker, `isaga`.

This is a stock, not an order: the talk decides. Two storyboards from the same talk take different pictures for at least half of the sentences.

## Never here

- a brand name or logo of a real app that was not said.
- two switches or sliders one after the other.
- anything that the README forbids (section 3): invented facts, worship as a picture, the same kind twice in a row.

## Before you send it

`run.py check` says OK · `run.py motion` says MOTION OK and you have looked at its sheet · one `strip` for each event: it happens on its word · one moment at full size: letters are not cut, nothing covers a face.
