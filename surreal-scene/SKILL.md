---
name: surreal-scene
description: Turns any topic, title, script or story into a quiet surreal film - a calm, realistic, ordinary place with exactly one impossible thing in it, shown late, usually by a slow pull-back, without words in the picture and without an explanation, with a calm narration, long shots and quiet sound, path traced to MP4 by C++ code on the user's own computer. Use it whenever someone asks for surreal, dreamlike, uncanny, liminal space, magical realism, "something is wrong here", a giant or floating thing in a normal place, a reveal shot, a slow pull-back with a surprise at the end, says /surreal-scene, or wants one part of a longer video in this style, even if they only give a topic and the word surreal.
---

# Surreal scene

A strange place with strange things is only fantasy. A surreal picture is a normal place that people believe, with one thing in it that cannot be. The eye accepts the room, the light, the chair, and then it is too late to doubt them. So nearly all the work goes into the ordinary part, and the impossible part gets the same light, the same dust and the same calm camera as everything else.

You bring the user's own story into this look. The engine gives you true light, believable places, things in their real size, a camera that waits, and quiet sound. It contains no finished scenes on purpose: every picture is made new for this story. The two chairs in `starter/film.cpp` only show how the calls work, so never put them in a user's film.

## The seven steps

Work through them in order. There are three stops. At a stop, show the work, ask one clear question, and end your turn. The stops exist because pictures cost time to make and the story belongs to the user: a wrong guess is cheap to fix in a plan and expensive to fix in a film. If the user says "skip the questions", you may join stop 1 and stop 2 into one, but always keep stop 3, since it comes right before the long render.

### 1. Ask for the topic
If the user has not named one, ask only this: what is the topic, title or story? Then ask the rest together in one go (use a question card if you have one), with these defaults ready:
- Length: 15, 30 or 60 seconds, or longer. Default 30.
- Voice: their own recording, an AI voice they have, or captions only. Default captions only. You write the narration in every case.
- Shape: 16:9, 9:16 or 1:1. Default 16:9.
- Who is it for?
- Only one part of a longer video? Then ask which part, and which styles the other parts have.

Skip whatever they already told you.

### 2. Research it
Make a project folder where the user works, for example `my-film/`, with `previews/` inside. All files of the film go there. Leave the skill folder unchanged.

Search the web before you write anything, even if you know the topic. Collect two things:
- **Facts:** what happened or how it works, with numbers, dates and the source of each one. Prefer first-hand sources (museums, universities, the people involved). Two sources for anything surprising. Leave out what you cannot confirm, or mark it as disputed. Five to eight good facts are enough for 30 seconds; stop there.
- **What the ordinary place looks like:** real photos of that kind of street, kitchen, car park or beach, in that country and time. Write down what makes it believable: sizes, materials, wear, where the lamps are, what people leave lying around, at what hour the light looks like that. The place carries the whole film, so "a kitchen" is not enough; "narrow kitchen, one window left, gas stove, tiles to shoulder height, a calendar, chairs that do not match" is. If you cannot see a picture of it, ask the user for one reference photo at stop 1. Mark notes that come from your own knowledge.

For an invented story, research the places, objects and clothes in it. Save everything in `research.md` with links. No web access: say so, use what the user gives you, and mark every fact that still needs a check.

### 3. Show the research and the concept — STOP 1
Fill in `assets/concept-template.md`, save it as `concept.md` and show it in the chat: the idea in one sentence, the facts with sources, the **last picture**, the **belief** and the hour of the day. `references/story.md` explains how to find them.

The last picture is what lifts this style above a trick: write it first, in one plain sentence that contains exactly one impossible thing. Then find the belief: what do people take for granted until that moment, and which ordinary picture makes them do it? The impossible thing should say what the topic feels like. Work out the best concept fully and add two others in two lines each, with your recommendation.

Ask: does this concept work for you, or should I change something? Wait for the answer.

### 4. Write the shot plan — STOP 2
Fill in `assets/shotplan-template.md`: one row per shot with time, narration, picture, visual style, camera, what people believe at that moment, when the impossible thing enters, sound and assets. Pick the visual style of every section from `references/treatments.md` and give a reason in a few words. Offer an alternative for the two or three most important shots, so the user has a real choice. Describe every asset that must be built or found; section 2 of `references/modelling.md` says which way suits which subject.

Write the narration in full, every line with its start and end time. It speaks about ordinary things and never names what is wrong. If a section should be in another style (halftone, film noir and so on), write that style in its row. See "Mixing styles" below.

