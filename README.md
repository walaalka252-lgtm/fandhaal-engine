# Fandhaal Editor 1

A voice, or a video in which a person talks, goes in. A film comes out in which every sentence has a picture that is made of light and matter and that happens on the word.
**You do not draw.** The pictures are ready: they come from the films that the owner of Fandhaal loves. You are the director: you understand the words, you choose the picture for each sentence, you write the few words that stand in it. Places, light, camera, movement, the second of every event, the subtitles and the sounds are made by the engine.

**Never write code for a film, never change the engine.** If a picture does not fit, take another one or leave the speaker there.

## 1. The way

```bash
python3 run.py doctor                                                                             # once
python3 run.py listen VOICE_OR_VIDEO voice.srt -o films/my.json --format 9:16 --colours footage --kind 2.5D
python3 run.py brief films/my.json                                                                # the sentences with numbers, two designs, the ready pictures and their words
#   look at refs/pictures-<your kind>.jpg (a mixed kind: both files): how each picture looks
#   write films/a.json and films/b.json
python3 run.py see films/a.json a.jpg                                                             # every picture of the plan, twice: LOOK at it. Change what "CHANGE" says
python3 board.py films/a.json board-1.jpg --number 1 --name "NAME" --line "one short line about this design"
python3 run.py roll films/a.json film.mp4 --quick --budget 240                                    # the film; run it again while it prints RESUME
python3 sound.py mix films/a.json film.mp4 final.mp4                                              # only if sounds were asked for: every picture knows its own, nothing to write
python3 srt.py films/a.json final.srt
```
`--format` 9:16 or 16:9. `--colours` footage (from the video), own (a voice: every storyboard gets its own colours, `brief` writes them into the two designs), or two or three colours "#0B2A4A, #F2B25C". `--kind` 2D (drawn, with light), 2.5D (things on a table seen from above), 3D (places in space), 2D+3D, 2.5D+3D. A sound file becomes a faceless film by itself.

## 2. The plan

```json
{"voice":"my.json",
 "design":{"skin":"miis","letters":"qalin","seed":1},
 "keys":["maalmood","yoolal","dhammaad"],
 "pictures":[
  {"s":"1","pic":"kalandar","number":"40","word":"maalmood","top":"ka haray sanadka"},
  {"s":"3-4","pic":"liis","items":["Qorshayaal","Hadafyo","Yoolal waaweyn"],"end":"cross"},
  {"s":"9","pic":"qoraal","word":"dib u dhac","line":"ma ahan dhammaad"},
  {"s":"13","pic":"taleefanno","words":["sanadkii","wuu dhammaanayaa"]}]}
```
- `s`: the number of the sentence, or two: "3-4". One picture for a sentence, never two pictures on one sentence, no sentence twice.
- `design`: take the one that `brief` proposes for plan a and for plan b. Another `seed` gives another arrangement.
- `keys`: 1 word in every second line of the subtitles that stands out: the word that carries the sentence.
- The other names are the words in the picture. Leave none at its default that the voice does not say. When a word in the picture is also said, it appears at that second. To tie it to another word: `"at":{"word":"jahwareersan"}`.
- The order of the pictures is the order of the sentences.
- `design` holds what the kinds need: `skin` (2.5D: dek, marmar, maro, alwaax, ciid, miis), `set` (3D: muuqaal, habeen, geedo), `tone` (2D: neon, habeen, dab, subax), `letters` (qalin, casri, buug, xoog, jilicsan, fudud, dhaxal). A mixed kind uses both families, roughly half and half: two or three of one after another, then the other.

## 3. How to choose

1. **Meaning first.** Ask of each sentence: what happens in it? Take the verb and the feeling, not the noun. "I put aside a little every month" is not a heap of coins but `geed`: a coin in the soil that grows. "I did not know whom to believe" is `jahwareer`. "He was accepted at last" is `diiwaan` with a stamp.
2. **Another picture every time.** No picture twice in one film (only in a film of several minutes, with other words, far apart).
3. **The speaker.** He is there for the first two seconds and wherever no picture stands. Give a picture to the sentences that show something; leave him alone when he greets, asks you directly, prays, or says something personal. He should come back at least every 8 to 10 seconds: a picture stays until the next one if they are less than 2 s apart, so leave whole sentences without a picture, or take one that shows him (`wejiga`, `dhexda`, `muraayad`, `taleefanno`, `dhammee`, `raac`, `aqoonsi`). A faceless film has a picture for every sentence.
4. **The words in the picture** are his words: 1 to 3 words, in the language of the voice, spelled as in the SRT (repair obvious mistakes of the transcript), never a sentence, no fact, name or number that he does not say. Not the same word as the whole subtitle line if another word says more.
5. **God, prophets, companions, worship, Quran:** never a picture. Leave the speaker there; in a faceless film take `qoraal` with a neutral word, `khariidad` or `waqti`.
6. **Two storyboards** are two different designs *and* mostly different pictures for the same sentences.

| he says | 2D | 2.5D | 3D |
|---|---|---|---|
| in less than 40 days the year is over | `badda` number 40, line maalmood | `kalandar` 40, maalmood | `loox` 40 / MAALMOOD |
| plans, goals, great aims | `buuro` | `liis` (end cross if not reached) | `wiish` |
| it is a setback, not the end; begin again | `garaac` down "dib u dhac" | `qoraal` "dib u dhac", line "ma ahan dhammaad" | `dheri` broken "dib u dhac", mended "dib u kac" |
| life has stages | `jaranjaro` | `koritaan` | `tiirar` |
| from Southampton to New York | `dunida` | `khariidad` | `jidka` |
| a ship, a harbour, a night in a year | `badda` (ship: doon, markab, rakaab) | `khariidad` | `loox` |
| a city, a country, a home | `magaalo` | `khariidad` | `saxan` thing guri |
| goods that were brought and sold | `safar` | `badeeco` | `wareeg` |
| who am I without name and papers? | `gudaha` | `aqoonsi` | `saxan` thing quful |
| your thoughts, a confused mind | `madax` | `jahwareer` | `albaabbo` |
| everybody says the same | `dadweyne` | `taleefanno` | `wareeg` |
| cheap at first, dear later; good and bad | `labada`, `dhexda` | `kala` | `miisaan` |
| money, a price, saving | | `lacag`, `geed` | `saxan` lacag |

## 4. Before you show it
Look at `see`. Is the word in the picture right and well spelled? Does each picture say what is said at that moment? Is one of them only decoration? Then take another. Do what stands after CHANGE. Two or three rounds are enough.

## 5. Keep the design (when the person says yes and gives a name)
Save it as a skill of that person: SKILL.md with the name, "use it when I say: make this with <name>", the way of this README in short (where the engine is, the commands), the kind and the `design` line of the chosen plan. Never the pictures: a new video gets new pictures in this design.
