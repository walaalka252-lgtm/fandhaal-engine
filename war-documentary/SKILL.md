---
name: war-documentary
description: Turns any event, topic, title or script into a cinematic miniature documentary - small models of figures, vehicles and houses on a map table under one warm lamp, filmed with a macro lens and very shallow focus, the world frozen and only the camera moving, with a calm narration, captions and sound, rendered to MP4 by C++ code on the user's own computer. It works for history, wars, disasters, crimes, inventions, sport and business. Use it whenever someone asks for a miniature documentary, war documentary, toy soldiers, tabletop or map-table reconstruction, diorama, scale models, macro lens look, frozen moment, says /war-documentary, or wants one part of a longer video in this style, even if they only give an event and the word miniature.
---

# Miniature documentary

A film crew has no camera at the moment that mattered. So the film goes to a table instead: a map, one warm lamp, small cast figures, and a macro lens that comes very close. Nothing on the table moves. The camera moves, slowly, and the viewer's own mind plays the event. That is why this style can show terrible things without showing them, and large things without a budget. The name comes from war films, but it suits any event with a place, some people and a decision: a flood, a robbery, a final match, a company that failed.

You bring the user's own story into this look. The engine gives you light that behaves like light, a macro lens, metals, paint, paper maps, figures in 18 poses, vehicles, houses, terrain boards, type and sound. It contains no finished scenes on purpose: every picture is made new for this story. The suitcase in `starter/film.cpp` only shows how the calls work, so never put it in a user's film.

## The seven steps

Work through them in order. There are three stops. At a stop, show the work, ask one clear question, and end your turn. The stops exist because pictures cost time to make and the story belongs to the user: a wrong guess is cheap to fix in a plan and expensive to fix in a film. If the user says "skip the questions", you may join stop 1 and stop 2 into one, but always keep stop 3, since it comes right before the long render.

### 1. Ask for the topic
If the user has not named one, ask only this: what is the topic, title or story? Then ask the rest together in one go (use a question card if you have one), with these defaults ready:
- Length: 15, 30 or 60 seconds, or longer. Default 30.
- Voice: their own recording, an AI voice they have, or no voice (captions only). Default captions only. This style lives from a calm narrator, so say that a voice is worth it.
- Shape: 16:9, 9:16 or 1:1. Default 16:9.
- Who is it for?
- Only one part of a longer video? Then ask which part, and which styles the other parts have.

Skip whatever they already told you.

### 2. Research it
Make a project folder where the user works, for example `my-film/`, with `previews/` inside. All files of the film go there. Leave the skill folder unchanged.

Search the web before you write anything, even if you know the topic. Collect two things:
- **Facts:** what happened or how it works, with numbers, dates and the source of each one. Prefer first-hand sources (museums, universities, the people involved). Two sources for anything surprising. Leave out what you cannot confirm, or mark it as disputed. Five to eight good facts are enough for 30 seconds; stop there.
- **What it looks like:** look at real photos and drawings of the main things (use image search if you have it, otherwise museum, manufacturer or species pages) and write down what makes them recognisable: proportions, parts and their names, materials, how they move. You will build from these notes in step 6, so "an old car" is not enough; "black saloon of 1935, upright grille, separate headlamps on stalks, running boards, spare wheel on the back" is. If the subject is hard and you cannot see a picture of it, ask the user for one reference photo at stop 1. Mark notes that come from your own knowledge.

For an invented story, research the places, objects and clothes in it. Save everything in `research.md` with links. No web access: say so, use what the user gives you, and mark every fact that still needs a check.

### 3. Show the research and the concept — STOP 1
Fill in `assets/concept-template.md`, save it as `concept.md` and show it in the chat: the idea in one sentence, the facts with sources, the hook, the **frozen moment**, the palette of materials (which metal, paint and wood), and the last picture. `references/story.md` explains how to find them.

The frozen moment is what lifts this style above filmed toys: which single second holds the whole event? The hand on the lever, the last train still at the platform, the goalkeeper before the ball. Everything on the table stands in that second, and each shot goes closer to it. Say also who gave the order, or whose decision it was, because that is where the film ends. Work out the best concept fully and add two others in two lines each, with your recommendation.

Ask: does this concept work for you, or should I change something? Wait for the answer.

### 4. Write the shot plan — STOP 2
Fill in `assets/shotplan-template.md`: one row per shot with time, narration, picture, visual style, camera and lens, light, words on screen, sound and assets. Pick the visual style of every section from `references/treatments.md` and give a reason in a few words. Offer an alternative for the two or three most important shots, so the user has a real choice. Describe every asset that must be built or found; section 2 of `references/modelling.md` says which way suits which subject. Write the **narration** in full in the same file, one line per row with start and end time: short sentences in the present tense, one fact per line, pauses between them, and the last line decides (rules in `references/story.md`). The user approves the narration here like everything else.

If a section should be in another style (halftone, risograph, film noir and so on), write that style in its row. See "Mixing styles" below.

Save it as `shotplan.md`, show it, and ask what they want to change: style, script, voice-over or assets. Wait.