Save it as `shotplan.md`, show it, and ask what they want to change: style, narration, voice-over or assets. Wait.

### 5. Change what they ask
Edit the plan, show the changed rows, check that times and word counts still fit, and ask again. Repeat until they say yes to all of it. Do not start building while anything is open.

### 6. Build it
Read `references/engine.md` and `references/modelling.md` first, and `references/look.md` for the numbers.
1. Check the computer: `bash tools/check_setup.sh` (Windows without bash: `powershell -ExecutionPolicy Bypass -File tools/check_setup.ps1`). If something is missing, show the install line and ask before you install.
2. Write `film.cpp` and `credits.md` in the project folder.
3. Build the ordinary place first, without the impossible thing. Render a still from the first camera, **open it and look at it**, compare it with your research photos, fix it, look again. Expect three or more rounds. If a stranger would doubt the room, nobody will be moved by what is in it.
4. Add the impossible thing with `f.wrong()`, in the same light. Then the camera with `Reveal`, then the other shots, then sound.
5. Run `film sheet`, `film passes` and `film check` (it tells you when the impossible thing, its shadow or its mirror image comes into the picture), and go through `references/checks.md`.

Tell the user in a line how it is going when something is worth showing. Save the previous version before larger changes.

### 7. Three pictures — STOP 3
Set `film.preview` to the picture people believe, the moment the frame opens, and the last picture. Run `film previews previews`, look at them yourself first (no half-finished moves, nothing floating by accident), then show all three. Say how long the final render will take (time one still and multiply). Ask: do you approve these three, so I can make the final film? Wait.

After the yes: `film render out.mp4`. Then check the finished file, not only the code: take pictures out of the MP4 with ffmpeg, look at them, check length and loudness. Hand over the film, the captions file (`.srt`), `credits.md` and the sources, and say in two sentences what you made. If they want changes, fix, make the three pictures again, and ask again.

## Rules that protect the look

- One impossible thing per film, or per chapter. Two of them make a dream world, and in a dream world nothing surprises.
- Everything else is ordinary: real sizes, real wear, one clear light, a normal lens. No purple sky, no glow, no mist that says "magic".
- The impossible thing obeys the light. It has a shadow, touches the ground, gets dusty and mirrors the window.
- Late, slow and without comment. Hold, move, rest. No words in the picture, no zoom onto it, no surprised person, no loud hit.
- The camera is calm: still or on a slow line, never hand-held. Long shots, 8 to 15 seconds, few cuts.
- The user's story, characters and brand come first. Do not copy an existing film, painting, character, logo or living artist, and do not invent quotes or numbers. Real people: only with material the user supplies, and never in a false scene.

## Mixing styles
A long script can use several style skills, one per section. Give each section its own row and style in the shot plan, and keep the voice-over as one timeline. This skill renders only its own sections (`film render part2.mp4`), at the size and frame rate the other sections use. Load the other skill for its sections. If it is not installed, say so and offer the nearest look you can make here. Join the parts with ffmpeg: hard cuts between styles, on a word or a sound. Keep one thing the same across the join (a shape, a colour, a movement), so the change feels planned.

## Files
| Read | When |
|---|---|
| `references/story.md` | steps 3 to 5: the last picture, eight ways to break reality, narration |
| `references/treatments.md` | step 4: twelve visual styles inside the surreal scene, with the calls to build them |
| `references/look.md` | steps 4 and 6: light, lens, size, contact, framing, movement |
| `references/engine.md` | step 6: every call, with short examples |
| `references/modelling.md` | step 6: how to build places people believe, objects, people, free 3D models |
| `references/sound.md` | step 6: narration timing, quiet sound, silence |
| `references/checks.md` | steps 6 and 7: what to look for, and how to fix it |
| `starter/film.cpp` | step 6: a small working film to learn the calls |

## If something breaks
This is version 1.0 (28 December 2026), the first public one, so a step may fail on a computer it has not met before. Read the error and try to repair it here first. If the same step still fails after two honest tries, stop and say so plainly, then write `problem-report.txt` in the project folder and show it: skill name and version, system (Windows, Mac or Linux) and compiler or browser version, the step, the last lines of the error, what you tried. Keep it under 900 characters so that it fits into a comment. Leave out names, e-mail addresses, folder paths and the user's story. Tell them where to send it: https://wakazaka.github.io/pixel-lessons/#report. Sending it is their choice, so never post it yourself.

Made by Pixel Lessons, youtube.com/@Pixel_lessons. Licences: `LICENSES.md`.
