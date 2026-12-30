---
name: table-world-documentary
description: Makes a finished documentary film (MP4) from a voice-over in Somali, English or any other language, all by itself, in one fixed cinematic style for any story. One unbroken camera flies through clouds over a table with maps, shining 3D routes, letters, newspapers and files that a feather writes on; a gold arrow turns, pulls, pushes and points, a living picture comes, the camera dives in and 3D scenes play: models of people and cars on a map table under a macro lens, whole towns through a tilt-shift lens, one giant thing in an ordinary place, furnished rooms, streets, sea. Then it comes out again. Every film gets new designs. No image prompts, no stock, no other tools. Use it when somebody gives a voice, narration, SRT or written story and wants a documentary, history, crime or biography video, or says "codkan muuqaal iiga dhig", "qisadan fiidyow ka samee", "dokumenteri", "miiska iyo daruuraha", "table world".
---

# Table world documentary: voice in, film out

The person gives a voice. You read the story, design a film for it, build it with the engine in this folder, look at it, correct it and send an MP4 (1280x720, 24 fps). The look and the movement are fixed in the engine. Your work is the **story, the plan and the scenes**, and they are new for every film.

**The voice may be in any language.** All words in the film (papers, map names, marks) are in the language of the voice: an English voice gets English papers, also when the person writes to you in Somali. Speak with the person in their own language, short and plain (often Somali). Do not show them code, paths or file names other than the film.

`S` below is the folder of this SKILL.md: `${CLAUDE_SKILL_DIR}` (if that is not filled in, the folder you read this file from). It may be read-only; never write into it.

## Before you start
* The voice is enough. If there is an SRT too, use it. Do not ask questions that you can decide yourself (surface, papers, scenes, colours). Ask only when the voice or the words are missing.
* Tell the person at the start how long it takes. Measured on two processor cores: about **35 minutes of computing for one minute of film** (over 150 seconds the engine takes a faster way: about 25), four cores need half; `plan` prints the time for this film and this machine. Planning, looking and correcting come on top (20-40 minutes). Say that the film comes when it is finished. For voices over about 5 minutes say that it will take hours and offer to make the first 60-90 seconds first.
* Look at `references/look_table.jpg`, `references/look_worlds.jpg` and `references/look_3d.jpg`: this is the level every picture must reach.

## The way

### 1. Set up
```bash
python3 $S/scripts/make.py setup          # compiles the renderer, makes the clouds (seconds)
python3 $S/scripts/make.py new ~/film-NAME # a project folder with film.py and shots.py to fill in
```
Copy the voice into the project folder as `voice.m4a` (or .mp3/.wav; set the name in film.py).

### 2. Words with times
* **SRT given:** save it as `voice.srt`.
* **No SRT:** you cannot hear the voice yourself, so get the words first. If a transcription tool is connected (Fandhaal, ElevenLabs ...), use it; if it costs credits, ask before. Otherwise ask the person once for the SRT or for the text of the narration. With the text only:
  `make.py align voice.m4a text.txt voice.srt` puts the words on the voice by its pauses (good to about half a second).
* **Only a text, no voice:** ask whether a voice will come. If the person wants it silent, `make.py pace text.txt voice.srt` gives times as if it were read calmly, and `voice=None` in film.py.
* Never guess what is said, and never make the film from a guessed text.
* `make.py when DIR "words"` tells when something is spoken.

### 3. Read the story, then write down the film
Read all lines. Who is the main person, and by what is he known in every shot (one fixed dress, hair, glasses, or a red cloth)? Where and when does it happen? What did people wear, build, sail, drive there, what stood in their rooms? Which turns does the story take? Which colours fit it (`look`), which skin (`skin`)? Check with a web search if a search tool is there and you are not sure about dress, places or dates; never correct the narrator silently, tell the person what looks wrong.

Then divide the voice (rules in `references/style.md`, times in `references/film-spec.md`):
`table 14-24 s -> film 18-30 s -> table -> film ...` with cuts at ends of sentences. `examples/dancooper1971/PLAN.md` shows how a narration becomes a plan. For each table part: 1-2 papers and what stands on them. For each film part: 6-9 shots of 2.4-5 seconds, one line each: place, hour, camera, who does what. Mix the worlds of `references/worlds.md`: 2-3 shots with models on the table, 1-2 of a town through the tilted lens, at most one thing far too big, the rest in real size. Two or three places in a part, each seen from 2-3 sides: wide, person, thing from near. Every paper kind, surface and camera view only once.

### 4. Write `film.py`, then check it
Read `references/film-spec.md` first (all papers, maps, times). Then
`make.py plan DIR` and change the times until it says *the plan is good*. This costs seconds; do it before any picture.