### 5. Change what they ask
Edit the plan, show the changed rows, check that times and word counts still fit, and ask again. Repeat until they say yes to all of it. Do not start building while anything is open.

### 6. Build it
Read `references/engine.md` and `references/modelling.md` first, and `references/look.md` for the numbers.
1. Check the computer: `bash tools/check_setup.sh` (Windows without bash: `powershell -ExecutionPolicy Bypass -File tools/check_setup.ps1`). If something is missing, show the install line and ask before you install.
2. Write `film.cpp` and `credits.md` in the project folder.
3. Build the hardest shot first, usually the main figure or vehicle from very near. If that picture convinces, the rest will. Render a still, **open it and look at it**, compare it with your research notes, fix it, look again. Expect three or more rounds for the main subject. A subject people cannot name within a second is not finished.
4. Add the other shots, then the type, then sound.
5. Run `film sheet`, `film passes` and `film check`, and go through `references/checks.md`.

Tell the user in a line how it is going when something is worth showing. Save the previous version before larger changes.

### 7. Three pictures — STOP 3
Set `film.preview` to a strong moment near the start, one in the middle and one at the end, run `film previews previews` (the folder must exist), look at them yourself first (no blinks, no half-finished moves, no accidental cuts), then show all three. Say how long the final render will take (time one full still and multiply by the number of pictures; pictures come 24 per second). Ask: do you approve these three, so I can make the final film? Wait.

After the yes: `film render out.mp4`. Then check the finished file, not only the code: take pictures out of the MP4 with ffmpeg, look at them, check length and loudness. Hand over the film, the captions file (`.srt`), `credits.md` and the sources, and say in two sentences what you made.

If they want changes after stop 3, fix, make the three pictures again, and ask again.

## Rules that protect the look

- The world is frozen. No walking, no driving, no waving flags. Only the camera, the focus and the dust move. This one rule makes the style.
- One warm lamp, a dark room, a weak cold rim from behind. Macro lens: 80 to 100 mm, close, f 4 to 8, something soft in front and behind.
- The camera is slow: push in, slide, small Dutch tilt of 3 to 6 degrees. A tilt that people notice is too fast.
- Real materials with faults: a mould seam, chipped paint, plywood edges, folded paper. Start wide, get closer, end on the person or the desk where it was decided.

## Rules for true events

- **Facts have sources.** Every number, date, name and quote is in `research.md` with a link. Mark what is disputed, and say it in the film ("reports differ").
- **No glory and no gore.** No blood, no bodies, no heroic poses with weapons for their own sake. Loss is an empty base, a toppled figure, a shoe, a list of names. It hits harder.
- **Real people** appear as unnamed figures, or by name only with facts that hold. Never invent words for them and never show them doing something that is not proven. For living people and open court cases use careful words ("is accused of").
- Show all sides as people. Ordinary flags and uniforms of the time are fine when the story needs them. Do not decorate with symbols of hate; leave them out or keep them out of focus.
- Recent tragedies: ask the user why they want to tell it, and leave out private victims. Do not copy an existing film, photo, book cover or living artist.

## Mixing styles
A long script can use several style skills, one per section. Give each section its own row and style in the shot plan, and keep the voice-over as one timeline. This skill renders only its own sections (`film render part2.mp4`), at the size and frame rate the other sections use. Load the other skill for its sections. If it is not installed, say so and offer the nearest look you can make here. Join the parts with ffmpeg: hard cuts between styles, on a word or a sound. Keep one thing the same across the join (a shape, a colour, a movement), so the change feels planned.

## Files
| Read | When |
|---|---|
| `references/story.md` | steps 3 to 5: the frozen moment, hooks, structure, how to write the narration |
| `references/treatments.md` | step 4: twelve visual styles inside the miniature documentary, with the calls to build them |
| `references/look.md` | steps 4 and 6: lens, light, materials, framing, camera speed, with numbers |
| `references/engine.md` | step 6: every call, first the ones of this style, then the general ones |
| `references/modelling.md` | step 6: figures, poses, vehicles, houses, terrain, free 3D models, what makes a model believable |
| `references/sound.md` | step 6: voice timing, effects, music, mixing |
| `references/checks.md` | steps 6 and 7: what to look for in the passes, and how to fix it |
| `starter/film.cpp` | step 6: a small working film to learn the calls |

## If something breaks
This is version 1.0 (28 December 2026), the first public one, so a step may fail on a computer it has not met before. Read the error and try to repair it here first. If the same step still fails after two honest tries, stop and say so plainly, then write `problem-report.txt` in the project folder and show it: skill name and version, system (Windows, Mac or Linux) and compiler or browser version, the step, the last lines of the error, what you tried. Keep it under 900 characters so that it fits into a comment. Leave out names, e-mail addresses, folder paths and the user's story. Tell them where to send it: https://wakazaka.github.io/pixel-lessons/#report. Sending it is their choice, so never post it yourself.

Made by Pixel Lessons, youtube.com/@Pixel_lessons. Licences: `LICENSES.md`.
