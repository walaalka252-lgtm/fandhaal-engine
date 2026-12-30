---
name: case-file-3d
description: Makes a finished 3D case-file documentary film (MP4) from a voice-over or a talking video, all by itself, in one look (Fandhaal Case File Documentary) - a dark navy world with a real raised map, a year on turning drums, black-and-white photographs that stand up, glowing red route lines, targets, red thread and stamps, small 3D models, REC and typed words on black bars, and one camera that flies without a cut. No image prompts, no Flow, no stock. Use it when somebody gives a voice, SRT or talking video and wants a case file, investigation, mystery, history or true-story documentary, or says "Case File Documentary ku samee", "kiis ka dhig", "dokumentari 3D".
---

# Case File 3D: voice in, film out

You read the story, plan the scenes, build each one as a 3D world (Blender, on the processor), look at it, repair it, and send an MP4 (1920x1080 or 1080x1920, 24 fps). The look, light, lines, words and film colour are in the engine. **Your work is the story, the things, the places and the camera: new for every film.**

`S` = the folder of this SKILL.md; never write into it. Speak with the person in their language (often Somali), short and plain, no code or file names except the film.

## The way
1. **Set up**: `python3 $S/run.py setup` (installs Blender's Python module once, about 430 MB), then `python3 $S/run.py new ~/film`. Copy the voice as `voice.m4a` (or `.mp3`/`.wav`, name it in `FILM`), a talking video as `footage.mp4`, the SRT as `voice.srt`, pictures of the person into the same folder.
2. **Times**: `run.py pauses ~/film` lists the pauses of the voice. **Every cut lies in a pause.** `say("words")` in film.py gives the second when words are said; use it for everything that appears.
3. **Plan** (for yourself, one line a scene): what is said → where are we (which map, or no map), which things come up on which word, how the camera flies. Rules below.
4. **Write `film.py`**: read `references/words.md` completely and both examples: `examples/louvre1911/film.py` (a theft, real map, 16:9, only voice, one flight of 30 s) and `examples/ganacsi/film.py` (a story of today, no map, 9:16, speaker in turns). Then `run.py plan ~/film` until it says *the plan is good*; it builds every scene, checks that everything can be read, and tells the time: tell the person honestly before you go on.
5. **Look**: `run.py look ~/film` and open every `work/look_N.jpg` large. Correct every line with `!` and everything you see yourself: is the picture full, is the hero big, does anything cover something else, is there an empty half? Lay it beside `references/look.jpg`. Two or three rounds are normal. **Here the quality is made.**
6. **Draft**: `run.py draft ~/film` makes the whole film small and rough with the voice in a few minutes, and measures jumps. Open `work/draft.jpg`; take single frames from `draft.mp4` where things arrive or a train starts. Repair, then go on.
7. **Draw**: `run.py render ~/film --minutes 9` in the foreground with the longest time limit your shell has (give one minute less), again and again until it prints `READY`. Everything finished is kept. Short of time: `--fast` (about half the time, a little softer). If the chat stops: when the person writes "sii wad", run the same command again.
8. **Join and check**: `run.py join ~/film`, `run.py check ~/film`; open `work/film.jpg`. Then send `film.mp4` and ask one thing: "Ma ka heshay? Maxaan ka beddelaa?" A change in one scene draws only that scene again.

## How the film is divided
* **Only a voice**: 3D scenes from the first second to the last, 12 to 35 seconds each: a scene is one flight through one world with 3 to 7 things. A cut is hidden by a dark post that passes the lens (the engine does it).
* **A talking video**: begin with the person (`person(t0, t1)`), then in turns: person 4-10 s, scene 8-20 s; in videos over two minutes person 10-30 s. Person for the opening, opinions, questions, feelings and the ending; a scene where something can be shown. The engine makes him cool and almost black-and-white; nothing lies on him but the typed words.

## Rules for good scenes
* **Everything is a file of evidence.** A place = `world_map` + `place`; a year or a number = `year`; a person or a place of the past = `photo` + `stamp`; a journey = `route` with a train, ship, car or plane; a count = `dots`, growth = `bars`; money = `coins`; time = `clock`, `hourglass`; an idea = `bulb`; a decision = `scales`, `gavel`; a secret = `lock`, `trunk`, `folder`, `door` that open; words that are read = `note`.
* **Story without places**: `dark_table()` and the things that are spoken of. Never a map only because it is pretty.
* **On its word**: something new every 2 to 3 seconds, at `say(...)`. The scene never begins empty: let the first thing come 0.5 s before the scene (t0 - .5) or open with `year`.
* **One flight**: the camera always moves, slow and soft, 4 to 8 keys, 2 to 3 seconds between two keys; begins 1 s before the scene and ends 1 s after it. It goes from thing to thing, and at the end up and back so that all are seen together. Arrange things along its way: one row from left to right, or front to back.
* **Full pictures.** 16:9: camera 5 to 7 units in front of the hero, z 1.8 to 2.6, looking at z .8 to 1; photographs h 1.3 to 1.5. **9:16**: camera 4.5 to 6 away, HIGH (z 3 to 4.8), looking down to z .1 to .8, so that the map fills the picture and the horizon lies in the upper fifth; build front to back (small things y -1, hero y 1, photographs y 2.5, dots or bars y 3 to 4.5), at most 3.6 wide; photographs h 1.4 to 1.7. Keep the third from below free for the typed words.
* **Nothing covers the hero**: photographs stand behind (y + .7 to 1.5) and beside (x ± 1.7 to 2.2) a place. A road passes in front of photographs, never through a model. Two places of one map lie at least 3.5 units apart: choose the corners of `world_map` so, and never let the camera look over one place at the other.
* **Opening**: with a voice only, `year` is the strongest beginning when a year is said; else a photograph with a stamp, or a target that closes on a place.
* **Words**: `FILM["red"]` = 5 to 12 key words that the typed line shows in red. Names on the map, captions and stamps: 1 to 3 words, only what is said, spelled as in the SRT.
* **Photographs**: first the pictures the person gives (every picture becomes an archive photograph), then `footage@12.5` (a moment of his video), then made ones. Made ones are symbols: caption them with what they stand for (`tuugga`, `suuqa`), never with the name of a real person as if it were his photograph. God, prophets and companions are never shown. No blood. Women are covered.
* **True**: no invented numbers, names, dates or quotes; look up coordinates and facts. No borders are drawn.
* **Never the same film twice**: other places, things, order and camera way than in the examples.
* **Sound**: the voice as it is; the engine adds only a few very soft sounds (a stamp, a photograph). None wanted: `sounds=False`. No music.

## When something goes wrong
| | |
|---|---|
| `setup`: bpy does not install | it needs Python 3.13 or 3.11: `python3.11 run.py setup`, and then use that Python for all commands |
| a scene stops with an error | the last lines name the line of film.py; correct it and run `look` for that scene: `run.py look ~/film 2` |
| "outside the picture while it has to be read" | camera further back or later away from it, or move the thing to the camera's way |
| "the camera is too fast" | more seconds between the keys, or things nearer together |
| too slow | `--fast`; longer person parts; fewer routes and clocks (moving things need more pictures) |
| a thing hovers over the sea | put it on land, or `o.location.z = 0` for ships and things on water |

Tell the person at the end what you could not do or check (you look at stills and measure the movement; you do not hear the film).