### 5. Write `shots.py`, then look
Read `references/worlds.md`, `references/shots-3d.md`, `references/stuff.md` and the nearest scenes in `examples/scenes.py` (45 sets; `grep -n "^def"` lists them), and see in `examples/dancooper1971/shots.py` how one place serves several shots. Build the places first, then the shots. Then
`make.py shots DIR` (or with names of single shots) and **open every `work/look_shots_N.jpg`**, and the ones you doubt also large in `work/look/`. Lay them in your mind beside `references/look_3d.jpg`: is the light as rich, is the place as full? Is it at once clear what is said here? Is the main person known at once? Something near, something far? Right dress, right time, women covered? Every line that begins with `!` (dark, burnt, still, an empty place) is something to correct. Correct and look again until every shot is good. **This is where the quality of the film is made**: three or four rounds are normal, and a plain or empty picture is not finished.

### 6. Look at the table parts
`make.py table DIR 1` (then 3, 5 ...) and open `work/look_table_N.jpg`. Read every word letter by letter. Does a cloud, the feather or the picture cover a word at the moment it is read? Do names on the map stand free? Correct in `film.py`. See also that the arrow does something else in every part (`plan` prints it).

### 7. Render
```bash
python3 $S/scripts/make.py render DIR --minutes 9
```
Run it in the **foreground with the longest time limit your shell allows** (give `--minutes` one minute less than that limit) and call it again and again until it prints `READY`. It keeps every finished frame, so nothing is lost when it stops. Do not end your reply while frames are missing unless you must; if you must stop, say how much is done and that one word ("sii wad", "continue") is enough to go on; then use the same command again. Do not change film.py or shots.py while it runs. When you correct something later, just change it and call `render` again: it finds out by itself which shots and parts were changed and makes only those again.

### 8. Join, check, send
```bash
python3 $S/scripts/make.py join DIR        # film.mp4 with the voice
python3 $S/scripts/make.py check DIR       # jumps, frozen pictures, length, contact sheets
```
Open the `work/look_film_N.jpg` sheets and look at the whole film once more. `jumps outside the cuts: none` and a length equal to the voice are needed. Then send the MP4 with a few plain sentences: that it is finished and how long it is, which papers are invented, what you could not check (you looked at stills and measured the movement; you did not watch it with sound). Offer one change round.

## Rules that are never broken
* One style: do not change engine files, camera speed, clouds, feather, arrow, or the way in and out of pictures. No music, no effects, no captions, no extra transitions unless asked.
* The 3D scenes are never empty: a place has walls or land, 10-20 fitting things, stuffs, light with a direction, something near the camera.
* The people always keep the look of this style; the stuffs of models (enamel, pewter, brass) are for vehicles, statues and things.
* No design twice: not in one film, not from the examples, not from an earlier film of the same person.
* Feather only on the table, never in 3D scenes. It leaves before the picture comes (`plan` checks it).
* Words on papers: few, large, in the language of the voice (Latin letters only, see film-spec), only facts from the narration, no spelling mistakes.
* People fit the story: place, time, dress. Women and girls always modestly covered. No religious signs unless the story is about them. Prophets and their companions are never shown.
* Newspapers, letters, files and books are invented props: no real newspaper names, logos or signatures, and tell the person so.
* No blood and no cruelty in the picture; show what is left behind.
* Borders: old stories without modern borders. Disputed areas: leave borders off.

## When something goes wrong
| | |
|---|---|
| `make.py setup` finds no compiler | nothing to do: ready-made libraries for x86-64 Linux are used |
| `plan` says the papers lie tight or the camera is fast | more seconds between the words of two papers, one paper less in that part, a wider map box |
| a paper needs more words | another paper or the 3D film should carry them |
| rendering is too slow | `fast=True` in FILM (3D pictures in two thirds of the time, hardly visible); fewer lamps with shadow, `near=.3` for far trees, smaller towns and crowds; more processor cores (`nproc`) |
| a stuff or colour "does not exist" | the names are in `references/stuff.md` |
| film file too large to send | `kbit=1700` in FILM (2600 is normal), then `join` again |
| process killed (memory) | render again; it goes on. If it happens again set `TW_PROCS=1` before the command |

## What is in this folder
`scripts/make.py` all commands · `engine/` renderer, table world, 3D kit (do not edit) · `references/film-spec.md` the plan · `references/worlds.md` models, towns, too big things · `references/shots-3d.md` 3D scenes: places, light, people, camera · `references/stuff.md` woods, cloths, wallpapers, colours · `references/style.md` style and choice of papers · `references/look_*.jpg` the look · `examples/scenes.py` 45 3D sets to learn from · `examples/dancooper1971/` (modern), `examples/muqdisho1331/` (old) and `examples/muqdisho1331_worlds/` (the same story in the three worlds) complete films with plan, shots and srt; copy a folder first if you want to run it · `examples/template/` start files · `data/` people, clothes, movements, maps, fonts · `LICENSES.md`.
