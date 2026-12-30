---
name: tilt-shift-miniature
description: Turns any place, topic, title or script into a tilt-shift miniature film - a whole town, harbour, factory, farm, station or fair seen from high up, one thin sharp band and strong blur above and below, bright clean colours, many small cars, people, boats and trains that move smoothly, and one hero in a colour that nothing else has, with a friendly narration, captions and sound, rendered to MP4 by C++ code on the user's own computer. Use it whenever someone asks for tilt-shift, a miniature city, model-railway look, toy town, a view from above with tiny people, a time-lapse of a city or factory, a guided tour of a place, how a place or a system works seen from above, says /tilt-shift-miniature, or wants one part of a longer video in this style, even if they only name a place.
---

# Tilt-shift miniature

Photos of small models have a very thin sharp zone, because the camera is so close. Our eyes have learned that. So if a picture of a whole town has one thin sharp band and strong blur above and below, the brain says: this is a model. Everything becomes small, tidy and friendly, and the viewer looks at a system like at a toy: how a harbour works, how a city wakes up, where a parcel goes.

You bring the user's own story into this look. The engine gives you a real tilted lens, daylight and lamps, six places that you can change (town, harbour, factory, farm, station, fair), vehicles, houses, people, and traffic that keeps its distance and brakes softly. It contains no finished scenes on purpose: every picture is made new for this story. The red delivery van in `starter/film.cpp` only shows how the calls work, so never put it in a user's film.

## The seven steps

Work through them in order. There are three stops. At a stop, show the work, ask one clear question, and end your turn. The stops exist because pictures cost time to make and the story belongs to the user: a wrong guess is cheap to fix in a plan and expensive to fix in a film. If the user says "skip the questions", you may join stop 1 and stop 2 into one, but always keep stop 3, since it comes right before the long render.

### 1. Ask for the topic
If the user has not named one, ask only this: what is the topic, title or story? Then ask the rest together in one go (use a question card if you have one), with these defaults ready:
- Length: 15, 30 or 60 seconds, or longer. Default 30.
- Voice: their own recording, an AI voice they have, or no voice (captions only). Default captions only. A friendly guide's voice suits this style.
- Shape: 16:9, 9:16 or 1:1. Default 16:9.
- Who is it for?
- Only one part of a longer video? Then ask which part, and which styles the other parts have.

Skip whatever they already told you.

### 2. Research it
Make a project folder where the user works, for example `my-film/`, with `previews/` inside. All files of the film go there. Leave the skill folder unchanged.

Search the web before you write anything, even if you know the topic. Collect two things:
- **Facts:** what happened or how it works, with numbers, dates and the source of each one. Prefer first-hand sources (museums, universities, the people involved). Two sources for anything surprising. Leave out what you cannot confirm, or mark it as disputed. Five to eight good facts are enough for 30 seconds; stop there.
- **What it looks like:** look at real photos and drawings of the main things (use image search if you have it, otherwise museum, manufacturer or species pages) and write down what makes them recognisable: proportions, parts and their names, materials, how they move. You will build from these notes in step 6, so "a harbour" is not enough; "one long quay from left to right, three blue cranes on rails, containers in blocks of five, a road behind them, a mole with a small lighthouse on the right" is. For a real place look at a map and at pictures from the air. If the subject is hard and you cannot see a picture of it, ask the user for one reference photo at stop 1. Mark notes that come from your own knowledge.

For an invented story, research the places, objects and clothes in it. Save everything in `research.md` with links. No web access: say so, use what the user gives you, and mark every fact that still needs a check.

### 3. Show the research and the concept — STOP 1
Fill in `assets/concept-template.md`, save it as `concept.md` and show it in the chat: the idea in one sentence, the facts with sources, the hook, the **hero and its way**, the palette, and the last picture. `references/story.md` explains how to find them.

The hero is what lifts this style above a pretty view: one small thing that the viewer can follow through the whole place, in a colour that nothing else has. A parcel, a school bus, one passenger, a tomato, a drop of water. Its way through the place is the story, and every stop on the way explains something. Work out the best concept fully and add two others in two lines each, with your recommendation.

Ask: does this concept work for you, or should I change something? Wait for the answer.

### 4. Write the shot plan — STOP 2
Fill in `assets/shotplan-template.md`: one row per shot with time, narration, picture, visual style, camera, where the hero is, what moves, words on screen, sound and assets. Pick the visual style of every section from `references/treatments.md` and give a reason in a few words. Offer an alternative for the two or three most important shots, so the user has a real choice. Describe every asset that must be built or found; section 2 of `references/modelling.md` says which way suits which subject. Write the **narration** in full in the same file, one line per row with start and end time: short sentences in the present tense, one fact per line, pauses, and the last line decides (rules in `references/story.md`). Add a small plan of the place: what lies where, and the way of the hero with its stops. The user approves both here like everything else.

