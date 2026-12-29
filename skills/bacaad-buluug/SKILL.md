---
name: fandhaal-bacaad-buluug
description: "Films in blue sand under the moon, seen from above: words and signs drawn with a white pencil, stones, footprints, people with long shadows. For the soul, feelings, faith in oneself, calm talks."
---
# Bacaad Buluug (skill 8 of Fandhaal Editor 2, `bacaad-buluug`)

**What we are is drawn in sand.** The wind takes away what is only a name; a line, a stone, a step stay.

**Use it for:** The soul, doubt and trust, loneliness, patience, who you are, two ways in life, a calm voice.  
**Not for:** Selling, news, numbers.

Look at `refs.jpg` (9:16) or `refs-wide.jpg` (16:9) before you choose: every picture stands there twice, in the middle and at its end. The grey figure is where the speaker will be; the line "halkan waa sadarka" is where the subtitle stands. A finished plan is in `plan.json`.

## The look: fixed, the engine keeps it

- **Ground:** fine blue sand from edge to edge, with ripples.
- **Light:** the moon from the lower left, very low: every groove has a bright and a dark side; people throw shadows of ten times their size.
- **Colours:** blue, white, a little red for the bad side. Storyboard 2 (an even seed): teal and amber.
- **Letters:** drawn into the sand by a white pencil, light runs through the groove.
- **Subtitles:** gold key words.
- **Camera:** slides over the sand; between two places the wind blows the sand over the picture and away (1.5 s).
- **The speaker:** his film is a phone that lies in the sand.
- **What the person's own colours change:** the sand takes your first colour, the stones of the bad side and the lights the second; moon, white stones and pencil stay.

## The pictures

| picture | for sentences about | what is seen | seconds | its words (default, longest) |
|---|---|---|---|---|
| **eray** | one strong thought, a term, a quote, a question, a name | a white pencil draws the word into the sand, stones lie around it | 2.5 | `word` "nafta" (14); `line` none (26) |
| **tiro** | a number, how many, how long, a year, a share | the number is drawn large and deep, light begins to run in its groove | 2.5 | `number` "3" (7); `word` none (18) |
| **masax** | what was and is no more, to forget, to let go, and then something new | a word stands in the sand, the wind wipes it away, a new word is written in its place | 4.0 | `old` "cabsi" (12); `new` "kalsooni" (12) |
| **qarsoon** | something hidden that is found, a secret, a treasure, the truth, your worth | the wind blows the sand away and golden letters lie there | 3.0 | `word` "QIIMO" (10); `line` none (26) |
| **saddex** | two or three states, kinds, stages: how somebody feels, how a thing can be | rings are drawn in the sand, in each one a sign; a word beside it | 4.0 | `names` jahawareer · isbedbedel · deggan (2 to 3, 12 letters); `signs` duufaan · laalaad · degan (2 to 3, 9 letters) |
| **kala** | two sides of something: good and bad, what to keep and what to leave, right and wrong | many stones lie mixed; they part, blue ones into rings on one side, red ones into a jagged star on the other | 4.0 | `good` "wanaag" (14); `bad` "xumaan" (14) |
| **goobo** | a circle that goes round and round: habits, a routine, a cycle, one thing leads to the other | a ring is drawn, stones stand on it, a word at each; a golden ball runs round | 3.8 | `words` caado · ficil · natiijo (3 to 4, 12 letters) |
| **dhagax** | two to five things one after another: steps, advice, reasons | flat stones with a word cut into each fall into the sand one after another like steps | 3.6 | `items` is baro · is aqbal · is hagaaji (2 to 5, 16 letters); `title` none (18) |
| **qaab** | love, family, home, a question, the way to a goal: many small things become one shape | stones roll together and form a heart, a star, a house, a question mark or an arrow; light wakes in it | 3.2 | `shape` "wadne" (7); `word` "qoys" (14) |
| **keligaa** | alone, with yourself, to think, silence, nobody understands you | one person stands in the sand, seen from above, with a long shadow; footprints lead to him; rings run out from him | 3.0 | `word` "keligaa" (12); `line` none (24); `who` "nin" (5) |
| **dad** | many people, society, everybody around you, a community, friends who come, to be seen | people come from all sides over the sand and stand around one | 3.4 | `word` "dadka" (12); `many` "haa" (4) |
| **raad** | a way from here to there, a journey, step by step, somebody who does not give up | somebody walks through the sand from one word to another and leaves footprints | 3.6 | `start` "bilow" (12); `end` "hadaf" (12); `who` "nin" (5) |
| **wadiiqo** | a choice, two ways, what if, a decision | a way in the sand parts; a word at the end of each; somebody walks and takes one | 3.8 | `left` "shaki" (10); `right` "kalsooni" (10); `take` "midig" (6) |
| **gudaha** | what is inside a person: the soul, faith in oneself, who you really are, strength | the outline of a person is drawn in the sand; a light wakes in the chest and runs out in fine lines | 3.8 | `word` "gudaha" (12) |
| **aqoonsi** | papers, names, what others know about you: identity, documents, what is only outside | passport, cards and papers with his picture fall into the sand; at the end the wind covers them | 4.2 | `card` "KAARKA AQOONSIGA" (20); `book` "BAASABOOR" (12); `paper` "SHARCI" (12); `name` "Magacaaga" (14); `wind` "haa" (4) |
| **geed** | something that grows out of little: patience, learning, a family, hope | a tree is drawn branch by branch, small stones become its leaves | 3.6 | `word` "dulqaad" (14); `line` none (22) |
| **isaga** (speaker) | who speaks; he himself; a quiet moment with him | he on a tablet in the sand, rings are drawn around it, his name under it | 2.5 | `name` none (14); `line` none (24) |
| **raac** (speaker) | call to action: follow, like, comment, share, write to me | he on a tablet in the sand, flat stones under it sink on the word and light up | 2.5 | `buttons` FOLLOW (1 to 3, 12 letters) |

- SIGNS for "signs": duufaan a tangle, storm, confusion, laalaad a pendulum that swings, not decided, degan raked sand with one stone, calm, wareeg a spiral, wadne a heart, xiddig a star, su_aal a question mark, il an eye, qorrax a sun, geed a small tree

## How a film is built with it

1. Begin with `eray`, `keligaa` or `aqoonsi` (papers that the wind takes away).
2. Something changes: `masax` (one word is wiped out, another is written).
3. A choice: `kala`, `wadiiqo`, `saddex`.
4. A way: `raad`, `goobo`, `dhagax`.
5. End with `gudaha`, `geed`, `qaab` or, with a speaker, `isaga`.

This is a stock, not an order: the talk decides. Two storyboards from the same talk take different pictures for at least half of the sentences.

## Never here

- more than four pictures in 20 seconds: this skill needs quiet, most pictures need 3.5 to 4 s.
- long words in `masax` (up to ten letters look best).
- anything that the README forbids (section 3): invented facts, worship as a picture, the same kind twice in a row.

## Before you send it

`run.py check` says OK · `run.py motion` says MOTION OK and you have looked at its sheet · one `strip` for each event: it happens on its word · one moment at full size: letters are not cut, nothing covers a face.
