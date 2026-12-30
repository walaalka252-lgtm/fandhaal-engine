---
name: paper-animation-3d
description: Makes a finished 3D paper animation film (MP4) from a voice-over or a talking video, all by itself, in one handmade look: maps, letters and newspapers on a table, die-cut words and numbers that stand up, houses that pop up like a pop-up book, ships, people, camels, cars, coins, clocks and waves cut from paper, warm light, shallow focus and a camera that never stops. No image prompts, no Flow, no Higgsfield, no stock. Use it when somebody gives a voice, SRT or talking video and wants a 3D paper animation, paper-cutout documentary, Al Vox style, or says "3D Paper Animation ku samee", "animation warqad", "codkan warqad 3D ah iiga dhig".
---

# 3D Paper Animation: voice in, film out

You read the story, plan the scenes, build each one with real 3D models of paper (Blender, on the processor), look at them, repair, and send an MP4 (1920x1080 or 1080x1920, 24 fps). The look, light, focus, movements and cuts are in the engine. **Your work is the story and the scenes, new for every film.**

`S` = the folder of this SKILL.md; never write into it. Speak with the person in their language (often Somali), short and plain, no code or file names except the film.

## The way
1. **Set up**: `python3 $S/run.py setup` (installs Blender's Python module once, about 430 MB), then `python3 $S/run.py new ~/film`. Copy the voice as `voice.m4a` (or `.mp3`/`.wav`, name it in `FILM`), a talking video as `footage.mp4`, the SRT as `voice.srt`.
2. **Times**: `run.py pauses ~/film` lists the pauses of the voice (middle and length). **Every cut lies in a pause.** `say("words")` in film.py gives the second when words are said; use it for everything that appears.
3. **Plan** (write it down for yourself, 1 line a scene): what is said → which place, which hero thing, which word or number, how the camera goes. Rules below.
4. **Write `film.py`**: read `references/words.md` completely (all models and movements) and both examples: `examples/muqdisho1331/film.py` (history, 16:9, only voice) and `examples/dukaanka/film.py` (today, 9:16, speaker in turns). Then `run.py plan ~/film` until it says *the plan is good*. It also tells the drawing time: tell the person honestly before you go on.
5. **Look**: `run.py look ~/film` and open every `work/look_N.jpg` large. Correct every line with `!` and everything you see yourself. Lay it beside `references/look.jpg`: as full, as warm, as clear? Is it clear without sound what is said here? Two or three rounds are normal. **Here the quality is made.**
6. **Motion**: `run.py motion ~/film`, open `work/motion_N.jpg`: does everything arrive before it leaves the picture, does nothing run through something else, does the camera flow?
7. **Draw**: `run.py render ~/film --minutes 9` in the foreground with the longest time limit your shell has (give one minute less), again and again until it prints `READY`. Finished pictures are kept. If your time or the person's limit is short: `--fast` (about half the time, a little softer). If the chat stops: when the person writes "sii wad", run the same command again.
8. **Join and check**: `run.py join ~/film`, `run.py check ~/film`; open `work/film.jpg`. Then send `film.mp4` and ask one thing: "Ma ka heshay? Maxaan ka beddelaa?" A change in one scene draws only that scene again.

`render --draft` + `join --draft` make the whole film quick and rough (a few minutes): use it to see the timing before you draw a film over 40 seconds.

## How the film is divided
* **Only a voice**: paper scenes from the first second to the last, 6 to 14 seconds each, never all the same length. A cut between two paper scenes is hidden by a sheet that passes the lens (the engine does it).
* **A talking video**: begin with the person (`person(t0, t1)`), then in turns: person 4-10 s, paper 6-14 s; in videos over two minutes person 10-30 s. Person for the opening, opinions, questions, feelings and the ending; paper where something can be shown. The engine writes his words on a paper strip.

## Rules for good scenes
* **One scene, one place, one hero.** The hero (a word, a number, a ship, a shop) is 30-60% of the picture. Around it 8 to 20 fitting things in three depths: something close and out of focus (`edge`), the hero, a full background (`wall`, `clouds`, `hills`, `books`).
* **Every sentence is seen.** Something new comes every 2 to 3 seconds **on its word**: a title, a flag, a pop-up, a route, a coin stack. Ideas become things: choice = `balance`, a chance = `door`, time = `clock`, growth = `bars`, a way = `route`, effort = `ladder`, news = `envelope`.
* **Never the same scene twice**, never the scenes of the examples again: another ground (map, invented shore, land, open book, night sea, newspaper table), another light (`left right evening cold night`), another camera way in every scene. Build your own models from `box lathe poly wire torn` when a thing is missing (words.md, last part).
* **Words**: 1 to 3 in a scene, 1 to 3 words each, only what is said, spelled as in the SRT (Latin letters). They stand still long enough to be read (1.5 s) and are fully in the picture then: `look` checks it.
* **Camera**: always moving, slow, 3 to 6 keys in a scene, 2 to 4 seconds between two keys, begins 0.4 s before the scene and ends 0.4 s after it. Low over the table (z 0.8 to 2.5), 4 to 7 units in front of the hero. Good ways: from near to wide, round the hero, along a route, out at the end so that everything is seen. In 9:16 the picture is narrow: stay 5 to 7 units away, words at most 2.2 wide at that distance, build upwards.
* **Slow and soft**: nothing flies in, nothing shakes. A long way of the camera needs 3 seconds or more.
* **True**: no invented numbers, names, dates or quotes. Real places with `map_sheet`; look up what you do not know. No modern borders are drawn.
* **People** fit the story (dress, skin, place); otherwise Somali; women are covered. They are small figures without faces: never film them so near that they fill the picture. A real person: only from a picture that the user gives (`cutout`, `photo`). God, prophets and companions are never shown. No blood.
* **Sound**: the voice as it is, light paper sounds under it, no music. If the person wants none: `sounds=False`.

## When something goes wrong
| | |
|---|---|
| `setup`: bpy does not install | it needs Python 3.13 or 3.11: `python3.11 run.py setup`, and then use that Python for all commands |
| a scene stops with an error | the last lines name the line of film.py; correct it and run `look` for that scene: `run.py look ~/film 2` |
| too slow | `--fast`; shorter paper parts and more of the person; fewer `crowd`, `books`, `ripples` |
| a thing lies in the ground or hovers | the table is z = 0.03, the open book `BOOK_Z` |
| the picture is empty or flat | an `edge` in front, a `wall` behind, clouds or hills between, two or three more things beside the hero |

Tell the person at the end what you could not do or check (you look at stills and measure the movement; you do not hear the film).