If a section should be in another style (halftone, risograph, film noir and so on), write that style in its row. See "Mixing styles" below.

Save it as `shotplan.md`, show it, and ask what they want to change: style, script, voice-over or assets. Wait.

### 5. Change what they ask
Edit the plan, show the changed rows, check that times and word counts still fit, and ask again. Repeat until they say yes to all of it. Do not start building while anything is open.

### 6. Build it
Read `references/engine.md` and `references/modelling.md` first, and `references/look.md` for the numbers.
1. Check the computer: `bash tools/check_setup.sh` (Windows without bash: `powershell -ExecutionPolicy Bypass -File tools/check_setup.ps1`). If something is missing, show the install line and ask before you install.
2. Write `film.cpp` and `credits.md` in the project folder.
3. Build the place first, seen as a whole from the first camera, then the hero on its way, then the rest of the traffic. If one still with place and hero convinces, the rest will. Render a still, **open it and look at it**, compare it with your research notes, fix it, look again. Expect three or more rounds for the main subject. A subject people cannot name within a second is not finished.
4. Add the other shots, then the type, then sound.
5. Run `film sheet`, `film passes` and `film check`, and go through `references/checks.md`.

Tell the user in a line how it is going when something is worth showing. Save the previous version before larger changes.

### 7. Three pictures — STOP 3
Set `film.preview` to a strong moment near the start, one in the middle and one at the end, run `film previews previews` (the folder must exist), look at them yourself first (no blinks, no half-finished moves, no accidental cuts), then show all three. Say how long the final render will take (time one full still and multiply by the number of pictures; pictures come 24 per second). Ask: do you approve these three, so I can make the final film? Wait.

After the yes: `film render out.mp4`. Then check the finished file, not only the code: take pictures out of the MP4 with ffmpeg, look at them, check length and loudness. Hand over the film, the captions file (`.srt`), `credits.md` and the sources, and say in two sentences what you made.

If they want changes after stop 3, fix, make the three pictures again, and ask again.

## Rules that protect the look

- One thin sharp band, about a tenth to a fifth of the picture height, and it lies on the hero. Strong blur above and below. A second sharp thing far away destroys the illusion.
- From high up: 30 to 50 degrees, 130 to 250 metres away, with a long lens of 70 to 100 mm. No horizon, no sky.
- The hero owns its colour. No other car, roof, sign or shirt has it. `film check` counts.
- Many small things move, all the time, smoothly: cars that brake, people that walk, a boat, a train. A little faster than life (1.3 to 2 times), never in jumps. Jumpy time-lapse is the most common mistake.
- Clean and bright: sun from the side, clear shadows, few dirt. Things are simple and well made, like good toys.
- One place per chapter, shown as a whole. The camera drifts and turns slowly, it never flies low.
- Show people kindly. Real places: check from maps and photos what is there, and say when it is simplified. No real company names or logos without the user's right to use them. Do not copy an existing film or living artist.

## Mixing styles
A long script can use several style skills, one per section. Give each section its own row and style in the shot plan, and keep the voice-over as one timeline. This skill renders only its own sections (`film render part2.mp4`), at the size and frame rate the other sections use. Load the other skill for its sections. If it is not installed, say so and offer the nearest look you can make here. Join the parts with ffmpeg: hard cuts between styles, on a word or a sound. Keep one thing the same across the join (a shape, a colour, a movement), so the change feels planned.

## Files
| Read | When |
|---|---|
| `references/story.md` | steps 3 to 5: the hero and its way, hooks, the guided tour, how to write the narration |
| `references/treatments.md` | step 4: twelve visual styles inside tilt-shift, with the calls to build them |
| `references/look.md` | steps 4 and 6: lens, band, height, colour, light, speed, with numbers |
| `references/engine.md` | step 6: every call, first the ones of this style, then the general ones |
| `references/modelling.md` | step 6: how to build a place people recognise, houses, vehicles, routes, crowds, free 3D models |
| `references/sound.md` | step 6: voice timing, effects, music, mixing |
| `references/checks.md` | steps 6 and 7: what to look for in the passes, and how to fix it |
| `starter/film.cpp` | step 6: a small working film to learn the calls |

## If something breaks
This is version 1.0 (28 December 2026), the first public one, so a step may fail on a computer it has not met before. Read the error and try to repair it here first. If the same step still fails after two honest tries, stop and say so plainly, then write `problem-report.txt` in the project folder and show it: skill name and version, system (Windows, Mac or Linux) and compiler or browser version, the step, the last lines of the error, what you tried. Keep it under 900 characters so that it fits into a comment. Leave out names, e-mail addresses, folder paths and the user's story. Tell them where to send it: https://wakazaka.github.io/pixel-lessons/#report. Sending it is their choice, so never post it yourself.

Made by Pixel Lessons, youtube.com/@Pixel_lessons. Licences: `LICENSES.md`.
